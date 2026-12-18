"""Command line: `api` prints the public surface; `undefined` lists fields with no definition."""

import sys

from elecdef._api import DOORS, render, undefined_fields


def main(argv: list[str]) -> int:
    """Run `api` or `undefined`; any other argument is a usage error (exit 2)."""
    if argv == ["api"]:
        sys.stdout.write(render(DOORS))
    elif argv == ["undefined"]:
        sys.stdout.write("".join(f"{name}\n" for name in undefined_fields(DOORS)))
    else:
        sys.stderr.write("usage: python -m elecdef api | undefined\n")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
