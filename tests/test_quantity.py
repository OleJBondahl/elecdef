"""E2 and E3: exact figures, units of one kind, no float."""

import decimal
import itertools
from decimal import Decimal

import pytest

from elecdef import Quantity, Unit
from elecdef.vocab import Kind

U = Unit

PAIRS = [(a, b) for a, b in itertools.permutations(U, 2) if a.kind is not b.kind]
SAME_KIND = [(a, b) for a, b in itertools.permutations(U, 2) if a.kind is b.kind]


def test_a_float_is_refused():
    with pytest.raises(TypeError):
        U.V(1.5)  # ty: ignore[invalid-argument-type] - the refusal under test
    with pytest.raises(TypeError):
        Quantity(1.5, U.V)  # ty: ignore[invalid-argument-type] - the refusal under test


def test_a_bool_and_junk_are_refused():
    for bad in (True, None, "abc", "NaN", Decimal("Infinity"), [1]):
        with pytest.raises(TypeError):
            U.V(bad)  # ty: ignore[invalid-argument-type] - the refusal under test


def test_int_str_and_decimal_are_accepted():
    assert U.V(24) == U.V("24") == U.V(Decimal(24))
    assert U.MM2("2.5").value == Decimal("2.5")


def test_equality_is_as_written_and_same_is_in_base_units():
    assert U.V(24) != U.MV(24000)
    assert U.V(24).same(U.MV(24000))
    assert U.V(24) == U.V("24.0")


def test_to_converts_within_a_kind():
    assert U.KV(1).to(U.V).value == 1000
    assert U.MV(1500).to(U.V).value == Decimal("1.5")
    assert U.PCT(75).to(U.PPM).value == 750000
    assert U.V(24).to(U.V) == U.V(24)


def test_ordering_is_in_base_units():
    assert U.V(1) < U.KV(1)
    assert U.KV(1) > U.V(999)
    assert U.V(1) <= U.MV(1000)
    assert U.V(1) >= U.MV(1000)
    assert not U.V(1) < U.MV(1000)


def test_every_factor_is_finite_and_positive():
    for unit in U:
        assert isinstance(unit.factor, Decimal)
        assert unit.factor.is_finite()
        assert unit.factor > 0


def test_every_cross_kind_pair_is_refused():
    assert len(PAIRS) > 400
    for a, b in PAIRS:
        with pytest.raises(TypeError):
            a(1).to(b)
        with pytest.raises(TypeError):
            a(1).same(b(1))
        with pytest.raises(TypeError):
            _ = a(1) < b(1)


def test_every_same_kind_pair_converts_back_exactly():
    for a, b in SAME_KIND:
        assert a(7).to(b).to(a).same(a(7))
        assert a(7).to(b).same(a(7))


def test_the_callers_decimal_context_is_not_used():
    with decimal.localcontext() as ctx:
        ctx.prec = 3
        assert U.KV("1.2345").base() == Decimal("1234.5")
        assert U.KV("1.2345").to(U.V).value == Decimal("1234.5")


def test_a_non_quantity_is_refused_by_same_and_ordering():
    with pytest.raises(TypeError):
        U.V(1).same(1)  # ty: ignore[invalid-argument-type] - the refusal under test
    with pytest.raises(TypeError):
        _ = U.V(1) < 1  # ty: ignore[unsupported-operator] - the refusal under test
    with pytest.raises(TypeError):
        U.V(1).to("V")  # ty: ignore[invalid-argument-type] - the refusal under test


def test_a_quantity_needs_a_decimal_and_a_unit():
    with pytest.raises(TypeError):
        Quantity(1, U.V)  # ty: ignore[invalid-argument-type] - the refusal under test
    with pytest.raises(TypeError):
        Quantity(Decimal(1), "V")  # ty: ignore[invalid-argument-type] - the refusal under test


def test_ampere_hour_is_charge_and_prints_as_ah():
    capacity = U.AH("2.5")
    assert U.AH.symbol == "Ah"
    assert U.AH.kind is Kind.CHARGE
    assert capacity == Quantity(Decimal("2.5"), U.AH)
    assert capacity.unit.symbol == "Ah"
    with pytest.raises(TypeError):
        capacity.to(U.A)


@pytest.mark.parametrize(
    ("text", "expected"),
    [("24 V", U.V(24)), ("2.5 mm2", U.MM2("2.5")), ("-40 degC", U.DEG_C(-40)), ("5 N m", U.N_M(5)),
     ("100 A2s", U.A2S(100)), ("0 V", U.V(0)), ("10 %", U.PCT(10))],
)  # fmt: skip
def test_parse_reads_a_figure_and_its_unit(text, expected):
    """A plain number, one space and a unit symbol read as that Quantity, as written."""
    assert Quantity.parse(text) == expected


@pytest.mark.parametrize(
    "text",
    ["24V", "24  V", " 24 V", "24 v", "24 X", "V", "", "1e3 V", ".5 V", "+5 V", "1,5 V", "24 V "],
)
def test_parse_refuses_other_text(text):
    """No unit, a wrong case, an exponent, a plus sign or a stray space is a ValueError."""
    with pytest.raises(ValueError, match="not a quantity"):
        Quantity.parse(text)


def test_melting_energy_is_its_own_kind():
    """A2s and kA2s are of kind I2T, convert between them and refuse every other kind."""
    assert U.A2S.kind is Kind.I2T
    assert U.KA2S(2).to(U.A2S) == U.A2S(2000000)
    with pytest.raises(TypeError):
        U.A2S(1).to(U.A)


def test_parse_refuses_a_non_str_as_a_type_error():
    """A malformed call is a TypeError, as `U.V("abc")` is; malformed text stays a ValueError."""
    with pytest.raises(TypeError):
        Quantity.parse(24)  # ty: ignore[invalid-argument-type] - the bad type is the test
    with pytest.raises(TypeError):
        U.V("abc")


@pytest.mark.parametrize(
    ("unit", "kind", "base"),
    [
        (U.PA, Kind.PRESSURE, "1"),
        (U.BAR, Kind.PRESSURE, "100000"),
        (U.M3_H, Kind.VOLUME_FLOW, "1"),
        (U.R_MIN, Kind.ROTATIONAL_SPEED, "1"),
        (U.PH, Kind.PH, "1"),
    ],
)
def test_the_new_units_convert_exactly_to_their_base(unit, kind, base):
    assert unit.kind is kind
    assert unit.factor == Decimal(base)
    assert Quantity.parse(f"7 {unit.symbol}") == unit(7)
    assert unit("1.5").base() == Decimal(base) * Decimal("1.5")
    assert U.BAR("2.5").to(U.PA).value == Decimal(250000)
    assert U.PA(250000).to(U.BAR).value == Decimal("2.5")
