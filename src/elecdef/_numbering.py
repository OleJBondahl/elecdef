"""The private helpers that number contacts and join their terminals for the composite blocks."""

from dataclasses import replace

from elecdef._coil import Coil
from elecdef._contact import Contact
from elecdef.terminals import Link, Marking, Terminal


def _numbered(
    contacts: tuple[Contact, ...], scheme: Marking, first: int = 1
) -> tuple[Contact, ...]:
    """The contacts set to `scheme` from number `first`; a contact with `own_terminals` is kept."""
    return tuple(
        contact if contact.own_terminals else replace(contact, number=number, scheme=scheme)
        for number, contact in enumerate(contacts, first)
    )


def _joined(
    coil: Coil | None, contacts: tuple[Contact, ...]
) -> tuple[tuple[Terminal, ...], tuple[Link, ...]]:
    """The coil terminals, if any, then the terminals and links of each contact in order."""
    terminals = coil.terminals if coil else ()
    links: tuple[Link, ...] = ()
    for contact in contacts:
        terminals += contact.terminals
        links += contact.links
    return terminals, links
