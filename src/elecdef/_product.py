"""The Symbol reference a drawn block holds, and the Product envelope around a block."""

from dataclasses import dataclass, field

from elecdef._block import Block
from elecdef._fields import check_fields
from elecdef._sysbase import meta

__all__ = ["Product", "Symbol"]


@dataclass(frozen=True)
class Symbol:
    """A reference to a drawn symbol by key and version.

    Nothing else of the symbol is held here.
    """

    key: str = field(metadata=meta("The key that names the drawn symbol.", "str, non-empty"))
    version: int = field(metadata=meta("The revision of the drawn symbol that is meant.", "int"))

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type."""
        check_fields(self)


@dataclass(frozen=True)
class Product:
    """A maker's product: part number, manufacturer, optional name and the block it is.

    `check` reports the figures the block's kind needs only for a block inside a Product.
    """

    mpn: str = field(
        metadata=meta("The maker's part number that identifies the product.", "str, non-empty")
    )
    manufacturer: str = field(metadata=meta("The maker of the product.", "str, non-empty"))
    block: Block = field(
        metadata=meta("The electrical description of what the product is.", "Block")
    )
    name: str | None = field(
        default=None,
        metadata=meta("A descriptive name of the product.", "str, non-empty, or None"),
    )

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type."""
        check_fields(self)
