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
