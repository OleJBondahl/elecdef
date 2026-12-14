"""The terminal issues of `check`: marking syntax per authored terminal, uniqueness over device."""

from dataclasses import fields

from elecdef._block import Block
from elecdef._checkwalk import join, walk
from elecdef._issue import Issue, IssueCode
from elecdef.terminals import Link, LinkKind, Terminal, TerminalRole, _is_marking


def _terminal_field(block: Block) -> str | None:
    """The attribute that holds the terminals the author gave, or a leaf's computed `terminals`."""
    names = {item.name for item in fields(block)}
    if "own_terminals" in names:
        return "own_terminals"
    if "terminals" in names:
        return "terminals"
    leaf = all(item is block for _, item in walk(block) if isinstance(item, Block))
    return "terminals" if leaf and hasattr(block, "terminals") else None


def authored(path: str, block: Block) -> list[tuple[str, Terminal]]:
    """Each authored terminal, with its subject path; a composite's computed ones are not."""
    name = _terminal_field(block)
    if name is None:
        return []
    return [
        (f"{join(path, name)}[{index}]", terminal)
        for index, terminal in enumerate(getattr(block, name))
    ]


def marking_issues(path: str, block: Block) -> list[Issue]:
    """BAD_MARKING for each authored terminal whose marking is not a run of marking characters."""
    return [
        Issue(
            IssueCode.BAD_MARKING,
            f"terminal marking {terminal.marking!r} is not a run of marking characters",
            subject,
        )
        for subject, terminal in authored(path, block)
        if not _is_marking(terminal.marking)
    ]


def link_issues(path: str, block: Block) -> list[Issue]:
    """DANGLING_LINK for each link marking that names no terminal of the block."""
    names = {terminal.marking for terminal in getattr(block, "terminals", ())}
    return [
        Issue(
            IssueCode.DANGLING_LINK,
            f"link names {marking!r}, which is no terminal",
            f"{join(path, 'links')}[{index}]",
        )
        for index, link in enumerate(getattr(block, "links", ()))
        for marking in link.markings
        if marking not in names
    ]


def rest_state_issues(path: str, block: Block) -> list[Issue]:
    """STRAY_REST_STATE for each link that is not SWITCHED yet states `closed_at_rest`."""
    return [
        Issue(
            IssueCode.STRAY_REST_STATE,
            f"a {link.kind.name} link states a rest state; only a SWITCHED link has one",
            f"{join(path, 'links')}[{index}]",
        )
        for index, link in enumerate(getattr(block, "links", ()))
        if link.kind is not LinkKind.SWITCHED and link.closed_at_rest is not None
    ]


def _rest_state_of(link: Link, roles: dict[str, TerminalRole]) -> bool | None:
    """The rest state a switched link's roles give: BREAK terminal closed, MAKE terminal open."""
    given = {roles.get(m) for m in link.markings}
    if link.kind is not LinkKind.SWITCHED or given == {TerminalRole.BREAK, TerminalRole.MAKE}:
        return None
    if TerminalRole.BREAK in given:
        return True
    return False if TerminalRole.MAKE in given else None


def conflicting_rest_issues(path: str, block: Block) -> list[Issue]:
    """CONFLICTING_REST_STATE: switched link whose break or make terminal denies its rest state."""
    roles = {terminal.marking: terminal.role for terminal in getattr(block, "terminals", ())}
    return [
        Issue(
            IssueCode.CONFLICTING_REST_STATE,
            f"the link states closed_at_rest={link.closed_at_rest} against its terminal roles",
            f"{join(path, 'links')}[{index}]",
        )
        for index, link in enumerate(getattr(block, "links", ()))
        if link.closed_at_rest is not None
        and _rest_state_of(link, roles) not in (None, link.closed_at_rest)
    ]


def _subjects(root: Block, terminals: tuple[Terminal, ...]) -> list[str]:
    """The subject of each terminal in the root's full set: its authored path, or `terminals[i]`."""
    pool = [
        pair
        for path, item in walk(root)
        if isinstance(item, Block)
        for pair in authored(path, item)
    ]
    subjects: list[str] = []
    for index, terminal in enumerate(terminals):
        match = next((at for at, (_, given) in enumerate(pool) if given == terminal), None)
        subjects.append(pool.pop(match)[0] if match is not None else f"terminals[{index}]")
    return subjects


def duplicate_issues(root: Block) -> list[Issue]:
    """DUPLICATE_MARKING for each repeat after the first over the outermost block's terminals."""
    terminals = tuple(getattr(root, "terminals", ()))
    found: list[Issue] = []
    seen: set[tuple[str, object]] = set()
    for terminal, subject in zip(terminals, _subjects(root, terminals), strict=True):
        if (terminal.marking, terminal.side) in seen:
            side = f" on side {terminal.side.name}" if terminal.side else ""
            message = f"terminal marking {terminal.marking!r} is repeated{side}"
            found.append(Issue(IssueCode.DUPLICATE_MARKING, message, subject))
        seen.add((terminal.marking, terminal.side))
    return found
