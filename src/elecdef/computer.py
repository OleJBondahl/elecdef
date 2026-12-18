"""The Computer block and its Port: a supply plus one terminal per data-port instance."""

from collections import Counter
from dataclasses import dataclass, field

from elecdef._block import Block, figure
from elecdef._body import Body
from elecdef._fields import check_fields
from elecdef._quantity import Kind
from elecdef._range import Range
from elecdef._sysbase import meta
from elecdef.connector import Connector
from elecdef.supply import SupplyInput
from elecdef.terminals import Link, Terminal, TerminalRole
from elecdef.vocab import PortKind

__all__ = ["Computer", "Port"]


@dataclass(frozen=True)
class Port:
    """A data port: its kind, how many there are and the connector it takes, if stated."""

    kind: PortKind = field(
        metadata=meta("The type of data interface the port is.", "PortKind, by name")
    )
    count: int = field(
        default=1,
        metadata=meta("How many ports of this kind and connector there are.", "int, at least 1"),
    )
    connector: Connector | None = field(
        default=None,
        metadata=meta("The connector the port takes, when stated.", "Connector or None"),
    )

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type, and a count below 1."""
        check_fields(self)
        count = self.count
        if count < 1:
            message = f"count is a positive int, not {count!r}"
            raise TypeError(message)


@dataclass(frozen=True)
class Computer(Block):
    """A computer: the supply it draws, its power and its data ports.

    Terminals are the supply terminals, then one `<KIND><n>` per port instance, numbered per kind.
    """

    supply: SupplyInput | None = field(
        default=None,
        metadata=meta("The supply the computer draws.", "SupplyInput or None"),
    )
    power: Range | None = figure(
        Kind.POWER,
        about=meta("The electrical power the computer takes.", "Range of kind POWER, or None"),
    )
    ports: tuple[Port, ...] = field(
        default=(),
        metadata=meta("The data ports; each instance adds one signal terminal.", "tuple of Port"),
    )
    body: Body | None = field(
        default=None,
        metadata=meta("The physical body of the computer.", "Body or None"),
    )

    @property
    def terminals(self) -> tuple[Terminal, ...]:
        """The supply terminals first, then each port instance in port order."""
        supply = self.supply.terminals if self.supply is not None else ()
        seen: Counter[PortKind] = Counter()
        ports: list[Terminal] = []
        for port in self.ports:
            for _ in range(port.count):
                seen[port.kind] += 1
                ports.append(Terminal(f"{port.kind.name}{seen[port.kind]}", TerminalRole.SIGNAL))
        return (*supply, *ports)

    @property
    def links(self) -> tuple[Link, ...]:
        """A computer joins nothing inside itself."""
        return ()
