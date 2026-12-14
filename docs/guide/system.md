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
