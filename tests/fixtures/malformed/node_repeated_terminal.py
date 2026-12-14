"""A Node that lists one terminal twice is malformed."""

from elecdef.system import Key, Node, OccurrenceRef, TerminalRef


def build():
    end = TerminalRef(at=OccurrenceRef(Key(("k1",))), marking="13")
    return Node(Key(("n1",)), terminals=(end, end))
