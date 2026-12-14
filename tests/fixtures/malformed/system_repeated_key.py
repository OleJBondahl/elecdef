"""A System that holds two occurrences with one key is malformed."""

from elecdef import Coil
from elecdef.system import Key, Occurrence, System


def build():
    one = Occurrence(Key(("k1",)), of=Coil())
    two = Occurrence(Key(("k1",)), of=Coil(), installed=False)
    return System(occurrences=(one, two))
