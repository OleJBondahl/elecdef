"""Data standard gates on the shape: D1, D2, D9, D10, D12, D14, D16, D17, D18, D24, D26, D27, D40.

Where today's code breaches a NOW rule, a strict table names the breach: a new one fails, and so
does an entry the code no longer breaches. Each table only falls; Appendix B lists the gaps.
"""

import dataclasses
import enum
from dataclasses import dataclass, field
from pathlib import Path

import family
import pytest
import shape
from shape import assert_breaches
from test_fields_e import UNDEFINED_STOCK

from elecdef import At

# D1: an init=False field outside equality, hash and repr.
D1_BREACHES = frozenset({"CoreColour.protective"})
# D10 and D26: a field type outside the D10 list (a frozenset, a bare Enum).
D10_BREACHES = frozenset({"At.items", "Contact.features"})
# D17: an enum `.value` read (G18, Appendix B).
D17_VALUE_READS = frozenset({"src/elecdef/_poles.py:_order", "src/elecdef/_range.py:_order"})
# D18: `raise ValueError` outside a parse function.
D18_RAISES = frozenset[str]()
# D32: an ANN401 noqa under src.
D32_NOQA = frozenset({"src/elecdef/_block.py:13"})
# D27: classes with a positional init field; only an identifying `key` or `segments` may be one.
D27_POSITIONAL = frozenset(
    {
        "AnalogIo",
        "At",
        "Body",
        "Cable",
        "Channel",
        "ChannelGroup",
        "CircuitBreaker",
        "Coil",
        "Computer",
        "ConductorProduct",
        "TerminationPoint",
        "Connector",
        "Contact",
        "ContactBlock",
        "ContactCircuit",
        "Contactor",
        "Core",
        "CoreColour",
        "Device",
        "DigitalInput",
        "DigitalOutput",
        "Fuse",
        "FuseHolder",
        "Issue",
        "Level",
        "Link",
        "OverloadRelay",
        "Pick",
        "Terminal",
        "PlcIoUnit",
        "Pole",
        "Port",
        "PowerSupply",
        "Product",
        "Quantity",
        "Range",
        "Rating",
        "Relay",
        "SupplyInput",
        "Symbol",
        "TerminalBlock",
        "TypeCode",
    }
)
# D9: every tuple field is ORDERED (its order is a fact) or SET (put in canonical order at build).
ORDERED, SET = "ORDERED", "SET"
D9_TABLE: dict[str, str] = {
    "AnalogIo.accuracy": SET,
    "At.items": SET,
    "Body.temperature": SET,
    "Cable.cores": ORDERED,
    "Cable.temperature": SET,
    "Channel.terminals": ORDERED,
    "ChannelGroup.common": SET,
    "ChannelGroup.markings": ORDERED,
    "CircuitBreaker.aux": ORDERED,
    "Coil.apparent_power": SET,
    "Coil.own_terminals": ORDERED,
    "Coil.power": SET,
    "Coil.voltage": SET,
    "Computer.ports": ORDERED,
    "ConductorProduct.colour": ORDERED,
    "TerminationPoint.conductor": SET,
    "TerminationPoint.conductor_awg": SET,
    "Contact.own_terminals": ORDERED,
    "Contact.switching": SET,
    "Contact.voltage": SET,
    "ContactBlock.contacts": ORDERED,
    "Contactor.aux": ORDERED,
    "Contactor.main": ORDERED,
    "Core.colour": ORDERED,
    "Container.interface": SET,
    "Key.segments": ORDERED,
    "Node.terminals": SET,
    "Supply.rails": SET,
    "Supply.terminals": SET,
    "SupplyRail.strips": SET,
    "System.aspects": SET,
    "System.conductors": SET,
    "System.nodes": SET,
    "System.occurrences": SET,
    "System.placements": SET,
    "System.supplies": SET,
    "CoreColour.colours": ORDERED,
    "Device.links": SET,
    "Device.terminals": ORDERED,
    "DigitalInput.current": SET,
    "DigitalInput.voltage": SET,
    "DigitalOutput.current": SET,
    "Fuse.breaking_capacity": SET,
    "Fuse.voltage": SET,
    "Link.markings": ORDERED,
    "OverloadRelay.aux": ORDERED,
    "Terminal.alternates": SET,
    "PlcIoUnit.groups": ORDERED,
    "Pole.terminals": ORDERED,
    "PowerSupply.efficiency": SET,
    "PowerSupply.markings": ORDERED,
    "PowerSupply.output_current": SET,
    "Rating.current": SET,
    "Rating.voltage": SET,
    "Relay.contacts": ORDERED,
    "SupplyInput.current": SET,
    "SupplyInput.terminals": ORDERED,
    "SupplyInput.voltage": SET,
    "TerminalBlock.levels": ORDERED,
    "TerminalBlock.sides": ORDERED,
}
# D9: SET fields that are canonicalised at construction today.
D9_CANONICAL = frozenset(
    {
        "At.items",
        "Container.interface",
        "Node.terminals",
        "Supply.rails",
        "Supply.terminals",
        "SupplyRail.strips",
        "System.aspects",
        "System.conductors",
        "System.nodes",
        "System.occurrences",
        "System.placements",
        "System.supplies",
        "Terminal.alternates",
    }
)
# D9: SET fields not put in canonical order at construction (G-row: canonical order).
D9_SET_BREACHES = frozenset(
    {
        "AnalogIo.accuracy",
        "Body.temperature",
        "Cable.temperature",
        "ChannelGroup.common",
        "Coil.apparent_power",
        "Coil.power",
        "Coil.voltage",
        "TerminationPoint.conductor",
        "TerminationPoint.conductor_awg",
        "Contact.switching",
        "Contact.voltage",
        "Device.links",
        "DigitalInput.current",
        "DigitalInput.voltage",
        "DigitalOutput.current",
        "Fuse.breaking_capacity",
        "Fuse.voltage",
        "PowerSupply.efficiency",
        "PowerSupply.output_current",
        "Rating.current",
        "Rating.voltage",
        "SupplyInput.current",
        "SupplyInput.voltage",
    }
)
# D40: a default other than None or (), with its reason.
D40_REASONS: dict[str, str] = {
    "Contact.features": "an empty frozenset today; becomes () when D10 replaces the frozenset",
    "CoreColour.screen": "False: the text is not a screen; becomes bool | None under D40",
    "OverloadRelay.phase_failure": "False: protection not claimed; becomes bool | None under D40",
    "PowerSupply.markings": "the two DC output markings; becomes () under D40",
    "Range.at": "the empty At: a Range with no stated conditions; becomes None under D40",
    "ContactBlock.numbered_from": "1: the first contact number; becomes int | None under D40",
    "Relay.latching": "False: not claimed; becomes bool | None under D40",
    "Relay.force_guided": "False: not claimed; becomes bool | None under D40",
    "Port.count": "1: one port; becomes int | None under D40",
    "Connector.shielded": "False: not claimed; becomes bool | None under D40",
    "Fuse.indicator": "False: not claimed; becomes bool | None under D40",
    "FuseHolder.disconnect": "False: not claimed; becomes bool | None under D40",
    "FuseHolder.indicator": "False: not claimed; becomes bool | None under D40",
    "Occurrence.installed": "True: built into the system; becomes bool | None under D40",
    "SupplyInput.terminals": "the plus and minus terminals of a DC input; becomes () under D40",
}


@dataclass(frozen=True)
class PlantedInitFalse:
    """A planted D1 breach: an init=False field inside equality."""

    derived: int = field(init=False, default=0)


@dataclass(frozen=True)
class PlantedIndex:
    """A lookup index is exempt from D10 (init=False); a dict that is an init field is not."""

    index: dict[str, int] = field(init=False, compare=False, hash=False, repr=False)
    wrong: dict[str, int] = field(default_factory=dict)


@dataclass(frozen=True)
class PlantedPositional:
    """A planted D27 breach: a positional field in a class with no key."""

    first: int
    second: int = 0


@dataclass(frozen=True)
class PlantedKeyed:
    """A planted D27 breach: the key and a second positional field."""

    key: int
    second: int = 0


@dataclass(frozen=True)
class PlantedKeyedAlone:
    """A keyed class whose identifying field alone is positional: allowed."""

    key: int
    rest: int = field(default=0, kw_only=True)


@dataclass(frozen=True)
class PlantedLeaf:
    """A planted D10 breach: a frozenset field."""

    members: frozenset[str] = field(default_factory=frozenset)


@dataclass(frozen=True)
class PlantedDefault:
    """A planted D40 breach: a default that guesses."""

    count: int = 7


class PlantedMember(enum.Enum):
    """A planted D2 breach: a member that means not stated."""

    UNKNOWN = 1


def _src(tmp_path: Path, text: str) -> Path:
    """A one-file source tree named like the library."""
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "elecdef"\n', encoding="utf-8")
    package = tmp_path / "src" / "elecdef"
    package.mkdir(parents=True, exist_ok=True)
    (package / "x.py").write_text(text, encoding="utf-8")
    return tmp_path


def test_d1_init_false_fields_stay_out_of_equality_hash_and_repr():
    assert_breaches(shape.init_false_breaches(), D1_BREACHES, "D1")


def test_d1_can_fail():
    assert shape.init_false_breaches([PlantedInitFalse]) == {"PlantedInitFalse.derived"}


def test_d2_no_enum_member_means_not_stated():
    assert not shape.banned_members()


def test_d2_can_fail():
    assert shape.banned_members([PlantedMember]) == {"PlantedMember.UNKNOWN"}


def test_d9_every_tuple_field_is_declared_ordered_or_set():
    assert set(D9_TABLE) == shape.tuple_fields(), "D9: the table and the tuple fields differ"
    assert set(D9_TABLE.values()) <= {ORDERED, SET}
    found = {key for key, kind in D9_TABLE.items() if kind == SET} - D9_CANONICAL
    assert_breaches(found, D9_SET_BREACHES, "D9")


def test_d9_can_fail_on_a_tuple_field_missing_from_the_table():
    assert "PlantedTuple.items" in shape.tuple_fields([PlantedTuple])
    assert "PlantedTuple.items" not in D9_TABLE


@dataclass(frozen=True)
class PlantedTuple:
    """A planted D9 breach: a tuple field the table does not declare."""

    items: tuple[int, ...] = ()


def test_d10_every_field_type_is_on_the_list():
    assert_breaches(shape.fields_with_leaf_breach(), D10_BREACHES, "D10")


def test_d10_can_fail():
    assert shape.fields_with_leaf_breach([PlantedLeaf]) == {"PlantedLeaf.members"}
    assert shape.fields_with_leaf_breach([PlantedIndex]) == {"PlantedIndex.wrong"}


def test_d12_no_class_writes_equality_or_hash():
    assert not shape.equality_definitions()


def test_d12_can_fail(tmp_path):
    text = "class A:\n    def __hash__(self):\n        return 1\n"
    assert shape.equality_definitions(_src(tmp_path, text)) == {"src/elecdef/x.py:A.__hash__"}


def test_d16_enum_branches_end_in_assert_never():
    assert not shape.branches_without_assert_never()


def test_d16_can_fail(tmp_path):
    match = "def f(m):\n    match m:\n        case 1:\n            return 1\n"
    match += "        case _:\n            return 2\n"
    assert shape.branches_without_assert_never(_src(tmp_path, match)) == {"src/elecdef/x.py:f"}
    chain = "def g(m):\n    if m is E.A:\n        return 1\n    elif m is E.B:\n        return 2\n"
    chain += "    else:\n        return 3\n"
    assert shape.branches_without_assert_never(_src(tmp_path, chain)) == {"src/elecdef/x.py:g"}


@pytest.mark.parametrize("cls", shape.enums_of_surface(), ids=lambda c: c.__name__)
def test_d17_an_enum_has_no_alias(cls):
    assert len(cls.__members__) == len(cls)


def test_d17_an_alias_is_found():
    class Aliased(enum.Enum):
        A = 1
        B = 1  # noqa: PIE796 - a planted alias

    assert len(Aliased.__members__) != len(Aliased)


def test_d17_no_enum_value_is_read():
    assert_breaches(shape.enum_value_reads(), D17_VALUE_READS, "D17")


def test_d17_can_fail(tmp_path):
    text = "def f(terminal):\n    return terminal.side.value\n"
    assert shape.enum_value_reads(_src(tmp_path, text)) == {"src/elecdef/x.py:f"}


def test_d18_value_error_is_raised_only_in_parse():
    assert_breaches(shape.value_error_raises(), D18_RAISES, "D18")


def test_d18_can_fail(tmp_path):
    text = "def read(t):\n    raise ValueError(t)\ndef parse(t):\n    raise ValueError(t)\n"
    assert shape.value_error_raises(_src(tmp_path, text)) == {"src/elecdef/x.py:read"}


def test_d26_bases_are_block_vocab_enum_or_type_error():
    allowed = {"Block", "Vocab", "Enum", "TypeError", "object"}
    bad = [c.__name__ for c in shape.surface().values() if c.__mro__[1].__name__ not in allowed]
    assert not bad, f"D26: a surface class has a foreign base: {bad}"


def test_d26_can_fail():
    assert PlantedLeaf.__mro__[1].__name__ not in {"Block", "Vocab", "Enum", "TypeError"}


def test_d27_no_positional_field_without_a_key():
    assert_breaches(shape.positional_classes(), D27_POSITIONAL, "D27")


def test_d27_can_fail():
    assert shape.positional_classes([PlantedPositional]) == {"PlantedPositional"}
    assert shape.positional_classes([PlantedKeyed]) == {"PlantedKeyed"}
    assert shape.positional_classes([PlantedKeyedAlone]) == set()


def test_d32_no_ann401_noqa():
    assert_breaches(shape.noqa_in_src("ANN401"), D32_NOQA, "D32")


def test_d32_can_fail(tmp_path):
    text = "def f(x):  # noqa: ANN401 - reason\n    return x\n"
    assert shape.noqa_in_src("ANN401", _src(tmp_path, text)) == {"src/elecdef/x.py:1"}


def test_d40_a_default_means_not_stated():
    found = shape.listed_defaults()
    assert found == set(D40_REASONS), f"D40: unlisted or stale: {found ^ set(D40_REASONS)}"
    assert all(D40_REASONS.values()), "D40: every listed default carries its reason"


def test_d40_can_fail():
    assert shape.listed_defaults([PlantedDefault]) == {"PlantedDefault.count"}


MALFORMED = sorted((family.ROOT / "tests" / "fixtures" / "malformed").glob("*.py"))
# D14: `raise TypeError` lines under src that no malformed fixture reaches (a ceiling that falls).
D14_UNCOVERED = 26


def test_d14_every_type_error_line_has_a_malformed_fixture():
    got = len(shape.uncovered_type_errors(MALFORMED))
    assert got == D14_UNCOVERED, f"D14: {got} raise lines uncovered; the ceiling is {D14_UNCOVERED}"


def test_d14_can_fail(tmp_path):
    fixture = tmp_path / "f.py"
    fixture.write_text("def build():\n    return None\n", encoding="utf-8")
    assert len(shape.uncovered_type_errors([fixture])) == len(shape.type_error_sites())


# D26: `At` takes any enum today, so a foreign enum is accepted. True falls to False when `At`
# takes the library's own enums only and the refusal becomes a malformed fixture.
D26_FOREIGN_ENUM_ACCEPTED = True


class ForeignEnum(enum.Enum):
    """An enum of another home."""

    X = enum.auto()


def test_d26_a_foreign_enum_in_at():
    try:
        At(ForeignEnum.X)
    except TypeError:
        accepted = False
    else:
        accepted = True
    assert accepted is D26_FOREIGN_ENUM_ACCEPTED


# D24: a field is defined when its `field(metadata=...)` carries a `definition`; the ceiling on
# fields without one is `UNDEFINED_STOCK`, which only falls.
def undefined_fields(classes: list[shape.Dataclass] | None = None) -> int:
    """How many dataclass fields carry no `definition` in their metadata."""
    return sum(
        "definition" not in item.metadata
        for cls in classes or shape.dataclasses_of_surface()
        for item in dataclasses.fields(cls)
    )


def test_d24_the_count_of_undefined_fields_only_falls():
    got = undefined_fields()
    assert got == UNDEFINED_STOCK, f"D24: {got} undefined fields; the ceiling is {UNDEFINED_STOCK}"


def test_d24_can_fail():
    assert undefined_fields([PlantedDefault]) == 1
