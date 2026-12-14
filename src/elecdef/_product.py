"""The Symbol reference a drawn block holds, and the Product envelope around a block."""

from dataclasses import dataclass

from elecdef._block import Block
from elecdef._fields import check_fields

__all__ = ["Product", "Symbol"]


@dataclass(frozen=True)
class Symbol:
    """A reference to a drawn symbol by key and version.

    Nothing else of the symbol is held here.
    """

    key: str
    version: int

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type."""
        check_fields(self)


@dataclass(frozen=True)
class Product:
    """A maker's product: part number, manufacturer, optional name and the block it is.

    `check` reports the figures the block's kind needs only for a block inside a Product.
    """

    mpn: str
    manufacturer: str
    block: Block
    name: str | None = None

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type."""
        check_fields(self)
