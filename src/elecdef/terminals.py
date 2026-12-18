"""The terminal door: marking schemes and the terminals and links of a contact."""

from dataclasses import dataclass, field
from enum import Enum, auto

from elecdef._fields import check_fields
from elecdef._sysbase import meta
from elecdef.vocab import ContactForm

__all__ = [
    "ContactCircuit",
    "Link",
    "LinkKind",
    "Marking",
    "Pole",
    "Side",
    "Terminal",
    "TerminalRole",
    "contact_terminals",
    "pair_poles",
    "poles",
    "terminal_side",
    "throws",
]

_PAIR = 2
_MAX_N = 9
_MARKING_CHARS = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/+-.'")


class TerminalRole(Enum):
    """What a terminal does in its part."""

    COMMON = auto()
    MAKE = auto()
    BREAK = auto()
    LINE = auto()
    LOAD = auto()
    COIL = auto()
    PLUS = auto()
    MINUS = auto()
    SIGNAL = auto()
    SUPPLY = auto()
    PE = auto()
    SCREEN = auto()


class Side(Enum):
    """Which side of a part a terminal is on."""

    A = auto()
    B = auto()


class LinkKind(Enum):
    """How two terminals of a part are joined."""

    CONDUCTIVE = auto()
    SWITCHED = auto()
    PROTECTIVE = auto()


class Marking(Enum):
    """The marking schemes; TIMER and PLAIN are proposed, not sourced."""

    AUX = auto()
    MAIN = auto()
    OVERLOAD = auto()
    TIMER = auto()
    PLAIN = auto()


@dataclass(frozen=True)
class Terminal:
    """One terminal: its marking, role, side and the alternate markings it may carry.

    The alternates are a set: stored in sorted order, so two orders are one terminal.
    """

    marking: str = field(
        metadata=meta(
            "The printed marking that names this connection point on its block.",
            "str, non-empty",
            "UNVERIFIED [terminal]",
        )
    )
    role: TerminalRole = field(
        metadata=meta("What the connection point does in its block.", "TerminalRole, by name")
    )
    side: Side | None = field(
        default=None,
        metadata=meta(
            "Which of the block's two sides the point is on; None means the block has one side.",
            "Side (A, B) or None",
        ),
    )
    alternates: tuple[str, ...] = field(
        default=(),
        metadata=meta(
            "The other markings that name the same point.",
            "set of str, canonical order, no duplicate",
        ),
    )

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type or a repeated alternate; sort the alternates."""
        check_fields(self)
        if len(set(self.alternates)) != len(self.alternates):
            message = "alternates holds a marking twice"
            raise TypeError(message)
        object.__setattr__(self, "alternates", tuple(sorted(self.alternates)))


@dataclass(frozen=True)
class Link:
    """A join between the two terminals in `markings`; `closed_at_rest` is for a switched link."""

    markings: tuple[str, ...] = field(
        metadata=meta(
            "The markings of the two terminals the link joins.", "tuple of exactly two str"
        )
    )
    kind: LinkKind = field(
        metadata=meta(
            "How the two terminals are joined: conductive, switched or protective.",
            "LinkKind, by name",
        )
    )
    closed_at_rest: bool | None = field(
        default=None,
        metadata=meta(
            "For a switched link, whether the contact is closed in its rest state.",
            "bool or None",
        ),
    )

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type, and markings that are not exactly two."""
        check_fields(self)
        if len(self.markings) != _PAIR:
            message = "markings is a tuple of exactly two str"
            raise TypeError(message)


def _is_marking(text: str) -> bool:
    """Say whether `text` is a non-empty run of the characters a marking may use."""
    return bool(text) and all(c in _MARKING_CHARS for c in text)


_M, _B, _C = TerminalRole.MAKE, TerminalRole.BREAK, TerminalRole.COMMON

# Rows are (marking template, role); link rows are (terminal index, terminal index, closed at rest).
# Template fields: n the contact index, a = 2n-1, b = 2n, c = 3n-2, d = 3n-1, e = 3n.
_AUX = {
    ContactForm.MAKE: ((("{n}3", _M), ("{n}4", _M)), ((0, 1, False),)),
    ContactForm.BREAK: ((("{n}1", _B), ("{n}2", _B)), ((0, 1, True),)),
    ContactForm.CHANGEOVER: (
        (("{n}1", _C), ("{n}2", _B), ("{n}4", _M)),
        ((0, 1, True), (0, 2, False)),
    ),
}
_MAIN = {
    ContactForm.MAKE: (
        (("{a}/L{n}", TerminalRole.LINE), ("{b}/T{n}", TerminalRole.LOAD)),
        ((0, 1, False),),
    ),
}
_OVERLOAD = {
    ContactForm.MAKE: ((("97", _M), ("98", _M)), ((0, 1, False),)),
    ContactForm.BREAK: ((("95", _B), ("96", _B)), ((0, 1, True),)),
    ContactForm.CHANGEOVER: ((("95", _C), ("96", _B), ("98", _M)), ((0, 1, True), (0, 2, False))),
}
# Proposed, not sourced.
_TIMER = {
    ContactForm.MAKE: ((("{n}5", _M), ("{n}8", _M)), ((0, 1, False),)),
    ContactForm.BREAK: ((("{n}5", _B), ("{n}6", _B)), ((0, 1, True),)),
    ContactForm.CHANGEOVER: (
        (("{n}5", _C), ("{n}6", _B), ("{n}8", _M)),
        ((0, 1, True), (0, 2, False)),
    ),
}
# Proposed, not sourced.
_PLAIN = {
    ContactForm.MAKE: ((("{a}", _M), ("{b}", _M)), ((0, 1, False),)),
    ContactForm.BREAK: ((("{a}", _B), ("{b}", _B)), ((0, 1, True),)),
    ContactForm.CHANGEOVER: (
        (("{c}", _C), ("{d}", _B), ("{e}", _M)),
        ((0, 1, True), (0, 2, False)),
    ),
}
_SCHEMES = {
    Marking.AUX: _AUX,
    Marking.MAIN: _MAIN,
    Marking.OVERLOAD: _OVERLOAD,
    Marking.TIMER: _TIMER,
    Marking.PLAIN: _PLAIN,
}


def contact_terminals(
    form: ContactForm, n: int, scheme: Marking
) -> tuple[tuple[Terminal, ...], tuple[Link, ...]]:
    """Return the terminals and links of contact `n` (1 to 9) in `form` under `scheme`.

    Raises TypeError for an `n` out of range or a form the scheme does not have.
    """
    if not isinstance(n, int) or isinstance(n, bool) or not 1 <= n <= _MAX_N:
        message = "n is an int from 1 to 9"
        raise TypeError(message)
    rows = _SCHEMES[scheme].get(form)
    if rows is None:
        message = f"the {scheme.name} scheme has no {form.name} contact"
        raise TypeError(message)
    fields = {"n": n, "a": 2 * n - 1, "b": 2 * n, "c": 3 * n - 2, "d": 3 * n - 1, "e": 3 * n}
    terminal_rows, link_rows = rows
    terminals = tuple(Terminal(template.format(**fields), role) for template, role in terminal_rows)
    links = tuple(
        Link((terminals[i].marking, terminals[j].marking), LinkKind.SWITCHED, closed)
        for i, j, closed in link_rows
    )
    return terminals, links


from elecdef._poles import Pole, pair_poles, poles  # noqa: E402 - needs Terminal and Link above; re-exported here
from elecdef._terminalside import terminal_side  # noqa: E402 - needs Side above; re-exported here
from elecdef._throws import ContactCircuit, throws  # noqa: E402 - needs Terminal and Link above; re-exported here
