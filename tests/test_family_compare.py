"""`scripts/family_compare.py` names each family file that differs or is missing elsewhere."""

import shutil
import subprocess
import sys
from pathlib import Path

import family
import pytest

SCRIPT = family.ROOT / "scripts" / "family_compare.py"
FILES = ["a.txt", "sub/b.txt"]


def _tree(root: Path, extra: str = "") -> Path:
    for name in FILES:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(f"{name}\n{extra if name == 'a.txt' else ''}", encoding="utf-8")
    return root


def _pair(tmp_path: Path) -> tuple[Path, Path]:
    here = _tree(tmp_path / "here")
    (here / "scripts").mkdir()
    shutil.copy2(SCRIPT, here / "scripts" / SCRIPT.name)
    (here / "scripts" / "family_files.txt").write_text("# list\n\na.txt\nsub/b.txt\n")
    return here, _tree(tmp_path / "other")


def run(here: Path, other: Path) -> tuple[int, str]:
    done = subprocess.run(  # noqa: S603 - runs a copy of the repository's own script
        [sys.executable, str(here / "scripts" / SCRIPT.name), str(other)],
        capture_output=True,
        text=True,
        check=False,
    )
    return done.returncode, done.stdout


def test_identical_trees_report_the_count(tmp_path):
    here, other = _pair(tmp_path)
    assert run(here, other) == (0, "family: identical (2 files)\n")


def test_one_byte_of_difference_names_the_file(tmp_path):
    here, other = _pair(tmp_path)
    (other / "sub" / "b.txt").write_text("sub/b.txt\nx", encoding="utf-8")
    assert run(here, other) == (1, "family: DIFFERENT sub/b.txt\n")


def test_a_missing_file_fails(tmp_path):
    here, other = _pair(tmp_path)
    (other / "a.txt").unlink()
    assert run(here, other) == (1, "family: DIFFERENT a.txt\n")


def test_the_list_names_itself():
    listing = family.ROOT / "scripts" / "family_files.txt"
    assert "scripts/family_files.txt" in listing.read_text(encoding="utf-8").split()


def _lib(root: Path, *, imports: str, deps: str, src: str) -> Path:
    """A one-module library tree with the given `imports`, `dependencies` and module text."""
    (root / "src" / "lib").mkdir(parents=True)
    (root / "src" / "lib" / "mod.py").write_text(src, encoding="utf-8")
    (root / "pyproject.toml").write_text(
        f'[project]\nname = "lib"\ndependencies = {deps}\n[tool.family]\nimports = {imports}\n',
        encoding="utf-8",
    )
    return root


def test_f1_and_f13_follow_the_imports_list(tmp_path):
    ok = _lib(
        tmp_path / "ok", imports='["refdef"]', deps='["refdef==0.4.0"]', src="import refdef\n"
    )
    family.gate_f1(ok)
    family.gate_f13(ok)
    alone = _lib(tmp_path / "alone", imports="[]", deps="[]", src="import refdef\n")
    with pytest.raises(AssertionError, match="F1"):
        family.gate_f1(alone)
    with pytest.raises(AssertionError, match="F13"):
        family.gate_f13(alone)
    ranged = _lib(tmp_path / "ranged", imports='["refdef"]', deps='["refdef>=0.4"]', src="")
    with pytest.raises(AssertionError, match="F1"):
        family.gate_f1(ranged)


def test_family_hash_fails_on_one_character(tmp_path):
    import test_family_rules as rules

    (tmp_path / "RULES.md").write_text(
        (family.ROOT / "RULES.md")
        .read_text(encoding="utf-8")
        .replace("frozen dataclass", "frozen dataclasss", 1),
        encoding="utf-8",
    )
    with pytest.raises(AssertionError):
        rules.check_family_rules(tmp_path)
