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
