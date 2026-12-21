# Blocks

This page shows the leaf blocks `TerminationPoint`, `Body`, `Rating` and `Symbol`, and the switching blocks `Coil`, `Contact`, `Relay`, `Contactor` and `ContactBlock`. A block holds figures checked for their kind, and a bare `Range` given to a list field becomes a one-item tuple. Every block subclasses the public `Block`, so `isinstance(x, Block)` tells a block from a value.

```python
from elecdef import Block, Contact
from elecdef.vocab import ContactForm

assert issubclass(Contact, Block)
assert isinstance(Contact(ContactForm.MAKE), Block)
assert isinstance(Block(), Block)
```

## TerminationPoint

`TerminationPoint` says how a conductor attaches. Fill only what a datasheet states; the other fields stay unfilled.

```python
from dataclasses import replace

from elecdef import TerminationPoint, Range, Role, Unit as U
from elecdef.connections import SCREW
from elecdef.vocab import Technology

torque = Range(Role.RATED, min=U.N_M("0.5"), max=U.N_M("0.6"))
screw_m3 = replace(SCREW, torque=torque, strip_length=U.MM(7))
assert screw_m3.technology is Technology.SCREW
assert SCREW.torque is None
```

`clamping_units` is the number of clamping units at that place, one when unfilled; `conductors_per_clamp` is the conductors each unit takes. A terminal block states one `TerminationPoint` per side, so a four-point terminal states 2 on each side and a one-in, three-out distribution terminal states 1 and 3.

```python
from elecdef import TerminationPoint, TerminalBlock, check
from elecdef.connections import SCREW

four_point = TerminalBlock(sides=(TerminationPoint(clamping_units=2), TerminationPoint(clamping_units=2)))
distribution = TerminalBlock(sides=(TerminationPoint(clamping_units=1), TerminationPoint(clamping_units=3)))
assert [side.clamping_units for side in distribution.sides] == [1, 3]
assert SCREW.clamping_units is None
assert check(four_point) == ()
```

## Body

`Body` holds the outer shape: three lengths, a protection code, temperature ranges and the mounting.

```python
from elecdef import Body, Range, Role, Unit as U
from elecdef.vocab import IpCode, Mounting

body = Body(width=U.MM(17), ip=IpCode.IP20, mounting=Mounting.DIN_RAIL,
            temperature=Range(Role.RATED, min=U.DEG_C(-25), max=U.DEG_C(55)))
assert len(body.temperature) == 1
```

## Rating

`Rating` holds the voltage, current and frequency a thing is rated for.

```python
from elecdef import Range, Rating, Role, Unit as U
from elecdef.vocab import OvervoltageCategory

rating = Rating(voltage=Range(Role.RATED, max=U.V(400)), overvoltage_category=OvervoltageCategory.CAT_III)
assert rating.voltage[0].max == U.V(400)
```

A datasheet that states the current for AC and for DC side by side fills `current`; `pick` reads one.

```python
from elecdef import At, Range, Rating, Role, Unit as U, pick
from elecdef.vocab import Current

rating = Rating(current=(Range(Role.RATED, max=U.A(16), at=At(Current.AC)),
                         Range(Role.RATED, max=U.A(20), at=At(Current.DC))))
assert pick(rating.current, Current.DC).found.max == U.A(20)
```

The power a part dissipates is `power_loss`, with the load it is stated at in `at`.

```python
from elecdef import At, Range, Rating, Role, Unit as U

rating = Rating(power_loss=Range(Role.RATED, nom=U.W("4.5"), at=At(U.A(16))))
assert rating.power_loss.nom == U.W("4.5")
```

## Symbol

`Symbol` names a drawn symbol by key and version and holds nothing else of it.

```python
from elecdef import Symbol

symbol = Symbol("relay-2co", 1)
assert symbol.version == 1
```

## Coil, Contact and Relay

`Coil` and `Contact` store only the terminals their author gives. Their terminals and links are read on every access, and a `Relay` numbers its contacts 1 to n each time, so `replace` never leaves a stale marking. `Contactor` numbers `main` contacts as MAIN, then `aux` as AUX; `ContactBlock` numbers AUX from `numbered_from`.

```python
from dataclasses import replace

from elecdef import Coil, Contact, ContactBlock, Contactor, Relay, Range, Role, Unit as U
from elecdef.terminals import TerminalRole
from elecdef.vocab import CoilKind, ContactFeature, ContactForm, RelayKind, Suppression

coil = Coil(CoilKind.DC, suppression=Suppression.DIODE, voltage=Range(Role.RATED, nom=U.V(24)))
co = Contact(ContactForm.CHANGEOVER, voltage=Range(Role.LIMITING, max=U.V(250)))
assert co.voltage[0].max == U.V(250)
relay = Relay(contacts=(co, co), coil=coil)
assert [terminal.marking for terminal in relay.terminals] == ["A1", "A2", "11", "12", "14", "21", "22", "24"]
assert relay.terminals[0].role is TerminalRole.PLUS
assert [terminal.marking for terminal in replace(relay, kind=RelayKind.TIMER).terminals][2] == "15"

mirror = Contact(ContactForm.BREAK, features=frozenset({ContactFeature.MIRROR}))
contactor = Contactor(coil, (Contact(ContactForm.MAKE),) * 3, (mirror,))
assert [terminal.marking for terminal in contactor.terminals][-2:] == ["11", "12"]

block = ContactBlock((Contact(ContactForm.MAKE), Contact(ContactForm.BREAK)), numbered_from=5)
assert [terminal.marking for terminal in block.terminals] == ["53", "54", "61", "62"]
```

## TerminalBlock and Level

`TerminalBlock` holds the levels of a terminal; each `Level` gives a terminal, and a fuse or disconnect level gives a second terminal `marking'` and a link.

```python
from elecdef import TerminalBlock
from elecdef.terminal_block import Level
from elecdef.vocab import LevelKind, Potential

block = TerminalBlock(levels=(Level("1", Potential.L, LevelKind.FUSE),))
assert [terminal.marking for terminal in block.terminals] == ["1", "1'"]
assert len(block.links) == 1
```

## Connector

`Connector` states a connector family and its poles; its terminals run from 1 to the poles.

```python
from elecdef.connector import Connector
from elecdef.vocab import ConnectorFamily

connector = Connector(family=ConnectorFamily.M12, poles=4)
assert [terminal.marking for terminal in connector.terminals] == ["1", "2", "3", "4"]
```

## Computer and Port

`Computer` gives its supply terminals, then one terminal per `Port` instance.

```python
from elecdef.computer import Computer, Port
from elecdef.supply import SupplyInput
from elecdef.vocab import PortKind

computer = Computer(supply=SupplyInput(), ports=(Port(PortKind.ETHERNET, 2),))
assert [terminal.marking for terminal in computer.terminals][-2:] == ["ETHERNET1", "ETHERNET2"]
```

## Device

`Device` holds terminals and links given outright, for a thing with no block yet.

```python
from elecdef import Device
from elecdef.terminals import Terminal, TerminalRole

device = Device(terminals=(Terminal("1", TerminalRole.SIGNAL),))
assert device.terminals[0].marking == "1"
```

## PowerSupply and PlcIoUnit

A `PlcIoUnit` numbers the channels of its groups 1..N and reads its terminals on every access; a `PowerSupply` reads its input, output and OK-contact terminals the same way.

```python
from elecdef import Contact, PlcIoUnit, PowerSupply
from elecdef.connections import PUSH_IN
from elecdef.terminals import Terminal, TerminalRole
from elecdef.plc import AnalogIo, Channel, ChannelGroup, DigitalInput, DigitalOutput
from elecdef.supply import SupplyInput
from elecdef.vocab import ContactForm, Signal

group = ChannelGroup(
    Channel(Signal.DI, electrical=DigitalInput()),
    markings=("1", "2"),
    common=("1M",),
    isolated=True,
    connection=PUSH_IN,
)
assert DigitalOutput().short_circuit_protected is None
assert AnalogIo().bits is None
card = PlcIoUnit(supply=SupplyInput(), groups=(group,))
assert [channel.number for channel in card.channels] == [1, 2]
assert [terminal.marking for terminal in card.terminals] == ["+", "-", "1", "2", "1M"]

mains = SupplyInput(terminals=(Terminal("L", TerminalRole.LINE), Terminal("N", TerminalRole.LINE), Terminal("PE", TerminalRole.PE)))
psu = PowerSupply(input=mains, ok_contact=Contact(ContactForm.MAKE))
assert [terminal.marking for terminal in psu.terminals] == ["L", "N", "PE", "+", "-", "13", "14"]
```

## OverloadRelay, Fuse and CircuitBreaker

`OverloadRelay` gives a main terminal pair per pole, then its auxiliaries numbered 95 to 98; `Fuse`, `FuseHolder` and `CircuitBreaker` give a line terminal and a load terminal per pole.

```python
from elecdef import CircuitBreaker, Contact, Fuse, OverloadRelay, Range, Role, Unit
from elecdef.fuse import FuseHolder
from elecdef.terminals import LinkKind
from elecdef.vocab import ContactForm, Reset, TripClass, TripCurve

overload = OverloadRelay(
    poles=3,
    setting=Range(Role.RATED, min=Unit.A(7), max=Unit.A(10)),
    trip_class=TripClass.C10,
    reset=Reset.BOTH,
    phase_failure=True,
    aux=(Contact(ContactForm.BREAK), Contact(ContactForm.MAKE)),
)
assert [terminal.marking for terminal in overload.terminals][-4:] == ["95", "96", "97", "98"]
fuse = Fuse(current=Range(Role.RATED, nom=Unit.A(16)))
assert fuse.links[0].kind is LinkKind.PROTECTIVE
assert [terminal.marking for terminal in FuseHolder(poles=2).terminals] == ["1", "2", "3", "4"]
assert len(CircuitBreaker(poles=2, curve=TripCurve.C).terminals) == 4
```

## Product and check

`Product` wraps a block with the maker's part number and manufacturer. `check` reports content problems as a tuple of `Issue`, never raising for them; a figure a block needs is reported only inside a `Product`, because a bare block is a template.

```python
from elecdef import Fuse, IssueCode, Product, Range, Role, Unit, check

fuse = Fuse(current=Range(Role.RATED, nom=Unit.A(16)))
assert check(Product("5SD", "Maker", fuse)) == ()
assert check(Fuse()) == ()
missing = check(Product("5SD", "Maker", Fuse()))
assert [issue.code for issue in missing] == [IssueCode.MISSING_FIGURE]
assert missing[0].subject == "current"
```
