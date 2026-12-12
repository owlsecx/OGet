from __future__ import annotations

import os
import sys

from . import dependency_checks as ui

ui._NO_COLOR = not sys.stdout.isatty() or os.environ.get("NO_COLOR")


class C:
    RED     = "" if ui._NO_COLOR else "\033[91m"
    GREEN   = "" if ui._NO_COLOR else "\033[92m"
    YELLOW  = "" if ui._NO_COLOR else "\033[93m"
    CYAN    = "" if ui._NO_COLOR else "\033[96m"
    WHITE   = "" if ui._NO_COLOR else "\033[97m"
    BOLD    = "" if ui._NO_COLOR else "\033[1m"
    RESET   = "" if ui._NO_COLOR else "\033[0m"
    MAGENTA = "" if ui._NO_COLOR else "\033[95m"
    BLUE    = "" if ui._NO_COLOR else "\033[94m"
    DIM     = "" if ui._NO_COLOR else "\033[2m"
    ORANGE  = "" if ui._NO_COLOR else "\033[38;5;214m"
    STRIKE  = "" if ui._NO_COLOR else "\033[9m"


def color(text: str, *clrs: str) -> str:
    if ui._NO_COLOR:
        return text
    return "".join(clrs) + str(text) + C.RESET
