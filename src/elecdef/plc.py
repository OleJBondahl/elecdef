"""The PLC door: the signal blocks of a channel, the Channel itself and the ChannelGroup."""

from dataclasses import dataclass, replace

from elecdef._block import Block, figure
from elecdef._connection import Connection
from elecdef._contact import Contact
from elecdef._product import Symbol
from elecdef._quantity import Kind
from elecdef._range import Range, Ranges
from elecdef.terminals import Terminal, TerminalRole
from elecdef.vocab import DiType, OutputKind, Polarity, RtdType, Signal, ThermocoupleType

__all__ = ["AnalogIo", "Channel", "ChannelGroup", "DigitalInput", "DigitalOutput"]


@dataclass(frozen=True)
class DigitalInput(Block):
    """What a digital input channel accepts: its type, polarity, voltage, thresholds and filter.

    Every field is unfilled by default; the block holds no terminal and no connection.
    """

    input_type: DiType | None = None
    polarity: Polarity | None = None
    voltage: Ranges = figure(Kind.VOLTAGE, many=True)
    off_max: Range | None = figure(Kind.VOLTAGE)
    on_min: Range | None = figure(Kind.VOLTAGE)
    current: Ranges = figure(Kind.CURRENT, many=True)
    filter_time: Range | None = figure(Kind.TIME)


@dataclass(frozen=True)
class DigitalOutput(Block):
    """What a digital output channel delivers: its stage, polarity and current.

    Every field is unfilled by default; the block holds no terminal and no connection.
    """

    kind: OutputKind | None = None
    polarity: Polarity | None = None
    current: Ranges = figure(Kind.CURRENT, many=True)
    short_circuit_protected: bool | None = None


@dataclass(frozen=True)
class AnalogIo(Block):
    """An analog channel: a voltage or current span, resolution, wires, sensor type and accuracy.

    Every field is unfilled by default; the block holds no terminal and no connection.
    """

    span: Range | None = figure(Kind.VOLTAGE, Kind.CURRENT)
    bits: int | None = None
    wires: int | None = None
    rtd: RtdType | None = None
    thermocouple: ThermocoupleType | None = None
    accuracy: Ranges = figure(Kind.RATIO, many=True)


@dataclass(frozen=True)
class Channel(Block):
    """One channel: its signal, number, electrical block and the terminals it is wired on.

    A leaf like Device: terminals stored as given. A group's template has no number or terminals.
    """

    signal: Signal | None = None
    number: int | None = None
    electrical: DigitalInput | DigitalOutput | AnalogIo | Contact | None = None
    terminals: tuple[Terminal, ...] = ()
    symbol: Symbol | None = None


@dataclass(frozen=True)
class ChannelGroup(Block):
    """Channels that share a template and a common: one per marking, numbered from `first`.

    `common` holds markings of the group's common terminals; every channel shares one `electrical`.
    """

    template: Channel | None = None
    markings: tuple[str, ...] = ()
    common: tuple[str, ...] = ()
    isolated: bool | None = None
    group_current: Range | None = figure(Kind.CURRENT)
    connection: Connection | None = None

    def __post_init__(self) -> None:
        """Refuse a template channel that carries a number or terminals."""
        super().__post_init__()
        if self.template is not None and (
            self.template.number is not None or self.template.terminals
        ):
            message = "a template channel carries no number or terminals; the group numbers them"
            raise TypeError(message)

    def channels(self, first: int = 1) -> tuple[Channel, ...]:
        """The template copied per marking, numbered from `first`, on a SIGNAL terminal each."""
        if self.template is None:
            return ()
        return tuple(
            replace(
                self.template, number=number, terminals=(Terminal(marking, TerminalRole.SIGNAL),)
            )
            for number, marking in enumerate(self.markings, first)
        )
