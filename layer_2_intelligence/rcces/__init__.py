"""
RCCES — Reality Convergence & Consensus Engineering System
Module #67 — Veritaxis Cognitive Stack

The system that designs how the information war ends.
Goes from "understanding the battlefield" (RFPWS) to "engineering the peace" (RCCES).

Core metrics:
- RCS  (Reality Convergence Score)        — can these groups be aligned?
- BNV  (Bridge Narrative Viability)       — will this message connect them?
- CSM  (Consensus Surface Map)            — where do they already agree?
- BTP  (Belief Transition Probability)    — who can be moved and when?
- CER  (Conflict Escalation Risk)         — what will make things worse?

Public API:
    from layer_2_intelligence.rcces import RCCESEngine, RCCESConfig
    engine = RCCESEngine()
    report = engine.convergence_plan("vaccine hesitancy", group_data)
    quick  = engine.quick_plan("climate debate", beliefs_a, beliefs_b)
"""

from .engine import RCCESEngine
from .schemas import (
    # Enums
    ConvergencePathType,
    EscalationRisk,
    # Core metrics
    RealityConvergenceScore,
    BridgeNarrativeViability,
    BridgeNarrative,
    ConsensusSurface,
    BeliefTransitionProbability,
    ConflictEscalationRisk,
    # Analysis outputs
    ConvergenceAnalysis,
    BridgeAnalysis,
    ConsensusAnalysis,
    TransitionAnalysis,
    RiskAnalysis,
    StrategyReport,
    # Final report
    ConvergenceReport,
    # Config
    RCCESConfig,
)
from .agents import (
    ConvergenceAgent,
    BridgeAgent,
    ConsensusAgent,
    TransitionAgent,
    RiskAgent,
    StrategyAgent,
    OrchestratorAgent,
)

__all__ = [
    # Engine
    "RCCESEngine",
    # Config
    "RCCESConfig",
    # Enums
    "ConvergencePathType",
    "EscalationRisk",
    # Core metrics
    "RealityConvergenceScore",
    "BridgeNarrativeViability",
    "BridgeNarrative",
    "ConsensusSurface",
    "BeliefTransitionProbability",
    "ConflictEscalationRisk",
    # Analysis outputs
    "ConvergenceAnalysis",
    "BridgeAnalysis",
    "ConsensusAnalysis",
    "TransitionAnalysis",
    "RiskAnalysis",
    "StrategyReport",
    "ConvergenceReport",
    # Agents (for direct use)
    "ConvergenceAgent",
    "BridgeAgent",
    "ConsensusAgent",
    "TransitionAgent",
    "RiskAgent",
    "StrategyAgent",
    "OrchestratorAgent",
]
