"""The PLC door: the signal blocks of a channel, the Channel itself and the ChannelGroup."""

from dataclasses import dataclass, field, replace

from elecdef._block import Block, figure
from elecdef._connection import TerminationPoint
from elecdef._contact import Contact
from elecdef._product import Symbol
from elecdef._quantity import Kind
from elecdef._range import Range, Ranges
from elecdef._sysbase import meta
from elecdef.terminals import Terminal, TerminalRole
from elecdef.vocab import DiType, OutputKind, Polarity, RtdType, Signal, ThermocoupleType

__all__ = ["AnalogIo", "Channel", "ChannelGroup", "DigitalInput", "DigitalOutput"]


@dataclass(frozen=True)
class DigitalInput(Block):
    """What a digital input channel accepts: its type, polarity, voltage, thresholds and filter.

    Every field is unfilled by default; the block holds no terminal and no connection.
    """

    input_type: DiType | None = field(
        default=None,
        metadata=meta(
            "The class of input characteristic the channel conforms to, fixing its limits.",
            "DiType (T1, T2, T3) or None",
        ),
    )
    polarity: Polarity | None = field(
        default=None,
        metadata=meta(
            "Whether the input sinks current from, or sources current to, the connected device.",
            "Polarity (SINKING, SOURCING, EITHER) or None",
        ),
    )
    voltage: Ranges = figure(
        Kind.VOLTAGE,
        many=True,
        about=meta(
            "The rated input voltage ranges over which the channel operates.",
            "tuple of Range of kind VOLTAGE, may be empty",
        ),
    )
    off_max: Range | None = figure(
        Kind.VOLTAGE,
        about=meta(
            "The highest input voltage at which the channel is still read as off.",
            "Range of kind VOLTAGE, or None",
        ),
    )
    on_min: Range | None = figure(
        Kind.VOLTAGE,
        about=meta(
            "The lowest input voltage at which the channel is read as on.",
            "Range of kind VOLTAGE, or None",
        ),
    )
    current: Ranges = figure(
        Kind.CURRENT,
        many=True,
        about=meta(
            "The input current the channel draws at its rated voltage.",
            "tuple of Range of kind CURRENT, may be empty",
        ),
    )
    filter_time: Range | None = figure(
        Kind.TIME,
        about=meta(
            "The input filter time: how long a change must last to be accepted as a signal.",
            "Range of kind TIME, or None",
        ),
    )


@dataclass(frozen=True)
class DigitalOutput(Block):
    """What a digital output channel delivers: its stage, polarity and current.

    Every field is unfilled by default; the block holds no terminal and no connection.
    """

    kind: OutputKind | None = field(
        default=None,
        metadata=meta(
            "The switching element of the output stage that drives the load.",
            "OutputKind (TRANSISTOR, RELAY, TRIAC) or None",
        ),
    )
    polarity: Polarity | None = field(
        default=None,
        metadata=meta(
            "Whether the output sinks current from, or sources current to, the load.",
            "Polarity (SINKING, SOURCING, EITHER) or None",
        ),
    )
    current: Ranges = figure(
        Kind.CURRENT,
        many=True,
        about=meta(
            "The rated load current the output can switch.",
            "tuple of Range of kind CURRENT, may be empty",
        ),
    )
    short_circuit_protected: bool | None = field(
        default=None,
        metadata=meta(
            "Whether the output stage limits or trips on a short circuit of its load.",
            "bool or None",
        ),
    )


@dataclass(frozen=True)
class AnalogIo(Block):
    """An analog channel: a voltage or current span, resolution, wires, sensor type and accuracy.

    Every field is unfilled by default; the block holds no terminal and no connection.
    """

    span: Range | None = figure(
        Kind.VOLTAGE,
        Kind.CURRENT,
        about=meta(
            "The measuring range of the channel signal, in volts or in amperes.",
            "Range of kind VOLTAGE or CURRENT, or None",
        ),
    )
    bits: int | None = field(
        default=None,
        metadata=meta(
            "The resolution of the analog conversion, as the number of bits of the converter.",
            "int or None",
        ),
    )
    wires: int | None = field(
        default=None,
        metadata=meta(
            "The number of conductors the channel uses to connect its sensor or load.",
            "int or None",
        ),
    )
    rtd: RtdType | None = field(
        default=None,
        metadata=meta(
            "The type of resistance thermometer the channel measures.",
            "RtdType (PT100, PT1000, NI100) or None",
        ),
    )
    thermocouple: ThermocoupleType | None = field(
        default=None,
        metadata=meta(
            "The type of thermocouple the channel measures, named by its letter.",
            "ThermocoupleType (J, K, N, T, E) or None",
        ),
    )
    accuracy: Ranges = figure(
        Kind.RATIO,
        many=True,
        about=meta(
            "The measuring or output error of the channel, as a ratio to its span.",
            "tuple of Range of kind RATIO, may be empty",
        ),
    )


@dataclass(frozen=True)
class Channel(Block):
    """One channel: its signal, number, electrical block and the terminals it is wired on.

    A leaf like Device: terminals stored as given. A group's template has no number or terminals.
    """

    signal: Signal | None = field(
        default=None,
        metadata=meta(
            "The kind of signal the channel carries: input or output, digital or analog.",
            "Signal, by name, or None",
        ),
    )
    number: int | None = field(
        default=None,
        metadata=meta(
            "The position of the channel among the channels of its card.",
            "int or None; None on a group template",
        ),
    )
    electrical: DigitalInput | DigitalOutput | AnalogIo | Contact | None = field(
        default=None,
        metadata=meta(
            "The electrical characteristics: the input or output stage, or a contact.",
            "DigitalInput, DigitalOutput, AnalogIo, Contact or None",
        ),
    )
    terminals: tuple[Terminal, ...] = field(
        default=(),
        metadata=meta(
            "The connection points on which the channel is wired.",
            "tuple of Terminal; empty on a group template",
        ),
    )
    symbol: Symbol | None = field(
        default=None,
        metadata=meta(
            "The graphical symbol that represents the channel in a diagram.",
            "Symbol or None",
        ),
    )


@dataclass(frozen=True)
class ChannelGroup(Block):
    """Channels that share a template and a common: one per marking, numbered from `first`.

    `common` holds markings of the group's common terminals; every channel shares one `electrical`.
    """

    template: Channel | None = field(
        default=None,
        metadata=meta(
            "The channel whose characteristics every channel of the group repeats.",
            "Channel with no number and no terminals, or None",
        ),
    )
    markings: tuple[str, ...] = field(
        default=(),
        metadata=meta(
            "The markings of the signal terminals, one channel per marking, in channel order.",
            "tuple of str, may be empty",
        ),
    )
    common: tuple[str, ...] = field(
        default=(),
        metadata=meta(
            "The markings of the common terminals the channels of the group share.",
            "tuple of str, may be empty",
        ),
    )
    isolated: bool | None = field(
        default=None,
        metadata=meta(
            "Whether the group is galvanically isolated from the rest of the card.",
            "bool or None",
        ),
    )
    group_current: Range | None = figure(
        Kind.CURRENT,
        about=meta(
            "The highest total current the channels of the group may carry together.",
            "Range of kind CURRENT, or None",
        ),
    )
    connection: TerminationPoint | None = field(
        default=None,
        metadata=meta(
            "The termination technology, conductor range and torque of the group terminals.",
            "TerminationPoint or None",
        ),
    )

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
