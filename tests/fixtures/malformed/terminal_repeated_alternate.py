"""A Terminal that names one alternate marking twice is malformed."""

from elecdef.terminals import Terminal, TerminalRole


def build():
    return Terminal("1", TerminalRole.COIL, alternates=("2", "2"))
