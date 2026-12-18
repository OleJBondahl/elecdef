"""The Rating block: the electrical limits of a part as a whole."""

from dataclasses import dataclass, field

from elecdef._block import Block, figure
from elecdef._quantity import Kind
from elecdef._range import Range, Ranges
from elecdef._sysbase import meta
from elecdef.vocab import OvervoltageCategory, PollutionDegree

__all__ = ["Rating"]


@dataclass(frozen=True)
class Rating(Block):
    """A part's ratings: voltages, currents, thermal current, power loss, frequency, clearances.

    Every field is unfilled by default.
    """

    voltage: Ranges = figure(
        Kind.VOLTAGE,
        many=True,
        about=meta(
            "The rated operational voltage, one row per set of conditions.",
            "tuple of Range of kind VOLTAGE",
        ),
    )
    insulation_voltage: Range | None = figure(
        Kind.VOLTAGE,
        about=meta(
            "The voltage the insulation is dimensioned for.", "Range of kind VOLTAGE, or None"
        ),
    )
    impulse_voltage: Range | None = figure(
        Kind.VOLTAGE,
        about=meta(
            "The peak transient voltage the insulation withstands.",
            "Range of kind VOLTAGE, or None",
        ),
    )
    thermal_current: Range | None = figure(
        Kind.CURRENT,
        about=meta(
            "The current the part carries without exceeding its temperature limit.",
            "Range of kind CURRENT, or None",
        ),
    )
    frequency: Range | None = figure(
        Kind.FREQUENCY,
        about=meta(
            "The supply frequency the part is rated for.", "Range of kind FREQUENCY, or None"
        ),
    )
    overvoltage_category: OvervoltageCategory | None = field(
        default=None,
        metadata=meta(
            "The class of transient overvoltage the part is designed to withstand.",
            "OvervoltageCategory, by name, or None",
        ),
    )
    pollution_degree: PollutionDegree | None = field(
        default=None,
        metadata=meta(
            "The degree of conductive or humid pollution the insulation is designed for.",
            "PollutionDegree, by name, or None",
        ),
    )
    current: Ranges = figure(
        Kind.CURRENT,
        many=True,
        about=meta(
            "The rated operational current, one row per set of conditions.",
            "tuple of Range of kind CURRENT",
        ),
    )
    power_loss: Range | None = figure(
        Kind.POWER,
        about=meta("The power the part dissipates as heat.", "Range of kind POWER, or None"),
    )
