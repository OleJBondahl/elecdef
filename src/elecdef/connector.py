"""The Connector block: a plug or socket family, its poles and its numbered terminals."""

from dataclasses import dataclass, field

from elecdef._block import Block
from elecdef._body import Body
from elecdef._connection import TerminationPoint
from elecdef._product import Symbol
from elecdef._rating import Rating
from elecdef._sysbase import meta
from elecdef.terminals import Link, Terminal, TerminalRole
from elecdef.vocab import Coding, ConnectorFamily, Gender, Locking

__all__ = ["Connector"]


@dataclass(frozen=True)
class Connector(Block):
    """A connector: family, coding, poles, gender, locking and whether it is shielded.

    Terminals `1..poles` are computed on every read. Every field is unfilled by default.
    """

    family: ConnectorFamily | None = field(
        default=None,
        metadata=meta(
            "The connector series, which fixes the mating interface and the contact layout.",
            "ConnectorFamily, by name, or None",
        ),
    )
    coding: Coding | None = field(
        default=None,
        metadata=meta(
            "The keying that lets only matching connectors of one family be mated.",
            "Coding, by name, or None",
        ),
    )
    poles: int | None = field(
        default=None,
        metadata=meta(
            "The number of contacts; each is a terminal numbered from 1.",
            "int, at least 1, or None",
        ),
    )
    gender: Gender | None = field(
        default=None,
        metadata=meta(
            "Whether the connector is the plug side or the socket side of a mating pair.",
            "Gender, by name, or None",
        ),
    )
    locking: Locking | None = field(
        default=None,
        metadata=meta(
            "The means that holds the mated connectors together.", "Locking, by name, or None"
        ),
    )
    shielded: bool = field(
        default=False,
        metadata=meta(
            "Whether the connector carries a screen connection, which adds an SH terminal.",
            "bool",
        ),
    )
    rating: Rating | None = field(
        default=None,
        metadata=meta(
            "The rated voltage, current and similar limits of the connector.",
            "Rating or None",
        ),
    )
    connection: TerminationPoint | None = field(
        default=None,
        metadata=meta(
            "How a conductor is joined to the contacts, such as crimp, screw or solder.",
            "TerminationPoint or None",
        ),
    )
    body: Body | None = field(
        default=None,
        metadata=meta(
            "The physical housing of the connector: its outline and mounting.", "Body or None"
        ),
    )
    symbol: Symbol | None = field(
        default=None,
        metadata=meta(
            "The graphical symbol that stands for the connector in a diagram.", "Symbol or None"
        ),
    )

    def __post_init__(self) -> None:
        """Refuse poles that are not positive."""
        super().__post_init__()
        if self.poles is not None and self.poles < 1:
            message = f"poles is a positive int, not {self.poles!r}"
            raise TypeError(message)

    @property
    def terminals(self) -> tuple[Terminal, ...]:
        """Terminals `1..poles`, each signal terminal, then `SH` with role SCREEN when shielded."""
        terminals = tuple(
            Terminal(str(n), TerminalRole.SIGNAL) for n in range(1, (self.poles or 0) + 1)
        )
        return (*terminals, Terminal("SH", TerminalRole.SCREEN)) if self.shielded else terminals

    @property
    def links(self) -> tuple[Link, ...]:
        """A connector joins nothing inside itself."""
        return ()
