"""The one construction check: every init field of a dataclass is of its annotated type."""

import functools
import types
import typing
from dataclasses import fields
from typing import Any

__all__ = ["check_fields"]

_UNION = (typing.Union, types.UnionType)


@functools.cache
def _hints(cls: type) -> dict[str, Any]:
    """The resolved annotations of a class, read once."""
    return typing.get_type_hints(cls)


def _fits(value: object, hint: type) -> bool:
    """True when `value` is of the annotated type; a bool is not an int."""
    origin, args = typing.get_origin(hint), typing.get_args(hint)
    if origin in _UNION:
        return any(_fits(value, arm) for arm in args)
    if hint is type(None):
        return value is None
    if origin in (tuple, frozenset):
        return (
            isinstance(value, tuple | frozenset)
            and isinstance(value, origin)
            and all(_fits(item, args[0]) for item in value)
        )
    if hint is int:
        return isinstance(value, int) and not isinstance(value, bool)
    return isinstance(value, hint)


def check_fields(obj: object) -> None:
    """Raise TypeError naming the class and field when an init field is not of its annotation."""
    cls = type(obj)
    hints = _hints(cls)
    for item in (each for each in fields(obj) if each.init):  # ty: ignore[invalid-argument-type] - callers are dataclass instances
        value = getattr(obj, item.name)
        if not _fits(value, hints[item.name]):
            message = f"{cls.__name__}.{item.name} takes {hints[item.name]}, not {type(value)}"
            raise TypeError(message)
