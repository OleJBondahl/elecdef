"""The CircuitBreaker block: pole terminals as a fuse holder has them, then auxiliaries (AUX)."""

from dataclasses import dataclass, field
from typing import ClassVar

from elecdef._block import Block, figure
from elecdef._body import Body
from elecdef._connection import TerminationPoint
from elecdef._contact import Contact
from elecdef._numbering import _joined, _numbered
from elecdef._product import Symbol
from elecdef._quantity import Kind
from elecdef._range import Range
from elecdef._rating import Rating
from elecdef._sysbase import meta
from elecdef.fuse import pole_terminals
from elecdef.terminals import Link, Marking, Terminal
from elecdef.vocab import TripCurve

__all__ = ["CircuitBreaker"]


@dataclass(frozen=True)
class CircuitBreaker(Block):
    """A circuit breaker: current, trip curve and breaking capacities, pole terminals, auxiliaries.

    Terminals and links are computed per read, so `replace(breaker, poles=1)` leaves none stale.
    """

    needs: ClassVar[tuple[str, ...]] = ("current", "curve")

    poles: int | None = field(
        default=None,
        metadata=meta(
            "The number of poles, each with a line and a load terminal; None gives no terminals.",
            "int of 1 or more, or None",
        ),
    )
    current: Range | None = figure(
        Kind.CURRENT,
        about=meta("The rated current of the breaker.", "Range of kind CURRENT, or None"),
    )
    curve: TripCurve | None = field(
        default=None,
        metadata=meta(
            "The instantaneous trip characteristic of the breaker, as a curve letter.",
            "TripCurve, by name or None",
        ),
    )
    icn: Range | None = figure(
        Kind.CURRENT,
        about=meta(
            "The rated short-circuit capacity of the breaker, for household-type use.",
            "Range of kind CURRENT, or None",
        ),
    )
    icu: Range | None = figure(
        Kind.CURRENT,
        about=meta(
            "The ultimate short-circuit breaking capacity, after which the breaker may be unfit.",
            "Range of kind CURRENT, or None",
        ),
    )
    ics: Range | None = figure(
        Kind.CURRENT,
        about=meta(
            "The service short-circuit breaking capacity, after which the breaker stays fit.",
            "Range of kind CURRENT, or None",
        ),
    )
    rating: Rating | None = field(
        default=None,
        metadata=meta("The electrical ratings of the breaker.", "Rating or None"),
    )
    aux: tuple[Contact, ...] = field(
        default=(),
        metadata=meta(
            "The auxiliary contacts of the breaker, numbered after the pole terminals.",
            "Tuple of Contact, empty if none",
        ),
    )
    connection: TerminationPoint | None = field(
        default=None,
        metadata=meta(
            "How a conductor is attached to the breaker terminals.", "TerminationPoint or None"
        ),
    )
    body: Body | None = field(
        default=None,
        metadata=meta("The physical body of the breaker.", "Body or None"),
    )
    symbol: Symbol | None = field(
        default=None,
        metadata=meta(
            "The drawn symbol that stands for the breaker.", "Symbol (key, version) or None"
        ),
    )

    def __post_init__(self) -> None:
        """Check the figures, then read the terminals once so a bad pole count fails here."""
        super().__post_init__()
        _ = self.terminals

    def _joined(self) -> tuple[tuple[Terminal, ...], tuple[Link, ...]]:
        """The pole terminals and links, then those of the auxiliaries."""
        pole_p, pole_l = pole_terminals(self.poles)
        terminals, links = _joined(None, _numbered(self.aux, Marking.AUX))
        return pole_p + terminals, pole_l + links

    @property
    def terminals(self) -> tuple[Terminal, ...]:
        """The pole terminals, then the terminals of each auxiliary contact."""
        return self._joined()[0]

    @property
    def links(self) -> tuple[Link, ...]:
        """One protective link per pole, then the links of the auxiliaries."""
        return self._joined()[1]
