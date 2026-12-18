"""The surface printer: `render` lists every door's `__all__` with signatures and docstrings."""

import annotationlib
import dataclasses
import enum
import importlib
import inspect

DOORS: tuple[str, ...] = (
    "elecdef",
    "elecdef.vocab",
    "elecdef.connections",
    "elecdef.terminals",
    "elecdef.supply",
    "elecdef.plc",
    "elecdef.tables",
    "elecdef.terminal_block",
    "elecdef.fuse",
    "elecdef.conductor",
    "elecdef.cable",
    "elecdef.connector",
    "elecdef.computer",
    "elecdef.system",
)


def _signature(obj: object) -> str:
    """The signature as source text, so 3.14 and 3.15 print the same bytes."""
    return str(inspect.signature(obj, annotation_format=annotationlib.Format.STRING))  # ty: ignore[invalid-argument-type] - obj is callable here


def _head(name: str, obj: object) -> str:
    """The first line of a name's entry."""
    if isinstance(obj, type) and issubclass(obj, enum.Enum | BaseException):
        return f"class {name}"
    if isinstance(obj, type) and dataclasses.is_dataclass(obj):
        return f"class {name}{_signature(obj)}"
    if callable(obj):
        return f"{name}{_signature(obj)}"
    return f"{name}: {type(obj).__name__}"


def _fields(obj: object) -> list[dataclasses.Field]:
    """The fields of a dataclass name, none for any other name."""
    if isinstance(obj, type) and dataclasses.is_dataclass(obj):
        return list(dataclasses.fields(obj))
    return []


def _entry(name: str, obj: object) -> list[str]:
    """A name's head, its docstring and field definitions indented four spaces, a blank line."""
    doc = inspect.getdoc(obj if callable(obj) else type(obj)) or ""
    defined = [
        f"    field {item.name}: {item.metadata['definition']}"
        for item in _fields(obj)
        if "definition" in item.metadata
    ]
    return [_head(name, obj), *(f"    {line}".rstrip() for line in doc.splitlines()), *defined, ""]


def undefined_fields(doors: tuple[str, ...]) -> tuple[str, ...]:
    """Return `Class.field` for each dataclass field of `doors` with no definition, sorted."""
    found: set[str] = set()
    for door in doors:
        module = importlib.import_module(door)
        for name in module.__all__:
            obj = getattr(module, name)
            found |= {
                f"{obj.__qualname__}.{item.name}"
                for item in _fields(obj)
                if "definition" not in item.metadata
            }
    return tuple(sorted(found))


def render(doors: tuple[str, ...]) -> str:
    """Return the public surface of `doors` as text: deterministic, one final newline."""
    lines: list[str] = []
    for door in doors:
        module = importlib.import_module(door)
        lines.append(f"## {door}")
        for name in sorted(module.__all__):
            lines += _entry(name, getattr(module, name))
    return "\n".join(lines).rstrip("\n") + "\n"
