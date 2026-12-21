"""The TerminationPoint block: how a conductor or a terminal is attached."""

from dataclasses import dataclass, field

from elecdef._block import Block, figure
from elecdef._quantity import Kind, Quantity
from elecdef._range import Range, Ranges
from elecdef._sysbase import meta
from elecdef.vocab import ConductorMaterial, ScrewSize, Technology

__all__ = ["TerminationPoint"]


@dataclass(frozen=True)
class TerminationPoint(Block):
    """One connection point: its technology, conductor range, strip length and torque.

    Every field is unfilled by default, so a leaf states only its technology.
    """

    technology: Technology | None = field(
        default=None,
        metadata=meta(
            "The termination technology of the connection, such as screw or spring clamp.",
            "Technology or None",
        ),
    )
    conductor: Ranges = figure(
        Kind.AREA,
        many=True,
        about=meta(
            "The conductor cross-sections the connection accepts.", "tuple of Range of kind AREA"
        ),
    )
    conductor_awg: Ranges = figure(
        Kind.GAUGE,
        many=True,
        about=meta(
            "The conductor sizes the connection accepts, in wire gauge.",
            "tuple of Range of kind GAUGE",
        ),
    )
    conductors_per_clamp: int | None = field(
        default=None,
        metadata=meta("How many conductors one clamping point takes.", "int above 0 or None"),
    )
    clamping_units: int | None = field(
        default=None,
        metadata=meta(
            "The clamping units of this connection at its place; unfilled means one.",
            "int above 0 or None",
            "UNVERIFIED [clamping unit]",
        ),
    )
    strip_length: Quantity | None = figure(
        Kind.LENGTH,
        about=meta(
            "The length of insulation removed from the conductor end.",
            "Quantity of kind LENGTH, or None",
        ),
    )
    torque: Range | None = figure(
        Kind.TORQUE,
        about=meta("The tightening torque of the clamping screw.", "Range of kind TORQUE, or None"),
    )
    screw: ScrewSize | None = field(
        default=None,
        metadata=meta("The size of the clamping screw.", "ScrewSize or None"),
    )
    pitch: Quantity | None = figure(
        Kind.LENGTH,
        about=meta(
            "The distance between adjacent connection points.", "Quantity of kind LENGTH, or None"
        ),
    )
    material: ConductorMaterial | None = field(
        default=None,
        metadata=meta(
            "The conductor material the connection is made for.", "ConductorMaterial or None"
        ),
    )
