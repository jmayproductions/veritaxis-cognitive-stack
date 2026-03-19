"""
Surveillance Module
===================
Counter-surveillance, dead drops, burner management, and 
physical/digital surveillance modeling.

WARNING: For research, simulation, and counter-defense purposes only.
"""

from .countersurveillance import (
    SurveillanceCounterplay,
    RouteVariationEngine,
    TailDetector,
    SafeHouseManager
)

from .covert_comms import (
    DigitalDeadDrop,
    BurnerManager,
    CovertChannelSelector,
    SignalProtocol
)

__all__ = [
    # Counter-surveillance
    "SurveillanceCounterplay",
    "RouteVariationEngine",
    "TailDetector",
    "SafeHouseManager",
    # Covert Communications
    "DigitalDeadDrop",
    "BurnerManager",
    "CovertChannelSelector",
    "SignalProtocol",
]
