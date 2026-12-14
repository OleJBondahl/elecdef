"""A SupplyRail whose figure is not a voltage is malformed."""

from elecdef import Quantity
from elecdef.system import Key, SupplyRail


def build():
    return SupplyRail(Key(("r",)), name="24 V", voltage=Quantity.parse("24 A"))
