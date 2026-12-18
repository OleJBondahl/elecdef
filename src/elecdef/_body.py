"""The Body block: the outer size, protection, temperature and mounting of a part."""

from dataclasses import dataclass, field

from elecdef._block import Block, figure
from elecdef._quantity import Kind, Quantity
from elecdef._range import Ranges
from elecdef._sysbase import meta
from elecdef.vocab import IpCode, Mounting

__all__ = ["Body"]


@dataclass(frozen=True)
class Body(Block):
    """The physical body of a part.

    Temperature rows tell operating (RATED) from storage (LIMITING) by their role.
    """

    width: Quantity | None = figure(
        Kind.LENGTH,
        about=meta(
            "The outer extent across the front of the part.", "Quantity of kind LENGTH, or None"
        ),
    )
    height: Quantity | None = figure(
        Kind.LENGTH,
        about=meta(
            "The outer extent from bottom to top of the part.", "Quantity of kind LENGTH, or None"
        ),
    )
    depth: Quantity | None = figure(
        Kind.LENGTH,
        about=meta(
            "The outer extent from front to back of the part.", "Quantity of kind LENGTH, or None"
        ),
    )
    ip: IpCode | None = field(
        default=None,
        metadata=meta(
            "The degree of protection the enclosure gives against solids and water.",
            "IpCode, by name, or None",
        ),
    )
    temperature: Ranges = figure(
        Kind.TEMPERATURE,
        many=True,
        about=meta(
            "The ambient temperature ranges: operating when RATED, storage when LIMITING.",
            "tuple of Range of kind TEMPERATURE",
        ),
    )
    mounting: Mounting | None = field(
        default=None,
        metadata=meta("How the part is fixed in place.", "Mounting, by name, or None"),
    )
