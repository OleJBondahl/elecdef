"""Helpers the system layer shares: field metadata and NFC text."""

import unicodedata

__all__ = ["meta", "text"]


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
