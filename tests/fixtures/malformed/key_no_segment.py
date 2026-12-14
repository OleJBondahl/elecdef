"""A Key with no segment is malformed."""

from elecdef.system import Key


def build():
    return Key(())
