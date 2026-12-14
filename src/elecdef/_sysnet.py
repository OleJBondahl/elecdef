"""Nodes and conductors: what the engineer declares joined, and what joins it."""

from dataclasses import dataclass, field

from elecdef._fields import check_fields
from elecdef._sysbase import canonical, meta
from elecdef._syskey import ConductorType, Key, RailRef
from elecdef._systerminal import TerminalRef, ref_order

__all__ = ["Conductor", "Node"]

_KEY = "Key"


@dataclass(frozen=True, slots=True, kw_only=True)
class Node:
    """The terminals the engineer declares to be one electrical node."""

    key: Key = field(
        kw_only=False, metadata=meta("The node's identity.", _KEY, "UNVERIFIED [node]")
    )
    terminals: tuple[TerminalRef, ...] = field(
        default=(),
        metadata=meta(
            "The terminals the engineer declares to be one electrical node.",
            "set of TerminalRef, canonical order, a repeat is malformed",
        ),
    )
    rail: RailRef | None = field(
        default=None,
        metadata=meta("The supply rail this node is, if any.", "RailRef or None"),
    )

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type and a repeated terminal; put the terminals in order."""
        check_fields(self)
        object.__setattr__(self, "terminals", canonical(self.terminals, ref_order))


@dataclass(frozen=True, slots=True, kw_only=True)
class Conductor:
    """A conductor between two terminals; it has no direction."""

    key: Key = field(
        kw_only=False, metadata=meta("The conductor's identity.", _KEY, "UNVERIFIED [conductor]")
    )
    a: TerminalRef = field(
        metadata=meta("One end of the conductor.", "TerminalRef, the lesser in canonical order")
    )
    b: TerminalRef = field(
        metadata=meta("The other end.", "TerminalRef, the greater; not equal to a")
    )
    kind: ConductorType = field(
        metadata=meta("What construction of conductor it is.", "ConductorType, by name")
    )
    carrier: Key | None = field(
        default=None,
        metadata=meta(
            "The cable occurrence that holds a core.",
            "Key or None; required for CORE, refused for every other type",
            "UNVERIFIED [cable]",
        ),
    )

    def __post_init__(self) -> None:
        """Refuse a wrong type, equal ends and a carrier that breaks the kind; order a and b."""
        check_fields(self)
        if self.a == self.b:
            message = "a conductor joins two different terminals"
            raise TypeError(message)
        if (self.kind is ConductorType.CORE) != (self.carrier is not None):
            message = "a core, and only a core, has a carrier"
            raise TypeError(message)
        first, second = sorted((self.a, self.b), key=ref_order)
        object.__setattr__(self, "a", first)
        object.__setattr__(self, "b", second)
