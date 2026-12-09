"""D33: `assert_type` lines for what the types must accept and how they read it."""

from decimal import Decimal
from typing import assert_type

from elecdef import Quantity, Range, Role, Unit
from elecdef.pins import Pin, PinRole

QUANTITY = Unit.V(24)
assert_type(QUANTITY, Quantity)
assert_type(QUANTITY.value, Decimal)
assert_type(QUANTITY.unit, Unit)
assert_type(Quantity.parse("24 V"), Quantity)
assert_type(Pin("1", PinRole.SIGNAL), Pin)
assert_type(Range(Role.RATED, min=QUANTITY), Range)
assert_type(Range(Role.RATED, min=QUANTITY).min, Quantity | None)
