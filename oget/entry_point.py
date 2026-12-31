from __future__ import annotations

from .interrupt import single_interrupt
import sys

from .cli_non_interactive import build_arg_parser, cli_main
from .dependency_checks import logger
from .helpers import alert
from .main_menu import main_menu
from .terminal_colors import C, color

def main():
    single_interrupt()
    parser = build_arg_parser()
    args   = parser.parse_args()

    has_cli = any([
        args.urls, args.file, args.decrypt, args.history,
        args.config, args.check_deps,
        getattr(args, "clear_hist", False),
    ])

    try:
        if has_cli:
            cli_main(args)
        else:
            main_menu()
    except KeyboardInterrupt:
        print(color("\n\n[!] Interrupted by user. Exiting…\n", C.YELLOW))
        logger.info("Interrupted by user.")
        sys.exit(0)
    except EOFError:
        print(color("\n\n[✔] Goodbye! — owlsec.org\n", C.GREEN))
        sys.exit(0)
    except PermissionError as exc:
        alert(f"Permission denied: {exc}")
        sys.exit(1)
    except Exception as exc:
        print(color(f"\n  [✘] Critical error: {exc}", C.RED))
        logger.critical("Critical: %s", exc, exc_info=True)
        sys.exit(1)
