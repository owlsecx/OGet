from __future__ import annotations

import os
from typing import List

from .encryption import decrypt_file, load_or_generate_key
from .helpers import alert, print_header, validate_url
from .interactive_download_config import _ask_and_run
from .terminal_colors import C, color

def module_download_urls():
    print_header("Download — Direct URLs")
    print()
    print(color("  [*] Enter URLs one per line. Empty line to start.", C.DIM))
    print()
    urls: List[str] = []
    while True:
        raw = input(color(f"    URL {len(urls)+1}: ", C.CYAN)).strip()
        if not raw:
            break
        if validate_url(raw):
            urls.append(raw)
            print(color(f"    [✔] Added", C.GREEN))
        else:
            print(color("    [✘] Must start with http:// or https://", C.RED))

    if not urls:
        print(color("  [✘] No URLs added.", C.RED))
        return

    _ask_and_run(urls)


def module_download_file():
    print_header("Download — From URL File")
    print()
    path = input(color("  [»] Path to TXT file (one URL per line): ", C.CYAN)).strip().strip('"')
    if not os.path.exists(path):
        print(color(f"  [✘] File not found: {path}", C.RED))
        return

    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
        raw_lines = [l.strip() for l in fh if l.strip() and not l.startswith("#")]

    valid   = [u for u in raw_lines if validate_url(u)]
    skipped = len(raw_lines) - len(valid)

    print(color(f"  [✔] Loaded {len(valid)} URL(s)", C.GREEN))
    if skipped:
        alert(f"{skipped} line(s) skipped (invalid URL format)", "MED")

    if not valid:
        print(color("  [✘] No valid URLs found.", C.RED))
        return

    _ask_and_run(valid)


def module_decrypt():
    print_header("Decrypt .enc File")
    print()
    path = input(color("  [»] Path to .enc file: ", C.CYAN)).strip().strip('"')
    if not os.path.exists(path):
        print(color(f"  [✘] File not found: {path}", C.RED))
        return
    key = load_or_generate_key()
    decrypt_file(path, key)
