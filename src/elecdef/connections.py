"""The thirteen leaf connections, each stating its technology only."""

from elecdef._connection import TerminationPoint
from elecdef.vocab import Technology

__all__ = [
    "BOLT",
    "CRIMP",
    "IDC",
    "PLUG_IN",
    "PRESS_IN",
    "PUSH_IN",
    "SCREW",
    "SMD",
    "SOLDER",
    "SPRING_CAGE",
    "TENSION",
    "THT",
    "WIRE_WRAP",
]

SCREW = TerminationPoint(technology=Technology.SCREW)
SPRING_CAGE = TerminationPoint(technology=Technology.SPRING_CAGE)
PUSH_IN = TerminationPoint(technology=Technology.PUSH_IN)
TENSION = TerminationPoint(technology=Technology.TENSION)
IDC = TerminationPoint(technology=Technology.IDC)
CRIMP = TerminationPoint(technology=Technology.CRIMP)
SOLDER = TerminationPoint(technology=Technology.SOLDER)
PRESS_IN = TerminationPoint(technology=Technology.PRESS_IN)
PLUG_IN = TerminationPoint(technology=Technology.PLUG_IN)
BOLT = TerminationPoint(technology=Technology.BOLT)
WIRE_WRAP = TerminationPoint(technology=Technology.WIRE_WRAP)
THT = TerminationPoint(technology=Technology.THT)
SMD = TerminationPoint(technology=Technology.SMD)
