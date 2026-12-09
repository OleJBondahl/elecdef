"""Fail when a source module is below the per-module coverage floor (E19, D36).

Reads the floor from `[tool.elecdef.coverage]` in `pyproject.toml` and the report from the last
`.coverage` data file, statements and branches together.

Usage (from the repository root, after `just cov`):
    uv run python scripts/cov_floor.py
"""

import json
import subprocess
import sys
import tomllib
from pathlib import Path


def floor(pyproject: str) -> float:
    """The `module_floor` of a pyproject text."""
    return float(tomllib.loads(pyproject)["tool"]["elecdef"]["coverage"]["module_floor"])


def below(report: dict, minimum: float) -> dict[str, float]:
    """The files of a coverage JSON report under `minimum` percent, by path."""
    return {
        name: item["summary"]["percent_covered"]
        for name, item in report["files"].items()
        if item["summary"]["percent_covered"] < minimum
    }


def main() -> int:
    """Run the check in the current directory; return the exit code."""
    argv = [sys.executable, "-m", "coverage", "json", "-o", "-"]
    done = subprocess.run(argv, capture_output=True, text=True, check=True)  # noqa: S603 - fixed argv
    minimum = floor(Path("pyproject.toml").read_text(encoding="utf-8"))
    bad = below(json.loads(done.stdout), minimum)
    for name, percent in sorted(bad.items()):
        sys.stdout.write(f"cov_floor: {name} {percent:.1f}% < {minimum:g}%\n")
    if not bad:
        sys.stdout.write(f"cov_floor: ok (every module at or above {minimum:g}%)\n")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
