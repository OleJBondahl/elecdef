# 0001: the data standard

Status: accepted 2026-12-07. Rules: [DATA-STANDARD.md](../DATA-STANDARD.md).

## Decision

elecdef is built as a data structure first. `docs/DATA-STANDARD.md` holds rules D1-D41 for its values, keys, text form and tests. Each rule names its binding point (NOW, or AT the shape that brings it) and the gate that fails a breach. `RULES.md` F1-F17 and E1-E21 stay in force; where they differ, `RULES.md` binds until the amendment lands in it.

## Why

The model is meant to grow for decades. A reader of an old document must still read it, a lookup must be keyed and constant-time, and one fact must have one home. Rules written down with a gate each stop a breach early and cost little to check.

## Amendments applied with it

- F7 allows a compatibility claim that names a standard and its number; no clause, edition or content is cited. The text is the same in both family libraries, its hash in `tests/test_family_rules.py` moves with it, and `tests/test_wording.py` exempts only the sentence that says "compatible with".
- E16: `IssueCode` grows by addition only.
- `ty` is the one type checker; every user of the library runs `ty`.

## Not applied here

The amendments to F1, F4, F5 and F13 land with the system shape. E3, E8, E18 and DESIGN 3.1 (`Quantity` has no ordering operators; magnitude order is the key `Quantity.base`) land with the G3 code change: rule text does not lead code. Code that does not yet meet a NOW rule is tracked as a ratchet in the standard.

## Consequences

A new surface change is read against the standard. A rule that cannot be gated says so and names review as its gate.
