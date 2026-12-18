"""The ConductorProduct block: the wire of a cable or of a terminal, as a datasheet states it."""

from dataclasses import dataclass, field
from typing import ClassVar

from elecdef._block import Block, figure
from elecdef._quantity import Kind, Quantity
from elecdef._sysbase import meta
from elecdef.vocab import Colour, ConductorClass, ConductorMaterial, Insulation

__all__ = ["ConductorProduct"]


@dataclass(frozen=True)
class ConductorProduct(Block):
    """One conductor: material, stranding class, cross-section, gauge, insulation and colour.

    It has no terminals; a product must fill the area.
    """

    needs: ClassVar[tuple[str, ...]] = ("area",)

    material: ConductorMaterial | None = field(
        default=None,
        metadata=meta("The metal the conductor is made of.", "ConductorMaterial, by name, or None"),
    )
    conductor_class: ConductorClass | None = field(
        default=None,
        metadata=meta(
            "The class of the conductor, which states how it is stranded and so how flexible.",
            "ConductorClass, by name, or None",
        ),
    )
    area: Quantity | None = figure(
        Kind.AREA,
        about=meta(
            "The nominal cross-sectional area of the conductor.", "Quantity of kind AREA or None"
        ),
    )
    gauge: Quantity | None = figure(
        Kind.GAUGE,
        about=meta(
            "The size of the conductor stated as a wire gauge number.",
            "Quantity of kind GAUGE or None",
        ),
    )
    insulation: Insulation | None = field(
        default=None,
        metadata=meta(
            "The material of the insulation around the conductor.", "Insulation, by name, or None"
        ),
    )
    max_temperature: Quantity | None = figure(
        Kind.TEMPERATURE,
        about=meta(
            "The highest conductor temperature allowed in continuous operation.",
            "Quantity of kind TEMPERATURE or None",
        ),
    )
    colour: tuple[Colour, ...] = field(
        default=(),
        metadata=meta("The colours of the insulation in print order.", "tuple of Colour, or empty"),
    )
    voltage_u0: Quantity | None = figure(
        Kind.VOLTAGE,
        about=meta(
            "The rated voltage between the conductor and earth.",
            "Quantity of kind VOLTAGE or None",
        ),
    )
    voltage_u: Quantity | None = figure(
        Kind.VOLTAGE,
        about=meta(
            "The rated voltage between this conductor and another conductor.",
            "Quantity of kind VOLTAGE or None",
        ),
    )
