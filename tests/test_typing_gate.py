"""D33: the type checker refuses what `tests/typing/refuse.py` lists, and a dead ignore fails."""

import subprocess
import sys
from pathlib import Path

import family

TY = Path(sys.executable).parent / "ty"


def ty(path: Path) -> subprocess.CompletedProcess[str]:
    """Run `ty check` on one file under this project's configuration."""
    argv = [str(TY), "check", "--project", str(family.ROOT), str(path)]
    return subprocess.run(argv, capture_output=True, text=True, check=False)  # noqa: S603 - fixed argv


def test_the_listed_refusals_are_refused_and_the_accepts_hold():
    done = ty(family.ROOT / "tests" / "typing")
    assert done.returncode == 0, done.stdout


def test_an_ignore_that_refuses_nothing_fails(tmp_path):
    probe = tmp_path / "unused.py"
    probe.write_text(
        "X = 1  # ty: ignore[invalid-argument-type] - nothing here\n", encoding="utf-8"
    )
    done = ty(probe)
    assert done.returncode != 0
    assert "unused-ignore-comment" in done.stdout


def test_a_used_ignore_passes(tmp_path):
    probe = tmp_path / "used.py"
    probe.write_text('X: int = "a"  # ty: ignore[invalid-assignment] - refused\n', encoding="utf-8")
    done = ty(probe)
    assert done.returncode == 0, done.stdout
