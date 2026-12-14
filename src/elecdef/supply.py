"""The SupplyInput block: what a powered thing draws, and its supply terminals."""

from dataclasses import dataclass

from elecdef._block import Block, figure
from elecdef._connection import Connection
from elecdef._quantity import Kind
from elecdef._range import Ranges
from elecdef.terminals import Terminal, TerminalRole

__all__ = ["SupplyInput"]

_SUPPLY_TERMINALS = (Terminal("+", TerminalRole.PLUS), Terminal("-", TerminalRole.MINUS))


@dataclass(frozen=True)
class SupplyInput(Block):
    """What a powered thing draws: voltage and current per conditions, and its supply terminals.

    The terminals default to a plus and a minus; a connection is unfilled until a leaf states one.
    """

    voltage: Ranges = figure(Kind.VOLTAGE, many=True)
    current: Ranges = figure(Kind.CURRENT, many=True)
    terminals: tuple[Terminal, ...] = _SUPPLY_TERMINALS
    connection: Connection | None = None
