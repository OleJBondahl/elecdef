"""The Fuse block (top level) and FuseHolder block: a fuse and its holder, with their terminals."""

from dataclasses import dataclass, field
from typing import ClassVar

from elecdef._block import Block, figure
from elecdef._body import Body
from elecdef._connection import TerminationPoint
from elecdef._product import Symbol
from elecdef._quantity import Kind
from elecdef._range import Range, Ranges
from elecdef._rating import Rating
from elecdef._sysbase import meta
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

    system: FuseSystem | None = field(
        default=None,
        metadata=meta(
            "The construction system the fuse belongs to.", "FuseSystem, by name or None"
        ),
    )
    fuse_class: FuseClass | None = field(
        default=None,
        metadata=meta(
            "The operating class of the fuse, which fixes the range of currents it breaks.",
            "FuseClass, by name or None",
        ),
    )
    current: Range | None = figure(
        Kind.CURRENT,
        about=meta("The rated current of the fuse.", "Range of kind CURRENT, or None"),
    )
    voltage: Ranges = figure(
        Kind.VOLTAGE,
        many=True,
        about=meta(
            "The rated voltages of the fuse, one entry per supply condition.",
            "Tuple of Range of kind VOLTAGE, empty if unfilled",
        ),
    )
    breaking_capacity: Ranges = figure(
        Kind.CURRENT,
        many=True,
        about=meta(
            "The highest prospective currents the fuse can break, one entry per condition.",
            "Tuple of Range of kind CURRENT, empty if unfilled",
        ),
    )
    speed: FuseSpeed | None = field(
        default=None,
        metadata=meta(
            "How fast the fuse element melts under overcurrent, as a speed letter.",
            "FuseSpeed, by name or None",
        ),
    )
    indicator: bool = field(
        default=False,
        metadata=meta("Whether the fuse shows by an indicator that its element has blown.", "bool"),
    )
    connection: TerminationPoint | None = field(
        default=None,
        metadata=meta(
            "How a conductor is attached to the fuse terminals.", "TerminationPoint or None"
        ),
    )
    symbol: Symbol | None = field(
        default=None,
        metadata=meta(
            "The drawn symbol that stands for the fuse.", "Symbol (key, version) or None"
        ),
    )
    i2t: Range | None = figure(
        Kind.I2T,
        about=meta(
            "The let-through energy integral of the fuse, a measure of its thermal withstand.",
            "Range of kind I2T, or None",
        ),
    )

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

    system: FuseSystem | None = field(
        default=None,
        metadata=meta(
            "The construction system of the fuses this holder takes.", "FuseSystem, by name or None"
        ),
    )
    poles: int | None = field(
        default=None,
        metadata=meta(
            "The number of poles, each with a line and a load terminal; None gives no terminals.",
            "int of 1 or more, or None",
        ),
    )
    disconnect: bool = field(
        default=False,
        metadata=meta("Whether the holder can isolate the circuit as a disconnector.", "bool"),
    )
    indicator: bool = field(
        default=False,
        metadata=meta("Whether the holder signals that a fuse in it has blown.", "bool"),
    )
    rating: Rating | None = field(
        default=None,
        metadata=meta("The electrical ratings of the holder.", "Rating or None"),
    )
    connection: TerminationPoint | None = field(
        default=None,
        metadata=meta(
            "How a conductor is attached to the holder terminals.", "TerminationPoint or None"
        ),
    )
    body: Body | None = field(
        default=None,
        metadata=meta("The physical body of the holder.", "Body or None"),
    )
    symbol: Symbol | None = field(
        default=None,
        metadata=meta(
            "The drawn symbol that stands for the holder.", "Symbol (key, version) or None"
        ),
    )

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
