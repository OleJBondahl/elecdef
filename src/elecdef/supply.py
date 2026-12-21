"""The SupplyInput block: what a powered thing draws, and its supply terminals."""

from dataclasses import dataclass, field

from elecdef._block import Block, figure
from elecdef._connection import TerminationPoint
from elecdef._quantity import Kind
from elecdef._range import Ranges
from elecdef._sysbase import meta
from elecdef.terminals import Terminal, TerminalRole

__all__ = ["SupplyInput"]

_SUPPLY_TERMINALS = (Terminal("+", TerminalRole.PLUS), Terminal("-", TerminalRole.MINUS))


@dataclass(frozen=True)
class SupplyInput(Block):
    """What a powered thing draws: voltage and current per conditions, and its supply terminals.

    The terminals default to a plus and a minus; a connection is unfilled until a leaf states one.
    """

    voltage: Ranges = figure(
        Kind.VOLTAGE,
        many=True,
        about=meta(
            "The supply voltage the part accepts, one row per set of conditions.",
            "tuple of Range of kind VOLTAGE",
        ),
    )
    current: Ranges = figure(
        Kind.CURRENT,
        many=True,
        about=meta(
            "The current the part draws from the supply, one row per set of conditions.",
            "tuple of Range of kind CURRENT",
        ),
    )
    terminals: tuple[Terminal, ...] = field(
        default=_SUPPLY_TERMINALS,
        metadata=meta(
            "The supply connection points; by default a plus and a minus.",
            "tuple of Terminal",
        ),
    )
    connection: TerminationPoint | None = field(
        default=None,
        metadata=meta(
            "How supply conductors are connected to the part.", "TerminationPoint or None"
        ),
    )
