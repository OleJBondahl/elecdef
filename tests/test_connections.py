"""The thirteen leaf connections state their technology only (E13); blocks check at construction."""

from dataclasses import MISSING, fields, replace

import pytest

from elecdef import IssueCode, Range, Role, TerminalBlock, check, connections
from elecdef import Unit as U  # noqa: N817 - the brief names the alias U
from elecdef._body import Body
from elecdef._connection import TerminationPoint
from elecdef._product import Symbol
from elecdef._rating import Rating
from elecdef.vocab import Technology

NAMES = [
    "SCREW",
    "SPRING_CAGE",
    "PUSH_IN",
    "TENSION",
    "IDC",
    "CRIMP",
    "SOLDER",
    "PRESS_IN",
    "PLUG_IN",
    "BOLT",
    "WIRE_WRAP",
    "THT",
    "SMD",
]


def unfilled(leaf: TerminationPoint) -> list[str]:
    """Names of the fields, other than technology, whose value differs from the field default."""
    filled = []
    for item in fields(leaf):
        if item.name == "technology":
            continue
        if item.default is not MISSING:
            default = item.default
        elif item.default_factory is not MISSING:
            default = item.default_factory()
        else:
            default = MISSING
        if getattr(leaf, item.name) != default:
            filled.append(item.name)
    return filled


def test_every_leaf_states_only_its_technology():
    for name in NAMES:
        leaf = getattr(connections, name)
        assert leaf.technology is Technology[name]
        assert unfilled(leaf) == []


def test_all_is_the_thirteen_names():
    assert sorted(connections.__all__) == sorted(NAMES)
    assert len(connections.__all__) == 13


def test_leaves_are_distinct():
    leaves = [getattr(connections, name) for name in NAMES]
    assert len({id(leaf) for leaf in leaves}) == 13
    assert len({leaf.technology for leaf in leaves}) == 13


def test_unfilled_can_fail():
    torque = Range(Role.RATED, nom=U.N_M(1))
    assert unfilled(replace(connections.SCREW, torque=torque)) == ["torque"]
    assert unfilled(replace(connections.SCREW, strip_length=U.M(1))) == ["strip_length"]


def test_replace_leaves_the_constant_alone():
    replace(connections.SCREW, torque=Range(Role.RATED, nom=U.N_M(1)))
    assert unfilled(connections.SCREW) == []


def test_connection_wrong_quantity_kind_raises():
    with pytest.raises(TypeError):
        TerminationPoint(strip_length=U.V(5))


def test_connection_wrong_range_kind_raises():
    with pytest.raises(TypeError):
        TerminationPoint(torque=Range(Role.RATED, max=U.V(1)))


def test_body_wraps_a_bare_range():
    rng = Range(Role.RATED, max=U.DEG_C(40))
    assert Body(temperature=rng).temperature == (rng,)  # ty: ignore[invalid-argument-type] - a bare Range is wrapped on purpose


def test_rating_wrong_kind_raises():
    with pytest.raises(TypeError):
        Rating(frequency=Range(Role.RATED, max=U.V(1)))


def test_symbol_accepts_a_key_and_a_version():
    assert Symbol("k", 1).version == 1


@pytest.mark.parametrize(("key", "version"), [(1, 1), ("k", True), ("k", "1")])
def test_symbol_refuses_other_types(key, version):
    with pytest.raises(TypeError):
        Symbol(key, version)


def test_clamping_units_defaults_to_unfilled():
    assert TerminationPoint().clamping_units is None
    assert check(TerminationPoint()) == ()


def test_clamping_units_valid_value_reports_nothing():
    assert TerminationPoint(clamping_units=2).clamping_units == 2
    assert check(TerminationPoint(clamping_units=2)) == ()


@pytest.mark.parametrize("units", [0, -1])
def test_clamping_units_not_positive_is_an_issue_not_an_exception(units):
    issues = check(TerminationPoint(clamping_units=units))
    assert [(i.code, i.subject) for i in issues] == [(IssueCode.NOT_POSITIVE, "clamping_units")]


def test_clamping_units_on_a_terminal_block_side_names_its_path():
    block = TerminalBlock(
        sides=(TerminationPoint(clamping_units=1), TerminationPoint(clamping_units=0))
    )
    assert [i.subject for i in check(block)] == ["sides[1].clamping_units"]


def test_clamping_units_refuses_a_bool():
    with pytest.raises(TypeError):
        TerminationPoint(clamping_units=True)


@pytest.mark.parametrize("units", [0, -2])
def test_conductors_per_clamp_not_positive_is_an_issue(units):
    issues = check(TerminationPoint(conductors_per_clamp=units))
    expected = [(IssueCode.NOT_POSITIVE, "conductors_per_clamp")]
    assert [(i.code, i.subject) for i in issues] == expected
    assert check(TerminationPoint(conductors_per_clamp=1)) == ()
