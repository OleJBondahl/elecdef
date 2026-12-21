# Changelog

This file holds one section per release of elecdef, newest first.
Every change to the public surface gets a line under Unreleased until the release is cut.

## Unreleased

## 0.12.0 (2026-12-21)

- Breaking: `Connection` is now `TerminationPoint`, `PlcCard` is now `PlcIoUnit` and `Overload` is now `OverloadRelay`; the old names are removed with no alias.
- Requires refdef 0.5.2 (was 0.5.1).
- Family rule F7 now allows an IEC Electropedia entry to be cited by its IEV number as a number only, never its definition text.
- `python -m elecdef api` prints the definition of each defined field under its class, and `python -m elecdef undefined` lists the fields that have none; a test holds that count from rising.
- The PLC doors (`plc`, `PlcIoUnit`) define their 36 bare fields: what each channel and card field means and its value domain.
- The cable doors (`cable`, `conductor`, `connector`) define their 45 bare fields: what each cable, core, colour, conductor and connector field means and its value domain.
- The protection doors (`fuse`, `CircuitBreaker`, `OverloadRelay`) define their 38 bare fields: what each rating and characteristic field means and its value domain.
- The switching doors (`Relay`, `Contactor`, `Coil`, `Contact`, `Pole`, `ContactCircuit`) define their 49 bare fields: what each coil, contact and pole field means and its value domain.
- The terminal doors (`terminal_block`, `Link`, `TerminationPoint`) define their 25 bare fields: what each level, terminal block, link and connection field means and its value domain.
- The remaining doors (`PowerSupply`, `Rating`, `Range`, `Quantity`, `Product`, `Symbol`, `Device`, `Body`, `Computer`, `SupplyInput`, `Issue`) define their last 68 bare fields, so every field of the surface now has a definition and the undefined stock is 0.

## 0.11.1 (2026-12-17)

## 0.11.1 (2026-12-17)

- Requires refdef 0.5.1 (was 0.5.0).

## 0.11.0 (2026-12-16)

- `Connection.clamping_units` is the number of clamping units of the connection at its place (unfilled means one); a terminal block states one `Connection` per side, so it is the units on that side. `conductors_per_clamp` stays the conductors each unit takes. `check` reports a zero or negative `clamping_units` or `conductors_per_clamp` as the new code `IssueCode.NOT_POSITIVE`; `IssueCode` has thirteen members.

## 0.10.1 (2026-12-15)

- elecdef depends on refdef 0.5.0, exact pin.

## 0.10.0 (2026-12-15)

- `check` takes a `System` and reports `DANGLING_KEY` (a key that names nothing) and `UNKNOWN_TERMINAL` (a terminal the occurrence does not hold); `IssueCode` has twelve members. The guide page `system.md` and the design section 3.7 describe the system layer.
- `elecdef.system` gains `AspectNode`, `Placement`, `Supply`, `SupplyRail` and `System`: the six collections are sets in canonical order (a repeated key is a `TypeError`), and nine lookups (`occurrence`, `node`, `rail`, `aspect`, `conductor`, `placement`, `supply`, `children`, `conductors_at`) read indexes built once.
- `elecdef.system` gains `TerminalRef`, `Container`, `Occurrence`, `Node` and `Conductor`. `Terminal`'s four fields carry a definition; `Occurrence.installed` defaults to True.
- New door `elecdef.system`: `Key`, the references `OccurrenceRef`, `NodeRef`, `RailRef` and `AspectRef`, the enums `ContainerRole` and `ConductorType`, and `NotSupported`, the `TypeError` that refuses a reserved concept. The surface printer lists an exception as a class.
- elecdef depends on refdef 0.4.0, exact pin (family rule F1 is one-way: a library lists the family library it imports); `label` and `segments` join the `str` field allowlist.
- `Terminal.alternates` is a set: stored in sorted order, so two orders of the same markings are one value; a repeated marking is a `TypeError`.
- A connection point is a terminal everywhere: the `elecdef.pins` door is now `elecdef.terminals`; `Pin` is now `Terminal`, `PinRole` is `TerminalRole`; the fields and keywords `pins`, `own_pins` are `terminals`, `own_terminals`; `contact_pins` is `contact_terminals` and `pin_side` is `terminal_side`.
- The `elecdef.terminal` door is now `elecdef.terminal_block` (`TerminalBlock` and `Level` keep their names), `vocab.Rail` is now `MountingRail` and `conductor.Conductor` is now `ConductorProduct`: the names `terminal`, `Rail` and `Conductor` are freed for the system layer.
- Every surface value refuses a wrong-typed field at construction with a `TypeError` (a list for a tuple, a set for a frozenset, any object for an enum, a bool for an int, a `Quantity` for a `Range`); `Contact.features` takes a `frozenset`, and `Rating.power_loss` no longer takes a bare `Quantity`.

## 0.9.1 (2026-12-09)

- Data-standard gates: a shape gate, law tests, a shape version and a typing gate (`tests/typing/accept.py`, `tests/typing/refuse.py`), each with a can-fail test.
- `hypothesis` is a dev dependency, for the law tests.
- Branch coverage is measured, with a per-module floor.
- The tests run under several `PYTHONHASHSEED` values.
- A retired-names table and `shape_guard` refuse a retired name that returns and a shape change without a version bump.
- Appendix A and B of the data standard; `ty` is the one type checker and every user of the library runs it.

## 0.9.0 (2026-12-07)

- `Breaker` is now `CircuitBreaker`, `pins.Throw` is now `ContactCircuit`: the IEC terms circuit-breaker and contact circuit.
- `Signal.output` and `Signal.analogue` state what a channel kind is (DO, RELAY and the analogue outputs drive; the analogue, RTD and TC kinds carry a value).
- `ConductorMark` (L1, L2, L3, N, L+, L-, M, PE): `ConductorMark.of(text)` maps a printed marking and the terminal letters (U and U1 name L1, V and V1 L2, W and W1 L3), + and - onto it, and `.marking` prints it.
- `core_colour(text)` reads a core colour code (`BU`, `GNYE`, `BKWH`, `BK1`, the screen `SH`) into a `CoreColour`; each `Colour` now has its colour name as `gloss`. `GNYE1` reads as `GNYE` with core number 1, and `CoreColour.protective` is true for green-yellow alone; `CoreColour.name` leaves the number out (`number` is its own field), and a screen is not a core, so the caller handles it.
- `pin_side(marking)` gives the side a marking states: odd numbers and a coil's `A1` are side A, even numbers and `A2` are side B.
- `pair_poles(pins, links)` pairs the pins no pole link joins, by number: an odd number pairs with the next (a coil's `A1` with `A2`), 1, 3, 4 gives 1 alone and 3 with 4; a pin with no mate is a pole of one pin, PE pins are left out.
- `Fuse.i2t`, a figure of the new `Kind.I2T` (melting energy), with the units `Unit.A2S` ("A2s") and `Unit.KA2S` ("kA2s").
- `Quantity.parse(text)` reads a text such as `24 V` into a Quantity; other text is a ValueError, a non-str a TypeError.

## 0.7.0 (2026-11-06)

- `poles` also counts a link of any kind that joins a `LINE` pin to a `LOAD` pin, so the conductive main links of an `Overload` are its poles (0.7.0, a minor: `poles` answers change for an overload; `Breaker`, `FuseHolder` and `Contactor` are unchanged).

## 0.6.0 (2026-11-03)

- `poles` keys a pin by `(marking, side)`: a marking on both sides of a part is two pins of one pole, joined by a link that names the marking twice. A part with no repeated marking gives the same poles as before.

## 0.5.0 (2026-10-26)

- `throws` and `Throw`: the switched links that join a common pin to a break or make pin, with the state at rest.
- `poles` and `Pole`: one pole per run of switched or protective links that share a pin, with every pin of the pole and the line pin named from the LINE role or the marking numbering. A fuse path is a pole, a changeover is one pole, and unlinked pins and coil pins are in none.
- `check` reports a rest state on a link that is not switched.
- `check` reports a switched link whose stated rest state contradicts its break or make pin.
- `IssueCode.STRAY_REST_STATE` and `IssueCode.CONFLICTING_REST_STATE`: the codes for those issues; `IssueCode` has ten members.

## 0.4.0 (2026-10-24)

- `Block`: the base class of every block, now exported; it refuses a figure of the wrong kind at construction.

## 0.3.0 (2026-10-24)

- `Unit.AH`, symbol "Ah", and `Kind.CHARGE`: battery and cell capacity in ampere-hours. It converts only within its own kind.

## 0.2.0 (2026-10-23)

- `Rating.current`: rated current as `Ranges`, per current kind and conditions.
- `Rating.power_loss`: the power a part dissipates, with the load in `at`.
- `Contact.voltage`: the limiting voltage as `Ranges`, per current kind, like `Rating.voltage`. Break from 0.1.0: the field was one `Range`; it is now a tuple of them, and a bare `Range` is wrapped into a one-item tuple, so `Contact(voltage=one_range)` still builds but `contact.voltage` reads as a tuple.

## 0.1.0 (2026-10-23)

- Value layer: Unit, Quantity, Range, Ranges, Role, At, pick, Pick, Issue and IssueCode, and the `elecdef.vocab` door with Kind, Current, Utilisation, CoilState and ConductorKind.
- Vocab and leaf blocks: the other vocabularies of `elecdef.vocab`, Connection, Body, Rating and Symbol, and the `elecdef.connections` door with its thirteen technology-only leaves.
- Pins and supply: the `elecdef.pins` door (Pin, PinRole, Side, Link, LinkKind, Marking, contact_pins) and the `elecdef.supply` door (SupplyInput).
- Switching: Contact, Coil, Relay, Contactor and ContactBlock; a contact or a coil stores only the pins its author gives, and a relay, contactor or contact block numbers its contacts on every read.
- Terminal, connector, computer and device: TerminalBlock and Device at top level, and the `elecdef.terminal` (Level), `elecdef.connector` (Connector) and `elecdef.computer` (Computer, Port) doors.
- PinRole.SCREEN, the last member of PinRole: the role of a cable screen pin.
- Tables: the `elecdef.tables` door, generated by `scripts/gen_tables.py` from `data/tables/*.toml`: CROSS_SECTIONS, AWG, AWG_METRIC, CORE_COLOURS, BREAKER_CURVES, BREAKER_CURRENTS, BREAKER_ICN, TRIP_TIMES, CABLE_VOLTAGES, OVERVOLTAGE_IMPULSE and E_SERIES.
- Conductor and cable: the `elecdef.conductor` door (Conductor) and the `elecdef.cable` door (Cable, Core, TypeCode); a Cable computes one pin per core and an SH pin with the role SCREEN when it has a screen.
- Protection: Overload, Fuse and Breaker at top level and the `elecdef.fuse` door (FuseHolder); an overload and a breaker number their auxiliaries on every read, and the fuse, fuse holder and breaker pin rows are proposed.
- PSU and PLC: PowerSupply and PlcCard at top level, and the `elecdef.plc` door (DigitalInput, DigitalOutput, AnalogIo, Channel, ChannelGroup); a power supply and a card store no pins and read them on every access.
- Product and check: Product(mpn, manufacturer, block, name=None) and check(block), which reports END_ORDER, DUPLICATE_MARKING, BAD_MARKING, DANGLING_LINK and UNKNOWN_CLASS for any block, and MISSING_FIGURE for the figures a block needs only inside a Product; the top-level surface is now 28 names.
- ChannelGroup refuses a template Channel that carries a number or pins, with TypeError; the group numbers its channels.
- check reports a marking-syntax issue once per authored pin, at the block that authored it (for example `contacts[1].own_pins[0]`), and DUPLICATE_MARKING once over the outermost block's full pin set.
- Docs: a worked-example guide page for the relay, contactor, overload and PLC card examples.
