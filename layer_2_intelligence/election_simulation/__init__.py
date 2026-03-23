"""
Election Simulation Engine (ESE) v1.0
Layer 2 Intelligence — Stack AB
Spec: MODULE_REGISTRY.md M-172, polalgo.md
"""

__version__ = "1.0.0"
__module__  = "election_simulation"
__layer__   = 2

from .election_engine import (
    # Master orchestrator
    ElectionSimulationEngine,

    # Core simulators
    ElectionSimulator,
    ElectionSimulatorWithBarriers,
    ElectionSimulatorWithFactors,

    # Societal loops
    WealthDistributionSimulator,
    UnrestProbabilitySimulator,
    PolarizationIndexSimulator,
    MediaTrustSimulator,
    SocialConformitySimulator,
    NarrativeInfluenceSimulator,
    ConfrontationDynamicsSimulator,

    # Models
    Candidate,
    ElectionResult,
    BarrierConfig,
    FactorConfig,
    SocietalState,

    # Enums
    ElectionSystem,
    CandidateParty,
)

__all__ = [
    "ElectionSimulationEngine",
    "ElectionSimulator",
    "ElectionSimulatorWithBarriers",
    "ElectionSimulatorWithFactors",
    "WealthDistributionSimulator",
    "UnrestProbabilitySimulator",
    "PolarizationIndexSimulator",
    "MediaTrustSimulator",
    "SocialConformitySimulator",
    "NarrativeInfluenceSimulator",
    "ConfrontationDynamicsSimulator",
    "Candidate",
    "ElectionResult",
    "BarrierConfig",
    "FactorConfig",
    "SocietalState",
    "ElectionSystem",
    "CandidateParty",
]
