from __future__ import annotations

from .banner import VERSION
from .terminal_colors import C, color

def show_help():
    W = 62
    border = color("║", C.CYAN)
    def row(text="", clr=C.WHITE):
        line = f"  {text}"
        pad  = W - len(line)
        return border + color(line, clr) + " " * max(pad, 0) + border

    print()
    print(color("╔" + "═" * W + "╗", C.CYAN))
    print(color("║", C.CYAN) + color(f"{'OGet v'+VERSION+' — Help & Usage':^{W}}", C.BOLD, C.WHITE) + color("║", C.CYAN))
    print(color("╠" + "═" * W + "╣", C.CYAN))

    sections = [
        ("DESCRIPTION", [
            "OGet fetches files with rotating headers, proxy support,",
            "optional Fernet encryption, stealth delays, resume,",
            "SHA-256 checksum verification, and daemon mode.",
            "Config file: ~/.oget/config.json",
            "History    : ~/.oget/history.json",
            "Log file   : ~/.oget/oget.log",
        ]),
        ("USAGE", [
            "oget -u https://example.com/file.zip",
            "oget -f urls.txt -t 10 --stealth",
            "oget -u https://example.com/file --encrypt",
            "oget -u https://example.com/file -p socks5://127.0.0.1:9050",
            "oget -u https://example.com/file --resume --verify",
            "oget --history",
            "oget --config",
        ]),
        ("OPTIONS", [
            "-u, --urls         One or more direct URLs",
            "-f, --file         TXT file with URLs (one per line)",
            "-o, --output-dir   Output directory  (default: ./downloads)",
            "-t, --threads      Concurrent threads (default: 5, max: 32)",
            "-e, --encrypt      Fernet-encrypt files after download",
            "-d, --decrypt      Decrypt a .enc file",
            "-p, --proxy        Proxy URL  (http:// or socks5://)",
            "-s, --stealth      Random delays + minimal output",
            "-b, --background   Run as background daemon",
            "    --resume       Resume interrupted downloads",
            "    --verify       SHA-256 verify after download",
            "    --no-progress  Disable progress bars",
            "    --retry N      Retry count (default: 3)",
            "    --timeout N    Timeout seconds (default: 30)",
            "    --rate N       Max KB/s per download (0 = unlimited)",
            "    --history      Show download history",
            "    --clear-hist   Clear download history",
            "    --config       Interactive config editor",
            "    --check-deps   Show dependency status",
        ]),
        ("SAFETY DEFAULTS", [
            "• Dry-run (HEAD probe) unless --live / interactive override",
            "• External URLs blocked unless --allow-external",
            "• SHA-256 verify on by default",
            "• max_bytes cap (default 100 MiB) refuses oversized files",
            "• Integrity JSON report written after each run",
        ]),
        ("ENCRYPTION", [
            "Fernet symmetric encryption (AES-128-CBC + HMAC-SHA256).",
            "Key saved to ~/.oget/secret.key — keep it safe!",
            "Encrypted files saved with .enc extension.",
            "Use -d / --decrypt to decrypt .enc files.",
        ]),
        ("DISCLAIMER", [
            "Use only to download files you are authorised to access.",
            "Respect server Terms of Service and applicable law.",
        ]),
    ]

    for title, lines in sections:
        header = f"  ┌─ {title}"
        pad    = W - len(header)
        print(color("║", C.CYAN) + color(header, C.YELLOW) + " " * max(pad, 0) + color("║", C.CYAN))
        for line in lines:
            padded = f"  │  {line}"
            p      = W - len(padded)
            print(color("║", C.CYAN) + color(padded, C.WHITE) + " " * max(p, 0) + color("║", C.CYAN))
        print(color("║", C.CYAN) + " " * W + color("║", C.CYAN))

    print(color("╚" + "═" * W + "╝", C.CYAN))
    print()
