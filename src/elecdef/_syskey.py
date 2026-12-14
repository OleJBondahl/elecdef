"""The key and the references of the system layer, its two enums and its refusal."""

from dataclasses import dataclass, field
from enum import Enum, auto

from elecdef._fields import check_fields
from elecdef._sysbase import meta, text

__all__ = [
    "AspectRef",
    "ConductorType",
    "ContainerRole",
    "Key",
    "NodeRef",
    "NotSupported",
    "OccurrenceRef",
    "RailRef",
]

_KEY = meta("The key of the element this reference names.", "Key")


SEP = "\x00"  # a control character, which no key segment or marking may hold


def key_order(key: Key) -> str:
    """The text a key sorts by: its segments joined by a separator no segment can hold."""
    return SEP.join(key.segments)


class NotSupported(TypeError):  # noqa: N818 - the name is fixed by the design
    """A concept the library reserves but does not build; its message is the concept's name."""


class ContainerRole(Enum):
    """The structural level a container stands for."""

    CIRCUIT_GROUP = auto()
    GROUP = auto()
    UNIT = auto()
    SYSTEM = auto()


class ConductorType(Enum):
    """What construction of conductor a conductor is."""

    WIRE = auto()
    CORE = auto()
    BUSBAR = auto()
    TRACE = auto()
    BRIDGE = auto()


@dataclass(frozen=True, slots=True)
class Key:
    """An element's place in the structure: one or more text segments, outermost first."""

    segments: tuple[str, ...] = field(
        metadata=meta(
            "The text segments of the key, outermost first.",
            "tuple of str, at least one; each non-empty, NFC, no control character",
        )
    )

    def __post_init__(self) -> None:
        """Refuse a wrong type, no segment, an empty segment or a control character; make NFC."""
        check_fields(self)
        if not self.segments:
            message = "a Key holds at least one segment"
            raise TypeError(message)
        object.__setattr__(self, "segments", tuple(text(segment) for segment in self.segments))


@dataclass(frozen=True, slots=True)
class OccurrenceRef:
    """A reference to an occurrence."""

    key: Key = field(metadata=_KEY)

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type."""
        check_fields(self)


@dataclass(frozen=True, slots=True)
class NodeRef:
    """A reference to a node."""

    key: Key = field(metadata=_KEY)

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type."""
        check_fields(self)


@dataclass(frozen=True, slots=True)
class RailRef:
    """A reference to a supply rail."""

    key: Key = field(metadata=_KEY)

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type."""
        check_fields(self)


@dataclass(frozen=True, slots=True)
class AspectRef:
    """A reference to an aspect node."""

    key: Key = field(metadata=_KEY)

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type."""
        check_fields(self)
