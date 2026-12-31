from __future__ import annotations

import sys

from .banner import banner
from .config import interactive_config, show_dep_status
from .help import show_help
from .helpers import clear, pause
from .history import show_history
from .modules import module_decrypt, module_download_file, module_download_urls
from .terminal_colors import C, color

def main_menu():
    while True:
        clear()
        banner()
        print(color("  [1]", C.GREEN)  + color("  Download — URLs       ", C.WHITE) + color("─ Enter URLs manually", C.DIM))
        print(color("  [2]", C.GREEN)  + color("  Download — File       ", C.WHITE) + color("─ Load URLs from .txt file", C.DIM))
        print(color("  [3]", C.GREEN)  + color("  Decrypt File          ", C.WHITE) + color("─ Decrypt an .enc file", C.DIM))
        print(color("  [4]", C.GREEN)  + color("  Download History      ", C.WHITE) + color("─ View past download log", C.DIM))
        print(color("  [5]", C.YELLOW) + color("  Settings              ", C.WHITE) + color("─ Edit default config", C.DIM))
        print(color("  [6]", C.YELLOW) + color("  Dependency Status     ", C.WHITE) + color("─ Check installed packages", C.DIM))
        print(color("  [H]", C.YELLOW) + color("  Help                  ", C.WHITE) + color("─ Usage guide & features", C.DIM))
        print(color("  [X]", C.RED)    + color("  Exit", C.WHITE))
        print()
        print(color("─" * 64, C.CYAN))

        choice = input(color("[»] Select option: ", C.YELLOW)).strip().upper()

        if   choice == "X": print(color("\n[✔] Goodbye! — owlsec.org\n", C.GREEN)); sys.exit(0)
        elif choice == "H": clear(); banner(); show_help(); pause()
        elif choice == "1": clear(); module_download_urls(); pause()
        elif choice == "2": clear(); module_download_file(); pause()
        elif choice == "3": clear(); module_decrypt();       pause()
        elif choice == "4": clear(); show_history();         pause()
        elif choice == "5": clear(); interactive_config();   pause()
        elif choice == "6": clear(); show_dep_status();      pause()
        else:
            print(color("[✘] Invalid option. Type H for help.", C.RED)); pause()
