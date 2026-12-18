"""The one base class of the blocks: it checks the kind of each figure and wraps a bare Range."""

from dataclasses import dataclass, field, fields
from typing import Any, ClassVar

from elecdef._fields import check_fields
from elecdef._quantity import Kind, Quantity
from elecdef._range import Range

__all__ = ["Block", "figure"]


def figure(*kinds: Kind, many: bool = False, about: dict[str, str] | None = None) -> Any:  # noqa: ANN401 - dataclasses types field() as Any
    """A block field that holds a figure of one of `kinds`; `many` holds a tuple of Range.

    `about` is the field's `meta(...)` definition, kept beside the kinds.
    """
    return field(
        default=() if many else None, metadata={"kinds": kinds, "many": many, **(about or {})}
    )


def _check_figure(name: str, value: Quantity | Range | None, kinds: tuple[Kind, ...]) -> None:
    """Refuse a filled figure whose kind is not one of `kinds`."""
    if value is None:
        return
    kind = value.unit.kind if isinstance(value, Quantity) else value.kind
    if kind not in kinds:
        message = f"{name} takes {[kind.name for kind in kinds]}, not {kind.name}"
        raise TypeError(message)


@dataclass(frozen=True)
class Block:
    """The base of every block: it refuses a figure of the wrong kind at construction.

    A caller types a block field, or checks isinstance, against this one class for every block.
    """

    needs: ClassVar[tuple[str, ...]] = ()

    def __post_init__(self) -> None:
        """Wrap a bare Range, check every field type, then each figure kind."""
        for item in fields(self):
            if item.metadata.get("many") and isinstance(getattr(self, item.name), Range):
                object.__setattr__(self, item.name, (getattr(self, item.name),))
        check_fields(self)
        for item in fields(self):
            if "kinds" in item.metadata:
                value = getattr(self, item.name)
                for each in value if item.metadata["many"] else (value,):
                    _check_figure(item.name, each, item.metadata["kinds"])
