# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Integration Module
# ═══════════════════════════════════════════════════════════════════════════════

"""
Integration bridges to other S_TIER components.

Connects governance to the sovereign intelligence stack.
"""

from .core_bridge import CoreBridge, GovernanceIntegration
from .evolution_bridge import EvolutionBridge, EvolutionGovernance
from .civilization_bridge import CivilizationBridge, CivilizationGovernance
from .deterministic_bridge import DeterministicBridge, DeterministicGovernance
from .testbed_bridge import TestbedBridge, TestbedGovernance

__all__ = [
    "CoreBridge",
    "GovernanceIntegration",
    "EvolutionBridge",
    "EvolutionGovernance",
    "CivilizationBridge",
    "CivilizationGovernance",
    "DeterministicBridge",
    "DeterministicGovernance",
    "TestbedBridge",
    "TestbedGovernance",
]
