"""The poles of a contact: each run of terminals a pole link joins."""

import re
from dataclasses import dataclass, field

from elecdef._fields import check_fields
from elecdef._sysbase import meta
from elecdef._terminalorder import line_marking, line_number, marking_key
from elecdef.terminals import Link, LinkKind, Side, Terminal, TerminalRole

_POLE_KINDS = frozenset({LinkKind.SWITCHED, LinkKind.PROTECTIVE})
_PAIR = 2


@dataclass(frozen=True)
class Pole:
    """One pole: every terminal its links join, in marking order, and the `line` terminal."""

    line: Terminal | None = field(
        metadata=meta(
            "The terminal of the pole that faces the supply, or None when it cannot be told.",
            "Terminal or None",
        )
    )
    terminals: tuple[Terminal, ...] = field(
        metadata=meta(
            "Every terminal that the links of the pole join, in marking order.",
            "tuple of Terminal, in marking order",
        )
    )

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type."""
        check_fields(self)


def _line(group: list[Terminal]) -> Terminal | None:
    """The line terminal of a pole: the one LINE role wins, else the numbering decides."""
    stated = [terminal for terminal in group if terminal.role is TerminalRole.LINE]
    if stated:
        return stated[0] if len(stated) == 1 else None
    marking = line_marking(tuple(terminal.marking for terminal in group))
    return next((terminal for terminal in group if terminal.marking == marking), None)


_Key = tuple[str, Side | None]


def _order(terminal: Terminal) -> tuple[object, int]:
    """Marking order, a terminal on no side first, then side A, then side B."""
    return marking_key(terminal.marking), terminal.side.value if terminal.side else 0


def _is_pole(link: Link, by_key: dict[_Key, Terminal], joined: set[_Key]) -> bool:
    """A pole link is switched, protective, or joins LINE terminal to LOAD terminal of any kind."""
    if link.kind in _POLE_KINDS:
        return True
    roles = {by_key[key].role for key in joined}
    return TerminalRole.LINE in roles and TerminalRole.LOAD in roles


def _groups(by_key: dict[_Key, Terminal], links: tuple[Link, ...]) -> list[set[_Key]]:
    """The sets of (marking, side) keys that pole links join; an absent or coil terminal skips it.

    A link marking names every terminal with it, so a marking on both sides joins both.
    """
    groups: list[set[_Key]] = []
    for link in links:
        named = [[key for key in by_key if key[0] == m] for m in link.markings]
        joined = {key for keys in named for key in keys}
        if not all(named) or len(joined) < _PAIR or not _is_pole(link, by_key, joined):
            continue
        if any(by_key[key].role is TerminalRole.COIL for key in joined):
            continue
        merged = joined.union(*(g for g in groups if g & joined))
        groups = [g for g in groups if not g & joined] + [merged]
    return groups


def poles(terminals: tuple[Terminal, ...], links: tuple[Link, ...]) -> tuple[Pole, ...]:
    """The poles in marking order: one per run of pole links that share a terminal.

    A pole link is switched, protective, or joins a LINE terminal to a LOAD terminal.
    """
    by_key: dict[_Key, Terminal] = {}
    for terminal in terminals:
        by_key.setdefault((terminal.marking, terminal.side), terminal)
    found = []
    for group in _groups(by_key, links):
        ordered = sorted((by_key[key] for key in group), key=_order)
        found.append(Pole(_line(ordered), tuple(ordered)))
    return tuple(sorted(found, key=lambda pole: _order(pole.terminals[0])))


def _pair(first: Terminal, second: Terminal) -> Pole:
    """A pair as a pole: the line terminal is the stated or numbered one, else side A's terminal."""
    line = _line([first, second])
    if line is None:
        on_a = [terminal for terminal in (first, second) if terminal.side is Side.A]
        line = on_a[0] if len(on_a) == 1 else None
    return Pole(line, (first, second))


_NUMBERED = re.compile(r"(\D*)(\d+)")


def _numbered(terminal: Terminal) -> tuple[str, int] | None:
    """The text and the number a marking ends in (`A1` is `A`, 1), None for another marking."""
    hit = _NUMBERED.fullmatch(terminal.marking)
    return (hit[1], int(hit[2])) if hit else None


def _mates(first: Terminal, second: Terminal) -> bool:
    """Whether `second` is the even mate of `first`: the same text, an odd number and the next."""
    one, two = _numbered(first), _numbered(second)
    return bool(one and two and one[0] == two[0] and line_number(one[1]) and two[1] == one[1] + 1)


def pair_poles(terminals: tuple[Terminal, ...], links: tuple[Link, ...] = ()) -> tuple[Pole, ...]:
    """The poles of the terminals no link joins, PE left out; an odd number pairs with the next.

    By number: 1, 3, 4 gives 1 alone, then 3 with 4; a coil's `A1` pairs with `A2`.
    """
    by_key: dict[_Key, Terminal] = {}
    for terminal in terminals:
        by_key.setdefault((terminal.marking, terminal.side), terminal)
    linked = set().union(*_groups(by_key, links))
    free = sorted(
        (
            terminal
            for key, terminal in by_key.items()
            if key not in linked and terminal.role is not TerminalRole.PE
        ),
        key=_order,
    )
    found: list[Pole] = []
    at = 0
    while at < len(free):
        mated = at + 1 < len(free) and _mates(free[at], free[at + 1])
        found.append(_pair(free[at], free[at + 1]) if mated else Pole(None, (free[at],)))
        at += _PAIR if mated else 1
    return tuple(found)
