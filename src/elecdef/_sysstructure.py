"""Aspect nodes, placements and supplies: how occurrences are viewed and powered."""

from dataclasses import dataclass, field

from refdef import Aspect  # noqa: TC002 - check_fields resolves the annotation at run time

from elecdef._fields import check_fields
from elecdef._quantity import Kind, Quantity
from elecdef._sysbase import canonical, meta, text
from elecdef._syskey import AspectRef, Key, OccurrenceRef, key_order
from elecdef._systerminal import TerminalRef, ref_order
from elecdef.vocab import Current

__all__ = ["AspectNode", "Placement", "Supply", "SupplyRail"]


def _key_text(key: Key) -> str:
    return key_order(key)


def _rail_order(rail: SupplyRail) -> str:
    return key_order(rail.key)


@dataclass(frozen=True, slots=True, kw_only=True)
class AspectNode:
    """A node of one view of the system: its key is a prefix of its items' keys."""

    key: Key = field(
        kw_only=False,
        metadata=meta("The aspect node's identity, a prefix of its items' keys.", "Key"),
    )
    aspect: Aspect = field(
        metadata=meta("Which view of the system the node is.", "Aspect, by name")
    )
    label: str = field(
        metadata=meta("The words a reader sees for the node.", "str, non-empty, NFC")
    )

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type and an empty label; make the label NFC."""
        check_fields(self)
        object.__setattr__(self, "label", text(self.label))


@dataclass(frozen=True, slots=True, kw_only=True)
class Placement:
    """An occurrence placed in an aspect node."""

    key: Key = field(kw_only=False, metadata=meta("Placement is a keyed entity.", "Key"))
    occurrence: OccurrenceRef = field(
        metadata=meta("The occurrence that is placed.", "OccurrenceRef")
    )
    aspect: AspectRef = field(metadata=meta("The aspect node it is placed in.", "AspectRef"))

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type."""
        check_fields(self)


@dataclass(frozen=True, slots=True, kw_only=True)
class SupplyRail:
    """A rail of a supply: a reference target, so keyed."""

    key: Key = field(kw_only=False, metadata=meta("A rail is a reference target, so keyed.", "Key"))
    name: str = field(
        metadata=meta("The rail's name as the engineer writes it (24 V, 0 V).", "str, non-empty")
    )
    voltage: Quantity = field(
        metadata=meta(
            "The nominal voltage of the rail.",
            "Quantity in a unit of voltage, finite; zero and a negative value are allowed",
            "UNVERIFIED [voltage]",
        )
    )
    strips: tuple[Key, ...] = field(
        default=(),
        metadata=meta("The terminal strips that make up the rail.", "set of Key, canonical order"),
    )

    def __post_init__(self) -> None:
        """Refuse a wrong type, an empty name, a figure that is no voltage and a repeated strip."""
        check_fields(self)
        if self.voltage.unit.kind is not Kind.VOLTAGE:
            message = f"a rail voltage is a figure of voltage, not {self.voltage.unit.kind.name}"
            raise TypeError(message)
        object.__setattr__(self, "name", text(self.name))
        object.__setattr__(self, "strips", canonical(self.strips, _key_text))


@dataclass(frozen=True, slots=True, kw_only=True)
class Supply:
    """A supply: its current kind, its rails, where it enters and the terminals that carry it."""

    key: Key = field(
        kw_only=False, metadata=meta("The supply's identity.", "Key", "UNVERIFIED [supply]")
    )
    current: Current = field(
        metadata=meta("Whether the supply is alternating or direct.", "Current (AC, DC)")
    )
    rails: tuple[SupplyRail, ...] = field(
        default=(),
        metadata=meta("The rails the supply provides.", "set of SupplyRail, canonical order"),
    )
    at: Key | None = field(
        default=None, metadata=meta("Where the supply enters the system.", "Key or None")
    )
    terminals: tuple[TerminalRef, ...] = field(
        default=(),
        metadata=meta(
            "The terminals that carry the supply in.", "set of TerminalRef, canonical order"
        ),
    )

    def __post_init__(self) -> None:
        """Refuse a wrong type and a repeated rail or terminal; put both in canonical order."""
        check_fields(self)
        object.__setattr__(self, "rails", canonical(self.rails, _rail_order))
        object.__setattr__(self, "terminals", canonical(self.terminals, ref_order))
