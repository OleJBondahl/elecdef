"""Helpers the system layer shares: field metadata, NFC text and sets in canonical order."""

import unicodedata
from collections.abc import Callable

__all__ = ["canonical", "meta", "text"]


def meta(definition: str, domain: str, iev: str = "UNVERIFIED") -> dict[str, str]:
    """The metadata of a defined field: its definition, value domain and the IEV term to look up."""
    return {"definition": definition, "domain": domain, "iev": iev}


def text(value: str) -> str:
    """The NFC form of a text; an empty text or one with a control character is a TypeError."""
    normal = unicodedata.normalize("NFC", value)
    if not normal or any(unicodedata.category(char) == "Cc" for char in normal):
        message = f"a text is non-empty and holds no control character, not {value!r}"
        raise TypeError(message)
    return normal


def canonical[T](items: tuple[T, ...], order: Callable[[T], str]) -> tuple[T, ...]:
    """The items sorted by the text `order` gives; two items with one text are a TypeError."""
    ordered = sorted(items, key=order)
    keys = [order(item) for item in ordered]
    if len(set(keys)) != len(keys):
        message = "a set holds one member twice"
        raise TypeError(message)
    return tuple(ordered)
