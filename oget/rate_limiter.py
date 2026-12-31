from __future__ import annotations

import threading
import time

class RateLimiter:
    """Token-bucket rate limiter (bytes/second)."""
    def __init__(self, rate_bps: float):
        self._rate      = rate_bps
        self._allowance = rate_bps
        self._last      = time.monotonic()
        self._lock      = threading.Lock()

    def consume(self, n: int):
        if self._rate <= 0:
            return
        with self._lock:
            now           = time.monotonic()
            elapsed       = now - self._last
            self._last    = now
            self._allowance = min(self._rate, self._allowance + elapsed * self._rate)
            if self._allowance < n:
                time.sleep((n - self._allowance) / self._rate)
                self._allowance = 0
            else:
                self._allowance -= n


_print_lock = threading.Lock()


def safe_print(*args, **kwargs):
    with _print_lock:
        print(*args, **kwargs)
