"""D33: one line per refusal the types must make; the ignore on each line must be used."""

from decimal import Decimal

from elecdef import Quantity, Range, Role, Unit
from elecdef.terminals import Terminal, TerminalRole

BAD_VALUE = Quantity("24", Unit.V)  # ty: ignore[invalid-argument-type] - value is a Decimal
BAD_UNIT = Quantity(Decimal(24), "V")  # ty: ignore[invalid-argument-type] - unit is a Unit
BAD_MARKING = Terminal(1, TerminalRole.SIGNAL)  # ty: ignore[invalid-argument-type] - a marking is text
BAD_ROLE = Terminal("1", "signal")  # ty: ignore[invalid-argument-type] - a role is a TerminalRole
BAD_RANGE_ROLE = Range("rated", min=Unit.V(1))  # ty: ignore[invalid-argument-type] - a Role
BAD_END = Range(Role.RATED, min=1)  # ty: ignore[invalid-argument-type] - an end is a Quantity
