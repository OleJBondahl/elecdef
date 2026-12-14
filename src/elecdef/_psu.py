"""The PowerSupply block: a composite whose terminals are its input, outputs and OK contact."""

from dataclasses import dataclass
from typing import ClassVar

from elecdef._block import Block, figure
from elecdef._body import Body
from elecdef._connection import Connection
from elecdef._contact import Contact
from elecdef._numbering import _joined, _numbered
from elecdef._product import Symbol
from elecdef._quantity import Kind
from elecdef._range import Range, Ranges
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

    kind: PsuKind | None = None
    input: SupplyInput | None = None
    markings: tuple[str, ...] = ("+", "-")
    output_voltage: Range | None = figure(Kind.VOLTAGE)
    output_current: Ranges = figure(Kind.CURRENT, many=True)
    boost_current: Range | None = figure(Kind.CURRENT)
    hold_up: Range | None = figure(Kind.TIME)
    overload: OverloadBehaviour | None = None
    circuit_class: CircuitClass | None = None
    isolated: bool | None = None
    redundant: bool | None = None
    efficiency: Ranges = figure(Kind.RATIO, many=True)
    ok_contact: Contact | None = None
    connection: Connection | None = None
    body: Body | None = None
    symbol: Symbol | None = None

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
