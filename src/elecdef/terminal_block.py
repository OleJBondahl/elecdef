"""The TerminalBlock block and its Level: a terminal's levels and the terminals they give."""

from dataclasses import dataclass, field
from typing import ClassVar

from elecdef._block import Block, figure
from elecdef._body import Body
from elecdef._connection import TerminationPoint
from elecdef._fields import check_fields
from elecdef._product import Symbol
from elecdef._quantity import Kind, Quantity
from elecdef._range import Range
from elecdef._rating import Rating
from elecdef._sysbase import meta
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

    marking: str = field(
        metadata=meta("The printed marking that names this level's terminal.", "str, non-empty")
    )
    potential: Potential = field(
        metadata=meta(
            "The potential the level carries, such as a phase, neutral or earth.",
            "Potential, by name",
        )
    )
    kind: LevelKind = field(
        metadata=meta(
            "What the level is: a plain feed-through, a fuse or a disconnect.", "LevelKind, by name"
        )
    )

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

    kind: LevelKind | None = field(
        default=None,
        metadata=meta("What the block as a whole is, by its levels' kind.", "LevelKind or None"),
    )
    levels: tuple[Level, ...] = field(
        default=(),
        metadata=meta(
            "The levels of the block, each a conducting path with its own terminals, in order.",
            "tuple of Level, in level order",
        ),
    )
    sides: tuple[TerminationPoint, ...] = field(
        default=(),
        metadata=meta(
            "How a conductor is attached on each side of the block.",
            "tuple of TerminationPoint, one per side",
        ),
    )
    cross_section: Quantity | None = figure(
        Kind.AREA,
        about=meta(
            "The largest conductor cross-section the block is rated for.",
            "Quantity of kind AREA, or None",
        ),
    )
    short_time_current: Range | None = figure(
        Kind.CURRENT,
        about=meta(
            "The short-time withstand current the block carries.", "Range of kind CURRENT, or None"
        ),
    )
    width: Quantity | None = figure(
        Kind.LENGTH,
        about=meta(
            "The width of the block along the mounting rail.", "Quantity of kind LENGTH, or None"
        ),
    )
    rail: MountingRail | None = field(
        default=None,
        metadata=meta("The type of mounting rail the block is fixed on.", "MountingRail or None"),
    )
    rating: Rating | None = field(
        default=None,
        metadata=meta("The rated voltage and current of the block.", "Rating or None"),
    )
    body: Body | None = field(
        default=None,
        metadata=meta("The physical enclosure and outline of the block.", "Body or None"),
    )
    symbol: Symbol | None = field(
        default=None,
        metadata=meta("The graphical symbol that stands for the block.", "Symbol or None"),
    )

    @property
    def terminals(self) -> tuple[Terminal, ...]:
        """The terminals of every level, in level order."""
        return tuple(terminal for level in self.levels for terminal in level.terminals)

    @property
    def links(self) -> tuple[Link, ...]:
        """The links of every level, in level order."""
        return tuple(link for level in self.levels for link in level.links)
