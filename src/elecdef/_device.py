"""The Device block: terminals and links given outright; the fallback for a thing with no block."""

from dataclasses import dataclass, field

from elecdef._block import Block
from elecdef._body import Body
from elecdef._connection import TerminationPoint
from elecdef._product import Symbol
from elecdef._rating import Rating
from elecdef._sysbase import meta
from elecdef.terminals import Link, Terminal

__all__ = ["Device"]


@dataclass(frozen=True)
class Device(Block):
    """A thing with no block of its own yet: its terminals and links are stored as given.

    Every field is unfilled by default.
    """

    terminals: tuple[Terminal, ...] = field(
        default=(),
        metadata=meta("The connection points of the part, as given.", "tuple of Terminal"),
    )
    links: tuple[Link, ...] = field(
        default=(),
        metadata=meta(
            "The internal joins between terminals of the part, as given.", "tuple of Link"
        ),
    )
    rating: Rating | None = field(
        default=None,
        metadata=meta("The electrical limits of the part as a whole.", "Rating or None"),
    )
    connection: TerminationPoint | None = field(
        default=None,
        metadata=meta("How conductors are connected to the part.", "TerminationPoint or None"),
    )
    body: Body | None = field(
        default=None,
        metadata=meta("The physical body of the part.", "Body or None"),
    )
    symbol: Symbol | None = field(
        default=None,
        metadata=meta("The drawn symbol the part is shown with.", "Symbol or None"),
    )
