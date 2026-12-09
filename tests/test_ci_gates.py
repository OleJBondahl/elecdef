"""D22 and D36: the hash-seed check and the per-module coverage floor can fail."""

import importlib.util
import sys

import family


def load(name: str):
    """Import a script of `scripts/` by name."""
    path = family.ROOT / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


seed_check = load("seed_check")
cov_floor = load("cov_floor")
SET_ORDER = [sys.executable, "-c", "print(list({'a', 'b', 'c', 'd', 'e', 'f'}))"]


def test_the_surface_printer_ignores_the_hash_seed():
    assert not seed_check.seed_dependent(seed_check.DEFAULT)


def test_a_set_order_output_depends_on_the_hash_seed():
    assert seed_check.seed_dependent(SET_ORDER)


def test_the_floor_is_read_from_pyproject():
    text = (family.ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert cov_floor.floor(text) == 95.0


def test_a_module_under_the_floor_is_found():
    report = {
        "files": {
            "a.py": {"summary": {"percent_covered": 100.0}},
            "b.py": {"summary": {"percent_covered": 94.9}},
        }
    }
    assert cov_floor.below(report, 95.0) == {"b.py": 94.9}
    assert cov_floor.below(report, 90.0) == {}
