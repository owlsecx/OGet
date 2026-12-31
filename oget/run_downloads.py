from __future__ import annotations

import signal
import threading
from queue import Queue
from typing import Dict, List, Optional, Tuple

from .dependency_checks import logger
from .helpers import alert, section
from .rate_limiter import RateLimiter, safe_print
from .terminal_colors import C, color
from .worker_thread import _worker

def run_downloads(
    urls:        List[str],
    output_dir:  str,
    cfg:         Dict,
    encrypt:     bool = False,
    key:         Optional[bytes] = None,
    background:  bool = False,
) -> Tuple[int, int]:

    if not urls:
        alert("No URLs to download.", "LOW")
        return 0, 0

    rate_kbps    = cfg.get("rate_kbps", 0)
    rate_limiter = RateLimiter(rate_kbps * 1024) if rate_kbps > 0 else None
    max_threads  = max(1, min(cfg.get("threads", 5), 32, len(urls)))
    stealth      = cfg.get("stealth", False)

    q          = Queue()
    results    = []
    stop_event = threading.Event()

    for i, url in enumerate(urls, 1):
        q.put((i, url))

    if not stealth:
        section(f"Queue — {len(urls)} file(s) | {max_threads} thread(s)")
        for i, url in enumerate(urls, 1):
            fname = url.split("/")[-1].split("?")[0] or url[:50]
            print(f"    {color(str(i)+'.', C.DIM)} {color(fname, C.WHITE)}")
        if rate_kbps:
            print(color(f"    Rate limit: {rate_kbps} KB/s", C.DIM))
        print()

    threads = []
    for _ in range(max_threads):
        t = threading.Thread(
            target  = _worker,
            args    = (q, results, output_dir, cfg, encrypt, key,
                       len(urls), rate_limiter, stop_event),
            daemon  = background,
        )
        t.start()
        threads.append(t)

    def _sigint_handler(sig, frame):
        stop_event.set()
        safe_print(color("\n\n[!] Interrupted — waiting for active downloads…", C.YELLOW))

    old_handler = signal.signal(signal.SIGINT, _sigint_handler)
    try:
        q.join()
    finally:
        signal.signal(signal.SIGINT, old_handler)

    ok_count   = sum(1 for _, s in results if s)
    dry        = bool(cfg.get("dry_run"))
    fail_count = len(results) - ok_count

    print()
    print(color("─" * 64, C.CYAN))
    section("Summary")
    print(f"    {color('Total    :', C.CYAN)} {color(str(len(urls)), C.WHITE)}")
    print(f"    {color('Reachable:' if dry else 'Success  :', C.CYAN)} {color(str(ok_count),   C.GREEN + C.BOLD if ok_count else C.DIM)}")
    print(f"    {color('Failed   :', C.CYAN)} {color(str(fail_count), C.RED + C.BOLD if fail_count else C.DIM)}")
    print(f"    {color('Output   :', C.CYAN)} {color(output_dir, C.DIM)}")
    if encrypt:
        print(f"    {color('Encrypted:', C.CYAN)} {color('Yes (.enc)', C.YELLOW)}")
    if dry:
        print(f"    {color('Dry run: nothing was downloaded (add --live, or switch it off in the settings).', C.YELLOW)}")
    print()
    print(color("─" * 64, C.CYAN))
    print()

    logger.info("Run complete: %d ok / %d failed", ok_count, fail_count)
    return ok_count, fail_count
