"""Contact and Coil: kind checks, terminals computed per read, and no stale default terminals."""

from dataclasses import replace

import pytest

from elecdef import At, Range, Role, pick
from elecdef import Unit as U  # noqa: N817 - the brief names the alias U
from elecdef._coil import Coil
from elecdef._contact import Contact
from elecdef.terminals import LinkKind, Marking, Terminal, TerminalRole
from elecdef.vocab import CoilKind, ContactForm, Current, Suppression

CO = Contact(ContactForm.CHANGEOVER)


def _markings(block) -> list[str]:
    return [terminal.marking for terminal in block.terminals]


def test_contact_figures_are_checked_for_kind():
    assert Contact(switching=(Range(Role.RATED, nom=U.A(6)),)).switching[0].nom == U.A(6)
    with pytest.raises(TypeError):
        Contact(switching=(Range(Role.RATED, nom=U.V(6)),))
    with pytest.raises(TypeError):
        Contact(voltage=(Range(Role.LIMITING, max=U.A(1)),))
    with pytest.raises(TypeError):
        Contact(min_load_current=Range(Role.RATED, min=U.V(1)))


def test_contact_states_that_it_needs_switching():
    assert Contact.needs == ("switching",)


def test_an_unnumbered_contact_has_no_terminals_and_no_links():
    assert CO.terminals == ()
    assert CO.links == ()


def test_a_numbered_contact_computes_its_terminals_and_links():
    contact = replace(CO, number=1, scheme=Marking.AUX)
    assert _markings(contact) == ["11", "12", "14"]
    assert [link.markings for link in contact.links] == [("11", "12"), ("11", "14")]
    assert all(link.kind is LinkKind.SWITCHED for link in contact.links)


def test_replace_of_form_renumbers_with_no_stale_terminals():
    fresh = Contact(ContactForm.MAKE, number=1, scheme=Marking.AUX)
    changed = replace(CO, number=1, scheme=Marking.AUX, form=ContactForm.MAKE)
    assert _markings(changed) == ["13", "14"]
    assert changed.terminals == fresh.terminals
    assert changed.links == fresh.links


def test_a_numbered_contact_writes_nothing_into_own_terminals():
    contact = replace(CO, number=2, scheme=Marking.AUX)
    assert contact.terminals
    assert contact.own_terminals == ()


def test_own_terminals_win_and_leave_no_links():
    given = (Terminal("X1", TerminalRole.MAKE), Terminal("X2", TerminalRole.MAKE))
    contact = Contact(ContactForm.MAKE, number=1, scheme=Marking.AUX, own_terminals=given)
    assert contact.terminals == given
    assert contact.links == ()


@pytest.mark.parametrize("number", [0, 10, -1, True, "1"])
def test_a_number_outside_1_to_9_is_refused_at_construction(number):
    with pytest.raises(TypeError):
        Contact(ContactForm.MAKE, number=number)
    with pytest.raises(TypeError):
        Contact(ContactForm.MAKE, number=number, scheme=Marking.AUX)


def test_a_form_the_scheme_refuses_is_refused_at_construction():
    with pytest.raises(TypeError):
        Contact(ContactForm.BREAK, number=1, scheme=Marking.MAIN)


def test_coil_figures_are_checked_for_kind():
    assert Coil(power=(Range(Role.RATED, nom=U.W(2)),)).power[0].nom == U.W(2)
    with pytest.raises(TypeError):
        Coil(power=(Range(Role.RATED, nom=U.VA(8)),))
    with pytest.raises(TypeError):
        Coil(apparent_power=(Range(Role.RATED, nom=U.W(2)),))
    with pytest.raises(TypeError):
        Coil(pick_up=Range(Role.LIMITING, max=U.V(5)))
    with pytest.raises(TypeError):
        Coil(power=U.VA(8))  # ty: ignore[invalid-argument-type] - the spec case: a bare Quantity is refused


def test_coil_states_that_it_needs_voltage():
    assert Coil.needs == ("voltage",)


def test_a_coil_has_a1_a2_and_no_links():
    coil = Coil(CoilKind.AC)
    assert _markings(coil) == ["A1", "A2"]
    assert [terminal.role for terminal in coil.terminals] == [TerminalRole.COIL, TerminalRole.COIL]
    assert coil.links == ()


def test_replace_of_kind_and_suppression_leaves_no_stale_default_terminals():
    coil = Coil(CoilKind.AC)
    polar = replace(coil, kind=CoilKind.DC, suppression=Suppression.DIODE)
    assert [terminal.role for terminal in polar.terminals] == [
        TerminalRole.PLUS,
        TerminalRole.MINUS,
    ]
    back = replace(polar, kind=CoilKind.AC)
    assert [terminal.role for terminal in back.terminals] == [TerminalRole.COIL, TerminalRole.COIL]
    assert [terminal.role for terminal in replace(polar, suppression=Suppression.RC).terminals] == [
        TerminalRole.COIL,
        TerminalRole.COIL,
    ]


def test_the_coil_default_is_not_stored_in_own_terminals():
    assert Coil(CoilKind.DC, suppression=Suppression.DIODE).own_terminals == ()


def test_coil_own_terminals_win():
    given = (Terminal("1", TerminalRole.COIL), Terminal("2", TerminalRole.COIL))
    assert Coil(CoilKind.DC, suppression=Suppression.DIODE, own_terminals=given).terminals == given


def test_contact_voltage_is_picked_per_current_kind():
    ac = Range(Role.LIMITING, max=U.V(250), at=At(Current.AC))
    dc = Range(Role.LIMITING, max=U.V(30), at=At(Current.DC))
    contact = Contact(voltage=(ac, dc))
    assert pick(contact.voltage, Current.DC).found is dc
    assert pick(contact.voltage, Current.AC).found is ac


def test_contact_voltage_wraps_a_bare_range_and_refuses_a_current():
    one = Range(Role.LIMITING, max=U.V(250))
    assert Contact(voltage=one).voltage == (one,)  # ty: ignore[invalid-argument-type] - a bare Range is wrapped on purpose
    with pytest.raises(TypeError):
        Contact(voltage=(Range(Role.LIMITING, max=U.A(1)),))
