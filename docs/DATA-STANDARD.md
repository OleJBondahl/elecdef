# elecdef: data standard

elecdef is a data structure before it is a library. These rules govern its values, keys, text form and tests, so the model can grow for decades without breaking a reader.
Each rule is a statement, its binding point and its GATE. `RULES.md` F1-F17 and E1-E21 stay in force. Where this standard and `RULES.md` differ, `RULES.md` binds until the amendment lands in it; the shape and enum changes the rules here name land with the code that meets them.

Status: accepted 2026-12-07 (decision 0001). Runtime needs only the standard library. The `refdef` runtime dependency binds once the F1 amendment lands verbatim in both family libraries. Hypothesis, exact-pinned, is a development dependency; `ty` is the one type checker.

**Binding.** NOW: today's code meets the rule and its gate runs. AT <shape>: the rule, its gate and a planted-failure probe land with the shape. The shapes are SYSTEM (keys, elements, references, the system and its index) and TEXT (the text form). A NOW rule with a migration size is a ratchet: its breach count only falls, and the gate is strict at zero.

## Terms

- **Value**: its identity is all of its fields. **Element**: a value whose identity field is `key: Key`, unique in one system.
- **Type**: what a thing is (a product, a block). **Occurrence**: one use of a type at a place in a system.
- **Reference**: a field naming another element of the same system. A cross-library name such as `Symbol` is not one.
- **Surface class**: a dataclass, enum or exception in `__all__` of the top level or a door.
- **Shape**: the classes, fields and enum members the text form writes; their names are the **persisted names**.
- **Failure kinds**, one meaning each: a text parser raises `ValueError` for malformed text; a constructor or call raises `TypeError` for a wrong shape; `check` returns issues for content. `None` means only "not stated".

## 1. One fact, one place

- **D1.** No input field stores what other fields of the same value determine. A derived fact is a property, or a field with `init=False, compare=False, hash=False, repr=False` set in `__post_init__`. NOW.
  GATE: `tests/test_data_shape.py` fails an `init=False` field in equality, hash or repr. A duplicate under another name is review (F5).
- **D2.** `None` means "not stated": a field left unfilled, or a lookup for which the system states no element. A known absence is a named enum member; a case with its own meaning is a class (D15). No enum member means "not stated". NOW.
  GATE: `test_data_shape.py` fails a member named `UNKNOWN`, `UNSPECIFIED` or `NOT_STATED`. A second meaning of `None` is review: a test cannot read meaning.
- **D3.** Two authored facts that must agree (an intent and its realisation) are listed here, and `check` has one issue code for their disagreement. Today: a link's rest state and its terminal roles. NOW.
  GATE: `tests/test_check_e.py` has one fixture per pair and asserts that the pair list equals the codes it maps to.

## 2. Identity and keys

- **D4.** Every surface dataclass is a value or an element; an element's first field is `key: Key`. Enums and exceptions are neither. AT SYSTEM.
  GATE: `test_data_shape.py` asserts that the classes with a `Key` field equal its element list.
- **D5.** A key is a `Key`, a value type holding one or more text segments, each non-empty, free of control characters and NFC (D37). Comparison is case-sensitive. A key is not a bare tuple. AT SYSTEM.
  GATE: one malformed fixture each for an empty key, an empty segment, a control character and a non-`str` segment.
- **D6.** A key is stable: no segment is a designation, a tuple position, a count or an enum ordinal, so renumbering or reordering changes no key. AT SYSTEM.
  GATE: review, because a test cannot see where a segment's text came from.
- **D7.** A reference names its target kind in its type, and each target has exactly one reference value. A bare `Key` types only an element's own `key`. AT SYSTEM.
  GATE: `test_data_shape.py` fails any other `Key` field. `tests/test_data_laws.py` asserts that two unequal references never resolve to one target; D33 proves the checker refuses a swap.
- **D8.** Two elements of one collection with one key are malformed. A reference to an absent key is an issue. A lookup returns the element or `None` (D2) and never raises for an absent key. AT SYSTEM.
  GATE: a malformed fixture for the duplicate, an issue fixture for the dangling reference, and a law that calls every lookup with an absent key.
- **D9.** Every tuple field is declared ORDERED (its order is a fact) or SET. A SET field is put in canonical order at construction by its member class's named key function (D17), so the same members give an equal value. NOW.
  GATE: `test_data_shape.py` fails a tuple field missing from its table; a law permutes each SET field and asserts equality.

## 3. Values

- **D10.** A value is immutable all the way down. A field is `str`, `int`, `bool`, `Decimal`, an enum, a frozen dataclass of the library, a `tuple` of those, or `None`. A set is a SET tuple, never a `frozenset`. NOW.
  GATE: `test_data_shape.py` resolves every field annotation under `src/` and fails any other type.
- **D11.** Construction checks every field against its annotation. A `bool` for an `int`, a list for a tuple and any other object for an enum are malformed. The only normalisations: a bare `Range` given to a `Ranges` field becomes a one-item tuple; a SET field is ordered (D9); text becomes NFC (D37). NOW.
  GATE: a law builds each class with a wrong-typed value in each field in turn and asserts `TypeError`.
- **D12.** Equality is the generated field-by-field equality, and every value is hashable; no class writes `__eq__` or `__hash__`. A `Decimal` compares by value: `24` equals `24.0`, `-0` equals `0`. NOW.
  GATE: `test_data_shape.py` fails those definitions, `eq=False` and `unsafe_hash=True`; a law asserts that equal values hash equal.
- **D13.** A class has ordering operators only when `a <= b` and `b <= a` hold exactly when `a == b`. Any other order is a named key function. `Quantity` has none; its magnitude order is the key `Quantity.base`. The rule is stated now; the code and the amendments to E3, E8 and E18 follow at G3. AT G3.
  GATE: a law for every class that defines `__lt__`; `tests/test_surface.py` fails an ordering dunder on `Quantity`.

## 4. Legal states

- **D14.** Every invariant has one enforcement point. Construction refuses what the library's own functions cannot use: a wrong type or kind, a duplicate key, a broken shape. `check` reports what may be wrong about the world: a figure, a marking, a reference. No known illegal state is silent. NOW.
  GATE: one fixture per refusal under `tests/fixtures/malformed/` and per issue code under `tests/fixtures/issues/`; the malformed run covers every `raise TypeError` line under `src/`.
- **D15.** Fields legal only together, or only for some value of another field, become one field typed as a union of classes. NOW.
  GATE: review for the design; until then the pair is a refusal with a D14 fixture.
- **D16.** A branch over an enum or a union ends in `assert_never`, with no default branch returning a value. Such a branch is a `match` on an enum or union subject, or an `if`/`elif` chain whose every test is `is <member>` on one subject; a membership test is not one. NOW.
  GATE: `test_data_shape.py` fails a `case _` or final `else` of such a branch without `assert_never`; `ty check` reports an unhandled member.
- **D17.** An enum member is persisted by name, never renamed or reused; a removed name goes in the `RETIRED` table. `.value` is never written, compared or used for order: a canonical order uses the member name or an explicit rank. No enum has an alias. NOW.
  GATE: `tests/test_shape_version.py` fails a `RETIRED` name that exists; `test_data_shape.py` asserts `len(E.__members__) == len(E)` and fails an enum `.value` read under `src/`.
- **D18.** Text enters through a parse function, once. It returns the value, raises `ValueError` for malformed text and `TypeError` for a non-`str` argument, and never returns `None` for text it cannot read. NOW.
  GATE: a law feeds generated text to every parse function and accepts only a value, `ValueError` or `TypeError`; `test_data_shape.py` fails `raise ValueError` outside a parse function.

## 5. Functions

- **D19.** Every surface function is total over every constructible value, including one `check` reports, and raises only by the failure kinds. NOW.
  GATE: a law calls every surface function on generated values and accepts no other exception.
- **D20.** A lookup by key in a system is O(1): a `dict` index built once in `__post_init__`, an `init=False, compare=False` field (D1) outside hash, repr and the text form. AT SYSTEM.
  GATE: `test_data_shape.py` asserts the index field's flags and that each lookup body is one subscript or `.get`; a law asserts each lookup equals a linear scan.
- **D21.** Withdrawn.
- **D22.** A result never depends on the hash seed, set order, the locale or the platform. NOW.
  GATE: CI runs the golden and text-form tests under two `PYTHONHASHSEED` values and compares bytes.

## 6. Type and occurrence

- **D23.** An occurrence refers to its type and copies no fact from it. A type holds no key, reference, designation or place. A thing with no catalogue type still gets a type value of its own. AT SYSTEM.
  GATE: `test_data_shape.py` fails a `Key`, reference or designation field on a type class, and pins each occurrence class's fields.
- **D24.** Every field is a defined property: a persisted name, a type, a kind for a figure (E4), a value domain where the type is wider than the fact (a count never negative), and a one-line definition in our own words, as data that `python -m elecdef api` prints. NOW, as a ratchet. Migration: about 265 fields; a new field carries its definition at once.
  GATE: a falling count of fields without a definition; a law passes an out-of-domain value to each field with a domain and asserts the refusal.

## 7. Holes and extension

- **D25.** The concept table is data: each name is BUILT or RESERVED. Using a RESERVED name raises `NotSupported(name)`, a `TypeError`. Nothing is dropped or defaulted in silence. AT SYSTEM.
  GATE: `tests/test_concepts.py` asserts every class and member of the system door is a row, each RESERVED row raises, each BUILT row round-trips (D28).
- **D26.** The shape is closed: no open field (`dict`, `Any`, free attributes). Inside the library the only bases are `Block`, `Vocab` and `Enum`, and `TypeError` for exceptions; nothing outside subclasses a surface class (E9). A field or condition taking an enum takes the library's own enums only. An application keeps its own facts in its own tables, keyed by `Key`. NOW.
  GATE: D10's type list; a test of every surface class's bases; E9's subclass report; a malformed fixture of a foreign enum in `At`.
- **D27.** Inside a major version (a minor before 1.0) the shape only grows: a new class, a new enum member, or a new field whose default means "not stated" (D40). The identifying fields of a class are the fields of its key under the key rule (D4); every other field is keyword-only, and a class with no key has no positional field. NOW. Migration: 42 of 43 surface dataclasses, in one breaking release; no class has a key before SYSTEM.
  GATE: `test_data_shape.py` fails a class with a positional field that is not in its ratchet table; `scripts/shape_guard.py` fails a persisted name that disappears without a `RETIRED` row (`docs/retired.toml`), and `scripts/release_guard.py` holds the bump.

## 8. Text form and versions

- **D28.** For every system `s`, `read(write(s)) == s`; for every text `t` that `write` can produce, `write(read(t)) == t`. `read` and `write` work on `str` and touch no file (F2). AT TEXT.
  GATE: `tests/test_text_form.py` asserts both over generated systems and the tracked goldens.
- **D29.** Equal systems give equal bytes. The writer writes every field, an enum by name, and a `Decimal` as plain decimal text with no exponent, trailing zero or negative zero, never a float; NFC UTF-8 with LF. A fact of the environment, such as a writing time, is an argument of `write`. AT TEXT.
  GATE: `a == b` implies equal bytes over generated pairs, `24`/`24.0` and `-0`/`0` included; goldens compare byte for byte under D22.
- **D30.** The shape has an integer version apart from the package version, because a document outlives the package that wrote it. It rises when a persisted name or the canonical bytes change, an added field included. Every document states it. AT TEXT.
  GATE: `test_shape_version.py` pins a hash of the persisted names and goldens to the version.
- **D31.** The reader accepts exactly what a supported writer wrote, within a stated depth and size limit. It refuses by name any other element, attribute, enum name, version and any document type declaration. One golden per concept is kept for every released version and read to its expected value. AT TEXT.
  GATE: an unknown element and attribute inserted at every position of a golden each give a named refusal; a document over each limit is refused; every released golden reads.

## 9. Typing

- **D32.** The surface is fully typed: no `Any`, no bare `object` return, no unparametrised generic. `ty check` passes, the guide examples included. NOW.
  GATE: `tests/test_surface.py` resolves every surface annotation; ruff `ANN401` has no `noqa` under `src/`; CI runs `ty`.
- **D33.** `tests/typing/refuse.py` holds one line per refusal the types must make, each with a named ignore; `tests/typing/accept.py` holds `assert_type` lines. NOW.
  GATE: the checker treats an unused ignore as an error.

## 10. Size

- **D34.** Every dataclass has `slots=True`, and `Block` declares `__slots__ = ()`, so no value has a `__dict__`. NOW, as a ratchet. Migration: 41 of 43 surface dataclasses and `Block`.
  GATE: a law asserts that no generated value has a `__dict__`.

## 11. Tests

- **D35.** Every surface class has one registered generator, and the laws of D11, D12, D13, D19, D28 and D29 run over all of them. Within one version `pickle` and `copy.deepcopy` return an equal value; only the text form is promised across versions. NOW.
  GATE: a surface class with no generator fails; Hypothesis runs derandomised; a found failure is pinned as an `@example`.
- **D36.** A function taking an enum is tested with every member, parametrised from the enum. Every gate here has one planted breach it must catch; an AT rule gets it when its shape lands. Coverage counts branches and holds per module (E19). NOW.
  GATE: a can-fail test per gate; `--cov-branch` and a per-module floor in `pyproject.toml`.

## 12. Text, containment, references and defaults

- **D37.** Every text field (a key segment, a marking, a name) is NFC, normalised at construction, so equal-looking text is equal text. NOW; AT SYSTEM for keys.
  GATE: a law builds each text field from a decomposed form and asserts equality with the composed form.
- **D38.** Containment is a tree: each element has at most one parent, and no chain returns to its start. A path key (the parent's segments, then the element's own) gives this by construction: it names exactly one parent and cannot be its own prefix. AT SYSTEM.
  GATE: by construction; if containment is ever stated by reference, a malformed fixture each for two parents and a cycle.
- **D39.** Each reference field is declared REQUIRED or OPTIONAL. An OPTIONAL one may be `None`; a REQUIRED one that is `None` is malformed; either, naming an absent key, is an issue (D8). AT SYSTEM.
  GATE: `test_data_shape.py` fails a reference field missing from the table; REQUIRED fields refuse `None`.
- **D40.** A default means "not stated": `None`, or `()` for a collection. No default guesses a value, so an older document reads as not stating a newer field. NOW.
  GATE: `test_data_shape.py` fails any other default outside a list carrying each entry's reason.
- **D41.** A system is immutable: `replace` builds a new one and rebuilds its index in O(n). This cost is accepted; no incremental index is kept. AT SYSTEM.
  GATE: review; D20's law proves the rebuilt index.

## Compatibility and sources

The property rule (D24) is compatible with IEC 61360. The text form is compatible with CAEX (IEC 62424). No standard's text is used.

- Values, identity, order: https://martinfowler.com/bliki/ValueObject.html, https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Comparable.html
- Python data model: https://docs.python.org/3/library/dataclasses.html
- Legal states: https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/
- Unicode: https://unicode.org/reports/tr15/
- Shape growth: https://protobuf.dev/best-practices/dos-donts/
- Canonical bytes, strict readers: https://www.rfc-editor.org/rfc/rfc8785, https://www.rfc-editor.org/rfc/rfc9413.html
- Properties: https://eclass.eu/support/technical-specification/structure-and-elements/property
- Tests: https://hypothesis.works/articles/encode-decode-invariant/

## Appendix A. Amendments to RULES.md and DESIGN.md

Applied: E16 and F7, with decision 0001 (`RULES.md`). The rest wait for the code that meets them (decision 0001, "Not applied here"): rule text never leads code.

**E3** (replaces; lands with G3). A `Unit` is an enum member with one `Kind` and an exact factor; `to` and `same` refuse a second kind.
GATE: `tests/test_quantity.py`, over every unit pair of different kinds, asserts `TypeError` from `to` and `same`; every factor is a finite `Decimal`.

**E8** (edit; lands with G3). Drop "`Quantity` ordering" from the truth-valued callables.

**E16** (replaces; applied). `check` reports the content issues the design names; `pick` returns `NO_RATING` and `AMBIGUOUS_RATING`. `IssueCode` grows by addition only: a new code arrives with the data-standard rule naming it (D3, D8, D25), and no code is renamed, reused or removed (D17).
GATE: `tests/test_check.py` asserts the members equal the list this rule and the data standard carry, one producing fixture per member, and that `check` emits only its codes.

**E18** (replaces; lands with G3). For F15, `Quantity` is the only numeric value type and defines no comparison, arithmetic or bitwise dunder. `==` compares number and unit as given (`U.V(24) == U.V("24.0")`, `U.V(1000) != U.KV(1)`). Magnitude order is the named key `Quantity.base`, applied within one kind.
GATE: `tests/test_surface.py` asserts no ordering, arithmetic or bitwise dunder on any surface class.

**E18b** (adds; lands with the pressure, volume flow, rotational speed and pH units). For F15, a unit has one spelling to read and one to print. `Unit.symbol` is the spelling to read: the ASCII key `Quantity.parse` accepts (`degC`, `m3/h`, `r/min`). The spelling to print is the unit's text, and the temperature unit keeps the symbol `degC` and prints as `°C`. Pressure has the base Pa, volume flow the base m3/h, rotational speed the base r/min and pH its own kind with factor 1, so every factor is an exact Decimal.
GATE: `tests/test_quantity.py::test_the_new_units_convert_exactly_to_their_base` asserts each new unit's kind and exact Decimal factor, and the conversion between bar and Pa.

**F7** (replaces, verbatim in both family libraries; applied). No standard's wording, table or figure is used; open sources are used only with the credit block in `README.md`. A compatibility claim may name a standard and its number ("compatible with IEC 60617"); no clause, edition or content is cited.
GATE: `tests/test_wording.py` fails a standards-body abbreviation followed by digits unless its sentence says "compatible with", and a clause reference or edition year, under `src/`, `docs/`, `README.md` or `CHANGELOG.md` outside the credit block; the credit block names every open source a `tables/` header declares.

**F1** (lands at S3). The designer's text, through the family-rule process, landing in both libraries together.

**DESIGN 3.1** (edit; lands with G3). "`==` compares number and unit as given, `same()` in base units; `Quantity.base` is the key for magnitude order within one kind."

**DESIGN 6** (edit; lands at S3). Drop "file reading or writing" for the text form: `read` and `write` work on `str` (D28); the library still touches no file (F2).

## Appendix B. Code gaps beyond G1-G17

Each NOW gate with a breach in today's code holds a strict table in its test: a new breach fails, and so does an entry the code no longer breaches. A table only falls.

- G18 D17: `At` orders by `Kind.value` (`_range.py`); poles by `side.value` (`_poles.py`). Table: `D17_VALUE_READS`.
- G19 D18: `core_colour` (`_corecolour.py`) and `ConductorMark.of` (`vocab/_conductor.py`) return `None` for unknown text; they must raise `ValueError`. `Quantity.parse` conforms (G5 closes).
- G20 D1: `CoreColour.protective` (`_corecolour.py`) is in equality and hash; add `compare=False, hash=False, repr=False` or make it a property. Table: `D1_BREACHES`.
- G21 D13: remove `Quantity`'s four ordering dunders (`_quantity.py`); fix callers and the E3 test (G3 ruled).
- G22 D34: `Block` (`_block.py`) has no `__slots__`; `hasattr(Contact(), '__dict__')` is True.
- G23 D26: `At` accepts any `Enum` (`_range.py`). Gate: `D26_FOREIGN_ENUM_ACCEPTED`.
- G24 D4: `Symbol.key: str` (`_product.py`) shares the element key's name; rename or exempt before SYSTEM.
- G25 D36, E19: closed by the per-module floor (`scripts/cov_floor.py`) and `--cov-branch`.
- G26 D32, D35: closed: Hypothesis is a pinned dev dependency; `ty` is the one checker.
- G27 F7: closed by decision 0001.
- G28 D10: `Contact.features` is a `frozenset`; it becomes a SET tuple. Table: `D10_BREACHES`.
- G29 D40: defaults other than `None` or `()` are listed with their reason in `D40_REASONS`; each becomes `None` or `()`.
