"""The TerminalBlock block and its Level: a terminal's levels and the terminals they give."""

from dataclasses import dataclass
from typing import ClassVar

from elecdef._block import Block, figure
from elecdef._body import Body
from elecdef._connection import Connection
from elecdef._fields import check_fields
from elecdef._product import Symbol
from elecdef._quantity import Kind, Quantity
from elecdef._range import Range
from elecdef._rating import Rating
from elecdef.terminals import Link, LinkKind, Side, Terminal, TerminalRole
from elecdef.vocab import LevelKind, MountingRail, Potential

__all__ = ["Level"]

_TWO_SIDED = (LevelKind.FUSE, LevelKind.DISCONNECT)
_ROLE = {
    Potential.PE: TerminalRole.PE,
    Potential.PEN: TerminalRole.PE,
    Potential.SIGNAL: TerminalRole.SIGNAL,
}


@dataclass(frozen=True)
class Level:
    """One level of a terminal: its marking, the potential it carries and its kind."""

    marking: str
    potential: Potential
    kind: LevelKind

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type."""
        check_fields(self)

    @property
    def terminals(self) -> tuple[Terminal, ...]:
        """One terminal, or for a fuse or disconnect level side A terminal and `marking'` on B."""
        role = _ROLE.get(self.potential, TerminalRole.SUPPLY)
        if self.kind not in _TWO_SIDED:
            return (Terminal(self.marking, role),)
        return (Terminal(self.marking, role, Side.A), Terminal(f"{self.marking}'", role, Side.B))

    @property
    def links(self) -> tuple[Link, ...]:
        """The join of a two-sided level: protective for a fuse, switched and closed otherwise."""
        if self.kind not in _TWO_SIDED:
            return ()
        pair = (self.marking, f"{self.marking}'")
        if self.kind is LevelKind.FUSE:
            return (Link(pair, LinkKind.PROTECTIVE),)
        return (Link(pair, LinkKind.SWITCHED, closed_at_rest=True),)


@dataclass(frozen=True)
class TerminalBlock(Block):
    """A terminal block: its levels, the connection on each side and its mounting.

    Terminals are computed from the levels on every read.
    """

    needs: ClassVar[tuple[str, ...]] = ("levels",)

    kind: LevelKind | None = None
    levels: tuple[Level, ...] = ()
    sides: tuple[Connection, ...] = ()
    cross_section: Quantity | None = figure(Kind.AREA)
    short_time_current: Range | None = figure(Kind.CURRENT)
    width: Quantity | None = figure(Kind.LENGTH)
    rail: MountingRail | None = None
    rating: Rating | None = None
    body: Body | None = None
    symbol: Symbol | None = None

    @property
    def terminals(self) -> tuple[Terminal, ...]:
        """The terminals of every level, in level order."""
        return tuple(terminal for level in self.levels for terminal in level.terminals)

    @property
    def links(self) -> tuple[Link, ...]:
        """The links of every level, in level order."""
        return tuple(link for level in self.levels for link in level.links)
