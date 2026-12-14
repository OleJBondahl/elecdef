"""The Coil block: the drive of a relay or contactor, with its A1 and A2 terminals."""

from dataclasses import dataclass
from typing import ClassVar

from elecdef._block import Block, figure
from elecdef._connection import Connection
from elecdef._product import Symbol
from elecdef._quantity import Kind
from elecdef._range import Range, Ranges
from elecdef.terminals import Link, Terminal, TerminalRole
from elecdef.vocab import CoilKind, Suppression

__all__ = ["Coil"]


@dataclass(frozen=True)
class Coil(Block):
    """One coil: kind, drive figures, suppression, and terminals computed from kind and suppression.

    `own_terminals` holds only authored terminals; else `terminals` is A1 and A2, read on access.
    """

    needs: ClassVar[tuple[str, ...]] = ("voltage",)

    kind: CoilKind | None = None
    voltage: Ranges = figure(Kind.VOLTAGE, many=True)
    pick_up: Range | None = figure(Kind.RATIO)
    drop_out: Range | None = figure(Kind.RATIO)
    resistance: Range | None = figure(Kind.RESISTANCE)
    power: Ranges = figure(Kind.POWER, many=True)
    apparent_power: Ranges = figure(Kind.APPARENT_POWER, many=True)
    operate_time: Range | None = figure(Kind.TIME)
    release_time: Range | None = figure(Kind.TIME)
    suppression: Suppression | None = None
    connection: Connection | None = None
    own_terminals: tuple[Terminal, ...] = ()
    symbol: Symbol | None = None

    @property
    def terminals(self) -> tuple[Terminal, ...]:
        """The author's `own_terminals`, else A1 and A2 (PLUS and MINUS for DC coil with diode)."""
        if self.own_terminals:
            return self.own_terminals
        polar = self.kind is CoilKind.DC and self.suppression is Suppression.DIODE
        first, second = (
            (TerminalRole.PLUS, TerminalRole.MINUS)
            if polar
            else (TerminalRole.COIL, TerminalRole.COIL)
        )
        return Terminal("A1", first), Terminal("A2", second)

    @property
    def links(self) -> tuple[Link, ...]:
        """A coil joins no terminals."""
        return ()
