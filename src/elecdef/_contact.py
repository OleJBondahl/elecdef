"""The Contact block: one switching element, with the terminals its number and scheme give."""

from dataclasses import dataclass, field
from typing import ClassVar

from elecdef._block import Block, figure
from elecdef._connection import Connection
from elecdef._product import Symbol
from elecdef._quantity import Kind
from elecdef._range import Range, Ranges
from elecdef.terminals import Link, Marking, Terminal, contact_terminals
from elecdef.vocab import ContactFeature, ContactForm, ContactMaterial

__all__ = ["Contact"]

_MAX_N = 9


@dataclass(frozen=True)
class Contact(Block):
    """One contact: form, ratings per condition, and the terminals computed from number and scheme.

    `own_terminals` holds only what the author gave; `terminals` is read from `number` and `scheme`.
    """

    needs: ClassVar[tuple[str, ...]] = ("switching",)

    form: ContactForm | None = None
    features: frozenset[ContactFeature] = field(default_factory=frozenset)
    switching: Ranges = figure(Kind.CURRENT, many=True)
    voltage: Ranges = figure(Kind.VOLTAGE, many=True)
    min_load_voltage: Range | None = figure(Kind.VOLTAGE)
    min_load_current: Range | None = figure(Kind.CURRENT)
    material: ContactMaterial | None = None
    mechanical_life: int | None = None
    electrical_life: int | None = None
    connection: Connection | None = None
    number: int | None = None
    scheme: Marking | None = None
    own_terminals: tuple[Terminal, ...] = ()
    symbol: Symbol | None = None

    def __post_init__(self) -> None:
        """Check the figures, then refuse a number out of range."""
        super().__post_init__()
        if self.number is not None and not 1 <= self.number <= _MAX_N:
            message = "number is an int from 1 to 9"
            raise TypeError(message)
        self._computed()

    def _computed(self) -> tuple[tuple[Terminal, ...], tuple[Link, ...]]:
        """The terminals and links read from form, number and scheme; empty when any is unset."""
        form, number, scheme = self.form, self.number, self.scheme
        if self.own_terminals or form is None or number is None or scheme is None:
            return (), ()
        return contact_terminals(form, number, scheme)

    @property
    def terminals(self) -> tuple[Terminal, ...]:
        """The author's `own_terminals`, else terminals of the contact's form, number and scheme."""
        return self.own_terminals or self._computed()[0]

    @property
    def links(self) -> tuple[Link, ...]:
        """The links of the computed terminals; none with `own_terminals`."""
        return self._computed()[1]
