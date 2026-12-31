from __future__ import annotations

import argparse
import json
import os
import sys
from typing import List

from .banner import VERSION, banner
from .config import interactive_config, load_config, show_dep_status
from .encryption import decrypt_file, load_or_generate_key
from .helpers import alert, validate_url, write_integrity_report
from .history import HISTORY_FILE, clear_history, show_history
from .run_downloads import run_downloads
from .terminal_colors import C, color

def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="oget",
        description="OGet — Secure Multi-File Downloader (Owl OS)",
        formatter_class=argparse.RawTextHelpFormatter,
        add_help=True,
    )
    ap.add_argument("-u", "--urls",        nargs="+", metavar="URL",  help="One or more direct URLs")
    ap.add_argument("-f", "--file",        metavar="FILE",            help="TXT file with URLs (one per line)")
    ap.add_argument("-o", "--output-dir",  metavar="DIR",             help="Output directory (default: downloads)")
    ap.add_argument("-t", "--threads",     type=int, metavar="N",     help="Concurrent threads (default: 5)")
    ap.add_argument("-e", "--encrypt",     action="store_true",       help="Encrypt files after download")
    ap.add_argument("-d", "--decrypt",     metavar="FILE",            help="Decrypt a .enc file")
    ap.add_argument("-p", "--proxy",       metavar="URL",             help="Proxy URL (http:// or socks5://)")
    ap.add_argument("-s", "--stealth",     action="store_true",       help="Stealth mode")
    ap.add_argument("-b", "--background",  action="store_true",       help="Background daemon mode")
    ap.add_argument("--resume",            action="store_true",       help="Resume interrupted downloads")
    ap.add_argument("--verify",            action="store_true",       help="SHA-256 verify after download")
    ap.add_argument("--dry-run",           action="store_true",       help="HEAD probe only — no file write")
    ap.add_argument("--live",              action="store_true",       help="Disable dry-run (real download)")
    ap.add_argument("--allow-external",    action="store_true",       help="Allow non-localhost/private URLs")
    ap.add_argument("--max-bytes",         type=int, metavar="N",     help="Refuse downloads larger than N bytes")
    ap.add_argument("--no-progress",       action="store_true",       help="Disable progress bars")
    ap.add_argument("--retry",             type=int, metavar="N",     help="Retry count (default: 3)")
    ap.add_argument("--timeout",           type=int, metavar="N",     help="Timeout seconds (default: 30)")
    ap.add_argument("--rate",              type=int, metavar="N",     help="Rate limit KB/s (0=unlimited)")
    ap.add_argument("--history",           action="store_true",       help="Show download history")
    ap.add_argument("--clear-hist",        action="store_true",       help="Clear download history")
    ap.add_argument("--config",            action="store_true",       help="Interactive config editor")
    ap.add_argument("--check-deps",        action="store_true",       help="Show dependency status")
    ap.add_argument("--version",           action="version",          version=f"OGet v{VERSION}")
    return ap


def cli_main(args: argparse.Namespace):
    """Handle non-interactive CLI invocation."""
    banner()
    cfg = load_config()

    if args.config:
        interactive_config(); return
    if args.check_deps:
        show_dep_status(); return
    if args.history:
        show_history(); return
    if getattr(args, "clear_hist", False):
        clear_history(); return

    if args.decrypt:
        if not os.path.isfile(args.decrypt):
            alert(f"File not found: {args.decrypt}"); sys.exit(1)
        if not decrypt_file(args.decrypt, load_or_generate_key()):
            sys.exit(1)
        return

    # Override config with CLI flags
    if args.output_dir:   cfg["output_dir"]   = args.output_dir
    if args.threads:      cfg["threads"]       = args.threads
    if args.retry:        cfg["retry"]         = args.retry
    if args.timeout:      cfg["timeout"]       = args.timeout
    if args.rate is not None: cfg["rate_kbps"] = args.rate
    if args.stealth:      cfg["stealth"]       = True
    if args.resume:       cfg["resume"]        = True
    if args.verify:       cfg["verify"]        = True
    if args.no_progress:  cfg["no_progress"]   = True
    if args.proxy:        cfg["proxy"]         = args.proxy
    cfg["dry_run"] = True
    if getattr(args, "live", False):
        cfg["dry_run"] = False
    if getattr(args, "dry_run", False):
        cfg["dry_run"] = True
    if getattr(args, "allow_external", False):
        cfg["allow_external"] = True
    if getattr(args, "max_bytes", None):
        cfg["max_bytes"] = args.max_bytes

    # Collect URLs
    urls: List[str] = []
    bad_urls = 0
    if args.urls:
        for u in args.urls:
            if validate_url(u):
                urls.append(u)
            else:
                alert(f"Skipping invalid URL: {u}", "MED")
                bad_urls += 1

    if args.file:
        if not os.path.exists(args.file):
            alert(f"File not found: {args.file}"); sys.exit(1)
        with open(args.file, "r", encoding="utf-8", errors="ignore") as fh:
            for line in fh:
                line = line.strip()
                if line and not line.startswith("#") and validate_url(line):
                    urls.append(line)

    if not urls:
        alert("No valid URLs provided. Use -u or -f.")
        sys.exit(1)

    key = load_or_generate_key() if args.encrypt else None
    good, failed = run_downloads(
        urls       = urls,
        output_dir = cfg["output_dir"],
        cfg        = cfg,
        encrypt    = args.encrypt,
        key        = key,
        background = args.background,
    )
    try:
        hist = []
        if HISTORY_FILE.exists():
            hist = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))[-max(len(urls), 1):]
        rep = write_integrity_report(hist, cfg["output_dir"])
        print(color(f"  [✔] Integrity report → {rep}", C.GREEN))
    except Exception as exc:
        alert(f"Integrity report skipped: {exc}", "LOW")
    if failed or bad_urls or good < len(urls):
        sys.exit(1)
