"""The surface classes of the library and the breach-table check the data-standard gates share."""

import ast
import dataclasses
import decimal
import enum
import importlib
import inspect
import json
import subprocess
import sys
import types
import typing
from collections.abc import Iterator
from pathlib import Path

import family

from elecdef import _api

if typing.TYPE_CHECKING:
    from _typeshed import DataclassInstance

    Dataclass = type[DataclassInstance]
else:
    Dataclass = type


def surface() -> dict[str, type]:
    """Every class in `__all__` of the top level or a door, by qualified name."""
    found: dict[str, type] = {}
    for door in _api.DOORS:
        module = importlib.import_module(door)
        for name in getattr(module, "__all__", ()):
            obj = getattr(module, name)
            if inspect.isclass(obj):
                found[f"{obj.__module__}.{obj.__qualname__}"] = obj
    return found


def dataclasses_of_surface() -> list[Dataclass]:
    """The surface dataclasses, in name order."""
    classes = [c for c in surface().values() if dataclasses.is_dataclass(c)]
    return sorted(classes, key=lambda c: c.__name__)


def enums_of_surface() -> list[type[enum.Enum]]:
    """The surface enums, in name order."""
    classes = [c for c in surface().values() if issubclass(c, enum.Enum)]
    return sorted(classes, key=lambda c: c.__name__)


def hints(cls: type, name: str) -> object:
    """The resolved annotation of one field of a dataclass."""
    return typing.get_type_hints(cls)[name]


def assert_breaches(found: set[str], table: frozenset[str], gate: str) -> None:
    """Strict: a breach not in the table is new, a table entry not found is stale."""
    new, stale = sorted(found - table), sorted(table - found)
    assert not new, f"{gate}: new breaches {new}; fix them (the table only falls)"
    assert not stale, f"{gate}: stale table entries {stale}; delete them"


def _members(annotation: object) -> list[object]:
    """The leaf types of an annotation: unions and `tuple[X, ...]` opened, `None` dropped."""
    origin = typing.get_origin(annotation)
    if origin in {typing.Union, types.UnionType}:
        return [m for a in typing.get_args(annotation) for m in _members(a)]
    if origin is tuple:
        return [m for a in typing.get_args(annotation) if a is not Ellipsis for m in _members(a)]
    return [] if annotation is type(None) else [annotation]


def _allowed_leaf(leaf: object) -> bool:
    """A D10 leaf: `str`, `int`, `bool`, `Decimal`, a library enum or frozen dataclass."""
    if leaf in {str, int, bool, decimal.Decimal}:
        return True
    if not inspect.isclass(leaf) or leaf is enum.Enum:
        return False
    params = getattr(leaf, "__dataclass_params__", None)
    return issubclass(leaf, enum.Enum) or bool(params and params.frozen)


def every_dataclass() -> list[Dataclass]:
    """Every dataclass defined under `src/elecdef`, surface or private, in name order."""
    found = {}
    for path in family.src_files():
        rel = path.relative_to(family.ROOT / "src").with_suffix("")
        module = importlib.import_module(".".join(rel.parts).removesuffix(".__init__"))
        for obj in vars(module).values():
            if (
                inspect.isclass(obj)
                and dataclasses.is_dataclass(obj)
                and obj.__module__ == module.__name__
            ):
                found[f"{obj.__module__}.{obj.__qualname__}"] = obj
    return [found[k] for k in sorted(found)]


def field_key(cls: Dataclass, name: str) -> str:
    """`Class.field`, the form a table names a field in."""
    return f"{cls.__name__}.{name}"


def fields_with_leaf_breach(classes: list[Dataclass] | None = None) -> set[str]:
    """`Class.field` of each init field with an annotation leaf outside D10's list.

    A lookup index is `init=False` (D1, D20) and is the one place a `dict` is held.
    """
    found = set()
    for cls in classes or every_dataclass():
        resolved = typing.get_type_hints(cls)
        for item in dataclasses.fields(cls):
            if item.init and not all(_allowed_leaf(m) for m in _members(resolved[item.name])):
                found.add(field_key(cls, item.name))
    return found


def tuple_fields(classes: list[Dataclass] | None = None) -> set[str]:
    """`Class.field` of each init field whose annotation is a tuple or holds one in a union."""
    found = set()
    for cls in classes or every_dataclass():
        resolved = typing.get_type_hints(cls)
        for item in (each for each in dataclasses.fields(cls) if each.init):
            parts = typing.get_args(resolved[item.name]) or (resolved[item.name],)
            if typing.get_origin(resolved[item.name]) is tuple or any(
                typing.get_origin(p) is tuple for p in parts
            ):
                found.add(field_key(cls, item.name))
    return found


_NAMED = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
_EQ_OFF = {("eq", "False"), ("unsafe_hash", "True")}


def _walk(node: ast.AST, scope: str = "") -> Iterator[tuple[str, ast.AST]]:
    """Every node of a tree with the dotted name of its enclosing class or function."""
    yield scope, node
    for child in ast.iter_child_nodes(node):
        inner = f"{scope}.{child.name}" if isinstance(child, _NAMED) else scope
        yield from _walk(child, inner.lstrip("."))


def src_nodes(root: Path = family.ROOT) -> Iterator[tuple[str, str, ast.AST]]:
    """Every node under `src/elecdef` as (repo-relative path, enclosing scope, node)."""
    for path, tree in family.src_trees(root):
        rel = str(path.relative_to(root))
        for scope, node in _walk(tree):
            yield rel, scope, node


def enum_value_reads(root: Path = family.ROOT) -> set[str]:
    """`path:scope` of each `.value` read that is not `self.value` (the Quantity field)."""
    return {
        f"{rel}:{scope}"
        for rel, scope, node in src_nodes(root)
        if isinstance(node, ast.Attribute)
        and node.attr == "value"
        and not (isinstance(node.value, ast.Name) and node.value.id == "self")
    }


def value_error_raises(root: Path = family.ROOT) -> set[str]:
    """`path:scope` of each `raise ValueError` outside a function named `parse*`."""
    found = set()
    for rel, scope, node in src_nodes(root):
        if not isinstance(node, ast.Raise) or node.exc is None:
            continue
        target = node.exc.func if isinstance(node.exc, ast.Call) else node.exc
        if ast.unparse(target) == "ValueError" and not scope.split(".")[-1].startswith("parse"):
            found.add(f"{rel}:{scope}")
    return found


def equality_definitions(root: Path = family.ROOT) -> set[str]:
    """`path:scope` of each `__eq__` or `__hash__` def, and of `eq=False` or `unsafe_hash=True`."""
    found = set()
    for rel, scope, node in src_nodes(root):
        if isinstance(node, ast.FunctionDef) and node.name in {"__eq__", "__hash__"}:
            found.add(f"{rel}:{scope}")
        if isinstance(node, ast.keyword) and (node.arg, ast.unparse(node.value)) in _EQ_OFF:
            found.add(f"{rel}:{scope}:{node.arg}")
    return found


def _is_member_test(test: ast.expr) -> bool:
    """True for an `x is Enum.MEMBER` test."""
    if isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.ops[0], ast.Is):
        right = test.comparators[0]
        return isinstance(right, ast.Attribute) and isinstance(right.value, ast.Name)
    return False


def _guarded(body: list[ast.stmt]) -> bool:
    """True when the last statement of a branch calls `assert_never`."""
    return bool(body) and "assert_never(" in ast.unparse(body[-1])


def _match_unguarded(node: ast.Match) -> bool:
    """A `match` whose wildcard case lacks `assert_never`."""
    last = node.cases[-1]
    wild = isinstance(last.pattern, ast.MatchAs) and last.pattern.pattern is None
    return wild and not _guarded(last.body)


def _chain_unguarded(node: ast.If) -> bool:
    """An `is`-member chain whose final `else` lacks `assert_never`."""
    chain = node
    while chain.orelse and isinstance(chain.orelse[0], ast.If):
        chain = chain.orelse[0]
    return bool(chain.orelse) and not _guarded(chain.orelse)


def branches_without_assert_never(root: Path = family.ROOT) -> set[str]:
    """`path:scope` of each enum `match` or `is`-member chain whose last branch lacks the guard."""
    found = set()
    for rel, scope, node in src_nodes(root):
        bad = isinstance(node, ast.Match) and _match_unguarded(node)
        bad = bad or (
            isinstance(node, ast.If) and _is_member_test(node.test) and _chain_unguarded(node)
        )
        if bad:
            found.add(f"{rel}:{scope}")
    return found


def noqa_in_src(code: str, root: Path = family.ROOT) -> set[str]:
    """`path:line` of each `# noqa: CODE` comment under `src/elecdef`."""
    found = set()
    for path in family.src_files(root):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if f"noqa: {code}" in line:
                found.add(f"{path.relative_to(root)}:{number}")
    return found


def init_false_breaches(classes: list[Dataclass] | None = None) -> set[str]:
    """`Class.field` of each `init=False` field that is in equality, hash or repr."""
    return {
        field_key(cls, item.name)
        for cls in classes or every_dataclass()
        for item in dataclasses.fields(cls)
        if not item.init and (item.compare or item.hash is not False or item.repr)
    }


_IDENTIFYING = ([], ["key"], ["segments"])


def positional_classes(classes: list[Dataclass] | None = None) -> set[str]:
    """Names of the classes with a positional init field other than one `key` or `segments`."""
    return {
        c.__name__
        for c in classes or dataclasses_of_surface()
        if [f.name for f in dataclasses.fields(c) if f.init and not f.kw_only] not in _IDENTIFYING
    }


def listed_defaults(classes: list[Dataclass] | None = None) -> set[str]:
    """`Class.field` of each default other than `None` or `()`."""
    found = set()
    for cls in classes or every_dataclass():
        for item in dataclasses.fields(cls):
            has = item.default is not dataclasses.MISSING
            if has and item.default is not None and item.default != ():
                found.add(field_key(cls, item.name))
            if item.default_factory is not dataclasses.MISSING:
                found.add(field_key(cls, item.name))
    return found


def banned_members(enums: list[type[enum.Enum]] | None = None) -> set[str]:
    """`Enum.MEMBER` of each member named UNKNOWN, UNSPECIFIED or NOT_STATED."""
    banned = {"UNKNOWN", "UNSPECIFIED", "NOT_STATED"}
    return {
        f"{e.__name__}.{m}"
        for e in enums or enums_of_surface()
        for m in e.__members__
        if m in banned
    }


_TRACE = """
import json, runpy, sys
seen = set()
def tracer(frame, event, arg):
    name = frame.f_code.co_filename
    if "/src/elecdef/" in name:
        if event == "line":
            seen.add(f"{name}:{frame.f_lineno}")
        return tracer
    return tracer if event == "call" else None
for path in sys.argv[1:]:
    ns = runpy.run_path(path)
    sys.settrace(tracer)
    try:
        ns["build"]()
    except TypeError:
        pass
    finally:
        sys.settrace(None)
print(json.dumps(sorted(seen)))
"""


def type_error_sites(root: Path = family.ROOT) -> set[str]:
    """`path:line` of each `raise TypeError` statement under `src/elecdef`."""
    found = set()
    for path, tree in family.src_trees(root):
        for node in ast.walk(tree):
            if isinstance(node, ast.Raise) and ast.unparse(node.exc or node).startswith(
                "TypeError"
            ):
                found.add(f"{path}:{node.lineno}")
    return found


def uncovered_type_errors(fixtures: list[Path], root: Path = family.ROOT) -> set[str]:
    """The `raise TypeError` lines no malformed fixture's `build()` reaches."""
    argv = [sys.executable, "-I", "-c", _TRACE, *map(str, fixtures)]
    done = subprocess.run(argv, capture_output=True, text=True, check=True)  # noqa: S603 - fixed argv
    reached = set(json.loads(done.stdout))
    return type_error_sites(root) - reached


_GENERIC = {tuple, list, dict, set, frozenset, type}


def _bad_annotation(annotation: object, *, is_return: bool) -> str | None:
    """Why an annotation breaks D32, or None."""
    if annotation is typing.Any:
        return "Any"
    if is_return and annotation is object:
        return "bare object return"
    if annotation in _GENERIC:
        return "unparametrised generic"
    for arg in typing.get_args(annotation):
        if arg is not Ellipsis and (why := _bad_annotation(arg, is_return=False)):
            return why
    return None


def _surface_callables() -> Iterator[tuple[str, object]]:
    """Every public function of a door and every public method of a surface class."""
    for door in _api.DOORS:
        module = importlib.import_module(door)
        for name in getattr(module, "__all__", ()):
            obj = getattr(module, name)
            if inspect.isfunction(obj):
                yield f"{door}.{name}", obj
            if inspect.isclass(obj) and obj.__module__.startswith("elecdef"):
                for member, fn in vars(obj).items():
                    fn = getattr(fn, "__func__", fn)
                    if inspect.isfunction(fn) and not member.startswith("_"):
                        yield f"{obj.__qualname__}.{member}", fn


def annotation_breaches() -> set[str]:
    """`owner.name:parameter` of each surface annotation that breaks D32."""
    found = set()
    for owner, fn in _surface_callables():
        for name, annotation in typing.get_type_hints(fn).items():
            if _bad_annotation(annotation, is_return=name == "return"):
                found.add(f"{owner}:{name}")
    for cls in dataclasses_of_surface():
        for name, annotation in typing.get_type_hints(cls).items():
            if _bad_annotation(annotation, is_return=False):
                found.add(f"{cls.__name__}:{name}")
    return found
