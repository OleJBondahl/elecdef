"""R8 member list: the TerminalRole members are pinned, SCREEN last (designer ruling 2026-10-22)."""

from elecdef.terminals import TerminalRole


def test_terminal_roles_are_pinned_with_screen_last() -> None:
    """A new role or a reorder fails here."""
    assert [r.name for r in TerminalRole] == [
        "COMMON", "MAKE", "BREAK", "LINE", "LOAD", "COIL", "PLUS", "MINUS",
        "SIGNAL", "SUPPLY", "PE", "SCREEN",
    ]  # fmt: skip
