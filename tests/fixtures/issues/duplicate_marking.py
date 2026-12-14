"""Two terminals of one marking and no side report DUPLICATE_MARKING."""

from elecdef import Device, check
from elecdef.terminals import Terminal, TerminalRole

VIA = "check"


def issues():
    return check(
        Device(terminals=(Terminal("1", TerminalRole.SIGNAL), Terminal("1", TerminalRole.SIGNAL)))
    )
