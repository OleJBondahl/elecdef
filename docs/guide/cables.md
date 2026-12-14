# Cables

This page shows `elecdef.conductor` and `elecdef.cable`: a conductor, and a cable whose terminals follow its cores and its screen. Cable terminals are a proposed row, not proven against a source.

## A conductor

```python
from elecdef import Unit
from elecdef.conductor import ConductorProduct
from elecdef.vocab import Colour, ConductorMaterial

wire = ConductorProduct(material=ConductorMaterial.CU, area=Unit.MM2("1.5"), colour=(Colour.BN,))
assert wire.area == Unit.MM2("1.5")
assert ConductorProduct.needs == ("area",)
```

## A cable from the 44-colour table

Each core takes its colours from `CORE_COLOURS`; a core with no number is marked by its colour letters, and a screen adds the terminal `SH`.

```python
from elecdef.cable import Cable, Core, TypeCode
from elecdef.terminals import TerminalRole
from elecdef.tables import CORE_COLOURS
from elecdef.vocab import Scheme, Screen

cable = Cable(
    cores=tuple(Core(colour=colours) for colours in CORE_COLOURS),
    screen=Screen.FOIL,
    type_code=TypeCode(Scheme.OTHER, "44-core control cable"),
)
markings = [terminal.marking for terminal in cable.terminals]
assert markings[:3] == ["WH", "BN", "GN"]
assert markings[10] == "GYPK"
assert markings[-2:] == ["RDBK", "SH"]
assert cable.terminals[-1].role is TerminalRole.SCREEN
assert cable.links == ()
```

With numbers the markings are the numbers: `Core(number=1)` gives the terminal `1`.

## A core colour text

`core_colour(text)` reads a core colour code: a base code (`BU`), two different base codes joined (`BKWH`, and `GNYE` as `Colour.GNYE`), a base code and a core number (`BK1`, `GNYE1`), or the screen code `SH` alone. It gives a `CoreColour` with `colours`, `number`, `screen`, `protective` (true for green-yellow alone) and the printed `name`, which leaves the number out (it is its own field), or None when the text is none of these. Colour names are the `gloss` of each `Colour`.

```python
from elecdef.cable import CoreColour, core_colour
from elecdef.vocab import Colour

assert core_colour("BK1") == CoreColour((Colour.BK,), number=1)
assert core_colour("GNYE").name == "green-yellow"
assert core_colour("GNYE1").protective
assert core_colour("BK1").name == core_colour("BK").name
assert core_colour("SH").screen
assert core_colour("BKBK") is None
```
