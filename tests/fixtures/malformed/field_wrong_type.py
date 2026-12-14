"""A block field given a set where a frozenset is annotated is malformed."""

from elecdef import Contact
from elecdef.vocab import ContactFeature


def build():
    return Contact(features={ContactFeature.MIRROR})  # ty: ignore[invalid-argument-type] - the malformed value
