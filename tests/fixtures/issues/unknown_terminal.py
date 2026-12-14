"""A reference to a terminal its occurrence does not hold reports UNKNOWN_TERMINAL."""

from elecdef import Coil, check
from elecdef.system import Key, Node, Occurrence, OccurrenceRef, System, TerminalRef

VIA = "check"


def issues():
    coil = Occurrence(Key(("k1",)), of=Coil())
    ref = TerminalRef(at=OccurrenceRef(coil.key), marking="99")
    return check(System(occurrences=(coil,), nodes=(Node(Key(("n1",)), terminals=(ref,)),)))
