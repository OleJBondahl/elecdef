"""E-side gate for ConductorProduct, Cable, Core and TypeCode (proposed cable terminal rows)."""

import dataclasses
from dataclasses import replace

import pytest

from elecdef import Unit as U  # noqa: N817 - the brief names the alias U
from elecdef.cable import Cable, Core, CoreColour, TypeCode, core_colour
from elecdef.conductor import ConductorProduct
from elecdef.tables import CORE_COLOURS
from elecdef.terminals import TerminalRole
from elecdef.vocab import Colour, CoreRole, Scheme, Screen


def test_conductor_defaults_are_unfilled() -> None:
    """A bare ConductorProduct holds nothing and needs the area."""
    c = ConductorProduct()
    assert c.area is None
    assert c.colour == ()
    assert ConductorProduct.needs == ("area",)


def test_conductor_takes_area_in_mm2() -> None:
    """An AREA quantity is held as given."""
    assert ConductorProduct(area=U.MM2("1.5"), colour=(Colour.BN,)).area == U.MM2("1.5")


def test_conductor_refuses_a_length_for_area() -> None:
    """A LENGTH quantity for area raises TypeError."""
    with pytest.raises(TypeError):
        ConductorProduct(area=U.M(2))


def test_conductor_is_frozen() -> None:
    """A ConductorProduct cannot be changed after construction."""
    with pytest.raises(dataclasses.FrozenInstanceError):
        ConductorProduct().area = U.MM2(1)  # ty: ignore[invalid-assignment] - frozen on purpose


# Cable and Core terminals are proposed rows (spec section 2 "Proposed"): no source proves them.
def test_core_is_built_and_checked() -> None:
    """A Core holds its fields and refuses a str number and a non-int pair."""
    core = Core(number=3, colour=(Colour.BN,), pair=1, role=CoreRole.CORE)
    assert (core.number, core.colour, core.pair, core.conductor) == (3, (Colour.BN,), 1, None)
    with pytest.raises(TypeError):
        Core(number="1")  # ty: ignore[invalid-argument-type] - a str number is refused on purpose
    with pytest.raises(TypeError):
        Core(pair="1")  # ty: ignore[invalid-argument-type] - a str pair is refused on purpose
    with pytest.raises(TypeError):
        Core(colour=("BN",))  # ty: ignore[invalid-argument-type] - a str colour is refused on purpose


def test_type_code_is_built_and_checked() -> None:
    """A TypeCode holds a Scheme and a str; a str scheme or a non-str text raises."""
    assert TypeCode(Scheme.HARMONISED, "H05VV-F").text == "H05VV-F"
    with pytest.raises(TypeError):
        TypeCode("VDE", "x")  # ty: ignore[invalid-argument-type] - a str scheme is refused on purpose
    with pytest.raises(TypeError):
        TypeCode(Scheme.VDE, 5)  # ty: ignore[invalid-argument-type] - an int text is refused on purpose


def test_core_terminals_by_number() -> None:
    """The marking of a numbered core is its number as text."""
    cable = Cable(cores=tuple(Core(number=i) for i in (1, 2, 3)))
    assert [(p.marking, p.role) for p in cable.terminals] == [
        (str(i), TerminalRole.SIGNAL) for i in (1, 2, 3)
    ]
    assert cable.links == ()


def test_core_terminals_by_colour() -> None:
    """Without a number the marking is the colour names joined."""
    cable = Cable(cores=(Core(colour=(Colour.BN,)), Core(colour=(Colour.GY, Colour.PK))))
    assert [p.marking for p in cable.terminals] == ["BN", "GYPK"]


@pytest.mark.parametrize(
    ("screen", "has_sh"),
    [
        (Screen.FOIL, True),
        (Screen.BRAID, True),
        (Screen.FOIL_BRAID, True),
        (Screen.NONE, False),
        (None, False),
    ],
)
def test_sh_terminal_follows_the_screen(screen: Screen | None, *, has_sh: bool) -> None:
    """SH is present for a real screen, last, with the role SCREEN; absent for NONE or unset."""
    terminals = Cable(cores=(Core(number=1),), screen=screen).terminals
    assert [p.marking for p in terminals] == (["1", "SH"] if has_sh else ["1"])
    if has_sh:
        assert terminals[-1].role is TerminalRole.SCREEN


def test_terminals_is_not_a_dataclass_field() -> None:
    """E10: terminals and links are properties, never stored (the probe target)."""
    names = {f.name for f in dataclasses.fields(Cable)}
    assert "terminals" not in names
    assert "links" not in names
    assert Cable(cores=(Core(number=1),)).terminals == Cable(cores=(Core(number=1),)).terminals


def test_replace_never_leaves_a_stale_terminal() -> None:
    """Terminals are computed on read, so replace on cores or screen moves them."""
    cable = Cable(cores=(Core(number=1),))
    assert len(replace(cable, screen=Screen.FOIL).terminals) == 2
    assert len(replace(cable, cores=(Core(number=1), Core(number=2))).terminals) == 2


# fmt: off
_MARKINGS_44 = (
    "WH", "BN", "GN", "YE", "GY", "PK", "BU", "RD", "BK", "VT",
    "GYPK", "RDBU", "WHGN", "BNGN", "WHYE", "YEBN", "WHGY", "GYBN", "WHPK", "PKBN",
    "WHBU", "BNBU", "WHRD", "BNRD", "WHBK", "BNBK", "GYGN", "YEGY", "PKGN", "YEPK",
    "GNBU", "YEBU", "GNRD", "YERD", "GNBK", "YEBK", "GYBU", "PKBU", "GYRD", "PKRD",
    "GYBK", "PKBK", "BUBK", "RDBK",
)
# fmt: on


def test_44_colour_table_gives_the_44_markings() -> None:
    """A 44-core Cable built from CORE_COLOURS terminals, 44 markings of SPEC R15, written out."""
    assert len(_MARKINGS_44) == 44
    cable = Cable(cores=tuple(Core(colour=c) for c in CORE_COLOURS), screen=Screen.FOIL)
    assert [p.marking for p in cable.terminals] == [*_MARKINGS_44, "SH"]


@pytest.mark.parametrize(
    ("text", "colours", "number", "name"),
    [
        ("BU", (Colour.BU,), None, "blue"),
        ("GNYE", (Colour.GNYE,), None, "green-yellow"),
        ("GNYE1", (Colour.GNYE,), 1, "green-yellow"),
        ("BKWH", (Colour.BK, Colour.WH), None, "black-white"),
        ("BK1", (Colour.BK,), 1, "black"),
        ("GY12", (Colour.GY,), 12, "grey"),
    ],
)
def test_core_colour_reads_a_colour_code(text, colours, number, name) -> None:
    """A base code, a two-colour code and a numbered core give their colours, number and name."""
    got = core_colour(text)
    assert got is not None
    assert got == CoreColour(colours, number)
    assert got.name == name
    assert not got.screen


def test_core_colour_reads_the_screen_and_refuses_the_rest() -> None:
    """`SH` alone is the screen; anything else that is no code, as the empty text, is None."""
    assert core_colour("SH") == CoreColour(screen=True)
    assert CoreColour(screen=True).name == "screen"
    bad = [
        "",
        "bu",
        "XX",
        "BK0",
        "BK01",
        "BK-1",
        "BKBK",
        "SHBK",
        "BKSH",
        "SH1",
        "BKWHBU",
        "BK1 ",
    ]
    assert [core_colour(t) for t in bad] == [None] * len(bad)


@pytest.mark.parametrize(
    ("text", "protective"),
    [
        ("GNYE", True),
        ("GNYE1", True),
        ("GN", False),
        ("GNBU", False),
        ("BK1", False),
        ("SH", False),
    ],
)
def test_only_green_yellow_is_protective(text: str, protective: bool) -> None:  # noqa: FBT001 - a parametrised flag
    """`protective` is true for green-yellow alone; a screen is not a core and is not protective."""
    got = core_colour(text)
    assert got is not None
    assert got.protective is protective
    assert CoreColour((Colour.GNYE,)).protective
    assert not CoreColour((Colour.GN, Colour.YE)).protective


def test_core_colour_name_leaves_the_number_to_its_own_field() -> None:
    """`BK` and `BK1` print one name; the number is `number`, and green-yellow reads as BK does."""
    plain, numbered, green = core_colour("BK"), core_colour("BK1"), core_colour("GNYE1")
    assert plain is not None
    assert numbered is not None
    assert green is not None
    assert plain.name == numbered.name == "black"
    assert green.name == "green-yellow"
    assert green.number == 1
    assert core_colour("GNYE0") is None
    assert core_colour("GNYEBK") is None
