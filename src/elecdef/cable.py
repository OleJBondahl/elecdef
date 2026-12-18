"""The Cable block with its Core and TypeCode: the cores and their terminals (proposed)."""

from dataclasses import dataclass, field
from typing import ClassVar

from elecdef._block import Block, figure
from elecdef._corecolour import CoreColour, core_colour
from elecdef._fields import check_fields
from elecdef._quantity import Kind, Quantity
from elecdef._range import Range, Ranges
from elecdef._sysbase import meta
from elecdef.conductor import ConductorProduct
from elecdef.terminals import Terminal, TerminalRole
from elecdef.vocab import Armour, Colour, CoreRole, Scheme, Screen, SheathMaterial

__all__ = ["Cable", "Core", "CoreColour", "TypeCode", "core_colour"]

_SCREEN_MARKING = "SH"


@dataclass(frozen=True)
class Core:
    """One core of a cable: its number, colour code, pair, role and own conductor."""

    number: int | None = field(
        default=None,
        metadata=meta("The number printed on the core to tell it from the others.", "int or None"),
    )
    colour: tuple[Colour, ...] = field(
        default=(),
        metadata=meta(
            "The colours of the core insulation in print order; green-yellow alone is protective.",
            "tuple of Colour, or empty",
        ),
    )
    pair: int | None = field(
        default=None,
        metadata=meta(
            "The number of the twisted pair or group of cores that this core belongs to.",
            "int or None",
        ),
    )
    role: CoreRole | None = field(
        default=None,
        metadata=meta(
            "What the core does in the circuit it carries, such as signal or protective earth.",
            "CoreRole, by name, or None",
        ),
    )
    conductor: ConductorProduct | None = field(
        default=None,
        metadata=meta(
            "The wire of this core, when it differs from the cable's common conductor.",
            "ConductorProduct or None",
        ),
    )

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type."""
        check_fields(self)

    @property
    def marking(self) -> str:
        """The core number as text, else the colour names joined, else empty."""
        if self.number is not None:
            return str(self.number)
        return "".join(c.name for c in self.colour)


@dataclass(frozen=True)
class TypeCode:
    """A cable type designation: the scheme family and the text as printed."""

    scheme: Scheme = field(
        metadata=meta(
            "The designation family whose rules the type text follows.", "Scheme, by name"
        )
    )
    text: str = field(
        metadata=meta(
            "The cable type designation exactly as printed on the cable.", "str, non-empty"
        )
    )

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type."""
        check_fields(self)


@dataclass(frozen=True)
class Cable(Block):
    """A cable: its conductor, cores, screen, sheath and ratings.

    Terminals are computed on read: one per core, plus SH (role SCREEN) when a screen is set.
    """

    needs: ClassVar[tuple[str, ...]] = ("cores",)

    conductor: ConductorProduct | None = field(
        default=None,
        metadata=meta(
            "The wire that every core has unless the core states its own.",
            "ConductorProduct or None",
        ),
    )
    cores: tuple[Core, ...] = field(
        default=(),
        metadata=meta(
            "The insulated conductors in the cable, each one a terminal of the cable.",
            "tuple of Core, in the order given",
        ),
    )
    screen: Screen | None = field(
        default=None,
        metadata=meta(
            "The construction of the screen around the cores; any but NONE adds an SH terminal.",
            "Screen, by name, or None",
        ),
    )
    armour: Armour | None = field(
        default=None,
        metadata=meta(
            "The mechanical protection layer applied over the cores, such as braid or wire.",
            "Armour, by name, or None",
        ),
    )
    outer_diameter: Quantity | None = figure(
        Kind.LENGTH,
        about=meta(
            "The diameter of the finished cable over its sheath.", "Quantity of kind LENGTH or None"
        ),
    )
    bend_radius_static: Range | None = figure(
        Kind.LENGTH,
        about=meta(
            "The smallest radius the fixed cable may be bent to once installed.",
            "Range of kind LENGTH or None",
        ),
    )
    bend_radius_moving: Range | None = figure(
        Kind.LENGTH,
        about=meta(
            "The smallest radius the cable may be bent to while it is in repeated movement.",
            "Range of kind LENGTH or None",
        ),
    )
    sheath_material: SheathMaterial | None = field(
        default=None,
        metadata=meta(
            "The material of the outer sheath of the cable.", "SheathMaterial, by name, or None"
        ),
    )
    sheath_colour: Colour | None = field(
        default=None,
        metadata=meta("The colour of the outer sheath of the cable.", "Colour, by name, or None"),
    )
    temperature: Ranges = figure(
        Kind.TEMPERATURE,
        many=True,
        about=meta(
            "The ambient temperature ranges in which the cable may be operated or handled.",
            "tuple of Range of kind TEMPERATURE, or empty",
        ),
    )
    halogen_free: bool | None = field(
        default=None,
        metadata=meta(
            "Whether the cable materials are free of halogens, so burning gives no halogen gas.",
            "bool or None",
        ),
    )
    flame_retardant: bool | None = field(
        default=None,
        metadata=meta("Whether the cable resists the spread of flame along it.", "bool or None"),
    )
    voltage_u0: Quantity | None = figure(
        Kind.VOLTAGE,
        about=meta(
            "The rated voltage between a core and earth or screen.",
            "Quantity of kind VOLTAGE or None",
        ),
    )
    voltage_u: Quantity | None = figure(
        Kind.VOLTAGE,
        about=meta(
            "The rated voltage between two cores of the cable.", "Quantity of kind VOLTAGE or None"
        ),
    )
    type_code: TypeCode | None = field(
        default=None,
        metadata=meta(
            "The type designation that the maker or a designation scheme gives the cable.",
            "TypeCode or None",
        ),
    )

    @property
    def terminals(self) -> tuple[Terminal, ...]:
        """One terminal per core, then SH when the screen is not NONE."""
        terminals = tuple(Terminal(core.marking, TerminalRole.SIGNAL) for core in self.cores)
        if self.screen is not None and self.screen is not Screen.NONE:
            terminals += (Terminal(_SCREEN_MARKING, TerminalRole.SCREEN),)
        return terminals

    @property
    def links(self) -> tuple[()]:
        """A cable joins no two terminals."""
        return ()
