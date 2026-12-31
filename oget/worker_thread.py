from __future__ import annotations

import threading
from queue import Empty, Queue
from typing import Dict, Optional

from .core_download import download_file
from .rate_limiter import RateLimiter

def _worker(
    q:            Queue,
    results:      list,
    output_dir:   str,
    cfg:          Dict,
    encrypt:      bool,
    key:          Optional[bytes],
    total:        int,
    rate_limiter: Optional[RateLimiter],
    stop_event:   threading.Event,
):
    while not stop_event.is_set():
        try:
            index, url = q.get_nowait()
        except Empty:
            break
        try:
            ok = download_file(
                url          = url,
                output_dir   = output_dir,
                cfg          = cfg,
                encrypt      = encrypt,
                key          = key,
                index        = index,
                total        = total,
                rate_limiter = rate_limiter,
            )
            results.append((url, ok))
        finally:
            q.task_done()
