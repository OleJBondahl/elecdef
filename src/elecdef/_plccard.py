"""The PlcCard block: groups of channels numbered 1..N, whose terminals are read on every access."""

from dataclasses import dataclass, field
from typing import ClassVar

from elecdef._block import Block
from elecdef._body import Body
from elecdef._sysbase import meta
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

    supply: SupplyInput | None = field(
        default=None,
        metadata=meta(
            "The supply input that powers the card, with its supply terminals.",
            "SupplyInput or None",
        ),
    )
    groups: tuple[ChannelGroup, ...] = field(
        default=(),
        metadata=meta(
            "The groups of channels of the card; channels are numbered 1..N across them.",
            "tuple of ChannelGroup, may be empty",
        ),
    )
    form: CardForm | None = field(
        default=None,
        metadata=meta(
            "Whether the card has a fixed set of channels or is built from plug-in modules.",
            "CardForm (COMPACT, MODULAR) or None",
        ),
    )
    role: CardRole | None = field(
        default=None,
        metadata=meta(
            "The function of the card in its station: controller, coupler or input/output.",
            "CardRole (CONTROLLER, COUPLER, IO) or None",
        ),
    )
    bus: Bus | None = field(
        default=None,
        metadata=meta(
            "The communication bus through which the card exchanges data with its station.",
            "Bus, by name, or None",
        ),
    )
    sil: Sil | None = field(
        default=None,
        metadata=meta(
            "The safety integrity level the card is rated for.",
            "Sil (SIL_1, SIL_2, SIL_3) or None",
        ),
    )
    pl: Pl | None = field(
        default=None,
        metadata=meta(
            "The performance level of safety functions the card is rated for.",
            "Pl (PL_A to PL_E) or None",
        ),
    )
    body: Body | None = field(
        default=None,
        metadata=meta(
            "The physical body of the card: its dimensions, mass and temperature limits.",
            "Body or None",
        ),
    )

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
