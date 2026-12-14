"""D17 and D27: a retired name never exists again, and a persisted name is not removed unretired."""

import importlib.util
import sys
from pathlib import Path

import family

SCRIPT = family.ROOT / "scripts" / "shape_guard.py"
_spec = importlib.util.spec_from_file_location("shape_guard", SCRIPT)
assert _spec is not None
assert _spec.loader is not None
guard = importlib.util.module_from_spec(_spec)
sys.modules["shape_guard"] = guard
_spec.loader.exec_module(guard)

ENUM = "from enum import Enum\n\nclass Colour(Enum):\n    RED = 1\n"
OLD = ENUM + "    BLUE = 2\n\nclass Terminal:\n    marking: str\n    side: str\n"
NEW = ENUM + "\nclass Terminal:\n    marking: str\n"


def sources(root: Path = family.ROOT) -> list[str]:
    """The text of each source file."""
    return [p.read_text(encoding="utf-8") for p in sorted((root / "src" / "elecdef").rglob("*.py"))]


def test_persisted_names_are_classes_fields_and_members():
    assert guard.persisted([OLD]) == {
        "Colour", "Colour.RED", "Colour.BLUE", "Terminal", "Terminal.marking", "Terminal.side",
    }  # fmt: skip


def test_no_retired_name_exists():
    rows = guard.retired((family.ROOT / "docs" / "retired.toml").read_text(encoding="utf-8"))
    assert guard.reused(guard.persisted(sources()), rows) == []


def test_a_retired_name_that_exists_is_found():
    assert guard.reused(guard.persisted([OLD]), {"Colour.BLUE"}) == ["Colour.BLUE"]


def test_a_removed_name_with_no_row_is_found():
    old, new = guard.persisted([OLD]), guard.persisted([NEW])
    assert guard.gone(old, new, set()) == ["Colour.BLUE", "Terminal.side"]
    assert guard.gone(old, new, {"Colour.BLUE", "Terminal.side"}) == []


def test_the_guard_passes_on_this_tree():
    assert guard.check("v0.9.0") is None


def test_a_retired_row_is_a_list_of_text():
    assert guard.retired('retired = ["Colour.BLUE"]') == {"Colour.BLUE"}
