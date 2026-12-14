"""A link that is not switched yet states a rest state reports STRAY_REST_STATE."""

from elecdef import Device, check
from elecdef.terminals import Link, LinkKind, Terminal, TerminalRole

VIA = "check"


def issues():
    terminals = (Terminal("1", TerminalRole.SIGNAL), Terminal("2", TerminalRole.SIGNAL))
    link = Link(("1", "2"), LinkKind.CONDUCTIVE, closed_at_rest=True)
    return check(Device(terminals=terminals, links=(link,)))
