"""A Key with empty segment is malformed."""

from elecdef.system import Key


def build():
    return Key(("a", ""))
