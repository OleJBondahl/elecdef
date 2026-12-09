"""Fail when a command's stdout depends on the hash seed (D22).

Usage (from the repository root):
    uv run python scripts/seed_check.py            # `python -m elecdef api`, seeds 0 and 1
"""

import os
import subprocess
import sys

SEEDS = ("0", "1")
DEFAULT = [sys.executable, "-m", "elecdef", "api"]


def output(argv: list[str], seed: str) -> bytes:
    """The stdout bytes of a command run under one `PYTHONHASHSEED`."""
    env = {**os.environ, "PYTHONHASHSEED": seed}
    return subprocess.run(argv, capture_output=True, check=True, env=env).stdout  # noqa: S603 - argv is fixed by the caller


def seed_dependent(argv: list[str]) -> bool:
    """True when the command's bytes differ between the two seeds."""
    return len({output(argv, seed) for seed in SEEDS}) > 1


def main() -> int:
    """Run the check on the surface printer; return the exit code."""
    if seed_dependent(DEFAULT):
        sys.stdout.write("seed_check: `python -m elecdef api` differs between hash seeds\n")
        return 1
    sys.stdout.write(f"seed_check: ok (identical bytes under seeds {', '.join(SEEDS)})\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
