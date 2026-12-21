"""The OverloadRelay block: a motor protection relay; terminals come from poles and auxiliaries."""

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
from elecdef._sysbase import meta
from elecdef.terminals import Link, LinkKind, Marking, Terminal, contact_terminals
from elecdef.vocab import ContactForm, Reset, TripClass

__all__ = ["OverloadRelay"]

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
class OverloadRelay(Block):
    """A motor overload relay: main terminals per pole, then auxiliaries numbered OVERLOAD.

    Terminals and links are computed per read, so `replace(overload, poles=2)` leaves none stale.
    """

    needs: ClassVar[tuple[str, ...]] = ("setting",)

    poles: int | None = field(
        default=None,
        metadata=meta(
            "The number of main poles, each with a line and a load terminal.",
            "int from 1 to 9, or None",
        ),
    )
    setting: Range | None = figure(
        Kind.CURRENT,
        about=meta(
            "The adjustable current range within which the trip current is set.",
            "Range of kind CURRENT, or None",
        ),
    )
    trip_class: TripClass | None = field(
        default=None,
        metadata=meta(
            "The class that fixes how long the relay takes to trip at a multiple of its setting.",
            "TripClass, by name or None",
        ),
    )
    reset: Reset | None = field(
        default=None,
        metadata=meta(
            "How the relay is returned to service after a trip.", "Reset, by name or None"
        ),
    )
    phase_failure: bool = field(
        default=False,
        metadata=meta("Whether the relay trips faster when a phase is lost.", "bool"),
    )
    aux: tuple[Contact, ...] = field(
        default=(),
        metadata=meta(
            "The auxiliary contacts of the relay, such as its trip signal contacts.",
            "Tuple of Contact, empty if none",
        ),
    )
    connection: TerminationPoint | None = field(
        default=None,
        metadata=meta(
            "How a conductor is attached to the relay terminals.", "TerminationPoint or None"
        ),
    )
    body: Body | None = field(
        default=None,
        metadata=meta("The physical body of the relay.", "Body or None"),
    )
    symbol: Symbol | None = field(
        default=None,
        metadata=meta(
            "The drawn symbol that stands for the relay.", "Symbol (key, version) or None"
        ),
    )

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
