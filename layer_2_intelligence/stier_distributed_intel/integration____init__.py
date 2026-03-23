# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Integration Module
# ═══════════════════════════════════════════════════════════════════════════════

"""
Integration bridges for distributed intelligence.

Connects to other S_TIER components.
"""

from .core_bridge import CoreBridge
from .governance_bridge import GovernanceBridge
from .evolution_bridge import EvolutionBridge
from .civilization_bridge import CivilizationBridge
from .deterministic_bridge import DeterministicBridge

__all__ = [
    "CoreBridge",
    "GovernanceBridge",
    "EvolutionBridge",
    "CivilizationBridge",
    "DeterministicBridge",
]
