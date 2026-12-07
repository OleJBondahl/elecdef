# Pins

This page shows `elecdef.pins` and `elecdef.supply`: pins, links, the marking schemes and the supply input. A contact's markings follow its form, its index and a scheme.

## Pins and links

```python
from elecdef.pins import Link, LinkKind, Marking, Pin, PinRole, Side

pin = Pin("A1", PinRole.PLUS, Side.A)
assert pin.alternates == ()
link = Link(("11", "12"), LinkKind.SWITCHED, closed_at_rest=True)
assert link.markings == ("11", "12")
assert Marking.AUX is not Marking.MAIN
```

A link names exactly two markings; one or three raise `TypeError`.

## Markings of a contact

```python
from elecdef.pins import Marking, contact_pins
from elecdef.vocab import ContactForm

pins, links = contact_pins(ContactForm.CHANGEOVER, 1, Marking.AUX)
assert [p.marking for p in pins] == ["11", "12", "14"]
assert [(l.markings, l.closed_at_rest) for l in links] == [(("11", "12"), True), (("11", "14"), False)]
main_pins, _ = contact_pins(ContactForm.MAKE, 2, Marking.MAIN)
assert [p.marking for p in main_pins] == ["3/L2", "4/T2"]
```

## Throws

`throws(pins, links)` reads the switched links that join a common pin to a break or make pin, in marking order. A break throw is closed at rest.

```python
from elecdef.pins import Marking, ContactCircuit, contact_pins, throws
from elecdef.vocab import ContactForm

pins, links = contact_pins(ContactForm.CHANGEOVER, 1, Marking.AUX)
found = throws(pins, links)
assert all(isinstance(t, ContactCircuit) for t in found)
assert [(t.common.marking, t.throw.marking, t.closed_at_rest) for t in found] == [("11", "12", True), ("11", "14", False)]
assert throws(*contact_pins(ContactForm.MAKE, 1, Marking.AUX)) == ()
```

## Poles

`poles(pins, links)` gives each pole as `Pole(line, pins)`: one per run of pole links that share a pin (a switched or protective link, or a link of any kind from a LINE pin to a LOAD pin), so a fuse path and the main path of an overload relay are poles and a changeover is one pole of three pins. `line` is the pin with the LINE role, else the line side the marking numbering gives, else None. A marking repeated on both sides, as the N of a 3P+N breaker, is two pins; a link naming it twice joins both into one pole. A pin no link joins is in no pole.

```python
from elecdef.pins import Marking, Pole, contact_pins, poles
from elecdef.vocab import ContactForm

found = poles(*contact_pins(ContactForm.MAKE, 2, Marking.MAIN))
assert all(isinstance(p, Pole) for p in found)
assert [(p.line.marking, [e.marking for e in p.pins]) for p in found] == [("3/L2", ["3/L2", "4/T2"])]
assert len(poles(*contact_pins(ContactForm.CHANGEOVER, 1, Marking.AUX))) == 1
assert poles(*contact_pins(ContactForm.CHANGEOVER, 1, Marking.AUX))[0].line.marking == "11"
```

`pin_side(marking)` gives the side a marking states: an odd number and a coil's `A1` are side A, an even number and `A2` are side B, any other marking none.

```python
from elecdef.pins import Side, pin_side

assert pin_side("13") is Side.A
assert pin_side("14") is Side.B
assert pin_side("A2") is Side.B
assert pin_side("PE") is None
```

`pair_poles(pins, links)` pairs the pins no pole link joins: an odd number pairs with the next (3 with 4, a coil's `A1` with `A2`), a pin with no mate is a pole of one pin with no line pin, and PE pins are left out. The pairing is by number, not position: 1, 3, 4 gives 1 alone and 3 with 4.

```python
from elecdef.pins import Pin, PinRole, pair_poles

found = pair_poles(tuple(Pin(m, PinRole.COMMON) for m in ("1", "2", "3")))
assert [[p.marking for p in pole.pins] for pole in found] == [["1", "2"], ["3"]]
assert found[1].line is None
```

## Supply input

```python
from elecdef.supply import SupplyInput

supply = SupplyInput()
assert [p.marking for p in supply.pins] == ["+", "-"]
```
