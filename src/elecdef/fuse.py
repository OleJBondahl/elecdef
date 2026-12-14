"""The Fuse block (top level) and FuseHolder block: a fuse and its holder, with their terminals."""

from dataclasses import dataclass
from typing import ClassVar

from elecdef._block import Block, figure
from elecdef._body import Body
from elecdef._connection import Connection
from elecdef._product import Symbol
from elecdef._quantity import Kind
from elecdef._range import Range, Ranges
from elecdef._rating import Rating
from elecdef.terminals import Link, LinkKind, Terminal, TerminalRole
from elecdef.vocab import FuseClass, FuseSpeed, FuseSystem

__all__ = ["FuseHolder"]


def pole_terminals(poles: int | None) -> tuple[tuple[Terminal, ...], tuple[Link, ...]]:
    """The terminals `2p-1` (LINE) and `2p` (LOAD) per pole, each joined by a protective link."""
    if poles is None:
        return (), ()
    if poles < 1:
        message = "poles is 1 or more"
        raise TypeError(message)
    terminals: tuple[Terminal, ...] = ()
    links: tuple[Link, ...] = ()
    for pole in range(1, poles + 1):
        line, load = str(2 * pole - 1), str(2 * pole)
        terminals += (Terminal(line, TerminalRole.LINE), Terminal(load, TerminalRole.LOAD))
        links += (Link((line, load), LinkKind.PROTECTIVE),)
    return terminals, links


@dataclass(frozen=True)
class Fuse(Block):
    """A fuse: system, class, current, voltage, breaking capacity, i2t and its two terminals.

    The terminals are `1` (LINE) and `2` (LOAD), joined by a protective link.
    """

    needs: ClassVar[tuple[str, ...]] = ("current",)

    system: FuseSystem | None = None
    fuse_class: FuseClass | None = None
    current: Range | None = figure(Kind.CURRENT)
    voltage: Ranges = figure(Kind.VOLTAGE, many=True)
    breaking_capacity: Ranges = figure(Kind.CURRENT, many=True)
    speed: FuseSpeed | None = None
    indicator: bool = False
    connection: Connection | None = None
    symbol: Symbol | None = None
    i2t: Range | None = figure(Kind.I2T)

    @property
    def terminals(self) -> tuple[Terminal, ...]:
        """The line terminal `1` and the load terminal `2`."""
        return pole_terminals(1)[0]

    @property
    def links(self) -> tuple[Link, ...]:
        """The protective link between the two terminals."""
        return pole_terminals(1)[1]


@dataclass(frozen=True)
class FuseHolder(Block):
    """A fuse holder: terminals `2p-1` and `2p` per pole, each pole joined by a protective link."""

    system: FuseSystem | None = None
    poles: int | None = None
    disconnect: bool = False
    indicator: bool = False
    rating: Rating | None = None
    connection: Connection | None = None
    body: Body | None = None
    symbol: Symbol | None = None

    def __post_init__(self) -> None:
        """Check the figures, then read the terminals once so a bad pole count fails here."""
        super().__post_init__()
        _ = self.terminals

    @property
    def terminals(self) -> tuple[Terminal, ...]:
        """The line and load terminal of each pole."""
        return pole_terminals(self.poles)[0]

    @property
    def links(self) -> tuple[Link, ...]:
        """One protective link per pole."""
        return pole_terminals(self.poles)[1]
