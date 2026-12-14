"""D25: the concept table of the system door is data; each row is BUILT or RESERVED."""

import enum
import importlib
import inspect
from collections.abc import Callable

import pytest

from elecdef import _api
from elecdef._sysconcepts import CONCEPTS, Concept, Status, reserved
from elecdef.system import NotSupported

DOOR = "elecdef.system"


def door_names() -> set[str]:
    """Each class of the system door, and each member of its enums as `Enum.MEMBER`."""
    module = importlib.import_module(DOOR)
    names = set()
    for name in module.__all__:
        obj = getattr(module, name)
        names.add(name)
        if inspect.isclass(obj) and issubclass(obj, enum.Enum):
            names |= {f"{name}.{member}" for member in obj.__members__}
    return names


def missing_rows(table: tuple[Concept, ...]) -> set[str]:
    """The door names `table` has no BUILT row for, and the BUILT rows naming no door name."""
    built = {row.name for row in table if row.status is Status.BUILT}
    return built ^ door_names()


def silent(refuse: Callable[[str, tuple[Concept, ...]], None]) -> list[str]:
    """The RESERVED rows whose name `refuse` accepts without raising NotSupported."""
    found = []
    for row in CONCEPTS:
        if row.status is not Status.RESERVED:
            continue
        try:
            refuse(row.name, CONCEPTS)
        except NotSupported:
            continue
        found.append(row.name)
    return found


def test_every_class_and_member_of_the_door_is_a_built_row() -> None:
    assert door_names()
    assert missing_rows(CONCEPTS) == set()


def test_a_class_without_a_row_is_found() -> None:
    table = tuple(row for row in CONCEPTS if row.name != "Key")
    assert missing_rows(table) == {"Key"}


def test_the_table_equals_the_snapshot_names_of_the_door() -> None:
    lines = (_api_snapshot()).splitlines()
    start = lines.index(f"## {DOOR}") + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    heads = [
        line.split("(")[0].removeprefix("class ") for line in lines[start:end] if line[:1].isalpha()
    ]
    classes = {row.name for row in CONCEPTS if row.status is Status.BUILT and "." not in row.name}
    assert set(heads) == classes


def _api_snapshot() -> str:
    return _api.render((DOOR,))


@pytest.mark.parametrize(
    "row", [r for r in CONCEPTS if r.status is Status.RESERVED], ids=lambda r: r.name
)
def test_each_reserved_row_raises_not_supported_with_its_name(row: Concept) -> None:
    with pytest.raises(NotSupported) as raised:
        reserved(row.name)
    assert raised.value.args == (row.name,)
    assert isinstance(raised.value, TypeError)


def test_a_built_name_or_an_unknown_one_is_not_refused() -> None:
    reserved("Key")
    reserved("NoSuchConcept")


def test_a_silent_reserved_name_is_found() -> None:
    assert silent(reserved) == []
    muted = silent(lambda name, table: None)  # noqa: ARG005 - the planted silent refusal
    assert muted == [r.name for r in CONCEPTS if r.status is Status.RESERVED]
    assert muted


def test_a_reserved_name_is_no_name_of_the_door() -> None:
    module = importlib.import_module(DOOR)
    for row in CONCEPTS:
        if row.status is Status.RESERVED:
            assert not hasattr(module, row.name)
            with pytest.raises(NotSupported, match=row.name):
                reserved(row.name)
