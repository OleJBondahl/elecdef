"""A CORE Conductor with no carrier is malformed."""

from elecdef.system import Conductor, ConductorType, Key, OccurrenceRef, TerminalRef


def build():
    a = TerminalRef(at=OccurrenceRef(Key(("k1",))), marking="13")
    b = TerminalRef(at=OccurrenceRef(Key(("k2",))), marking="A1")
    return Conductor(Key(("w1",)), a=a, b=b, kind=ConductorType.CORE)
