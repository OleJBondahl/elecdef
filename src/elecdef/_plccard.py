"""The PlcCard block: groups of channels numbered 1..N, whose terminals are read on every access."""

from dataclasses import dataclass
from typing import ClassVar

from elecdef._block import Block
from elecdef._body import Body
from elecdef.plc import Channel, ChannelGroup
from elecdef.supply import SupplyInput
from elecdef.terminals import Link, Terminal, TerminalRole
from elecdef.vocab import Bus, CardForm, CardRole, Pl, Sil

__all__ = ["PlcCard"]


def _channels(groups: tuple[ChannelGroup, ...]) -> tuple[tuple[Channel, ...], ...]:
    """The channels of each group, numbered 1..N across the groups."""
    out: list[tuple[Channel, ...]] = []
    first = 1
    for group in groups:
        channels = group.channels(first)
        out.append(channels)
        first += len(channels)
    return tuple(out)


@dataclass(frozen=True)
class PlcCard(Block):
    """A PLC card: supply, groups of channels, form, role, bus and safety levels.

    It stores no terminals: `terminals` are the supply, channel and common terminals.
    """

    needs: ClassVar[tuple[str, ...]] = ("groups",)

    supply: SupplyInput | None = None
    groups: tuple[ChannelGroup, ...] = ()
    form: CardForm | None = None
    role: CardRole | None = None
    bus: Bus | None = None
    sil: Sil | None = None
    pl: Pl | None = None
    body: Body | None = None

    @property
    def channels(self) -> tuple[Channel, ...]:
        """Every channel of every group, numbered 1..N."""
        return tuple(channel for each in _channels(self.groups) for channel in each)

    @property
    def terminals(self) -> tuple[Terminal, ...]:
        """The supply terminals, then for each group its channel and common terminals."""
        terminals = self.supply.terminals if self.supply else ()
        for group, channels in zip(self.groups, _channels(self.groups), strict=True):
            terminals += tuple(terminal for channel in channels for terminal in channel.terminals)
            terminals += tuple(Terminal(marking, TerminalRole.COMMON) for marking in group.common)
        return terminals

    @property
    def links(self) -> tuple[Link, ...]:
        """No links: the card's terminals are not joined inside the card."""
        return ()
