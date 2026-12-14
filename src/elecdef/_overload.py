"""The Overload block: a motor protection relay whose terminals come from poles and auxiliaries."""

from dataclasses import dataclass
from typing import ClassVar

from elecdef._block import Block, figure
from elecdef._body import Body
from elecdef._connection import Connection
from elecdef._contact import Contact
from elecdef._numbering import _joined, _numbered
from elecdef._product import Symbol
from elecdef._quantity import Kind
from elecdef._range import Range
from elecdef.terminals import Link, LinkKind, Marking, Terminal, contact_terminals
from elecdef.vocab import ContactForm, Reset, TripClass

__all__ = ["Overload"]

_MAX_POLES = 9


def _main(poles: int | None) -> tuple[tuple[Terminal, ...], tuple[Link, ...]]:
    """Main terminals `1/L1 2/T1 ...` of `poles` poles, each pole joined by a conductive link."""
    if poles is None:
        return (), ()
    if not 1 <= poles <= _MAX_POLES:
        message = "poles is from 1 to 9"
        raise TypeError(message)
    terminals: tuple[Terminal, ...] = ()
    links: tuple[Link, ...] = ()
    for pole in range(1, poles + 1):
        pair = contact_terminals(ContactForm.MAKE, pole, Marking.MAIN)[0]
        terminals += pair
        links += (Link((pair[0].marking, pair[1].marking), LinkKind.CONDUCTIVE),)
    return terminals, links


@dataclass(frozen=True)
class Overload(Block):
    """A motor overload relay: main terminals per pole, then auxiliaries numbered OVERLOAD.

    Terminals and links are computed per read, so `replace(overload, poles=2)` leaves none stale.
    """

    needs: ClassVar[tuple[str, ...]] = ("setting",)

    poles: int | None = None
    setting: Range | None = figure(Kind.CURRENT)
    trip_class: TripClass | None = None
    reset: Reset | None = None
    phase_failure: bool = False
    aux: tuple[Contact, ...] = ()
    connection: Connection | None = None
    body: Body | None = None
    symbol: Symbol | None = None

    def __post_init__(self) -> None:
        """Check the figures, then read the terminals once."""
        super().__post_init__()
        _ = self.terminals

    def _joined(self) -> tuple[tuple[Terminal, ...], tuple[Link, ...]]:
        """The main terminals and links, then those of the auxiliaries."""
        main_terminals, main_links = _main(self.poles)
        terminals, links = _joined(None, _numbered(self.aux, Marking.OVERLOAD))
        return main_terminals + terminals, main_links + links

    @property
    def terminals(self) -> tuple[Terminal, ...]:
        """The main terminals, then the terminals of each auxiliary contact."""
        return self._joined()[0]

    @property
    def links(self) -> tuple[Link, ...]:
        """The conductive main links, then the links of the auxiliaries."""
        return self._joined()[1]
