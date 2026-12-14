# Terminals

This page shows `elecdef.terminals` and `elecdef.supply`: terminals, links, the marking schemes and the supply input. A contact's markings follow its form, its index and a scheme.

## Terminals and links

```python
from elecdef.terminals import Link, LinkKind, Marking, Terminal, TerminalRole, Side

terminal = Terminal("A1", TerminalRole.PLUS, Side.A)
assert terminal.alternates == ()
link = Link(("11", "12"), LinkKind.SWITCHED, closed_at_rest=True)
assert link.markings == ("11", "12")
assert Marking.AUX is not Marking.MAIN
```

A link names exactly two markings; one or three raise `TypeError`.

## Markings of a contact

```python
from elecdef.terminals import Marking, contact_terminals
from elecdef.vocab import ContactForm

terminals, links = contact_terminals(ContactForm.CHANGEOVER, 1, Marking.AUX)
assert [p.marking for p in terminals] == ["11", "12", "14"]
assert [(l.markings, l.closed_at_rest) for l in links] == [(("11", "12"), True), (("11", "14"), False)]
main_terminals, _ = contact_terminals(ContactForm.MAKE, 2, Marking.MAIN)
assert [p.marking for p in main_terminals] == ["3/L2", "4/T2"]
```

## Throws

`throws(terminals, links)` reads the switched links that join a common terminal to a break or make terminal, in marking order. A break throw is closed at rest.

```python
from elecdef.terminals import Marking, ContactCircuit, contact_terminals, throws
from elecdef.vocab import ContactForm

terminals, links = contact_terminals(ContactForm.CHANGEOVER, 1, Marking.AUX)
found = throws(terminals, links)
assert all(isinstance(t, ContactCircuit) for t in found)
assert [(t.common.marking, t.throw.marking, t.closed_at_rest) for t in found] == [("11", "12", True), ("11", "14", False)]
assert throws(*contact_terminals(ContactForm.MAKE, 1, Marking.AUX)) == ()
```

## Poles

`poles(terminals, links)` gives each pole as `Pole(line, terminals)`: one per run of pole links that share a terminal (a switched or protective link, or a link of any kind from a LINE terminal to a LOAD terminal), so a fuse path and the main path of an overload relay are poles and a changeover is one pole of three terminals. `line` is the terminal with the LINE role, else the line side the marking numbering gives, else None. A marking repeated on both sides, as the N of a 3P+N breaker, is two terminals; a link naming it twice joins both into one pole. A terminal no link joins is in no pole.

```python
from elecdef.terminals import Marking, Pole, contact_terminals, poles
from elecdef.vocab import ContactForm

found = poles(*contact_terminals(ContactForm.MAKE, 2, Marking.MAIN))
assert all(isinstance(p, Pole) for p in found)
assert [(p.line.marking, [e.marking for e in p.terminals]) for p in found] == [("3/L2", ["3/L2", "4/T2"])]
assert len(poles(*contact_terminals(ContactForm.CHANGEOVER, 1, Marking.AUX))) == 1
assert poles(*contact_terminals(ContactForm.CHANGEOVER, 1, Marking.AUX))[0].line.marking == "11"
```

`terminal_side(marking)` gives the side a marking states: an odd number and a coil's `A1` are side A, an even number and `A2` are side B, any other marking none.

```python
from elecdef.terminals import Side, terminal_side

assert terminal_side("13") is Side.A
assert terminal_side("14") is Side.B
assert terminal_side("A2") is Side.B
assert terminal_side("PE") is None
```

`pair_poles(terminals, links)` pairs the terminals no pole link joins: an odd number pairs with the next (3 with 4, a coil's `A1` with `A2`), a terminal with no mate is a pole of one terminal with no line terminal, and PE terminals are left out. The pairing is by number, not position: 1, 3, 4 gives 1 alone and 3 with 4.

```python
from elecdef.terminals import Terminal, TerminalRole, pair_poles

found = pair_poles(tuple(Terminal(m, TerminalRole.COMMON) for m in ("1", "2", "3")))
assert [[p.marking for p in pole.terminals] for pole in found] == [["1", "2"], ["3"]]
assert found[1].line is None
```

## Supply input

```python
from elecdef.supply import SupplyInput

supply = SupplyInput()
assert [p.marking for p in supply.terminals] == ["+", "-"]
```
