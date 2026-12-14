"""A terminal whose marking holds a space reports BAD_MARKING."""

from elecdef import Device, check
from elecdef.terminals import Terminal, TerminalRole

VIA = "check"


def issues():
    return check(Device(terminals=(Terminal("a b", TerminalRole.SIGNAL),)))
