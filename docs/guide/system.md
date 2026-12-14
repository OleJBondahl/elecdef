# System

This page shows `elecdef.system`: the keys, references and enums a system of occurrences is built from.

## Keys and references

A `Key` holds one or more text segments, outermost first. Each is non-empty and free of control characters; the text is NFC. A reference names its target kind in its type.

```python
from elecdef.system import AspectRef, Key, NodeRef, OccurrenceRef, RailRef

key = Key(("cabinet", "k1"))
assert key.segments == ("cabinet", "k1")
assert OccurrenceRef(key).key == key
assert NodeRef(key) != RailRef(key) and AspectRef(key).key == key
```

## Enums and the refusal of a reserved concept

```python
from elecdef.system import ConductorType, ContainerRole, NotSupported

assert [role.name for role in ContainerRole] == ["CIRCUIT_GROUP", "GROUP", "UNIT", "SYSTEM"]
assert ConductorType.CORE.name == "CORE"
assert issubclass(NotSupported, TypeError)
```

## Terminals, occurrences, nodes and conductors

A `TerminalRef` names one terminal of an occurrence by its marking and side; `side=None` is exact and means the block has one side. An `Occurrence` is one use of a product, a block or a `Container`; the container holds the boundary terminals. A `Node` lists the terminals the engineer declares to be one electrical node. A `Conductor` joins two terminals, has no direction (its ends are stored in canonical order) and is a CORE only when it names its carrier.

```python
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
from elecdef.terminals import Terminal, TerminalRole

relay = Occurrence(Key(("cabinet", "k1")), of=Coil())
board = Occurrence(
    Key(("cabinet",)),
    of=Container(role=ContainerRole.UNIT, interface=(Terminal("X1", TerminalRole.SIGNAL),)),
)
assert relay.installed and relay.designation is None
a = TerminalRef(at=OccurrenceRef(relay.key), marking="A1")
b = TerminalRef(at=OccurrenceRef(board.key), marking="X1")
wire = Conductor(Key(("w1",)), a=b, b=a, kind=ConductorType.WIRE)
assert wire == Conductor(Key(("w1",)), a=a, b=b, kind=ConductorType.WIRE)
assert Node(Key(("n1",)), terminals=(b, a)) == Node(Key(("n1",)), terminals=(a, b))
```

## Structure, supply and the system

An `AspectNode` is a node of one view (function, location or product) and a `Placement` puts an occurrence in it. A `Supply` has a current kind and `SupplyRail`s; a rail's voltage is a `Quantity` of voltage (zero and a negative value are allowed). A `System` holds six collections, each a set in canonical order: a repeated key is a `TypeError`. Its lookups read indexes built once, and return the element or `None`.

```python
from refdef import Aspect

from elecdef import Coil, Quantity
from elecdef.system import (
    AspectNode,
    AspectRef,
    Key,
    Occurrence,
    OccurrenceRef,
    Placement,
    RailRef,
    Supply,
    SupplyRail,
    System,
)
from elecdef.vocab import Current

relay = Occurrence(Key(("cabinet", "k1")), of=Coil())
view = AspectNode(Key(("function",)), aspect=Aspect.FUNCTION, label="Motor start")
placed = Placement(Key(("p1",)), occurrence=OccurrenceRef(relay.key), aspect=AspectRef(view.key))
rail = SupplyRail(Key(("s1", "24")), name="24 V", voltage=Quantity.parse("24 V"))
supply = Supply(Key(("s1",)), current=Current.DC, rails=(rail,))
system = System(occurrences=(relay,), aspects=(view,), placements=(placed,), supplies=(supply,))
assert system.occurrence(OccurrenceRef(relay.key)) == relay
assert system.rail(RailRef(rail.key)) == rail
assert system.children(Key(("cabinet",))) == (relay,)
assert system.supply(Key(("absent",))) is None
assert System(occurrences=(relay,), aspects=(view,)) == System(aspects=(view,), occurrences=(relay,))
```

## A worked example and `check`

A switch drives a relay coil; a strip terminal, a cable and a board complete the circuit. The parts are invented. `check` reports structure only: a key that names nothing, and a terminal an occurrence does not hold.

```python
from elecdef import Coil, Device, IssueCode, Quantity, TerminalBlock, check
from elecdef.cable import Cable, Core
from elecdef.system import (
    Conductor,
    ConductorType,
    Container,
    ContainerRole,
    Key,
    Node,
    Occurrence,
    OccurrenceRef,
    Supply,
    SupplyRail,
    System,
    TerminalRef,
)
from elecdef.terminal_block import Level
from elecdef.terminals import Terminal, TerminalRole
from elecdef.vocab import Current, LevelKind, Potential


def at(name: str, marking: str) -> TerminalRef:
    return TerminalRef(at=OccurrenceRef(Key(("board", name))), marking=marking)


switch = Device(terminals=(Terminal("1", TerminalRole.SIGNAL), Terminal("2", TerminalRole.SIGNAL)))
strip = TerminalBlock(levels=(Level("1", Potential.L, LevelKind.FEED_THROUGH),))
board = Container(role=ContainerRole.UNIT, interface=(Terminal("X1", TerminalRole.SUPPLY),))
parts = {"s1": switch, "k1": Coil(), "x1": strip, "w1": Cable(cores=(Core(number=1), Core(number=2)))}
occurrences = tuple(Occurrence(Key(("board", name)), of=part) for name, part in parts.items())
rail = SupplyRail(Key(("rail", "24")), name="24 V", voltage=Quantity.parse("24 V"), strips=(Key(("board", "x1")),))
system = System(
    occurrences=(Occurrence(Key(("board",)), of=board), *occurrences),
    nodes=(Node(Key(("n1",)), terminals=(at("s1", "2"), at("k1", "A1"))),),
    conductors=(
        Conductor(Key(("c1",)), a=at("s1", "2"), b=at("k1", "A1"), kind=ConductorType.WIRE),
        Conductor(
            Key(("c2",)),
            a=at("w1", "1"),
            b=at("x1", "1"),
            kind=ConductorType.CORE,
            carrier=Key(("board", "w1")),
        ),
    ),
    supplies=(Supply(Key(("s",)), current=Current.DC, rails=(rail,)),),
)
assert check(system) == ()
broken = Node(Key(("n2",)), terminals=(at("k1", "99"), at("absent", "1")))
codes = [issue.code for issue in check(System(occurrences=system.occurrences, nodes=(broken,)))]
assert codes == [IssueCode.DANGLING_KEY, IssueCode.UNKNOWN_TERMINAL]
```
