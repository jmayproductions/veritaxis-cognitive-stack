"""
Actor Cognition Module
======================
Sections 38, 41-43 of the Veritaxis Omnicopilot stack,
ported as native thinking_types intelligence modules.

Engines:
  - CausalityEngine        — Pearl do-calculus, Granger, SCM, Shapley attribution
  - IntentionMotivationEngine — Theory-of-mind: goals, plans, motivation vectors
  - DeceptionManipulationEngine — Lie detection, omissions, misdirection, propaganda
  - AgendaInfluenceEngine  — Agenda profiling, influence networks, Politigon ideology

Usage::

    from layer_2_intelligence.actor_cognition import (
        CausalityEngine, CausationType, CausalEdge,
        IntentionMotivationEngine,
        DeceptionManipulationEngine,
        AgendaInfluenceEngine,
    )
"""

from .causality_engine import (
    CausalityEngine,
    CausationType,
    CausalEdge,
)

from .intention_motivation_engine import (
    IntentionMotivationEngine,
    GoalHypothesis,
    BehaviorPattern,
    IntentionProfile,
    PlanCandidate,
    MotivationVector,
    IntentionConflict,
    IntentImpactVector,
)

from .deception_manipulation_engine import (
    DeceptionManipulationEngine,
    LieDetection,
    HalfTruth,
    Omission,
    Misdirection,
    NarrativeAgenda,
    DeceptionCluster,
    PropagandaPattern,
    DeceptionTimeline,
)

from .agenda_influence_engine import (
    AgendaInfluenceEngine,
    AgendaProfile,
    InfluenceRelation,
    IdeologySignature,
    IncentiveStructure,
    CoordinationSignal,
    AgendaHypothesis,
    PowerStructure,
    AgendaEvolutionPoint,
)

from .role_reasoning_engine import (
    RoleReasoningEngine,
    RoleAssignment,
    RoleTransition,
    AgencyScore,
    IdentityDrift,
)

from .investigation_pipeline import (
    InvestigationPipeline,
    InvestigationReport,
)

__all__ = [
    # Causality
    "CausalityEngine", "CausationType", "CausalEdge",
    # Intention
    "IntentionMotivationEngine", "GoalHypothesis", "BehaviorPattern",
    "IntentionProfile", "PlanCandidate", "MotivationVector",
    "IntentionConflict", "IntentImpactVector",
    # Deception
    "DeceptionManipulationEngine", "LieDetection", "HalfTruth",
    "Omission", "Misdirection", "NarrativeAgenda", "DeceptionCluster",
    "PropagandaPattern", "DeceptionTimeline",
    # Agenda
    "AgendaInfluenceEngine", "AgendaProfile", "InfluenceRelation",
    "IdeologySignature", "IncentiveStructure", "CoordinationSignal",
    "AgendaHypothesis", "PowerStructure", "AgendaEvolutionPoint",
    # Role
    "RoleReasoningEngine", "RoleAssignment", "RoleTransition",
    "AgencyScore", "IdentityDrift",
    # Pipeline
    "InvestigationPipeline", "InvestigationReport",
]
