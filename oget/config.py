from __future__ import annotations

import json
from typing import Dict

from .dependency_checks import HAS_CRYPTO, HAS_TQDM, HAS_UA, LOG_DIR, logger
from .helpers import alert, print_header
from .terminal_colors import C, color

CONFIG_FILE = LOG_DIR / "config.json"


_DEFAULT_CONFIG: Dict = {
    "output_dir":    "downloads",
    "threads":       5,
    "retry":         3,
    "timeout":       30,
    "stealth":       False,
    "verify":        True,
    "resume":        True,
    "dry_run":       True,
    "max_bytes":     104857600,
    "allow_external": False,
    "no_progress":   False,
    "rate_kbps":     0,
    "proxy":         "",
    "chunk_size":    16384,
    "stealth_min_delay": 2.5,
    "stealth_max_delay": 9.0,
}


def load_config() -> Dict:
    cfg = dict(_DEFAULT_CONFIG)
    if CONFIG_FILE.exists():
        try:
            saved = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            cfg.update(saved)
        except Exception as exc:
            logger.warning("Config read error: %s", exc)
    return cfg


def save_config(cfg: Dict):
    try:
        CONFIG_FILE.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
        print(color(f"  [✔] Config saved → {CONFIG_FILE}", C.GREEN))
    except Exception as exc:
        alert(f"Could not save config: {exc}")


def interactive_config():
    print_header("Configuration Editor")
    cfg = load_config()
    fields = [
        ("output_dir",          "Output directory",           str),
        ("threads",             "Concurrent threads",         int),
        ("retry",               "Retry count",                int),
        ("timeout",             "Timeout (seconds)",          int),
        ("rate_kbps",           "Rate limit KB/s  (0=off)",   int),
        ("stealth",             "Stealth mode (true/false)",  bool),
        ("verify",              "SHA-256 verify (true/false)", bool),
        ("resume",              "Auto-resume (true/false)",   bool),
        ("no_progress",         "Disable progress bars",      bool),
        ("stealth_min_delay",   "Stealth min delay (s)",      float),
        ("stealth_max_delay",   "Stealth max delay (s)",      float),
    ]
    for key, label, typ in fields:
        current = cfg.get(key, _DEFAULT_CONFIG.get(key, ""))
        raw = input(
            color(f"  {label} ", C.CYAN) +
            color(f"[{current}]: ", C.DIM)
        ).strip()
        if raw:
            try:
                if typ is bool:
                    cfg[key] = raw.lower() in ("true", "yes", "1", "y")
                else:
                    cfg[key] = typ(raw)
            except ValueError:
                alert(f"Invalid value for {key}, keeping: {current}", "LOW")
    save_config(cfg)


def show_dep_status():
    print_header("Dependency Status")
    deps = [
        ("requests",           True,     "Core HTTP client"),
        ("tqdm",               HAS_TQDM, "Progress bars"),
        ("cryptography",       HAS_CRYPTO, "Fernet encryption"),
        ("fake_useragent",     HAS_UA,   "Random User-Agent"),
    ]
    for name, ok, desc in deps:
        icon = color("[✔]", C.GREEN) if ok else color("[✘]", C.RED)
        status = color("installed", C.GREEN) if ok else color("missing", C.RED)
        print(f"    {icon}  {color(name, C.WHITE):<20} {status:<20} {color(desc, C.DIM)}")
    print()
