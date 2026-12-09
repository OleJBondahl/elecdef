"""Fail when a persisted name (class, field, enum member) is gone since the last tag, unretired.

A persisted name is written by the text form (D17, D27). A removed name needs a row in
`docs/retired.toml`; the release guard holds the bump. A retired name is never reused.

Usage (from the repository root):
    uv run python scripts/shape_guard.py
"""

import ast
import subprocess
import sys
import tomllib
from pathlib import Path

SRC = "src/elecdef"
RETIRED = Path("docs/retired.toml")
_ENUM_BASES = {"Enum", "Vocab", "IntEnum", "StrEnum"}


def _is_enum(node: ast.ClassDef) -> bool:
    """True when a base of the class is a known enum base by name."""
    return any(ast.unparse(base).split(".")[-1] in _ENUM_BASES for base in node.bases)


def _class_names(node: ast.ClassDef) -> set[str]:
    """`Class`, `Class.field` for annotated fields and `Class.MEMBER` for enum members."""
    found = {node.name}
    for stmt in node.body:
        if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
            found.add(f"{node.name}.{stmt.target.id}")
        if _is_enum(node) and isinstance(stmt, ast.Assign):
            found |= {f"{node.name}.{t.id}" for t in stmt.targets if isinstance(t, ast.Name)}
    return found


def persisted(sources: list[str]) -> set[str]:
    """The persisted names of public classes in source texts: no leading underscore."""
    found: set[str] = set()
    for text in sources:
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
                found |= {n for n in _class_names(node) if not n.split(".")[-1].startswith("_")}
    return found


def retired(text: str) -> set[str]:
    """The names listed under `retired` in a `retired.toml` text."""
    return set(tomllib.loads(text).get("retired", []))


def gone(old: set[str], new: set[str], rows: set[str]) -> list[str]:
    """The names present in `old`, absent in `new` and missing from `rows`."""
    return sorted(old - new - rows)


def reused(new: set[str], rows: set[str]) -> list[str]:
    """The retired names that exist again."""
    return sorted(new & rows)


def _git(*args: str) -> subprocess.CompletedProcess[str]:
    argv = ["git", *args]
    return subprocess.run(argv, capture_output=True, text=True, check=False)  # noqa: S603 - fixed git argv


def _tag_sources(tag: str) -> list[str]:
    """The text of each `.py` file under `src/elecdef` at `tag`."""
    listing = _git("ls-tree", "-r", "--name-only", tag, SRC).stdout.split()
    texts = (_git("show", f"{tag}:{p}").stdout for p in listing if p.endswith(".py"))
    return list(texts)


def check(tag: str) -> str | None:
    """The failure message for the persisted names since `tag`, or None."""
    rows = retired(RETIRED.read_text(encoding="utf-8"))
    new = persisted([p.read_text(encoding="utf-8") for p in sorted(Path(SRC).rglob("*.py"))])
    if bad := reused(new, rows):
        return f"retired names exist again ({', '.join(bad)}): a retired name is never reused"
    missing = gone(persisted(_tag_sources(tag)), new, rows)
    if missing:
        return f"persisted names gone since {tag} with no row in {RETIRED}: {', '.join(missing)}"
    return None


def main() -> int:
    """Run the guard in the current directory; return the exit code."""
    described = _git("describe", "--tags", "--abbrev=0", "--match", "v*")
    if described.returncode != 0:
        sys.stdout.write("shape_guard: no release tag yet, nothing to compare\n")
        return 0
    message = check(described.stdout.strip())
    if message:
        sys.stdout.write(f"shape_guard: {message}\n")
        return 1
    sys.stdout.write(f"shape_guard: ok (since {described.stdout.strip()})\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
