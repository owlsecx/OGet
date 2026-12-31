from __future__ import annotations

from .terminal_colors import C, color

VERSION = "2.0.0"


def banner():
    print(color(r"""
   ██████╗  ██████╗ ███████╗████████╗
  ██╔═══██╗██╔════╝ ██╔════╝╚══██╔══╝
  ██║   ██║██║  ███╗█████╗     ██║
  ██║   ██║██║   ██║██╔══╝     ██║
  ╚██████╔╝╚██████╔╝███████╗   ██║
   ╚═════╝  ╚═════╝ ╚══════╝   ╚═╝
""", C.CYAN))
    print(color(f"        Secure Multi-File Downloader  v{VERSION} — Owl OS", C.MAGENTA))
    print(color("  Multi-URL | Verify | Resume | Proxy | Integrity Report", C.WHITE))
    print()
    print(
        color("  Author  : ", C.DIM, C.WHITE) + color("khaled.s.haddad", C.CYAN) +
        color("   |   Website : ", C.DIM, C.WHITE) + color("owlsec.org", C.CYAN)
    )
    print(color("─" * 64, C.CYAN))
    print()
