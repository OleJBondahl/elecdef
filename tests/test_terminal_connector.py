"""E12 gate (terminal, connector, computer, device): terminals each block gives (proposed rows)."""

import dataclasses

import pytest

from elecdef import Device, TerminalBlock
from elecdef.computer import Computer, Port
from elecdef.connector import Connector
from elecdef.supply import SupplyInput
from elecdef.terminal_block import Level
from elecdef.terminals import Link, LinkKind, Side, Terminal, TerminalRole
from elecdef.vocab import ConnectorFamily, LevelKind, PortKind, Potential


def _level(marking: str, kind: LevelKind, potential: Potential = Potential.L) -> Level:
    return Level(marking, potential, kind)


def test_device_stores_terminals_and_links_as_given() -> None:
    """Terminals and links are held and returned as given (the typed fallback)."""
    terminals = (Terminal("1", TerminalRole.LINE), Terminal("2", TerminalRole.LOAD))
    links = (Link(("1", "2"), LinkKind.CONDUCTIVE),)
    device = Device(terminals=terminals, links=links)
    assert device.terminals == terminals
    assert device.links == links


def test_device_defaults_are_empty() -> None:
    """A bare Device has no terminals, no links and nothing else filled."""
    device = Device()
    assert (device.terminals, device.links) == ((), ())
    assert device.rating is device.connection is device.body is device.symbol is None


@pytest.mark.parametrize("field", ["terminals", "links"])
def test_device_wrong_types_raise(field: str) -> None:
    """A non-tuple, or a tuple of the wrong item, is a TypeError."""
    with pytest.raises(TypeError):
        Device(**{field: ["x"]})  # ty: ignore[invalid-argument-type] - refused on purpose
    with pytest.raises(TypeError):
        Device(**{field: ("x",)})  # ty: ignore[invalid-argument-type] - refused on purpose


def test_feed_through_level_gives_one_terminal() -> None:
    """Proposed row: a FEED_THROUGH level on two sides gives one terminal and no link."""
    block = TerminalBlock(levels=(_level("1", LevelKind.FEED_THROUGH),))
    assert block.terminals == (Terminal("1", TerminalRole.SUPPLY),)
    assert block.links == ()


def test_fuse_level_gives_a_primed_terminal_and_a_link() -> None:
    """Proposed row (D7): a FUSE level gives `1` on side A, `1'` on side B and a protective link."""
    block = TerminalBlock(levels=(_level("1", LevelKind.FUSE),))
    assert block.terminals == (
        Terminal("1", TerminalRole.SUPPLY, Side.A),
        Terminal("1'", TerminalRole.SUPPLY, Side.B),
    )
    assert block.links == (Link(("1", "1'"), LinkKind.PROTECTIVE),)


def test_disconnect_level_gives_a_switched_link() -> None:
    """Proposed row (D7): a DISCONNECT level gives two terminals and a link closed at rest."""
    block = TerminalBlock(levels=(_level("2", LevelKind.DISCONNECT),))
    assert [terminal.marking for terminal in block.terminals] == ["2", "2'"]
    assert block.links == (Link(("2", "2'"), LinkKind.SWITCHED, closed_at_rest=True),)


def test_pe_level_has_the_pe_role() -> None:
    """Proposed row: a PE level carries the PE role; a signal potential the SIGNAL role."""
    block = TerminalBlock(
        levels=(
            _level("PE", LevelKind.PE, Potential.PE),
            _level("3", LevelKind.SENSOR_ACTUATOR, Potential.SIGNAL),
        )
    )
    assert [terminal.role for terminal in block.terminals] == [TerminalRole.PE, TerminalRole.SIGNAL]


def test_levels_are_needed_and_terminals_follow_replace() -> None:
    """`needs` names levels; terminals are computed per read, so replace never leaves them stale."""
    assert TerminalBlock.needs == ("levels",)
    block = TerminalBlock(levels=(_level("1", LevelKind.FEED_THROUGH),))
    changed = dataclasses.replace(block, levels=(_level("7", LevelKind.FEED_THROUGH),))
    assert changed.terminals[0].marking == "7"
    assert TerminalBlock().terminals == ()


def test_level_marking_must_be_a_str() -> None:
    """A Level marking that is not a str is a TypeError."""
    with pytest.raises(TypeError):
        Level(1, Potential.L, LevelKind.FEED_THROUGH)  # ty: ignore[invalid-argument-type] - refused on purpose


def test_connector_terminals_run_one_to_poles() -> None:
    """Proposed row: poles=4 gives terminals 1 to 4, in order."""
    connector = Connector(family=ConnectorFamily.M12, poles=4)
    assert [terminal.marking for terminal in connector.terminals] == ["1", "2", "3", "4"]
    assert connector.links == ()
    assert Connector().terminals == ()


@pytest.mark.parametrize("poles", [0, -1, True, "4"])
def test_connector_bad_poles_raise(poles: object) -> None:
    """Zero, a negative, a bool and a str are not poles."""
    with pytest.raises(TypeError):
        Connector(poles=poles)  # ty: ignore[invalid-argument-type] - refused on purpose


def test_connector_shielded_must_be_a_bool() -> None:
    """A shielded flag that is not a bool is a TypeError."""
    with pytest.raises(TypeError):
        Connector(shielded=1)  # ty: ignore[invalid-argument-type] - refused on purpose


def test_computer_terminals_are_supply_then_ports() -> None:
    """Proposed row: supply terminals first, then ETHERNET1, ETHERNET2 for count 2."""
    computer = Computer(supply=SupplyInput(), ports=(Port(PortKind.ETHERNET, 2),))
    assert [terminal.marking for terminal in computer.terminals] == [
        "+",
        "-",
        "ETHERNET1",
        "ETHERNET2",
    ]
    assert computer.links == ()
    assert Computer().terminals == ()


def test_port_instances_are_numbered_per_kind() -> None:
    """Two Port entries of one kind never repeat a marking; another kind restarts at 1."""
    computer = Computer(
        ports=(Port(PortKind.USB), Port(PortKind.ETHERNET), Port(PortKind.USB, 2)),
    )
    assert [terminal.marking for terminal in computer.terminals] == [
        "USB1",
        "ETHERNET1",
        "USB2",
        "USB3",
    ]


@pytest.mark.parametrize("count", [0, -1, True, 1.5])
def test_port_bad_count_raises(count: object) -> None:
    """A count that is not a positive int is a TypeError."""
    with pytest.raises(TypeError):
        Port(PortKind.USB, count)  # ty: ignore[invalid-argument-type] - refused on purpose


def test_shielded_connector_ends_with_an_sh_screen_terminal() -> None:
    """Proposed row: a shielded connector adds `SH` after its poles, with the role SCREEN."""
    terminals = Connector(poles=2, shielded=True).terminals
    assert [terminal.marking for terminal in terminals] == ["1", "2", "SH"]
    assert terminals[-1].role is TerminalRole.SCREEN
    assert [terminal.marking for terminal in Connector(poles=2).terminals] == ["1", "2"]
