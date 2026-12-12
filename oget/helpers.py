from __future__ import annotations

import json
import os
import re
import socket
import time
from datetime import datetime
from pathlib import Path
from typing import Dict
from urllib.parse import unquote, urlparse

from .banner import VERSION
from .dependency_checks import logger
from .http_session_factory import make_session
from .terminal_colors import C, color
from .user_agent_pool import get_headers

def clear():
    os.system("cls" if os.name == "nt" else "clear")


def print_header(title: str):
    print()
    print(color("─" * 64, C.CYAN))
    print(color(f"  {title}", C.BOLD, C.CYAN))
    print(color("─" * 64, C.CYAN))


def section(title: str):
    print()
    print(color(f"  ┌─ {title}", C.YELLOW, C.BOLD))


def alert(msg: str, level: str = "HIGH"):
    clr = {
        "HIGH": C.RED,
        "MED":  C.ORANGE,
        "LOW":  C.YELLOW,
    }.get(level, C.YELLOW)
    print(f"  {color(f'[!] {level}:', clr, C.BOLD)} {color(msg, C.WHITE)}")
    logger.warning("[%s] %s", level, msg)


def stamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def fmt_bytes(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} PB"


def fmt_speed(bps: float) -> str:
    return fmt_bytes(bps) + "/s"


def fmt_eta(secs: float) -> str:
    if secs < 0:
        return "??s"
    m, s = divmod(int(secs), 60)
    h, m = divmod(m, 60)
    if h:
        return f"{h}h{m:02d}m{s:02d}s"
    if m:
        return f"{m}m{s:02d}s"
    return f"{s}s"


def sanitize_filename(name: str) -> str:
    """Remove dangerous characters from filenames."""
    name = unquote(name)
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name)
    name = name.strip(". ")
    return name or f"oget_{int(time.time())}"


def validate_url(url: str) -> bool:
    try:
        result = urlparse(url)
        if result.scheme not in ("http", "https") or not result.netloc:
            return False
        if result.username or result.password:
            return False
        return True
    except Exception:
        return False


def _is_local_url(url: str) -> bool:
    try:
        host = (urlparse(url).hostname or "").lower()
        if host in ("localhost", "127.0.0.1", "::1"):
            return True
        import ipaddress
        ip = ipaddress.ip_address(host)
        return bool(ip.is_private or ip.is_loopback or ip.is_link_local)
    except Exception:
        return False


def write_integrity_report(entries: list, out_dir: str) -> str:
    os.makedirs(out_dir, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(out_dir, f"oget_integrity_{ts}.json")
    Path(path).write_text(json.dumps({
        "tool": "OGet", "version": VERSION, "generated": stamp(),
        "count": len(entries), "entries": entries,
        "note": "Defensive integrity ledger",
    }, indent=2), encoding="utf-8")
    return path


def dry_run_probe(url: str, cfg: Dict) -> Dict:
    info = {"url": url, "status": "error", "content_length": None,
            "content_type": None, "local": _is_local_url(url), "dry_run": True}
    if not validate_url(url):
        info["status"] = "invalid_url"
        return info
    try:
        session = make_session(proxy=cfg.get("proxy") or None, retry=0)
        r = session.head(url, headers=get_headers(),
                         timeout=cfg.get("timeout", 30), allow_redirects=True)
        info["status"] = f"http_{r.status_code}"
        info["content_length"] = r.headers.get("Content-Length")
        info["content_type"] = (r.headers.get("Content-Type") or "")[:80]
        info["final_url"] = str(r.url)[:200]
    except Exception as exc:
        info["status"] = f"probe_fail:{type(exc).__name__}"
    return info


def check_connectivity(host: str = "1.1.1.1", port: int = 53, timeout: int = 3) -> bool:
    try:
        socket.setdefaulttimeout(timeout)
        socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect((host, port))
        return True
    except OSError:
        return False


def pause():
    input(color("\n[↩] Press Enter to return to main menu...", C.YELLOW))
