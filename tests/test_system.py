"""The system layer: terminal references, occurrences, nodes and conductors."""

from collections.abc import Callable
from dataclasses import replace

import pytest

from elecdef import Coil, Quantity
from elecdef import _system as _system_module
from elecdef.system import (
    AspectRef,
    Conductor,
    ConductorType,
    Container,
    ContainerRole,
    Key,
    Node,
    NodeRef,
    Occurrence,
    OccurrenceRef,
    RailRef,
    Supply,
    SupplyRail,
    System,
    TerminalRef,
)
from elecdef.terminals import Side, Terminal, TerminalRole
from elecdef.vocab import Current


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


def _occurrence(*segments: str) -> Occurrence:
    return Occurrence(Key(segments), of=Coil())


def _system() -> System:
    one, two = _occurrence("cab", "k1"), _occurrence("cab", "k2")
    return System(
        occurrences=(two, one),
        conductors=(wire(ref("cab", "k1"), ref("cab", "k2")),),
        supplies=(Supply(Key(("s",)), current=Current.AC, rails=(_rail("a"), _rail("b"))),),
    )


def _rail(name: str) -> SupplyRail:
    return SupplyRail(Key(("rail", name)), name=name, voltage=Quantity.parse("0 V"))


def test_the_collections_are_sets_in_canonical_order() -> None:
    system = _system()
    assert [o.key.segments[-1] for o in system.occurrences] == ["k1", "k2"]
    assert system == System(
        occurrences=system.occurrences[::-1], conductors=system.conductors, supplies=system.supplies
    )
    assert hash(system) == hash(replace(system, occurrences=system.occurrences[::-1]))


def test_a_repeated_key_is_refused_in_every_collection() -> None:
    one = _occurrence("k1")
    with pytest.raises(TypeError):
        System(occurrences=(one, one))
    supply = Supply(Key(("s",)), current=Current.DC, rails=(_rail("a"),))
    other = Supply(Key(("t",)), current=Current.DC, rails=(_rail("a"),))
    with pytest.raises(TypeError):
        System(supplies=(supply, other))
    with pytest.raises(TypeError):
        Supply(Key(("s",)), current=Current.DC, rails=(_rail("a"), _rail("a")))


def test_a_rail_voltage_is_a_voltage_and_may_be_zero_or_negative() -> None:
    assert _rail("a").voltage == Quantity.parse("0 V")
    assert SupplyRail(Key(("r",)), name="-24 V", voltage=Quantity.parse("-24 V")).voltage.value < 0
    with pytest.raises(TypeError):
        SupplyRail(Key(("r",)), name="x", voltage=Quantity.parse("1 A"))


def test_every_lookup_answers_an_absent_key_without_raising() -> None:
    system, absent = _system(), Key(("absent",))
    assert system.occurrence(OccurrenceRef(absent)) is None
    assert system.node(NodeRef(absent)) is None
    assert system.rail(RailRef(absent)) is None
    assert system.aspect(AspectRef(absent)) is None
    assert system.conductor(absent) is None
    assert system.placement(absent) is None
    assert system.supply(absent) is None
    assert system.children(absent) == ()
    assert system.conductors_at(ref("absent")) == ()


def test_lookups_find_what_a_scan_finds() -> None:
    system = _system()
    for item in system.occurrences:
        assert system.occurrence(OccurrenceRef(item.key)) is item
    assert [c.key for c in system.conductors_at(ref("cab", "k1"))] == [Key(("w",))]
    assert system.conductors_at(ref("cab", "k2")) == system.conductors
    assert system.children(Key(("cab",))) == system.occurrences
    assert system.rail(RailRef(Key(("rail", "b")))) == _rail("b")


class _Counter:
    """Counts the builds of the two grouped indexes."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.builds = 0
        for name in ("_children", "_at"):
            real = getattr(_system_module, name)
            monkeypatch.setattr(_system_module, name, self._wrap(real))

    def _wrap(self, real: Callable[[tuple], dict]) -> Callable[[tuple], dict]:
        def counted(items: tuple) -> dict:
            self.builds += 1
            return real(items)

        return counted


def _builds_after_lookups(
    monkeypatch: pytest.MonkeyPatch, lookup: Callable[[System], object]
) -> int:
    counter = _Counter(monkeypatch)
    system = _system()
    built = counter.builds
    for _ in range(5):
        lookup(system)
    return counter.builds - built


def test_the_index_is_built_once_and_a_lookup_does_not_rebuild_it(monkeypatch) -> None:
    assert _builds_after_lookups(monkeypatch, lambda s: s.children(Key(("cab",)))) == 0
    system = _system()
    counter = _Counter(monkeypatch)
    replace(system, nodes=())
    assert counter.builds == 2


def test_a_lookup_that_scans_is_found(monkeypatch) -> None:
    def scanning(system: System) -> object:
        return replace(system).children(Key(("cab",)))

    assert _builds_after_lookups(monkeypatch, scanning) > 0
