"""The throws of a contact: which switched links join a common terminal to a break or make one."""

from dataclasses import dataclass, field

from elecdef._fields import check_fields
from elecdef._sysbase import meta
from elecdef._terminalorder import marking_key
from elecdef.terminals import Link, LinkKind, Terminal, TerminalRole

_THROWS = frozenset({TerminalRole.BREAK, TerminalRole.MAKE})


@dataclass(frozen=True)
class ContactCircuit:
    """A contact circuit: `common` terminal, `throw` terminal it closes to, and its rest state.

    `closed_at_rest` is True when the throw is a break terminal, False when a make terminal.
    """

    common: Terminal = field(
        metadata=meta("The terminal the contact circuit switches from.", "Terminal, role COMMON")
    )
    throw: Terminal = field(
        metadata=meta(
            "The terminal the common one is joined to when the contact circuit closes.",
            "Terminal, role MAKE or BREAK",
        )
    )
    closed_at_rest: bool = field(
        metadata=meta(
            "Whether the circuit is closed when the contact is not operated.",
            "bool, True for a break throw",
        )
    )

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type."""
        check_fields(self)


def _throw(link: Link, by_marking: dict[str, Terminal]) -> ContactCircuit | None:
    """The throw `link` makes, or None when it is not switched or joins no common to a throw."""
    first, second = (by_marking.get(marking) for marking in link.markings)
    if link.kind is not LinkKind.SWITCHED or first is None or second is None:
        return None
    for common, throw in ((first, second), (second, first)):
        if common.role is TerminalRole.COMMON and throw.role in _THROWS:
            return ContactCircuit(common, throw, throw.role is TerminalRole.BREAK)
    return None


def throws(terminals: tuple[Terminal, ...], links: tuple[Link, ...]) -> tuple[ContactCircuit, ...]:
    """The switched links that join a COMMON terminal to a BREAK or MAKE terminal, in marking order.

    A link that names an absent terminal is skipped; `check` reports it.
    """
    by_marking: dict[str, Terminal] = {}
    for terminal in terminals:
        by_marking.setdefault(terminal.marking, terminal)
    found = (_throw(link, by_marking) for link in links)
    return tuple(
        sorted(
            (t for t in found if t is not None),
            key=lambda t: (marking_key(t.common.marking), marking_key(t.throw.marking)),
        )
    )
