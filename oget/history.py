from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Dict, List, Optional

from .dependency_checks import LOG_DIR, logger
from .helpers import alert, fmt_bytes, print_header, section, stamp
from .terminal_colors import C, color

HISTORY_FILE = LOG_DIR / "history.json"


_hist_lock   = threading.Lock()


def _history_url(value):
    """Keep the origin only. Paths and queries may contain access tokens."""
    from urllib.parse import urlsplit
    try:
        parsed = urlsplit(value if "://" in value else "//" + value)
        host = parsed.hostname
        if not host or any(ch in host for ch in ("@", "\\", "%")):
            return "[REDACTED]"
        if ":" in host:
            host = "[" + host + "]"
        port = f":{parsed.port}" if parsed.port is not None else ""
        return (parsed.scheme + "://" if parsed.scheme else "") + host + port
    except (ValueError, TypeError, AttributeError):
        return "[REDACTED]"


def log_download(url: str, path: str, size: int, status: str, checksum: Optional[str] = None):
    with _hist_lock:
        try:
            history: List[Dict] = []
            if HISTORY_FILE.exists():
                history = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
            history.append({
                "timestamp": stamp(),
                "url":       _history_url(url),
                "path":      str(path),
                "size":      size,
                "status":    status,
                "sha256":    checksum,
            })
            # Keep last 500 records
            if len(history) > 500:
                history = history[-500:]
            HISTORY_FILE.write_text(json.dumps(history, indent=2), encoding="utf-8")
        except Exception as exc:
            logger.error("History write error: %s", exc)


def show_history(limit: int = 30):
    print_header("Download History")
    if not HISTORY_FILE.exists():
        print(color("  [✘] No history found.", C.DIM))
        print()
        return

    try:
        history: List[Dict] = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except Exception:
        print(color("  [✘] Could not read history.", C.RED))
        return

    total   = len(history)
    ok_n    = sum(1 for e in history if e.get("status") == "ok")
    fail_n  = total - ok_n
    section(f"Records — {total} total  |  {ok_n} ok  |  {fail_n} failed")

    header_cols = f"    {'Timestamp':<21} {'Status':<12} {'Size':<10} {'File'}"
    print(color(header_cols, C.DIM))
    print(color("  " + "─" * 64, C.DIM))

    for entry in history[-limit:]:
        st    = entry.get("status", "?")
        s_clr = C.GREEN if st == "ok" else C.RED
        sz    = fmt_bytes(entry.get("size", 0))
        # Older versions accidentally used the function call as a field name.
        url = entry.get("url") or entry.get("_history_url(url)", "")
        fname = Path(entry.get("path") or "").name or (_history_url(url)[:35] if url else "")
        sha   = entry.get("sha256", "")
        sha_s = color(f"  SHA: {sha[:16]}…", C.DIM) if sha else ""
        print(
            f"    {color(entry.get('timestamp','')[:19], C.WHITE)}  "
            f"{color(f'{st:<12}', s_clr)}"
            f"{color(f'{sz:<10}', C.DIM)}"
            f"{color(fname, C.CYAN)}"
            f"{sha_s}"
        )
    print()


def clear_history():
    try:
        HISTORY_FILE.unlink(missing_ok=True)
        print(color("  [✔] History cleared.", C.GREEN))
    except Exception as exc:
        alert(f"Could not clear history: {exc}")
