"""The colour text of a core, read into colours."""

from dataclasses import dataclass, field

from elecdef._fields import check_fields
from elecdef._sysbase import meta
from elecdef.vocab import Colour

_SCREEN = "SH"
_GNYE = Colour.GNYE.name
_BASE = {c.name: c for c in Colour if c is not Colour.GNYE}


@dataclass(frozen=True)
class CoreColour:
    """What a core colour text states: its colours, its core number, or that it is a screen.

    `protective` is true for green-yellow alone. A screen is not a core: the caller handles it.
    """

    colours: tuple[Colour, ...] = field(
        default=(),
        metadata=meta(
            "The insulation colours the code names, in the order the code gives them.",
            "tuple of Colour, or empty",
        ),
    )
    number: int | None = field(
        default=None,
        metadata=meta(
            "The core number that follows the colours in the code, when there is one.",
            "int, positive, or None",
        ),
    )
    screen: bool = field(
        default=False,
        metadata=meta("Whether the code names the screen of the cable and not a core.", "bool"),
    )
    protective: bool = field(
        init=False,
        metadata=meta(
            "Whether the colours are green-yellow alone, the colour of a protective conductor.",
            "bool, derived from colours",
        ),
    )

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type, then set `protective`: green-yellow alone."""
        check_fields(self)
        object.__setattr__(self, "protective", self.colours == (Colour.GNYE,))

    @property
    def name(self) -> str:
        """The printed colour name, `screen` for a screen; the core number is its own field."""
        return "screen" if self.screen else "-".join(c.gloss for c in self.colours)


def _number(rest: str) -> int | None:
    """A core number: digits with no sign and no leading zero, else None."""
    return int(rest) if rest.isascii() and rest.isdigit() and rest[0] != "0" else None


def _with_rest(first: Colour, rest: str) -> CoreColour | None:
    """A base colour followed by `rest`: a core number, a second base colour, or nothing."""
    if not rest:
        return CoreColour((first,))
    if (number := _number(rest)) is not None:
        return CoreColour((first,), number=number)
    second = _BASE.get(rest)
    return CoreColour((first, second)) if second is not None and second is not first else None


def _green_yellow(rest: str) -> CoreColour | None:
    """Green-yellow followed by `rest`: a core number or nothing."""
    if not rest:
        return CoreColour((Colour.GNYE,))
    number = _number(rest)
    return None if number is None else CoreColour((Colour.GNYE,), number=number)


def core_colour(text: str) -> CoreColour | None:
    """The colours of a core colour code (`BU`, `BKWH`, `GNYE`, `BK1`, `GNYE1`, `SH`), else None.

    A core number has no sign and no leading zero; two joined base codes differ.
    """
    if not isinstance(text, str):
        message = f"expected a str, not {type(text).__name__}"
        raise TypeError(message)
    if text == _SCREEN:
        return CoreColour(screen=True)
    if text.startswith(_GNYE):
        return _green_yellow(text[len(_GNYE) :])
    first = _BASE.get(text[:2])
    return None if first is None else _with_rest(first, text[2:])
