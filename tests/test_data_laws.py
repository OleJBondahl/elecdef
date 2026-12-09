"""The data-standard laws (D11, D12, D18, D19, D34, D35, D37) over a generator per surface class.

Each strict table lists the breaches that exist today; a new breach and a stale entry both fail.
"""

import copy
import dataclasses
import functools
import inspect
import pickle
import types
import typing
from collections.abc import Callable, Mapping, Sequence
from decimal import Decimal
from typing import Any

import pytest
from generators import GENERATORS, auto, fields, quantity_of, range_of
from hypothesis import given, settings
from hypothesis import strategies as st
from shape import assert_breaches, dataclasses_of_surface, hints

from elecdef import At, Quantity, Unit, check, pick
from elecdef._quantity import Kind
from elecdef.cable import core_colour
from elecdef.pins import Link, Marking, Pin, contact_pins, pair_poles, pin_side, poles, throws
from elecdef.vocab import ConductorMark, ContactForm

CLASSES = dataclasses_of_surface()
_ALLOWED = (TypeError, ValueError)
_UNION = (typing.Union, types.UnionType)

# Appendix B gap: D11, each entry is a field that accepts a wrong type.
BREACHES_D11: frozenset[str] = frozenset(
    {
        "AnalogIo.bits",
        "AnalogIo.rtd",
        "AnalogIo.thermocouple",
        "AnalogIo.wires",
        "Body.ip",
        "Body.mounting",
        "Cable.armour",
        "Cable.conductor",
        "Cable.cores",
        "Cable.flame_retardant",
        "Cable.halogen_free",
        "Cable.screen",
        "Cable.sheath_colour",
        "Cable.sheath_material",
        "Cable.type_code",
        "Channel.number",
        "Channel.signal",
        "Channel.symbol",
        "ChannelGroup.connection",
        "ChannelGroup.isolated",
        "CircuitBreaker.aux",
        "CircuitBreaker.body",
        "CircuitBreaker.connection",
        "CircuitBreaker.curve",
        "CircuitBreaker.rating",
        "CircuitBreaker.symbol",
        "Coil.connection",
        "Coil.kind",
        "Coil.own_pins",
        "Coil.suppression",
        "Coil.symbol",
        "Computer.body",
        "Computer.ports",
        "Computer.supply",
        "Conductor.colour",
        "Conductor.conductor_class",
        "Conductor.insulation",
        "Conductor.material",
        "Connection.conductors_per_clamp",
        "Connection.material",
        "Connection.screw",
        "Connection.technology",
        "Connector.body",
        "Connector.coding",
        "Connector.connection",
        "Connector.family",
        "Connector.gender",
        "Connector.locking",
        "Connector.rating",
        "Connector.symbol",
        "Contact.connection",
        "Contact.electrical_life",
        "Contact.features",
        "Contact.form",
        "Contact.material",
        "Contact.mechanical_life",
        "Contact.own_pins",
        "Contact.scheme",
        "Contact.symbol",
        "ContactBlock.actuator",
        "ContactBlock.body",
        "ContactBlock.contacts",
        "ContactBlock.numbered_from",
        "ContactBlock.symbol",
        "ContactCircuit.closed_at_rest",
        "ContactCircuit.common",
        "ContactCircuit.throw",
        "Contactor.aux",
        "Contactor.body",
        "Contactor.coil",
        "Contactor.main",
        "Contactor.rating",
        "Core.conductor",
        "Core.role",
        "CoreColour.colours",
        "CoreColour.number",
        "CoreColour.screen",
        "Device.body",
        "Device.connection",
        "Device.rating",
        "Device.symbol",
        "DigitalInput.input_type",
        "DigitalInput.polarity",
        "DigitalOutput.kind",
        "DigitalOutput.polarity",
        "DigitalOutput.short_circuit_protected",
        "Fuse.connection",
        "Fuse.fuse_class",
        "Fuse.indicator",
        "Fuse.speed",
        "Fuse.symbol",
        "Fuse.system",
        "FuseHolder.body",
        "FuseHolder.connection",
        "FuseHolder.disconnect",
        "FuseHolder.indicator",
        "FuseHolder.rating",
        "FuseHolder.symbol",
        "FuseHolder.system",
        "Issue.code",
        "Issue.message",
        "Issue.subject",
        "Level.kind",
        "Level.potential",
        "Link.closed_at_rest",
        "Link.kind",
        "Overload.aux",
        "Overload.body",
        "Overload.connection",
        "Overload.phase_failure",
        "Overload.reset",
        "Overload.symbol",
        "Overload.trip_class",
        "Pick.issue",
        "Pin.alternates",
        "Pin.marking",
        "Pin.role",
        "Pin.side",
        "PlcCard.body",
        "PlcCard.bus",
        "PlcCard.form",
        "PlcCard.pl",
        "PlcCard.role",
        "PlcCard.sil",
        "PlcCard.supply",
        "Pole.line",
        "Pole.pins",
        "Port.connector",
        "Port.kind",
        "PowerSupply.body",
        "PowerSupply.circuit_class",
        "PowerSupply.connection",
        "PowerSupply.input",
        "PowerSupply.isolated",
        "PowerSupply.kind",
        "PowerSupply.ok_contact",
        "PowerSupply.overload",
        "PowerSupply.redundant",
        "PowerSupply.symbol",
        "Rating.overvoltage_category",
        "Rating.pollution_degree",
        "Relay.body",
        "Relay.coil",
        "Relay.contacts",
        "Relay.force_guided",
        "Relay.kind",
        "Relay.latching",
        "Relay.timer_function",
        "SupplyInput.connection",
        "SupplyInput.pins",
        "TerminalBlock.body",
        "TerminalBlock.kind",
        "TerminalBlock.levels",
        "TerminalBlock.rail",
        "TerminalBlock.rating",
        "TerminalBlock.sides",
        "TerminalBlock.symbol",
    }
)
# Appendix B gap: D18, a parse function returns None or takes a non-str.
BREACHES_D18: frozenset[str] = frozenset(
    {
        "ConductorMark.of",
        "core_colour",
        "pin_side",
    }
)
# Appendix B gap: D19, a surface function raises beyond TypeError and ValueError.
BREACHES_D19: frozenset[str] = frozenset()
# Appendix B gap: D34, a dataclass without slots=True (Block without __slots__).
BREACHES_D34: frozenset[str] = frozenset(
    {
        "AnalogIo",
        "At",
        "Block",
        "Body",
        "Cable",
        "Channel",
        "ChannelGroup",
        "CircuitBreaker",
        "Coil",
        "Computer",
        "Conductor",
        "Connection",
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
        "Overload",
        "Pick",
        "Pin",
        "PlcCard",
        "Pole",
        "Port",
        "PowerSupply",
        "Product",
        "Rating",
        "Relay",
        "SupplyInput",
        "Symbol",
        "TerminalBlock",
        "TypeCode",
    }
)
# Appendix B gap: D37, a text field not normalised to NFC at construction.
BREACHES_D37: frozenset[str] = frozenset(
    {
        "ChannelGroup.common",
        "ChannelGroup.markings",
        "Issue.message",
        "Issue.subject",
        "Level.marking",
        "Link.markings",
        "Pin.alternates",
        "Pin.marking",
        "PowerSupply.markings",
        "Product.manufacturer",
        "Product.mpn",
        "Product.name",
        "Symbol.key",
        "TypeCode.text",
    }
)

_COMPOSED = chr(0xE9)
_DECOMPOSED = "e" + chr(0x301)
_WRONG = (object(), "x", 1, True, 1.5, [], (), frozenset(), None, ("x",), (object(),), (1,))


def _fits(value: Any, hint: Any) -> bool:
    """True when `value` is of the annotated type (a bool is not an int)."""
    origin, args = typing.get_origin(hint), typing.get_args(hint)
    if origin in _UNION:
        return any(_fits(value, arm) for arm in args)
    if hint is type(None):
        return value is None
    if origin in (tuple, frozenset):
        return isinstance(value, origin) and all(_fits(item, args[0]) for item in value)
    if hint is int:
        return isinstance(value, int) and not isinstance(value, bool)
    return isinstance(value, hint)


@functools.cache
def _base(cls: type) -> object:
    """A valid value of a class: the first example of its generator."""
    seen: list[object] = []

    @settings(max_examples=1, database=None)
    @given(GENERATORS[cls] if cls in GENERATORS else auto(cls))
    def first(value: object) -> None:
        seen.append(value)

    first()
    return seen[0]


def _kwargs(cls: type, value: object) -> dict[str, object]:
    return {f.name: getattr(value, f.name) for f in fields(cls) if f.init}


def _build(cls: type, kwargs: dict[str, Any]) -> object:
    """Build with keywords; an At takes its conditions as arguments."""
    return At(*kwargs["items"]) if cls is At else cls(**kwargs)


def _items(cls: type) -> list[tuple[str, object]]:
    """The init fields of a class with their annotations."""
    return [(f.name, hints(cls, f.name)) for f in fields(cls) if f.init]


def _refused(cls: type, name: str, wrong: object) -> bool:
    kwargs = _kwargs(cls, _base(cls)) | {name: (wrong,) if cls is At else wrong}
    try:
        _build(cls, kwargs)
    except TypeError:
        return True
    except Exception:  # noqa: BLE001 - any other exception is the breach this gate records
        return False
    return False


def found_d11(classes: Sequence[type]) -> set[str]:
    """Class.field for each field that takes some wrong-typed value without a TypeError."""
    return {
        f"{cls.__name__}.{name}"
        for cls in classes
        for name, hint in _items(cls)
        for wrong in _WRONG
        if not _fits(wrong, hint) and not _refused(cls, name, wrong)
    }


def _guard(found: set[str], label: str, call: Callable[[], object]) -> object:
    """Run `call`; an exception outside the failure kinds records `label`."""
    try:
        return call()
    except _ALLOWED:
        return None
    except Exception:  # noqa: BLE001 - any other exception is the breach this gate records
        found.add(label)
        return None


def _parse_breach(parse: Callable[[str], object], text: str) -> bool:
    try:
        return parse(text) is None
    except ValueError:
        return False


def _refuses_non_str(parse: Callable[[Any], object]) -> bool:
    for wrong in (object(), 1, None, b"x", True):
        try:
            parse(wrong)
        except TypeError:
            continue
        except Exception:  # noqa: BLE001 - any other exception is the breach this gate records
            return False
        return False
    return True


PARSERS: dict[str, Callable[[str], object]] = {
    "Quantity.parse": Quantity.parse,
    "core_colour": core_colour,
    "ConductorMark.of": ConductorMark.of,
    "pin_side": pin_side,
}


def found_d18(parsers: Mapping[str, Callable[[str], object]], texts: list[str]) -> set[str]:
    """The parse functions that return None for some text or accept a non-str."""
    found = {n for n, p in parsers.items() for t in texts if _parse_breach(p, t)}
    return found | {n for n, p in parsers.items() if not _refuses_non_str(p)}


def found_d34(classes: Sequence[type]) -> set[str]:
    """The classes whose instances have a `__dict__`."""
    return {cls.__name__ for cls in classes if cls.__dictoffset__ != 0}


def _text_fields(cls: type) -> list[tuple[str, bool]]:
    """The init fields that hold text, flagged True for a tuple of text."""
    found = []
    for name, hint in _items(cls):
        arms = typing.get_args(hint) if typing.get_origin(hint) in _UNION else (hint,)
        if str in arms:
            found.append((name, False))
        elif tuple[str, ...] in arms:
            found.append((name, True))
    return found


def _nfc_differs(cls: type, name: str, *, many: bool) -> bool:
    texts = []
    for text in (_DECOMPOSED, _COMPOSED):
        kwargs = _kwargs(cls, _base(cls)) | {name: (text, text) if many else text}
        texts.append(_build(cls, kwargs))
    return texts[0] != texts[1]


def found_d37(classes: Sequence[type]) -> set[str]:
    """Class.field for each text field that keeps a decomposed text apart from the composed one."""
    return {
        f"{cls.__name__}.{name}"
        for cls in classes
        for name, many in _text_fields(cls)
        if _nfc_differs(cls, name, many=many)
    }


def _for_all(cls: type, law: Callable[[object], None]) -> None:
    given(GENERATORS[cls])(law)()


def _missing(classes: Sequence[type], generators: Mapping[type, object]) -> list[type]:
    return [cls for cls in classes if cls not in generators]


def _hashable(value: object) -> bool:
    try:
        return isinstance(hash(value), int)
    except TypeError:
        return False


def _zero_arg(value: object) -> list[tuple[str, Callable[[], object]]]:
    """The public properties and zero-argument methods of a value as labelled calls."""
    calls = []
    for name in dir(type(value)):
        if name.startswith("_"):
            continue
        label = f"{type(value).__name__}.{name}"
        attr = getattr(value, name, None)
        if callable(attr) and not inspect.signature(attr).parameters:
            calls.append((label, attr))
        elif not callable(attr):
            calls.append((label, functools.partial(getattr, value, name)))
    return calls


# D35 -------------------------------------------------------------------------------------------


def test_d35_every_surface_dataclass_has_a_generator() -> None:
    """A surface dataclass with no registered generator fails."""
    assert _missing(CLASSES, GENERATORS) == []


def test_d35_gate_catches_a_class_without_generator() -> None:
    """Can fail: a planted class with no generator is reported."""

    @dataclasses.dataclass
    class Planted:
        x: int

    assert _missing([*CLASSES, Planted], GENERATORS) == [Planted]


@pytest.mark.parametrize("cls", CLASSES, ids=lambda c: c.__name__)
def test_d35_generator_yields_its_class_and_copies_equal(cls: type) -> None:
    """Pickle and deepcopy return an equal value within one version."""

    def law(value: object) -> None:
        assert type(value) is cls
        assert pickle.loads(pickle.dumps(value)) == value  # noqa: S301 - our own round trip
        assert copy.deepcopy(value) == value

    _for_all(cls, law)


# D12 -------------------------------------------------------------------------------------------


@pytest.mark.parametrize("cls", CLASSES, ids=lambda c: c.__name__)
def test_d12_equal_values_hash_equal(cls: type) -> None:
    """Every value is hashable, and a copy and a rebuild hash as the value does."""

    def law(value: object) -> None:
        twin = _build(cls, _kwargs(cls, value))
        assert _hashable(value)
        assert twin == value
        assert hash(twin) == hash(value) == hash(copy.deepcopy(value))

    _for_all(cls, law)


def test_d12_decimal_compares_by_value() -> None:
    """24 equals 24.0 and -0 equals 0 inside a Quantity, with equal hashes."""
    for left, right in ((Decimal(24), Decimal("24.0")), (Decimal("-0"), Decimal(0))):
        one, two = Quantity(left, Unit.V), Quantity(right, Unit.V)
        assert one == two
        assert hash(one) == hash(two)


def test_d12_gate_catches_an_unhashable_value() -> None:
    """Can fail: a mutable dataclass is not hashable."""

    @dataclasses.dataclass
    class Mutable:
        x: int

    assert _hashable(Mutable(1)) is False
    assert _hashable(Quantity(Decimal(1), Unit.V)) is True


# D11 -------------------------------------------------------------------------------------------


def test_d11_wrong_types_are_refused() -> None:
    """Every field refuses a wrong-typed value with a TypeError, apart from the table."""
    assert_breaches(found_d11(CLASSES), BREACHES_D11, "D11")


def test_d11_gate_catches_a_loose_class() -> None:
    """Can fail: a class that checks nothing, and a planted entry that is not found."""

    @dataclasses.dataclass(frozen=True)
    class Loose:
        x: int

    assert found_d11([Loose]) == {"Loose.x"}
    with pytest.raises(AssertionError, match="new breaches"):
        assert_breaches({"Loose.x"}, frozenset(), "D11")
    with pytest.raises(AssertionError, match="stale table entries"):
        assert_breaches(set(), frozenset({"Gone.x"}), "D11")


# D18 -------------------------------------------------------------------------------------------


def test_d18_parse_functions() -> None:
    """A parse function returns a value or raises ValueError, and refuses a non-str."""
    texts: list[str] = []

    @settings(max_examples=40)
    @given(st.text())
    def draw(text: str) -> None:
        texts.append(text)

    draw()
    assert_breaches(found_d18(PARSERS, texts), BREACHES_D18, "D18")


def test_d18_gate_catches_a_parse_returning_none() -> None:
    """Can fail: a parse that returns None for text and takes a non-str is reported."""
    planted = {"planted": lambda _text: None}
    assert found_d18(planted, ["x"]) == {"planted"}
    assert found_d18({"ok": Quantity.parse}, ["24 V", "x"]) == set()


# D19 -------------------------------------------------------------------------------------------


def _method_ops(found: set[str]) -> None:
    """Properties, zero-argument methods and `check` of each generated value."""
    for cls in CLASSES:

        def law(value: object) -> None:
            for label, call in _zero_arg(value):
                _guard(found, label, call)
            _guard(found, "check", lambda: check(value))  # ty: ignore[invalid-argument-type] - check refuses non-blocks

        _for_all(cls, law)


def _ops_found() -> set[str]:
    """The labels of the surface functions that raise outside the failure kinds."""
    found: set[str] = set()
    _quantity_ops(found)
    _range_ops(found)
    _pin_ops(found)
    _method_ops(found)
    return found


def _quantity_ops(found: set[str]) -> None:
    @given(quantity_of(), quantity_of(), st.sampled_from(list(Unit)))
    def law(one: Quantity, two: Quantity, unit: Unit) -> None:
        for label, call in {
            "Quantity.base": one.base,
            "Quantity.to": lambda: one.to(unit),
            "Quantity.same": lambda: one.same(two),
            "Quantity.lt": lambda: one < two,
            "Quantity.ge": lambda: one >= two,
        }.items():
            _guard(found, label, call)

    law()


def _range_ops(found: set[str]) -> None:
    asks = st.one_of(quantity_of(), range_of(), st.sampled_from(list(Kind)))

    @given(range_of(), quantity_of(), range_of(), st.lists(asks, max_size=2))
    def law(one: object, quantity: Quantity, other: object, ask: list[object]) -> None:
        _guard(found, "Range.contains", lambda: one.contains(quantity))  # ty: ignore[unresolved-attribute] - a Range
        _guard(found, "Range.covers", lambda: one.covers(other))  # ty: ignore[unresolved-attribute] - a Range
        _guard(found, "Range.tolerance", lambda: one.tolerance)  # ty: ignore[unresolved-attribute] - a Range
        _guard(found, "pick", lambda: pick((one, other), *ask))  # ty: ignore[invalid-argument-type] - pick refuses wrong types
        _guard(found, "At", lambda: At(*ask))  # ty: ignore[invalid-argument-type] - At refuses wrong types

    law()


def _pin_ops(found: set[str]) -> None:
    pins = st.lists(GENERATORS[Pin], max_size=3).map(tuple)
    links = st.lists(GENERATORS[Link], max_size=3).map(tuple)

    @given(pins, links, st.text())
    def law(pin_row: tuple, link_row: tuple, text: str) -> None:
        _guard(found, "poles", lambda: poles(pin_row, link_row))
        _guard(found, "pair_poles", lambda: pair_poles(pin_row, link_row))
        _guard(found, "throws", lambda: throws(pin_row, link_row))
        _guard(found, "pin_side", lambda: pin_side(text))

    law()
    for form in ContactForm:
        for scheme in Marking:
            for n in (0, 1, 9, 10):
                _guard(found, "contact_pins", functools.partial(contact_pins, form, n, scheme))


def test_d19_surface_functions_are_total() -> None:
    """Surface functions and methods raise only TypeError or ValueError."""
    assert_breaches(_ops_found(), BREACHES_D19, "D19")


def test_d19_gate_catches_a_stray_exception() -> None:
    """Can fail: a KeyError outside the failure kinds is recorded, a TypeError is not."""
    found: set[str] = set()
    _guard(found, "planted", lambda: {}["k"])
    _guard(found, "fine", lambda: Quantity.parse(1))  # ty: ignore[invalid-argument-type] - TypeError planted
    assert found == {"planted"}


# D34 -------------------------------------------------------------------------------------------


def test_d34_slots() -> None:
    """No dataclass instance has a `__dict__`, apart from the table."""
    assert_breaches(found_d34(CLASSES), BREACHES_D34, "D34")


def test_d34_gate_catches_a_class_with_dict() -> None:
    """Can fail: a plain dataclass is found, a slots dataclass is not."""

    @dataclasses.dataclass
    class Plain:
        x: int

    @dataclasses.dataclass(slots=True)
    class Slotted:
        x: int

    assert found_d34([Plain, Slotted]) == {"Plain"}


# D37 -------------------------------------------------------------------------------------------


def test_d37_text_is_nfc() -> None:
    """Decomposed text builds a value equal to the composed form, apart from the table."""
    assert_breaches(found_d37(CLASSES), BREACHES_D37, "D37")


def test_d37_gate_catches_unnormalised_text() -> None:
    """Can fail: a text field that keeps the decomposed form is found."""

    @dataclasses.dataclass(frozen=True)
    class Raw:
        s: str

    assert found_d37([Raw]) == {"Raw.s"}
