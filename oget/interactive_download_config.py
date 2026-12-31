from __future__ import annotations

import json
from typing import List

from .config import load_config
from .encryption import load_or_generate_key
from .helpers import alert, section, write_integrity_report
from .history import HISTORY_FILE
from .run_downloads import run_downloads
from .terminal_colors import C, color

def _ask_and_run(urls: List[str]):
    """Prompt user for download options and start downloads."""
    cfg = load_config()
    print()
    section("Download Options")

    out = input(color(f"  [»] Output directory [{cfg['output_dir']}]: ", C.CYAN)).strip()
    if out:
        cfg["output_dir"] = out

    t_raw = input(color(f"  [»] Threads [{cfg['threads']}]: ", C.CYAN)).strip()
    if t_raw.isdigit() and int(t_raw) > 0:
        cfg["threads"] = int(t_raw)

    proxy_raw = input(color("  [»] Proxy [leave blank for none]: ", C.CYAN)).strip()
    cfg["proxy"] = proxy_raw or cfg.get("proxy", "")

    for key_q, label, default_key in [
        ("dry_run",        "Dry-run only (HEAD probe, no download)", "dry_run"),
        ("allow_external", "Allow external (non-localhost) URLs",     "allow_external"),
        ("resume",         "Resume interrupted downloads",           "resume"),
        ("verify",         "SHA-256 verify after download",          "verify"),
    ]:
        cur = "Y" if cfg.get(default_key) else "N"
        ans = input(color(f"  [»] {label}? [{cur}]: ", C.CYAN)).strip().lower()
        if ans in ("y", "yes"):
            cfg[key_q] = True
        elif ans in ("n", "no"):
            cfg[key_q] = False

    encrypt_r = input(color("  [»] Encrypt files after download? [y/N]: ", C.CYAN)).strip().lower()
    encrypt   = encrypt_r in ("y", "yes")
    key       = load_or_generate_key() if encrypt else None

    print()
    print(color("─" * 64, C.CYAN))

    run_downloads(urls=urls, output_dir=cfg["output_dir"], cfg=cfg,
                  encrypt=encrypt, key=key)
    try:
        hist = []
        if HISTORY_FILE.exists():
            hist = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))[-max(len(urls),1):]
        rep = write_integrity_report(hist, cfg["output_dir"])
        print(color(f"  [✔] Integrity report → {rep}", C.GREEN))
    except Exception as exc:
        alert(f"Integrity report skipped: {exc}", "LOW")
