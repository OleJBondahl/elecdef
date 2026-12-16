"""The Connection block: how a conductor or a terminal is attached."""

from dataclasses import dataclass, field

from elecdef._block import Block, figure
from elecdef._quantity import Kind, Quantity
from elecdef._range import Range, Ranges
from elecdef._sysbase import meta
from elecdef.vocab import ConductorMaterial, ScrewSize, Technology

__all__ = ["Connection"]


@dataclass(frozen=True)
class Connection(Block):
    """One connection point: its technology, conductor range, strip length and torque.

    Every field is unfilled by default, so a leaf states only its technology.
    """

    technology: Technology | None = None
    conductor: Ranges = figure(Kind.AREA, many=True)
    conductor_awg: Ranges = figure(Kind.GAUGE, many=True)
    conductors_per_clamp: int | None = None
    clamping_units: int | None = field(
        default=None,
        metadata=meta(
            "The clamping units of this connection at its place; unfilled means one.",
            "int above 0 or None",
            "UNVERIFIED [clamping unit]",
        ),
    )
    strip_length: Quantity | None = figure(Kind.LENGTH)
    torque: Range | None = figure(Kind.TORQUE)
    screw: ScrewSize | None = None
    pitch: Quantity | None = figure(Kind.LENGTH)
    material: ConductorMaterial | None = None
