"""The Coil block: the drive of a relay or contactor, with its A1 and A2 terminals."""

from dataclasses import dataclass, field
from typing import ClassVar

from elecdef._block import Block, figure
from elecdef._connection import TerminationPoint
from elecdef._product import Symbol
from elecdef._quantity import Kind
from elecdef._range import Range, Ranges
from elecdef._sysbase import meta
from elecdef.terminals import Link, Terminal, TerminalRole
from elecdef.vocab import CoilKind, Suppression

__all__ = ["Coil"]


@dataclass(frozen=True)
class Coil(Block):
    """One coil: kind, drive figures, suppression, and terminals computed from kind and suppression.

    `own_terminals` holds only authored terminals; else `terminals` is A1 and A2, read on access.
    """

    needs: ClassVar[tuple[str, ...]] = ("voltage",)

    kind: CoilKind | None = field(
        default=None,
        metadata=meta("The supply type the coil is designed for, AC or DC.", "CoilKind or None"),
    )
    voltage: Ranges = figure(
        Kind.VOLTAGE,
        many=True,
        about=meta(
            "The rated control supply voltage of the coil.",
            "Ranges of kind VOLTAGE, empty when absent",
        ),
    )
    pick_up: Range | None = figure(
        Kind.RATIO,
        about=meta(
            "The fraction of rated voltage at which the coil operates the contacts.",
            "Range of kind RATIO, or None",
        ),
    )
    drop_out: Range | None = figure(
        Kind.RATIO,
        about=meta(
            "The fraction of rated voltage at which the coil releases the contacts.",
            "Range of kind RATIO, or None",
        ),
    )
    resistance: Range | None = figure(
        Kind.RESISTANCE,
        about=meta(
            "The winding resistance of the coil.",
            "Range of kind RESISTANCE, or None",
        ),
    )
    power: Ranges = figure(
        Kind.POWER,
        many=True,
        about=meta(
            "The active power the energised coil takes.",
            "Ranges of kind POWER, empty when absent",
        ),
    )
    apparent_power: Ranges = figure(
        Kind.APPARENT_POWER,
        many=True,
        about=meta(
            "The apparent power the energised coil takes, as for an AC coil.",
            "Ranges of kind APPARENT_POWER, empty when absent",
        ),
    )
    operate_time: Range | None = figure(
        Kind.TIME,
        about=meta(
            "The time from energising the coil until the contacts have changed state.",
            "Range of kind TIME, or None",
        ),
    )
    release_time: Range | None = figure(
        Kind.TIME,
        about=meta(
            "The time from de-energising the coil until the contacts have returned.",
            "Range of kind TIME, or None",
        ),
    )
    suppression: Suppression | None = field(
        default=None,
        metadata=meta(
            "The built-in circuit that limits the voltage spike when the coil is switched off.",
            "Suppression or None",
        ),
    )
    connection: TerminationPoint | None = field(
        default=None,
        metadata=meta("How the coil is connected to the wiring.", "TerminationPoint or None"),
    )
    own_terminals: tuple[Terminal, ...] = field(
        default=(),
        metadata=meta(
            "The terminals the author states; when empty the coil terminals are A1 and A2.",
            "tuple of Terminal, empty for the default",
        ),
    )
    symbol: Symbol | None = field(
        default=None,
        metadata=meta("The drawn symbol of the coil, by key and version.", "Symbol or None"),
    )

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
