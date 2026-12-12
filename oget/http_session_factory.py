from __future__ import annotations

import requests
from requests.adapters import HTTPAdapter
from typing import Optional
from urllib3.util.retry import Retry

def make_session(proxy: Optional[str] = None, retry: int = 0) -> requests.Session:
    """Return a requests.Session with retry adapter and optional proxy."""
    session = requests.Session()
    adapter = HTTPAdapter(
        max_retries=Retry(
            total=retry,
            backoff_factor=0.5,
            status_forcelist={429, 500, 502, 503, 504},
            allowed_methods={"GET", "HEAD"},
            raise_on_status=False,
        ),
        pool_maxsize=32,
        pool_connections=16,
    )
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    if proxy:
        session.proxies = {"http": proxy, "https": proxy}
    return session
