"""The Contact block: one switching element, with the terminals its number and scheme give."""

from dataclasses import dataclass, field
from typing import ClassVar

from elecdef._block import Block, figure
from elecdef._connection import TerminationPoint
from elecdef._product import Symbol
from elecdef._quantity import Kind
from elecdef._range import Range, Ranges
from elecdef._sysbase import meta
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

    form: ContactForm | None = field(
        default=None,
        metadata=meta(
            "The contact arrangement, such as make, break or change-over.",
            "ContactForm or None",
        ),
    )
    features: frozenset[ContactFeature] = field(
        default_factory=frozenset,
        metadata=meta(
            "The special properties of the contact, such as a mirror contact.",
            "set of ContactFeature, may be empty",
        ),
    )
    switching: Ranges = figure(
        Kind.CURRENT,
        many=True,
        about=meta(
            "The rated switching current of the contact, per load condition.",
            "Ranges of kind CURRENT, empty when absent",
        ),
    )
    voltage: Ranges = figure(
        Kind.VOLTAGE,
        many=True,
        about=meta(
            "The rated switching voltage of the contact, per load condition.",
            "Ranges of kind VOLTAGE, empty when absent",
        ),
    )
    min_load_voltage: Range | None = figure(
        Kind.VOLTAGE,
        about=meta(
            "The lowest voltage at which the contact switches reliably.",
            "Range of kind VOLTAGE, or None",
        ),
    )
    min_load_current: Range | None = figure(
        Kind.CURRENT,
        about=meta(
            "The lowest current at which the contact switches reliably.",
            "Range of kind CURRENT, or None",
        ),
    )
    material: ContactMaterial | None = field(
        default=None,
        metadata=meta(
            "The material of the contact surface, such as silver alloy.",
            "ContactMaterial or None",
        ),
    )
    mechanical_life: int | None = field(
        default=None,
        metadata=meta(
            "The number of switching operations the contact endures with no load.",
            "int of operations, or None",
        ),
    )
    electrical_life: int | None = field(
        default=None,
        metadata=meta(
            "The number of switching operations the contact endures at its rated load.",
            "int of operations, or None",
        ),
    )
    connection: TerminationPoint | None = field(
        default=None,
        metadata=meta("How the contact is connected to the wiring.", "TerminationPoint or None"),
    )
    number: int | None = field(
        default=None,
        metadata=meta(
            "The function number of the contact, the first digit of its terminal markings.",
            "int from 1 to 9, or None",
        ),
    )
    scheme: Marking | None = field(
        default=None,
        metadata=meta(
            "The marking scheme that turns form and number into terminal markings.",
            "Marking or None",
        ),
    )
    own_terminals: tuple[Terminal, ...] = field(
        default=(),
        metadata=meta(
            "The terminals the author states; when empty they follow from form, number and scheme.",
            "tuple of Terminal, empty for the computed ones",
        ),
    )
    symbol: Symbol | None = field(
        default=None,
        metadata=meta("The drawn symbol of the contact, by key and version.", "Symbol or None"),
    )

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
