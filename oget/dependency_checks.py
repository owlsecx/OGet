from __future__ import annotations

import logging
import sys
from pathlib import Path

def _require(pkg, install_hint):
    import importlib.util
    if importlib.util.find_spec(pkg) is None:
        print(f"\033[91m  [✘] Missing package: {pkg}\033[0m")
        print(f"\033[93m  [!] Install with: {install_hint}\033[0m")
        sys.exit(1)


_require("requests", "pip install requests")


try:
    from tqdm import tqdm
    HAS_TQDM = True
except ImportError:
    tqdm = None
    HAS_TQDM = False


try:
    from cryptography.fernet import Fernet, InvalidToken
    HAS_CRYPTO = True
except ImportError:
    Fernet = None
    InvalidToken = Exception
    HAS_CRYPTO = False


try:
    from fake_useragent import UserAgent
    _UA_INSTANCE = UserAgent(fallback="Mozilla/5.0")
    HAS_UA = True
except Exception:
    HAS_UA = False
    _UA_INSTANCE = None


LOG_DIR  = Path.home() / ".oget"


LOG_DIR.mkdir(exist_ok=True)


_log_file = LOG_DIR / "oget.log"


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    handlers=[logging.FileHandler(_log_file, encoding="utf-8")],
)


logger = logging.getLogger("oget")


def set_no_color(flag: bool = True) -> None:
    global _NO_COLOR
    _NO_COLOR = flag
