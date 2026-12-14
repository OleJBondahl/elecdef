"""A Link with three markings is malformed."""

from elecdef.terminals import Link, LinkKind


def build():
    return Link(("11", "12", "14"), LinkKind.SWITCHED)
