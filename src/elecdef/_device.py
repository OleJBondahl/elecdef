"""The Device block: terminals and links given outright; the fallback for a thing with no block."""

from dataclasses import dataclass

from elecdef._block import Block
from elecdef._body import Body
from elecdef._connection import Connection
from elecdef._product import Symbol
from elecdef._rating import Rating
from elecdef.terminals import Link, Terminal

__all__ = ["Device"]


@dataclass(frozen=True)
class Device(Block):
    """A thing with no block of its own yet: its terminals and links are stored as given.

    Every field is unfilled by default.
    """

    terminals: tuple[Terminal, ...] = ()
    links: tuple[Link, ...] = ()
    rating: Rating | None = None
    connection: Connection | None = None
    body: Body | None = None
    symbol: Symbol | None = None
