"""Terminal references, containers and occurrences: what a system holds in its places."""

from dataclasses import dataclass, field

from refdef import Designation  # noqa: TC002 - check_fields resolves the annotation at run time

from elecdef._block import Block
from elecdef._fields import check_fields
from elecdef._product import Product
from elecdef._sysbase import canonical, meta, text
from elecdef._syskey import SEP, ContainerRole, Key, OccurrenceRef, key_order
from elecdef.terminals import Side, Terminal

__all__ = ["Container", "Occurrence", "TerminalRef", "ref_order"]


def _side(side: Side | None) -> str:
    """The text a side sorts by: none first, then A, then B."""
    return "" if side is None else side.name


def terminal_order(terminal: Terminal) -> str:
    """The text a terminal sorts by: its marking, then its side."""
    return SEP.join((terminal.marking, _side(terminal.side)))


@dataclass(frozen=True, slots=True, kw_only=True)
class TerminalRef:
    """A reference to one terminal of an occurrence, by its marking and side."""

    at: OccurrenceRef = field(
        metadata=meta("The occurrence whose terminal is meant.", "OccurrenceRef")
    )
    marking: str = field(
        metadata=meta("The marking of the terminal on that occurrence.", "str, non-empty")
    )
    side: Side | None = field(
        default=None,
        metadata=meta(
            "Which side of a two-sided block; None only when the block has one side, exact.",
            "Side or None",
        ),
    )

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type and an empty marking; make the marking NFC."""
        check_fields(self)
        object.__setattr__(self, "marking", text(self.marking))


def ref_order(ref: TerminalRef) -> str:
    """The text a terminal reference sorts by: its occurrence key, marking and side."""
    return SEP.join((key_order(ref.at.key), ref.marking, _side(ref.side)))


@dataclass(frozen=True, slots=True, kw_only=True)
class Container:
    """A structural level of the system and its boundary terminals."""

    role: ContainerRole = field(
        metadata=meta("The structural level the container stands for.", "ContainerRole, by name")
    )
    interface: tuple[Terminal, ...] = field(
        default=(),
        metadata=meta(
            "The boundary terminals of a container; the only home of an interface.",
            "set of Terminal, canonical order",
        ),
    )

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type and a repeated terminal; put the interface in order."""
        check_fields(self)
        object.__setattr__(self, "interface", canonical(self.interface, terminal_order))


@dataclass(frozen=True, slots=True, kw_only=True)
class Occurrence:
    """One use of a product, a block or a container at a place in the system."""

    key: Key = field(
        kw_only=False,
        metadata=meta("The occurrence's place in the structure path.", "Key", "UNVERIFIED"),
    )
    of: Product | Block | Container = field(
        metadata=meta(
            "The type this occurrence is an instance of, or the container it is.",
            "Product, Block or Container; None is not accepted",
            "UNVERIFIED [item]",
        )
    )
    designation: Designation | None = field(
        default=None,
        metadata=meta("The reference designation the occurrence carries.", "Designation or None"),
    )
    installed: bool = field(
        default=True,
        metadata=meta(
            "Whether the occurrence is built into the system, or only drawn.", "bool, default True"
        ),
    )

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type."""
        check_fields(self)
