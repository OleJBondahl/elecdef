"""The concept table of the system layer: each name is BUILT or RESERVED, with a reference text."""

from dataclasses import dataclass
from enum import Enum, auto

from elecdef._syskey import NotSupported


class Status(Enum):
    """Whether a concept is built or only reserved."""

    BUILT = auto()
    RESERVED = auto()


@dataclass(frozen=True, slots=True)
class Concept:
    """One row: a concept's name, its status and a free text that says what it is."""

    name: str
    status: Status
    text: str


_BUILT = {
    "Key": "the place of an element in the structure, as text segments",
    "OccurrenceRef": "a reference that names an occurrence",
    "NodeRef": "a reference that names a node",
    "RailRef": "a reference that names a supply rail",
    "AspectRef": "a reference that names an aspect node",
    "ContainerRole": "the structural level a container stands for",
    "ContainerRole.CIRCUIT_GROUP": "a group of devices that form one circuit",
    "ContainerRole.GROUP": "a group of things placed together",
    "ContainerRole.UNIT": "a self-contained part of the system with its own boundary",
    "ContainerRole.SYSTEM": "the whole system",
    "ConductorType": "the construction of a conductor",
    "ConductorType.WIRE": "a single insulated conductor",
    "ConductorType.CORE": "a conductor inside a cable",
    "ConductorType.BUSBAR": "a rigid bar that carries current",
    "ConductorType.TRACE": "a conductor path on a printed board",
    "ConductorType.BRIDGE": "a link between adjacent terminals of one strip",
    "TerminalRef": "a reference to one terminal of an occurrence by marking and side",
    "Container": "a structural level of the system with its boundary terminals",
    "Occurrence": "one use of a product, a block or a container at a place in the system",
    "Node": "terminals the engineer declares to be one electrical node",
    "Conductor": "a conductor between two terminals, with no direction",
    "AspectNode": "a node of one view of the system: function, location or product",
    "Placement": "an occurrence placed in an aspect node",
    "Supply": "what powers the system: its current kind, rails and entry",
    "SupplyRail": "a rail of a supply with its nominal voltage",
    "System": "the occurrences, nodes, conductors, aspects, placements and supplies of one system",
    "NotSupported": "the refusal of a reserved concept, naming it",
}
_RESERVED = {
    "Assembly": "several products ordered and placed as one",
    "Variant": "an alternative build of the same system, beyond built in or only drawn",
    "PhaseGroup": "the phases a terminal belongs to",
    "SignalNode": "a node that carries a signal",
    "BusNode": "a node that carries a data bus",
    "ProtocolNode": "a node that carries a protocol",
    "ScreenCore": "the screen of a cable used as a conductor",
    "HarnessBlock": "a bundle of conductors laid as one",
    "FaultCurrent": "the current a fault drives through a path",
    "Capacity": "the load a path or a part can carry",
    "Coupling": "an effect of one conductor on another",
    "DictionaryId": "an identifier from an external dictionary of concepts",
}
CONCEPTS: tuple[Concept, ...] = (
    *(Concept(name, Status.BUILT, note) for name, note in _BUILT.items()),
    *(Concept(name, Status.RESERVED, note) for name, note in _RESERVED.items()),
)


def reserved(name: str, table: tuple[Concept, ...] = CONCEPTS) -> None:
    """Raise NotSupported(name) when `table` holds `name` as RESERVED; else return."""
    if any(row.name == name and row.status is Status.RESERVED for row in table):
        raise NotSupported(name)
