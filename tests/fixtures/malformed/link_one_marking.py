"""A Link with one marking is malformed."""

from elecdef.terminals import Link, LinkKind


def build():
    return Link(("11",), LinkKind.SWITCHED)
