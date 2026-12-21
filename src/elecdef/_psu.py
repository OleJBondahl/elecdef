"""The PowerSupply block: a composite whose terminals are its input, outputs and OK contact."""

from dataclasses import dataclass, field
from typing import ClassVar

from elecdef._block import Block, figure
from elecdef._body import Body
from elecdef._connection import TerminationPoint
from elecdef._contact import Contact
from elecdef._numbering import _joined, _numbered
from elecdef._product import Symbol
from elecdef._quantity import Kind
from elecdef._range import Range, Ranges
from elecdef._sysbase import meta
from elecdef.supply import SupplyInput
from elecdef.terminals import Link, Marking, Terminal, TerminalRole
from elecdef.vocab import CircuitClass, OverloadBehaviour, PsuKind

__all__ = ["PowerSupply"]


@dataclass(frozen=True)
class PowerSupply(Block):
    """A power supply: input, output figures and OK contact; the terminals are read on every access.

    Outputs: the first PLUS, the second MINUS, a further one PLUS; the OK contact is AUX 1.
    """

    needs: ClassVar[tuple[str, ...]] = ("output_voltage", "output_current")

    kind: PsuKind | None = field(
        default=None,
        metadata=meta("The converter type of the supply.", "PsuKind, by name, or None"),
    )
    input: SupplyInput | None = field(
        default=None,
        metadata=meta("The supply the unit draws on its input side.", "SupplyInput or None"),
    )
    markings: tuple[str, ...] = field(
        default=("+", "-"),
        metadata=meta(
            "The markings of the output terminals; the second is the negative pole.",
            "tuple of str, each non-empty",
        ),
    )
    output_voltage: Range | None = figure(
        Kind.VOLTAGE,
        about=meta("The output voltage the unit delivers.", "Range of kind VOLTAGE, or None"),
    )
    output_current: Ranges = figure(
        Kind.CURRENT,
        many=True,
        about=meta(
            "The output current the unit delivers, one row per set of conditions.",
            "tuple of Range of kind CURRENT",
        ),
    )
    boost_current: Range | None = figure(
        Kind.CURRENT,
        about=meta(
            "The short-time output current above the continuous rating.",
            "Range of kind CURRENT, or None",
        ),
    )
    hold_up: Range | None = figure(
        Kind.TIME,
        about=meta(
            "The time the output stays within limits after the input is lost.",
            "Range of kind TIME, or None",
        ),
    )
    overload: OverloadBehaviour | None = field(
        default=None,
        metadata=meta(
            "How the output behaves when its current limit is exceeded.",
            "OverloadBehaviour, by name, or None",
        ),
    )
    circuit_class: CircuitClass | None = field(
        default=None,
        metadata=meta(
            "The limited-energy class of the output circuit.", "CircuitClass, by name, or None"
        ),
    )
    isolated: bool | None = field(
        default=None,
        metadata=meta(
            "Whether the output is galvanically separated from the input.", "bool or None"
        ),
    )
    redundant: bool | None = field(
        default=None,
        metadata=meta(
            "Whether the unit is built to run in parallel with another for redundancy.",
            "bool or None",
        ),
    )
    efficiency: Ranges = figure(
        Kind.RATIO,
        many=True,
        about=meta(
            "The ratio of output power to input power, one row per set of conditions.",
            "tuple of Range of kind RATIO",
        ),
    )
    ok_contact: Contact | None = field(
        default=None,
        metadata=meta(
            "The signalling contact that reports the output is within limits.", "Contact or None"
        ),
    )
    connection: TerminationPoint | None = field(
        default=None,
        metadata=meta("How conductors are connected to the unit.", "TerminationPoint or None"),
    )
    body: Body | None = field(
        default=None,
        metadata=meta("The physical body of the unit.", "Body or None"),
    )
    symbol: Symbol | None = field(
        default=None,
        metadata=meta("The drawn symbol the unit is shown with.", "Symbol or None"),
    )

    def _joined(self) -> tuple[tuple[Terminal, ...], tuple[Link, ...]]:
        """Terminals and links; the OK contact is AUX 1 when it has no terminals of its own."""
        outputs = tuple(
            Terminal(marking, TerminalRole.MINUS if index == 1 else TerminalRole.PLUS)
            for index, marking in enumerate(self.markings)
        )
        contacts = _numbered((self.ok_contact,), Marking.AUX) if self.ok_contact else ()
        terminals, links = _joined(None, contacts)
        return (self.input.terminals if self.input else ()) + outputs + terminals, links

    @property
    def terminals(self) -> tuple[Terminal, ...]:
        """The input terminals, the output terminals, then the OK contact terminals."""
        return self._joined()[0]

    @property
    def links(self) -> tuple[Link, ...]:
        """The links of the OK contact."""
        return self._joined()[1]
