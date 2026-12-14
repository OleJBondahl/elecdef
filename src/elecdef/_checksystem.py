"""The structure issues `check` reports for a System: an absent key, an absent terminal.

It judges nothing else: whether a node agrees with its conductors is not a check of this library.
"""

from elecdef._issue import Issue, IssueCode
from elecdef._syskey import Key, OccurrenceRef
from elecdef._system import System
from elecdef._systerminal import Container, Occurrence, TerminalRef


def _terminals(occurrence: Occurrence) -> tuple[tuple[str, object], ...]:
    """The (marking, side) of each terminal the occurrence's type or container holds."""
    held = occurrence.of
    held = getattr(held, "block", held)
    terminals = held.interface if isinstance(held, Container) else getattr(held, "terminals", ())
    return tuple((terminal.marking, terminal.side) for terminal in terminals)


def _dangling(path: str, what: str, key: Key) -> Issue:
    message = f"{what} {'/'.join(key.segments)} names nothing in the system"
    return Issue(IssueCode.DANGLING_KEY, message, path)


def _terminal_issues(system: System, path: str, ref: TerminalRef) -> list[Issue]:
    """DANGLING_KEY for an absent occurrence, UNKNOWN_TERMINAL for a terminal it does not hold."""
    occurrence = system.occurrence(ref.at)
    if occurrence is None:
        return [_dangling(path, "occurrence", ref.at.key)]
    if (ref.marking, ref.side) in _terminals(occurrence):
        return []
    side = "no side" if ref.side is None else f"side {ref.side.name}"
    message = (
        f"terminal {ref.marking} ({side}) is not on occurrence {'/'.join(ref.at.key.segments)}"
    )
    return [Issue(IssueCode.UNKNOWN_TERMINAL, message, path)]


def _occurrence_issues(system: System, path: str, key: Key | None) -> list[Issue]:
    """DANGLING_KEY when a key that should name an occurrence names none; None is not stated."""
    if key is None or system.occurrence(OccurrenceRef(key)) is not None:
        return []
    return [_dangling(path, "occurrence", key)]


def _numbered(
    path: str, name: str, items: tuple[TerminalRef, ...]
) -> list[tuple[str, TerminalRef]]:
    return [(f"{path}.{name}[{index}]", ref) for index, ref in enumerate(items)]


def _node_issues(system: System) -> list[Issue]:
    found: list[Issue] = []
    for index, node in enumerate(system.nodes):
        path = f"nodes[{index}]"
        for subject, ref in _numbered(path, "terminals", node.terminals):
            found += _terminal_issues(system, subject, ref)
        if node.rail is not None and system.rail(node.rail) is None:
            found.append(_dangling(f"{path}.rail", "rail", node.rail.key))
    return found


def _conductor_issues(system: System) -> list[Issue]:
    found: list[Issue] = []
    for index, conductor in enumerate(system.conductors):
        path = f"conductors[{index}]"
        found += _terminal_issues(system, f"{path}.a", conductor.a)
        found += _terminal_issues(system, f"{path}.b", conductor.b)
        found += _occurrence_issues(system, f"{path}.carrier", conductor.carrier)
    return found


def _placement_issues(system: System) -> list[Issue]:
    found: list[Issue] = []
    for index, placement in enumerate(system.placements):
        path = f"placements[{index}]"
        found += _occurrence_issues(system, f"{path}.occurrence", placement.occurrence.key)
        if system.aspect(placement.aspect) is None:
            found.append(_dangling(f"{path}.aspect", "aspect node", placement.aspect.key))
    return found


def _supply_issues(system: System) -> list[Issue]:
    found: list[Issue] = []
    for index, supply in enumerate(system.supplies):
        path = f"supplies[{index}]"
        found += _occurrence_issues(system, f"{path}.at", supply.at)
        for subject, ref in _numbered(path, "terminals", supply.terminals):
            found += _terminal_issues(system, subject, ref)
        for number, rail in enumerate(supply.rails):
            for strip, key in enumerate(rail.strips):
                found += _occurrence_issues(system, f"{path}.rails[{number}].strips[{strip}]", key)
    return found


def system_issues(system: System) -> tuple[Issue, ...]:
    """The structure issues of a system: nodes, conductors, placements, then supplies."""
    return tuple(
        _node_issues(system)
        + _conductor_issues(system)
        + _placement_issues(system)
        + _supply_issues(system)
    )
