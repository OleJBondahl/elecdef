"""A node, conductor, placement or supply that names an absent key reports DANGLING_KEY."""

from elecdef import Coil, check
from elecdef.system import Key, Node, Occurrence, OccurrenceRef, System, TerminalRef

VIA = "check"


def issues():
    ref = TerminalRef(at=OccurrenceRef(Key(("absent",))), marking="A1")
    present = Occurrence(Key(("k1",)), of=Coil())
    return check(System(occurrences=(present,), nodes=(Node(Key(("n1",)), terminals=(ref,)),)))
