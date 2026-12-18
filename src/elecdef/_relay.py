"""Relay, Contactor and ContactBlock: composites whose terminals come from contacts and coil."""

from dataclasses import dataclass, field
from typing import ClassVar

from elecdef._block import Block
from elecdef._body import Body
from elecdef._coil import Coil
from elecdef._contact import Contact
from elecdef._numbering import _joined, _numbered
from elecdef._product import Symbol
from elecdef._rating import Rating
from elecdef._sysbase import meta
from elecdef.terminals import Link, Marking, Terminal
from elecdef.vocab import ActuatorKind, ContactForm, RelayKind, TimerFunction

__all__ = ["ContactBlock", "Contactor", "Relay"]


@dataclass(frozen=True)
class Relay(Block):
    """A relay: a coil and contacts numbered 1..n on every read (the timer scheme for a timer).

    It owns no terminal and no symbol of its own, so it has no connection.
    """

    needs: ClassVar[tuple[str, ...]] = ("contacts",)

    kind: RelayKind | None = field(
        default=None,
        metadata=meta(
            "The relay type, such as electromechanical, solid-state or timing relay.",
            "RelayKind or None",
        ),
    )
    coil: Coil | None = field(
        default=None,
        metadata=meta("The operating coil that drives the contacts.", "Coil or None"),
    )
    contacts: tuple[Contact, ...] = field(
        default=(),
        metadata=meta(
            "The contacts the coil operates, numbered 1 to n in the order given.",
            "tuple of Contact, in order",
        ),
    )
    latching: bool = field(
        default=False,
        metadata=meta(
            "Whether the relay keeps its operated state after the coil is de-energised.",
            "bool",
        ),
    )
    force_guided: bool = field(
        default=False,
        metadata=meta(
            "Whether the contacts are mechanically linked so make and break contacts never close"
            " together.",
            "bool",
        ),
    )
    timer_function: TimerFunction | None = field(
        default=None,
        metadata=meta(
            "The time function of a timing relay, such as on-delay or off-delay.",
            "TimerFunction or None",
        ),
    )
    body: Body | None = field(
        default=None,
        metadata=meta("The physical housing of the relay.", "Body or None"),
    )

    def __post_init__(self) -> None:
        """Check the figures, then read the terminals once so a number out of range fails here."""
        super().__post_init__()
        _ = self.terminals

    def _joined(self) -> tuple[tuple[Terminal, ...], tuple[Link, ...]]:
        """The terminals and links with the contacts numbered for the relay's kind."""
        scheme = Marking.TIMER if self.kind is RelayKind.TIMER else Marking.AUX
        return _joined(self.coil, _numbered(self.contacts, scheme))

    @property
    def terminals(self) -> tuple[Terminal, ...]:
        """The coil terminals, then the terminals of each contact."""
        return self._joined()[0]

    @property
    def links(self) -> tuple[Link, ...]:
        """The links of the contacts."""
        return self._joined()[1]


@dataclass(frozen=True)
class Contactor(Block):
    """A contactor: a coil, MAKE main contacts numbered MAIN 1..n, then auxiliaries AUX 1..n.

    A mirror contact is an auxiliary whose features hold `ContactFeature.MIRROR`.
    """

    coil: Coil | None = field(
        default=None,
        metadata=meta("The operating coil that closes the main contacts.", "Coil or None"),
    )
    main: tuple[Contact, ...] = field(
        default=(),
        metadata=meta(
            "The make contacts that carry the load current, numbered as main contacts.",
            "tuple of Contact, each a make contact",
        ),
    )
    aux: tuple[Contact, ...] = field(
        default=(),
        metadata=meta(
            "The auxiliary contacts for control and signalling, numbered after the main ones.",
            "tuple of Contact, in order",
        ),
    )
    rating: Rating | None = field(
        default=None,
        metadata=meta("The rated load figures of the contactor.", "Rating or None"),
    )
    body: Body | None = field(
        default=None,
        metadata=meta("The physical housing of the contactor.", "Body or None"),
    )

    def __post_init__(self) -> None:
        """Refuse a main contact that is not a MAKE, then read the terminals once."""
        super().__post_init__()
        if any(contact.form is not ContactForm.MAKE for contact in self.main):
            message = "a main contact is a MAKE contact"
            raise TypeError(message)
        _ = self.terminals

    def _joined(self) -> tuple[tuple[Terminal, ...], tuple[Link, ...]]:
        """The terminals and links with main and auxiliary contacts numbered by their schemes."""
        contacts = _numbered(self.main, Marking.MAIN) + _numbered(self.aux, Marking.AUX)
        return _joined(self.coil, contacts)

    @property
    def terminals(self) -> tuple[Terminal, ...]:
        """The coil terminals, the main terminals, then the auxiliary terminals."""
        return self._joined()[0]

    @property
    def links(self) -> tuple[Link, ...]:
        """The links of the main and auxiliary contacts."""
        return self._joined()[1]


@dataclass(frozen=True)
class ContactBlock(Block):
    """A coil-less carrier of contacts numbered AUX from `numbered_from`."""

    contacts: tuple[Contact, ...] = field(
        default=(),
        metadata=meta(
            "The contacts of the block, which has no coil of its own.",
            "tuple of Contact, in order",
        ),
    )
    numbered_from: int = field(
        default=1,
        metadata=meta(
            "The function number given to the first contact; the others follow in sequence.",
            "int from 1 to 9",
        ),
    )
    actuator: ActuatorKind | None = field(
        default=None,
        metadata=meta(
            "The kind of operating head that moves the contacts, such as a push button.",
            "ActuatorKind or None",
        ),
    )
    body: Body | None = field(
        default=None,
        metadata=meta("The physical housing of the contact block.", "Body or None"),
    )
    symbol: Symbol | None = field(
        default=None,
        metadata=meta("The drawn symbol of the block, by key and version.", "Symbol or None"),
    )

    def __post_init__(self) -> None:
        """Check the figures, then read the terminals once so a number out of range fails here."""
        super().__post_init__()
        _ = self.terminals

    def _joined(self) -> tuple[tuple[Terminal, ...], tuple[Link, ...]]:
        """The terminals and links of the contacts numbered from `numbered_from`."""
        return _joined(None, _numbered(self.contacts, Marking.AUX, self.numbered_from))

    @property
    def terminals(self) -> tuple[Terminal, ...]:
        """The terminals of each contact."""
        return self._joined()[0]

    @property
    def links(self) -> tuple[Link, ...]:
        """The links of the contacts."""
        return self._joined()[1]
