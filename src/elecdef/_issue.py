"""Issues as values: what `check` and `pick` report instead of raising."""

from dataclasses import dataclass, field
from enum import Enum, auto

from elecdef._fields import check_fields
from elecdef._sysbase import meta


class IssueCode(Enum):
    """The closed set of issue codes: `check` reports nine or two, `pick` two."""

    END_ORDER = auto()
    DUPLICATE_MARKING = auto()
    BAD_MARKING = auto()
    DANGLING_LINK = auto()
    STRAY_REST_STATE = auto()
    CONFLICTING_REST_STATE = auto()
    MISSING_FIGURE = auto()
    UNKNOWN_CLASS = auto()
    NO_RATING = auto()
    AMBIGUOUS_RATING = auto()
    DANGLING_KEY = auto()
    UNKNOWN_TERMINAL = auto()
    NOT_POSITIVE = auto()


@dataclass(frozen=True)
class Issue:
    """One finding: a code, a message and the subject path it concerns, such as `coil.voltage`."""

    code: IssueCode = field(
        metadata=meta("The kind of finding, from a closed set.", "IssueCode, by name")
    )
    message: str = field(metadata=meta("The finding stated in words.", "str"))
    subject: str = field(
        metadata=meta(
            "The path of the part of the value the finding concerns.", "str, a dotted path"
        )
    )

    def __post_init__(self) -> None:
        """Refuse a field of the wrong type."""
        check_fields(self)
