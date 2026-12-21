"""A TerminationPoint whose clamping_units or conductors_per_clamp is zero reports NOT_POSITIVE."""

from elecdef import TerminationPoint, check

VIA = "check"


def issues():
    return check(TerminationPoint(clamping_units=0, conductors_per_clamp=0))
