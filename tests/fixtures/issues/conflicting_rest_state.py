"""A switched link whose rest state its break terminal denies reports CONFLICTING_REST_STATE."""

from elecdef import Device, check
from elecdef.terminals import Link, LinkKind, Terminal, TerminalRole

VIA = "check"


def issues():
    terminals = (Terminal("11", TerminalRole.COMMON), Terminal("12", TerminalRole.BREAK))
    link = Link(("11", "12"), LinkKind.SWITCHED, closed_at_rest=False)
    return check(Device(terminals=terminals, links=(link,)))
