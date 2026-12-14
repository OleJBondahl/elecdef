"""The system layer: terminal references, occurrences, nodes and conductors."""

import pytest

from elecdef import Coil
from elecdef.system import (
    Conductor,
    ConductorType,
    Container,
    ContainerRole,
    Key,
    Node,
    Occurrence,
    OccurrenceRef,
    TerminalRef,
)
from elecdef.terminals import Side, Terminal, TerminalRole


def ref(*segments: str, marking: str = "1", side: Side | None = None) -> TerminalRef:
    """A terminal reference to `marking` on the occurrence at `segments`."""
    return TerminalRef(at=OccurrenceRef(Key(segments)), marking=marking, side=side)


def wire(a: TerminalRef, b: TerminalRef, **kwargs: object) -> Conductor:
    """A WIRE conductor between two references."""
    return Conductor(Key(("w",)), a=a, b=b, kind=ConductorType.WIRE, **kwargs)  # ty: ignore[invalid-argument-type] - kwargs name fields


def test_a_conductor_has_no_direction() -> None:
    a, b = ref("k1"), ref("k2")
    assert wire(a, b) == wire(b, a)
    assert hash(wire(a, b)) == hash(wire(b, a))
    assert (wire(b, a).a, wire(b, a).b) == (a, b)


def test_a_conductor_is_not_equal_when_an_end_differs() -> None:
    assert wire(ref("k1"), ref("k2")) != wire(ref("k1"), ref("k3"))


def test_a_conductor_refuses_equal_ends_and_a_carrier_that_breaks_the_kind() -> None:
    a, b = ref("k1"), ref("k2")
    with pytest.raises(TypeError):
        wire(a, a)
    with pytest.raises(TypeError):
        Conductor(Key(("w",)), a=a, b=b, kind=ConductorType.CORE)
    with pytest.raises(TypeError):
        wire(a, b, carrier=Key(("c",)))
    core = Conductor(Key(("w",)), a=a, b=b, kind=ConductorType.CORE, carrier=Key(("c",)))
    assert core.carrier == Key(("c",))


def test_a_set_is_in_canonical_order_and_a_repeat_is_refused() -> None:
    a, b = ref("k1"), ref("k1", marking="2", side=Side.B)
    assert (
        Node(Key(("n",)), terminals=(b, a)).terminals
        == Node(Key(("n",)), terminals=(a, b)).terminals
    )
    with pytest.raises(TypeError):
        Node(Key(("n",)), terminals=(a, a))
    one = Terminal("N", TerminalRole.SIGNAL, side=Side.A)
    two = Terminal("N", TerminalRole.SIGNAL, side=Side.B)
    interface = Container(role=ContainerRole.UNIT, interface=(two, one)).interface
    assert interface == (one, two)
    with pytest.raises(TypeError):
        Container(role=ContainerRole.UNIT, interface=(one, one))


def test_the_side_of_a_reference_is_exact() -> None:
    assert ref("k1") != ref("k1", side=Side.A)
    assert ref("k1", side=Side.A) != ref("k1", side=Side.B)


def test_an_occurrence_has_no_interface_of_its_own() -> None:
    occurrence = Occurrence(Key(("k1",)), of=Coil())
    assert not hasattr(occurrence, "interface")
    assert occurrence.installed is True
    with pytest.raises(TypeError):
        Occurrence(Key(("k1",)), of=None)  # ty: ignore[invalid-argument-type] - None is not accepted
    with pytest.raises(TypeError):
        Occurrence(Key(("k1",)), of=Coil(), installed=1)  # ty: ignore[invalid-argument-type] - a bool
