"""A Key with control character is malformed."""

from elecdef.system import Key


def build():
    return Key(("a\n",))
