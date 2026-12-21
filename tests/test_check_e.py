"""The E tests of `check`: its codes, its fixtures, the Product rule and the carried checks."""

from dataclasses import dataclass
from pathlib import Path

import family
import pytest

from elecdef import (
    CircuitBreaker,
    Coil,
    Contact,
    Contactor,
    Device,
    Fuse,
    Issue,
    IssueCode,
    OverloadRelay,
    PlcIoUnit,
    PowerSupply,
    Product,
    Range,
    Relay,
    Role,
    TerminalBlock,
    check,
)
from elecdef import Unit as U  # noqa: N817 - the short alias the tests use
from elecdef.cable import Cable, Core
from elecdef.computer import Computer
from elecdef.conductor import ConductorProduct
from elecdef.connector import Connector
from elecdef.fuse import FuseHolder
from elecdef.plc import Channel, ChannelGroup
from elecdef.supply import SupplyInput
from elecdef.terminal_block import Level
from elecdef.terminals import Link, LinkKind, Terminal, TerminalRole
from elecdef.vocab import CoilKind, ContactForm, LevelKind, Potential

FIXTURES = Path(__file__).parent / "fixtures" / "issues"
CODES = {
    "END_ORDER",
    "DUPLICATE_MARKING",
    "BAD_MARKING",
    "DANGLING_LINK",
    "STRAY_REST_STATE",
    "CONFLICTING_REST_STATE",
    "MISSING_FIGURE",
    "UNKNOWN_CLASS",
    "NO_RATING",
    "AMBIGUOUS_RATING",
    "DANGLING_KEY",
    "UNKNOWN_TERMINAL",
    "NOT_POSITIVE",
}
PICK_CODES = {IssueCode.NO_RATING, IssueCode.AMBIGUOUS_RATING}
STEMS = {
    "end_order": IssueCode.END_ORDER,
    "duplicate_marking": IssueCode.DUPLICATE_MARKING,
    "bad_marking": IssueCode.BAD_MARKING,
    "dangling_link": IssueCode.DANGLING_LINK,
    "stray_rest_state": IssueCode.STRAY_REST_STATE,
    "conflicting_rest_state": IssueCode.CONFLICTING_REST_STATE,
    "missing_figure": IssueCode.MISSING_FIGURE,
    "unknown_class": IssueCode.UNKNOWN_CLASS,
    "pick_no_rating": IssueCode.NO_RATING,
    "pick_ambiguous": IssueCode.AMBIGUOUS_RATING,
    "dangling_key": IssueCode.DANGLING_KEY,
    "unknown_terminal": IssueCode.UNKNOWN_TERMINAL,
    "not_positive": IssueCode.NOT_POSITIVE,
}
COIL = Coil(CoilKind.DC, voltage=(Range(Role.RATED, nom=U.V(24)),))
CONTACT = Contact(ContactForm.MAKE)


@dataclass(frozen=True)
class MyCoil(Coil):
    """A coil subclass defined outside the catalogue."""


def _fixtures() -> list[tuple[Path, list[Issue], str]]:
    found = []
    for path in sorted(FIXTURES.glob("*.py")):
        module = family._load_fixture(path)
        found.append((path, list(module.issues()), module.VIA))
    return found


def _supply_ac() -> SupplyInput:
    terminals = (
        Terminal("L", TerminalRole.LINE),
        Terminal("N", TerminalRole.LINE),
        Terminal("PE", TerminalRole.PE),
    )
    return SupplyInput(terminals=terminals)


def _example_blocks() -> list:
    level = Level("1", Potential.L, LevelKind.FEED_THROUGH)
    group = ChannelGroup(template=Channel(), markings=("1", "2"), common=("M",))
    return [
        COIL,
        CONTACT,
        Relay(coil=COIL, contacts=(CONTACT, CONTACT)),
        Contactor(coil=COIL, main=(CONTACT,), aux=(Contact(ContactForm.BREAK),)),
        Fuse(),
        FuseHolder(poles=2),
        CircuitBreaker(),
        TerminalBlock(levels=(level,)),
        Cable(cores=(Core(number=1), Core(number=2))),
        PowerSupply(input=_supply_ac()),
        Connector(poles=3),
        Computer(supply=SupplyInput()),
        Device(terminals=(Terminal("1", TerminalRole.SIGNAL),)),
        PlcIoUnit(supply=SupplyInput(), groups=(group,)),
    ]


def _codes(issues: tuple[Issue, ...]) -> set[IssueCode]:
    return {issue.code for issue in issues}


def test_issue_code_is_exactly_the_thirteen() -> None:
    """IssueCode has exactly the thirteen codes."""
    assert {code.name for code in IssueCode} == CODES


def test_every_code_has_a_fixture_named_for_it() -> None:
    """The fixtures cover all thirteen codes and each reports only the code its name gives."""
    seen: set[IssueCode] = set()
    for path, issues, _via in _fixtures():
        assert issues, path.name
        assert _codes(tuple(issues)) == {STEMS[path.stem]}, path.name
        seen |= _codes(tuple(issues))
    assert {code.name for code in seen} == CODES


def test_check_fixtures_report_no_pick_code() -> None:
    """A fixture made by `check` reports none of the pick codes."""
    for path, issues, via in _fixtures():
        if via == "check":
            assert not _codes(tuple(issues)) & PICK_CODES, path.name


@pytest.mark.parametrize("block", _example_blocks(), ids=lambda b: type(b).__name__)
def test_check_of_examples_emits_only_the_eight(block) -> None:
    """`check` of an example block, bare and in a Product, never reports a pick code."""
    assert not _codes(check(block)) & PICK_CODES
    assert not _codes(check(Product("P-1", "Maker", block))) & PICK_CODES


NEEDY = [
    (Coil(), "voltage"),
    (Contact(), "switching"),
    (Fuse(), "current"),
    (CircuitBreaker(), "current"),
    (Relay(), "contacts"),
    (OverloadRelay(), "setting"),
    (PowerSupply(), "output_voltage"),
    (TerminalBlock(), "levels"),
    (ConductorProduct(), "area"),
    (Cable(), "cores"),
    (PlcIoUnit(), "groups"),
]


@pytest.mark.parametrize(("block", "name"), NEEDY, ids=lambda v: type(v).__name__)
def test_missing_figure_only_inside_a_product(block, name) -> None:
    """An unfilled need is clean in a bare block and MISSING_FIGURE in a Product."""
    assert IssueCode.MISSING_FIGURE not in _codes(check(block))
    issues = [
        i for i in check(Product("P-1", "Maker", block)) if i.code is IssueCode.MISSING_FIGURE
    ]
    assert name in {i.subject for i in issues}


def test_missing_figure_inside_a_relay_names_the_path() -> None:
    """An unfilled Contact inside a Relay in a Product is `contacts[0].switching`."""
    relay = Relay(coil=COIL, contacts=(Contact(ContactForm.MAKE),))
    subjects = {i.subject for i in check(Product("R-1", "Maker", relay))}
    assert "contacts[0].switching" in subjects


def test_a_clean_coil_and_its_product_report_nothing() -> None:
    """A Coil with its voltage filled, bare or in a Product, gives `()`."""
    assert check(COIL) == ()
    assert check(Product("C-1", "Maker", COIL)) == ()


@pytest.mark.parametrize("value", [3, None, Terminal("1", TerminalRole.SIGNAL)])
def test_check_of_a_non_block_is_a_type_error(value) -> None:
    """`check` takes a Block or a Product and nothing else."""
    with pytest.raises(TypeError):
        check(value)


def _coil_with(**ends) -> Coil:
    return Coil(voltage=(Range(Role.RATED, **ends),))


@pytest.mark.parametrize(
    "ends",
    [
        {"min": U.V(5), "max": U.V(2)},
        {"min": U.V(5), "nom": U.V(2)},
        {"nom": U.V(5), "max": U.V(2)},
    ],
)
def test_end_order_reports_ends_out_of_order(ends) -> None:
    """A min above max, a min above nom and a nom above max are each END_ORDER."""
    issues = check(_coil_with(**ends))
    assert [i.code for i in issues] == [IssueCode.END_ORDER]


def test_end_order_clean_for_ends_in_order() -> None:
    """Ends in order report nothing."""
    assert check(_coil_with(min=U.V(2), nom=U.V(5), max=U.V(9))) == ()


def test_end_order_subject_is_the_path_of_a_nested_range() -> None:
    """A bad Range inside a sub-block has the path `coil.voltage[0]`."""
    relay = Relay(coil=_coil_with(min=U.V(5), max=U.V(2)), contacts=(CONTACT,))
    assert [i.subject for i in check(relay)] == ["coil.voltage[0]"]


def test_unknown_class_for_a_coil_subclass_outside_the_catalogue() -> None:
    """A Coil subclass defined here is UNKNOWN_CLASS at the root, subject `block`."""
    issues = check(MyCoil())
    assert [(i.code, i.subject) for i in issues] == [(IssueCode.UNKNOWN_CLASS, "block")]


def test_unknown_class_never_fires_for_catalogue_blocks() -> None:
    """No catalogue example is reported UNKNOWN_CLASS."""
    for block in _example_blocks():
        assert IssueCode.UNKNOWN_CLASS not in _codes(check(block))


def test_a_power_supply_with_default_input_repeats_a_marking() -> None:
    """Default input terminals `+ -` against default outputs `+ -` give DUPLICATE_MARKING."""
    issues = check(PowerSupply(input=SupplyInput()))
    assert IssueCode.DUPLICATE_MARKING in _codes(issues)


def test_a_power_supply_with_ac_input_has_no_duplicate() -> None:
    """An AC input with terminals `L N PE` shares no marking with the outputs."""
    issues = check(PowerSupply(input=_supply_ac()))
    assert IssueCode.DUPLICATE_MARKING not in _codes(issues)


def test_a_cable_core_with_no_number_or_colour_is_a_bad_marking() -> None:
    """A Core with no number and no colour gives an empty marking, BAD_MARKING at `terminals[0]`."""
    issues = check(Cable(cores=(Core(),)))
    assert [(i.code, i.subject) for i in issues] == [(IssueCode.BAD_MARKING, "terminals[0]")]


def test_a_cable_with_numbered_cores_has_no_bad_marking() -> None:
    """Numbered cores give valid markings."""
    issues = check(Cable(cores=(Core(number=1), Core(number=2))))
    assert IssueCode.BAD_MARKING not in _codes(issues)


def test_channel_group_refuses_a_template_number_or_terminals() -> None:
    """A template Channel carries no number or terminals; the group numbers them."""
    message = "a template channel carries no number or terminals; the group numbers them"
    with pytest.raises(TypeError, match=message):
        ChannelGroup(template=Channel(number=99), markings=("A",))
    with pytest.raises(TypeError, match=message):
        ChannelGroup(
            template=Channel(terminals=(Terminal("X", TerminalRole.SIGNAL),)), markings=("A",)
        )
    assert ChannelGroup(template=Channel(), markings=("A",)).channels()[0].number == 1


def _pairs(issues: tuple[Issue, ...], code: IssueCode) -> list[tuple[IssueCode, str]]:
    return [(issue.code, issue.subject) for issue in issues if issue.code is code]


def test_bad_marking_is_reported_once_per_authored_terminal_at_its_own_path() -> None:
    """Two sibling contacts each marked with a space give two BAD_MARKING with distinct subjects."""
    bad = Terminal("a b", TerminalRole.SIGNAL)
    relay = Relay(contacts=(Contact(own_terminals=(bad,)), Contact(own_terminals=(bad,))))
    assert _pairs(check(relay), IssueCode.BAD_MARKING) == [
        (IssueCode.BAD_MARKING, "contacts[0].own_terminals[0]"),
        (IssueCode.BAD_MARKING, "contacts[1].own_terminals[0]"),
    ]


def test_a_sub_block_terminal_is_syntax_checked_once_not_again_in_the_composite() -> None:
    """A bad marking in a supply shows once, at the supply's own path, not on the computer."""
    bad = SupplyInput(terminals=(Terminal("a b", TerminalRole.PLUS),))
    found = check(Computer(supply=bad))
    assert _pairs(found, IssueCode.BAD_MARKING) == [(IssueCode.BAD_MARKING, "supply.terminals[0]")]


def test_three_equal_markings_on_one_block_give_two_duplicates() -> None:
    """n equal markings give n-1 DUPLICATE_MARKING, at the repeats after the first."""
    one = Terminal("1", TerminalRole.SIGNAL)
    found = check(Device(terminals=(one, one, one)))
    assert _pairs(found, IssueCode.DUPLICATE_MARKING) == [
        (IssueCode.DUPLICATE_MARKING, "terminals[1]"),
        (IssueCode.DUPLICATE_MARKING, "terminals[2]"),
    ]


def test_sibling_contacts_sharing_a_marking_give_one_duplicate_at_the_composite() -> None:
    """Markings are unique across the whole device: the repeat is the second contact's terminal."""
    terminal = Terminal("13", TerminalRole.SIGNAL)
    relay = Relay(contacts=(Contact(own_terminals=(terminal,)), Contact(own_terminals=(terminal,))))
    assert _pairs(check(relay), IssueCode.DUPLICATE_MARKING) == [
        (IssueCode.DUPLICATE_MARKING, "contacts[1].own_terminals[0]")
    ]


def test_a_clean_relay_has_no_terminal_issue() -> None:
    """A coil and two numbered contacts give no issue."""
    assert check(Relay(coil=COIL, contacts=(CONTACT, CONTACT))) == ()


@pytest.mark.parametrize(
    ("role", "stated", "reported"),
    [
        (TerminalRole.BREAK, False, True),
        (TerminalRole.MAKE, True, True),
        (TerminalRole.BREAK, True, False),
        (TerminalRole.MAKE, False, False),
    ],
)
def test_a_stated_rest_state_is_checked_against_the_terminal_role(role, stated, reported) -> None:
    """A break terminal rests closed and a make terminal open; a contradicting link is reported."""
    terminals = (Terminal("1", TerminalRole.COMMON), Terminal("2", role))
    link = Link(("1", "2"), LinkKind.SWITCHED, closed_at_rest=stated)
    got = _codes(check(Device(terminals=terminals, links=(link,))))
    assert (IssueCode.CONFLICTING_REST_STATE in got) is reported


def _rest_state_pair() -> Device:
    """A link stated closed at rest whose terminal role is make: the two facts disagree."""
    terminals = (Terminal("1", TerminalRole.COMMON), Terminal("2", TerminalRole.MAKE))
    return Device(
        terminals=terminals, links=(Link(("1", "2"), LinkKind.SWITCHED, closed_at_rest=True),)
    )


# D3: the pairs of authored facts that must agree, each with its one issue code and a fixture.
D3_PAIRS = {
    "a link's rest state and its terminal roles": (
        IssueCode.CONFLICTING_REST_STATE,
        _rest_state_pair,
    )
}


def test_d3_each_authored_pair_has_one_issue_code():
    codes = {code for code, _ in D3_PAIRS.values()}
    assert codes == {IssueCode.CONFLICTING_REST_STATE}, "D3: the pair list and its codes differ"
    for code, fixture in D3_PAIRS.values():
        assert code in _codes(check(fixture())), "D3: the disagreeing fixture gives its code"
