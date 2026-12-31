from __future__ import annotations

from .dependency_checks import tqdm

import os
import random
import requests
import time
from typing import Dict, Optional
from urllib.parse import urlparse

from .dependency_checks import HAS_TQDM, logger
from .encryption import encrypt_file, sha256_file
from .helpers import _is_local_url, alert, dry_run_probe, fmt_bytes, fmt_eta, fmt_speed, sanitize_filename, validate_url
from .history import log_download
from .http_session_factory import make_session
from .rate_limiter import RateLimiter, safe_print
from .terminal_colors import C, color
from .user_agent_pool import get_headers

def download_file(
    url:         str,
    output_dir:  str,
    cfg:         Dict,
    encrypt:     bool          = False,
    key:         Optional[bytes] = None,
    index:       int           = 1,
    total:       int           = 1,
    rate_limiter: Optional[RateLimiter] = None,
) -> bool:
    stealth      = cfg.get("stealth",      False)
    proxy        = cfg.get("proxy",        None) or None
    no_progress  = cfg.get("no_progress",  False)
    resume       = cfg.get("resume",       True)
    verify       = cfg.get("verify",       False)
    timeout      = cfg.get("timeout",      30)
    retry        = cfg.get("retry",        3)
    chunk_size   = cfg.get("chunk_size",   16384)
    smin         = cfg.get("stealth_min_delay", 2.5)
    smax         = cfg.get("stealth_max_delay", 9.0)

    if not validate_url(url):
        safe_print(color(f"  [✘] Invalid URL: {url}", C.RED))
        log_download(url, "", 0, "invalid_url")
        return False

    if cfg.get("dry_run"):
        probe = dry_run_probe(url, cfg)
        safe_print(color(f"  [DRY-RUN] {url}", C.YELLOW))
        safe_print(color(
            f"    status={probe.get('status')}  len={probe.get('content_length')}  "
            f"type={probe.get('content_type')}", C.DIM))
        log_download(url, "", 0, "dry_run")
        return str(probe.get("status")).startswith(("http_2", "http_3"))

    if not cfg.get("allow_external", False) and not _is_local_url(url):
        safe_print(color(
            f"  [✘] External URL blocked (enable allow_external / --allow-external): {url}",
            C.RED))
        log_download(url, "", 0, "blocked_external")
        return False

    os.makedirs(output_dir, exist_ok=True)

    parsed   = urlparse(url)
    raw_name = parsed.path.split("/")[-1].split("?")[0]
    filename = sanitize_filename(raw_name) if raw_name else f"oget_{int(time.time())}"
    output_path = os.path.join(output_dir, filename)

    # unfinished data has its own name; a complete file is never touched half way
    part_path = output_path + ".part"

    prefix = color(f"  [{index}/{total}]", C.CYAN)

    for attempt in range(1, retry + 1):
        try:
            session = make_session(proxy=proxy)
            headers = get_headers()

            resume_pos = 0
            if resume and os.path.exists(part_path):
                resume_pos = os.path.getsize(part_path)
                if resume_pos > 0:
                    headers["Range"] = f"bytes={resume_pos}-"
                    if not stealth:
                        safe_print(color(f"  │  Resuming from {fmt_bytes(resume_pos)}…", C.DIM))

            r = session.get(url, headers=headers, stream=True, timeout=timeout)

            # Handle 206 Partial Content for resumed downloads
            if resume_pos > 0 and r.status_code == 416:
                # the unfinished file does not fit to this address any more: start again
                os.unlink(part_path)
                continue

            r.raise_for_status()

            total_size = int(r.headers.get("content-length", 0))
            max_b = int(cfg.get("max_bytes") or 0)
            if max_b and total_size and (total_size + resume_pos) > max_b:
                safe_print(color(f"  [✘] Refusing download > max_bytes ({max_b}): {url}", C.RED))
                log_download(url, output_path, 0, "too_large")
                return False
            if resume_pos and r.status_code == 200:
                # Server does not support range — restart
                resume_pos = 0
                headers.pop("Range", None)

            write_mode = "ab" if (resume and resume_pos > 0) else "wb"

            show_bar = HAS_TQDM and not stealth and not no_progress and total_size > 0

            if not stealth:
                safe_print(f"\n{prefix} {color(filename, C.WHITE, C.BOLD)}")
                safe_print(f"    {color('URL  :', C.CYAN)} {color(url[:72], C.DIM)}")
                if total_size:
                    safe_print(f"    {color('Size :', C.CYAN)} {color(fmt_bytes(total_size + resume_pos), C.WHITE)}")
                if proxy:
                    safe_print(f"    {color('Proxy:', C.CYAN)} {color(proxy, C.DIM)}")

            bar = None
            if show_bar:
                bar = tqdm(
                    total=total_size + resume_pos,
                    initial=resume_pos,
                    desc=f"    {color('Fetch', C.CYAN)}",
                    unit="B", unit_scale=True, unit_divisor=1024,
                    bar_format="{l_bar}{bar:25}{r_bar}",
                    leave=False,
                )

            t_start     = time.monotonic()
            downloaded  = resume_pos

            with open(part_path, write_mode) as fh:
                for chunk in r.iter_content(chunk_size=chunk_size):
                    if chunk:
                        fh.write(chunk)
                        downloaded += len(chunk)
                        if bar:
                            bar.update(len(chunk))
                        if rate_limiter:
                            rate_limiter.consume(len(chunk))

            if bar:
                bar.close()

            # the server said how long the file is: less than that is no success
            if total_size and not r.headers.get("content-encoding") and downloaded != total_size + resume_pos:
                raise requests.exceptions.ConnectionError(
                    f"incomplete: {downloaded} of {total_size + resume_pos} bytes")

            elapsed = max(time.monotonic() - t_start, 0.001)
            os.replace(part_path, output_path)
            size    = os.path.getsize(output_path)
            speed   = (size - resume_pos) / elapsed

            if not stealth:
                safe_print(f"    {color('Saved:', C.CYAN)} {color(output_path, C.WHITE)}")
                safe_print(f"    {color('Size :', C.CYAN)} {color(fmt_bytes(size), C.GREEN)}")
                safe_print(f"    {color('Speed:', C.CYAN)} {color(fmt_speed(speed), C.WHITE)}")

            checksum = None
            if verify or encrypt:
                checksum = sha256_file(output_path)
                if not stealth:
                    safe_print(f"    {color('SHA256:', C.CYAN)} {color(checksum, C.DIM)}")
                logger.info("SHA256 %s %s", checksum, output_path)

            if encrypt and key:
                encrypt_file(output_path, key)

            log_download(url, output_path, size, "ok", checksum)
            logger.info("OK  %s  %s  %.1f KB/s", filename, fmt_bytes(size), speed / 1024)

            if not stealth:
                safe_print(color(f"    [✔] Done in {fmt_eta(elapsed)}", C.GREEN))
            else:
                safe_print(color(f"  [✔] {filename} ({fmt_bytes(size)}) @ {fmt_speed(speed)}", C.GREEN))

            if stealth:
                delay = random.uniform(smin, smax)
                time.sleep(delay)

            return True

        except requests.exceptions.HTTPError as exc:
            code = exc.response.status_code if exc.response is not None else "?"
            safe_print(color(f"  [✘] HTTP {code}: {url}", C.RED))
            logger.warning("HTTP %s: %s", code, url)
            # No retry on 4xx client errors (except 429)
            if isinstance(code, int) and 400 <= code < 500 and code != 429:
                log_download(url, output_path, 0, f"http_{code}")
                return False

        except requests.exceptions.ProxyError:
            safe_print(color(f"  [✘] Proxy error: {proxy}", C.RED))
            log_download(url, output_path, 0, "proxy_error")
            return False

        except requests.exceptions.SSLError as exc:
            safe_print(color(f"  [✘] SSL error: {exc}", C.RED))
            logger.warning("SSL: %s %s", url, exc)
            log_download(url, output_path, 0, "ssl_error")
            return False

        except requests.exceptions.ConnectionError as exc:
            safe_print(color(f"  [✘] Connection error (attempt {attempt}/{retry}): {url}", C.RED))
            if "ncomplete" in str(exc):
                safe_print(color("      incomplete: the server closed before the whole file was sent", C.RED))
            logger.warning("Connection [%d/%d]: %s %s", attempt, retry, url, exc)

        except requests.exceptions.Timeout:
            safe_print(color(f"  [✘] Timeout (attempt {attempt}/{retry}): {url}", C.RED))
            logger.warning("Timeout [%d/%d]: %s", attempt, retry, url)

        except OSError as exc:
            alert(f"File system error: {exc}")
            logger.error("OSError: %s %s", url, exc)
            log_download(url, output_path, 0, "fs_error")
            return False

        except Exception as exc:
            safe_print(color(f"  [✘] Unexpected error (attempt {attempt}/{retry}): {exc}", C.RED))
            logger.error("Unexpected [%d/%d]: %s %s", attempt, retry, url, exc)

        if attempt < retry:
            wait = min(2 ** attempt + random.uniform(0, 1), 60)
            if not stealth:
                safe_print(color(f"  │  Retrying in {wait:.1f}s…", C.DIM))
            time.sleep(wait)

    log_download(url, output_path, 0, "failed")
    logger.error("FAILED: %s", url)
    return False
