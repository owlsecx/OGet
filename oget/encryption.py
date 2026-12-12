from __future__ import annotations

from .dependency_checks import Fernet, InvalidToken

import hashlib
import os
import sys
from pathlib import Path
from typing import Optional

from .dependency_checks import HAS_CRYPTO, LOG_DIR, logger
from .helpers import alert
from .terminal_colors import C, color

KEY_FILE = LOG_DIR / "secret.key"


def load_or_generate_key() -> bytes:
    if not HAS_CRYPTO:
        print(color("  [✘] cryptography not installed.", C.RED))
        print(color("      pip install cryptography", C.YELLOW))
        sys.exit(1)
    if KEY_FILE.exists():
        key = KEY_FILE.read_bytes()
        print(color(f"  [✔] Using existing key: {KEY_FILE}", C.DIM))
    else:
        key = Fernet.generate_key()
        KEY_FILE.write_bytes(key)
        KEY_FILE.chmod(0o600)
        print(color(f"  [✔] New encryption key saved: {KEY_FILE}", C.GREEN))
    return key


def encrypt_file(file_path: str, key: bytes) -> Optional[str]:
    try:
        fernet   = Fernet(key)
        data     = Path(file_path).read_bytes()
        enc_data = fernet.encrypt(data)
        enc_path = file_path + ".enc"
        Path(enc_path).write_bytes(enc_data)
        os.remove(file_path)
        print(color(f"  [✔] Encrypted → {enc_path}", C.GREEN))
        logger.info("Encrypted: %s", enc_path)
        return enc_path
    except Exception as exc:
        alert(f"Encryption failed: {exc}")
        logger.error("Encryption failed for %s: %s", file_path, exc)
        return None


def decrypt_file(enc_path: str, key: bytes) -> bool:
    if not HAS_CRYPTO:
        alert("cryptography not installed.")
        return False
    try:
        fernet   = Fernet(key)
        data     = Path(enc_path).read_bytes()
        dec_data = fernet.decrypt(data)
        out_path = enc_path.removesuffix(".enc") if enc_path.endswith(".enc") else enc_path + ".dec"
        Path(out_path).write_bytes(dec_data)
        print(color(f"  [✔] Decrypted → {out_path}", C.GREEN))
        logger.info("Decrypted: %s → %s", enc_path, out_path)
        return True
    except InvalidToken:
        alert("Decryption failed — wrong key or corrupt file.")
        return False
    except Exception as exc:
        alert(f"Decryption error: {exc}")
        return False


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()
