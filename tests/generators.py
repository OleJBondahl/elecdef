"""Hypothesis generators for every surface dataclass (D35): built from the field annotations."""

import dataclasses
import functools
import types
import typing
from decimal import Decimal
from enum import Enum
from typing import TYPE_CHECKING, Any

from hypothesis import HealthCheck, settings
from hypothesis import strategies as st
from shape import dataclasses_of_surface, enums_of_surface, hints

if TYPE_CHECKING:
    from hypothesis.strategies import SearchStrategy

from refdef import Aspect, Designation, Level

from elecdef import At, Block, Quantity, Range, Role, Unit
from elecdef.system import Key

settings.register_profile(
    "data-laws",
    derandomize=True,
    database=None,
    max_examples=25,
    deadline=None,
    suppress_health_check=list(HealthCheck),
)
settings.load_profile("data-laws")

_DECIMALS = st.decimals(
    min_value=-1000, max_value=1000, places=2, allow_nan=False, allow_infinity=False
)
_TEXT = st.text(alphabet="abcXYZ0123/+-." + chr(0xE9), max_size=5)
_INTS = st.integers(min_value=0, max_value=12)
_SEGMENT = st.text(alphabet="abcXYZ0123/+-." + chr(0xE9), min_size=1, max_size=5)
_UNION = (typing.Union, types.UnionType)
_ENDS = ("min", "nom", "typ", "max")


@functools.cache
def quantity_of(*kinds: object) -> SearchStrategy[Quantity]:
    """A Quantity whose unit is of one of `kinds` (any kind when none is named)."""
    units = [unit for unit in Unit if not kinds or unit.kind in kinds]
    return st.builds(Quantity, _DECIMALS, st.sampled_from(units))


def _condition_key(cond: object) -> object:
    if isinstance(cond, Quantity):
        return cond.unit.kind
    return cond.kind if isinstance(cond, Range) else type(cond)


def _distinct(conds: list[Any]) -> At:
    """An At from the first condition of each kind."""
    return At(*{_condition_key(c): c for c in reversed(conds)}.values())


@functools.cache
def _conditions() -> SearchStrategy[At]:
    enums = [st.sampled_from(list(e)) for e in enums_of_surface()]
    cond = st.one_of(quantity_of(), *enums)
    return st.lists(cond, max_size=2).map(_distinct)


@functools.cache
def range_of(*kinds: object) -> SearchStrategy[Range]:
    """A Range of one of `kinds` (any kind when none is named), up to four ends."""

    @st.composite
    def build(draw: st.DrawFn) -> Range:
        kind = draw(st.sampled_from(kinds or tuple({unit.kind for unit in Unit})))
        ends = draw(st.lists(st.sampled_from(_ENDS), min_size=1, unique=True))
        values = {name: draw(quantity_of(kind)) for name in ends}
        role = draw(st.sampled_from(list(Role)))
        return Range(role, at=draw(_conditions()), **values)

    return build()


def _arm(arm: Any, kinds: tuple[object, ...]) -> SearchStrategy[object]:
    if arm is Quantity and kinds:
        return quantity_of(*kinds)
    if arm is Range and kinds:
        return range_of(*kinds)
    return _for(arm)


def _for(hint: Any) -> SearchStrategy[object]:
    """A strategy for one annotation, class references resolved lazily."""
    origin = typing.get_origin(hint)
    args = typing.get_args(hint)
    if origin in _UNION:
        return st.one_of(*[_for(arm) for arm in args])
    if hint is type(None):
        return st.none()
    if origin is tuple:
        return st.lists(_for(args[0]), max_size=2).map(tuple)
    if origin is frozenset:
        return st.lists(_for(args[0]), max_size=2).map(frozenset)
    return _leaf(hint)


def _leaf(hint: Any) -> SearchStrategy[object]:
    """A strategy for a Block, a plain type, an enum, or a class registered later."""
    if hint is Block:
        return st.deferred(
            lambda: st.one_of(*[g for c, g in GENERATORS.items() if issubclass(c, Block)])
        )
    simple = {bool: st.booleans(), int: _INTS, str: _TEXT, Decimal: _DECIMALS}
    if hint in simple:
        return simple[hint]
    if isinstance(hint, type) and issubclass(hint, Enum):
        return st.sampled_from(list(hint))
    return st.deferred(lambda: GENERATORS[hint])


def fields(cls: type) -> list[dataclasses.Field[Any]]:
    """The fields of a dataclass."""
    return list(dataclasses.fields(cls))  # ty: ignore[invalid-argument-type] - cls is a dataclass


def _field(cls: type, item: dataclasses.Field) -> SearchStrategy[object]:
    hint = hints(cls, item.name)
    kinds = tuple(item.metadata.get("kinds", ()))
    if not kinds:
        return _for(hint)
    if typing.get_origin(hint) is tuple:
        return st.lists(_arm(typing.get_args(hint)[0], kinds), max_size=2).map(tuple)
    return st.one_of(*[_arm(arm, kinds) for arm in typing.get_args(hint)])


def _attempt(cls: type, kwargs: dict[str, object]) -> object | None:
    """The value, or None when the fields together are refused (a cross-field rule)."""
    try:
        return cls(**kwargs)
    except TypeError:
        return None


def auto(cls: type) -> SearchStrategy[object]:
    parts = {item.name: _field(cls, item) for item in fields(cls) if item.init}
    built = st.fixed_dictionaries(parts).map(lambda kwargs: _attempt(cls, kwargs))
    return built.filter(lambda value: value is not None)


def _designations() -> SearchStrategy[Designation]:
    aspects = st.sampled_from([Aspect.FUNCTION, Aspect.PRODUCT, Aspect.LOCATION])
    level = st.builds(Level, aspects, st.just("K"), st.integers(min_value=1, max_value=9))
    return st.lists(level, max_size=2).map(tuple).map(lambda levels: Designation(levels))


def _hand() -> dict[type, SearchStrategy[object]]:
    """The classes whose constructor the annotations alone do not describe."""
    return {
        Quantity: quantity_of(),
        Range: range_of(),
        At: _conditions(),
        Block: st.just(Block()),
        Designation: _designations(),
        Key: st.lists(_SEGMENT, min_size=1, max_size=2).map(tuple).map(Key),
    }


GENERATORS: dict[type, SearchStrategy[object]] = {}
GENERATORS.update({cls: auto(cls) for cls in dataclasses_of_surface()})
GENERATORS.update(_hand())
