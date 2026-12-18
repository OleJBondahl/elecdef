"""D24 ratchet: the surface printer prints each field definition; undefined fields only fall."""

import textwrap

from elecdef import _api
from elecdef.__main__ import main

# Fields without a definition today; a change that defines fields lowers it, never raises it.
UNDEFINED_STOCK = 180

DOOR = '''
"""A stand-in door."""
import dataclasses

__all__ = ["Box", "LIMIT"]


@dataclasses.dataclass(frozen=True)
class Box:
    """A box."""

    width: int = dataclasses.field(default=1, metadata={"definition": "How wide it is."})
    depth: int = 1


LIMIT = 3
'''


def _door(tmp_path, monkeypatch):
    (tmp_path / "standin_fields.py").write_text(textwrap.dedent(DOOR), encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))


def test_render_prints_a_defined_field_and_skips_an_undefined_one(tmp_path, monkeypatch):
    _door(tmp_path, monkeypatch)
    text = _api.render(("standin_fields",))
    assert "    A box.\n    field width: How wide it is.\n" in text
    assert "field depth" not in text


def test_undefined_fields_lists_only_the_bare_ones(tmp_path, monkeypatch):
    _door(tmp_path, monkeypatch)
    assert _api.undefined_fields(("standin_fields",)) == ("Box.depth",)


def test_the_stock_of_undefined_fields_does_not_rise():
    assert len(_api.undefined_fields(_api.DOORS)) == UNDEFINED_STOCK


def test_main_lists_the_undefined_fields(capsys):
    assert main(["undefined"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == UNDEFINED_STOCK
    assert lines == sorted(lines)
