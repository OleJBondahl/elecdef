"""The system: six collections of elements, each a set in canonical order, and O(1) lookups."""

from dataclasses import dataclass, field

from elecdef._fields import check_fields
from elecdef._sysbase import canonical, meta
from elecdef._syskey import AspectRef, Key, NodeRef, OccurrenceRef, RailRef, key_order
from elecdef._sysnet import Conductor, Node
from elecdef._sysstructure import AspectNode, Placement, Supply, SupplyRail
from elecdef._systerminal import Occurrence, TerminalRef

__all__ = ["System"]

_COLLECTIONS = ("occurrences", "nodes", "conductors", "aspects", "placements", "supplies")
_DERIVED = "derived at construction; not persisted"
Element = Occurrence | Node | Conductor | AspectNode | Placement | Supply | SupplyRail


def _element_order(element: Element) -> str:
    return key_order(element.key)


def _rails(supplies: tuple[Supply, ...]) -> tuple[SupplyRail, ...]:
    return tuple(rail for supply in supplies for rail in supply.rails)


def _children(occurrences: tuple[Occurrence, ...]) -> dict[Key, tuple[Occurrence, ...]]:
    """The occurrences under each parent key: the key without its last segment."""
    found: dict[Key, list[Occurrence]] = {}
    for occurrence in occurrences:
        if len(occurrence.key.segments) > 1:
            found.setdefault(Key(occurrence.key.segments[:-1]), []).append(occurrence)
    return {key: tuple(items) for key, items in found.items()}


def _at(conductors: tuple[Conductor, ...]) -> dict[TerminalRef, tuple[Conductor, ...]]:
    """The conductors at each terminal reference, at either end."""
    found: dict[TerminalRef, list[Conductor]] = {}
    for conductor in conductors:
        for end in (conductor.a, conductor.b):
            found.setdefault(end, []).append(conductor)
    return {end: tuple(items) for end, items in found.items()}


@dataclass(frozen=True, slots=True, kw_only=True)
class System:
    """A system: its occurrences, nodes, conductors, aspects, placements and supplies."""

    occurrences: tuple[Occurrence, ...] = field(
        default=(),
        metadata=meta("The occurrences of the system.", "set of Occurrence, canonical order"),
    )
    nodes: tuple[Node, ...] = field(
        default=(),
        metadata=meta("The nodes the engineer declares.", "set of Node, canonical order"),
    )
    conductors: tuple[Conductor, ...] = field(
        default=(),
        metadata=meta("The conductors of the system.", "set of Conductor, canonical order"),
    )
    aspects: tuple[AspectNode, ...] = field(
        default=(),
        metadata=meta("The aspect nodes of the views.", "set of AspectNode, canonical order"),
    )
    placements: tuple[Placement, ...] = field(
        default=(),
        metadata=meta(
            "The occurrences placed in aspect nodes.", "set of Placement, canonical order"
        ),
    )
    supplies: tuple[Supply, ...] = field(
        default=(), metadata=meta("The supplies of the system.", "set of Supply, canonical order")
    )
    _occurrences: dict[Key, Occurrence] = field(
        init=False,
        compare=False,
        hash=False,
        repr=False,
        metadata=meta("Occurrences by key.", _DERIVED),
    )
    _nodes: dict[Key, Node] = field(
        init=False, compare=False, hash=False, repr=False, metadata=meta("Nodes by key.", _DERIVED)
    )
    _conductors: dict[Key, Conductor] = field(
        init=False,
        compare=False,
        hash=False,
        repr=False,
        metadata=meta("Conductors by key.", _DERIVED),
    )
    _aspects: dict[Key, AspectNode] = field(
        init=False,
        compare=False,
        hash=False,
        repr=False,
        metadata=meta("Aspect nodes by key.", _DERIVED),
    )
    _placements: dict[Key, Placement] = field(
        init=False,
        compare=False,
        hash=False,
        repr=False,
        metadata=meta("Placements by key.", _DERIVED),
    )
    _supplies: dict[Key, Supply] = field(
        init=False,
        compare=False,
        hash=False,
        repr=False,
        metadata=meta("Supplies by key.", _DERIVED),
    )
    _rails: dict[Key, SupplyRail] = field(
        init=False,
        compare=False,
        hash=False,
        repr=False,
        metadata=meta("Supply rails by key.", _DERIVED),
    )
    _children: dict[Key, tuple[Occurrence, ...]] = field(
        init=False,
        compare=False,
        hash=False,
        repr=False,
        metadata=meta("The occurrences under a key.", _DERIVED),
    )
    _at: dict[TerminalRef, tuple[Conductor, ...]] = field(
        init=False,
        compare=False,
        hash=False,
        repr=False,
        metadata=meta("The conductors at a terminal.", _DERIVED),
    )

    def __post_init__(self) -> None:
        """Refuse a wrong type or a repeated key; put each set in order and build the indexes."""
        check_fields(self)
        for name in _COLLECTIONS:
            object.__setattr__(self, name, canonical(getattr(self, name), _element_order))
        rails = canonical(_rails(self.supplies), _element_order)
        built = {
            "_occurrences": {item.key: item for item in self.occurrences},
            "_nodes": {item.key: item for item in self.nodes},
            "_conductors": {item.key: item for item in self.conductors},
            "_aspects": {item.key: item for item in self.aspects},
            "_placements": {item.key: item for item in self.placements},
            "_supplies": {item.key: item for item in self.supplies},
            "_rails": {item.key: item for item in rails},
            "_children": _children(self.occurrences),
            "_at": _at(self.conductors),
        }
        for name, index in built.items():
            object.__setattr__(self, name, index)

    def occurrence(self, ref: OccurrenceRef) -> Occurrence | None:
        """The occurrence `ref` names, or None."""
        return self._occurrences.get(ref.key)

    def node(self, ref: NodeRef) -> Node | None:
        """The node `ref` names, or None."""
        return self._nodes.get(ref.key)

    def rail(self, ref: RailRef) -> SupplyRail | None:
        """The supply rail `ref` names, or None."""
        return self._rails.get(ref.key)

    def aspect(self, ref: AspectRef) -> AspectNode | None:
        """The aspect node `ref` names, or None."""
        return self._aspects.get(ref.key)

    def conductor(self, key: Key) -> Conductor | None:
        """The conductor with this key, or None."""
        return self._conductors.get(key)

    def placement(self, key: Key) -> Placement | None:
        """The placement with this key, or None."""
        return self._placements.get(key)

    def supply(self, key: Key) -> Supply | None:
        """The supply with this key, or None."""
        return self._supplies.get(key)

    def children(self, key: Key) -> tuple[Occurrence, ...]:
        """The occurrences directly under `key`, in canonical order; none gives ()."""
        return self._children.get(key, ())

    def conductors_at(self, ref: TerminalRef) -> tuple[Conductor, ...]:
        """The conductors that end at the terminal `ref` names, in canonical order."""
        return self._at.get(ref, ())
