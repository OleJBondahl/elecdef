"""A link that names a marking no terminal carries reports DANGLING_LINK."""

from elecdef import Device, check
from elecdef.terminals import Link, LinkKind, Terminal, TerminalRole

VIA = "check"


def issues():
    terminals = (Terminal("1", TerminalRole.SIGNAL),)
    return check(Device(terminals=terminals, links=(Link(("1", "2"), LinkKind.CONDUCTIVE),)))
