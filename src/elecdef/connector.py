"""The Connector block: a plug or socket family, its poles and its numbered terminals."""

from dataclasses import dataclass

from elecdef._block import Block
from elecdef._body import Body
from elecdef._connection import Connection
from elecdef._product import Symbol
from elecdef._rating import Rating
from elecdef.terminals import Link, Terminal, TerminalRole
from elecdef.vocab import Coding, ConnectorFamily, Gender, Locking

__all__ = ["Connector"]


@dataclass(frozen=True)
class Connector(Block):
    """A connector: family, coding, poles, gender, locking and whether it is shielded.

    Terminals `1..poles` are computed on every read. Every field is unfilled by default.
    """

    family: ConnectorFamily | None = None
    coding: Coding | None = None
    poles: int | None = None
    gender: Gender | None = None
    locking: Locking | None = None
    shielded: bool = False
    rating: Rating | None = None
    connection: Connection | None = None
    body: Body | None = None
    symbol: Symbol | None = None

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
