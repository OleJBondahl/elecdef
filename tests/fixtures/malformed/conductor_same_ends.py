"""A Conductor that joins a terminal to itself is malformed."""

from elecdef.system import Conductor, ConductorType, Key, OccurrenceRef, TerminalRef


def build():
    end = TerminalRef(at=OccurrenceRef(Key(("k1",))), marking="13")
    return Conductor(Key(("w1",)), a=end, b=end, kind=ConductorType.WIRE)
