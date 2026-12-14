# 0002: one annotation-driven construction check

Status: accepted 2026-12-14. Rule: D11 in [DATA-STANDARD.md](../DATA-STANDARD.md).

## Decision

Every surface dataclass checks its init fields against their annotations in one private function, `check_fields`, called from `__post_init__`. `Block.__post_init__` calls it for every block, after wrapping a bare Range given to a `many` figure and before the figure-kind check. A wrong value raises `TypeError` naming the class and field.

The check is strict: a `set` for a `frozenset` field, a list for a tuple field, any object for an enum field, a `bool` for an `int`, a `Quantity` for a `Range` and a `None` inside a tuple are all refused. The one normalisation stays: a bare Range for a `many` figure becomes a one-item tuple.

## Why

Hand-written `isinstance` blocks checked some fields and missed others, so a `set` made a contact unhashable and a list passed for a tuple. One check driven by the annotations cannot miss a field, and it replaces the hand-written type blocks.

## Consequences

`Contact.features` takes a `frozenset`, and `Rating.power_loss` no longer takes a bare Quantity. A range or value check (a number from 1 to 9) stays in the class; only the type check moved. The strict table `BREACHES_D11` only falls.
