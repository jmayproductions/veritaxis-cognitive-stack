"""Structured Analytic Techniques (SAT) v1.0 — Layer 2/3, M-191. 26 IC techniques."""
__version__ = "1.0.0"; __module__ = "structured_analytic_techniques"; __layer__ = 2

from .sat_engine import (
    # Orchestrator
    SATOrchestrator, create_sat_orchestrator,

    # Shared types
    SATResult, SATCategory,

    # Diagnostic
    ACH, ACHHypothesis, ACHEvidence,
    KAC,
    LinchpinAnalysis,
    IndicatorsAnalysis,
    QualityOfInformationCheck,
    TimelineAnalysis,

    # Contrarian
    RedTeam,
    DevilsAdvocacy,
    RedCellAnalysis,
    StrategicAssumptionsSurfacing,

    # Imaginative
    StructuredBrainstorming,
    Premortem,
    ScenarioPlanning,
    MindMapping,
    OutsideInThinking,
    WhatIfAnalysis,
    AlternativeFuturesAnalysis,
    SimpleScenarios,
    ConeOfPlausibility,
    ForceFieldAnalysis,
    CausalFlowDiagram,
    NetworkMapping,
    CrossImpactAnalysis,

    # Decision
    Delphi, ExpertEstimate,
    HILP,
    InfluenceMatrix,

    # Registry
    SAT_REGISTRY,
)

__all__ = [
    "SATOrchestrator", "create_sat_orchestrator",
    "SATResult", "SATCategory",
    "ACH", "ACHHypothesis", "ACHEvidence",
    "KAC", "LinchpinAnalysis", "IndicatorsAnalysis",
    "QualityOfInformationCheck", "TimelineAnalysis",
    "RedTeam", "DevilsAdvocacy", "RedCellAnalysis", "StrategicAssumptionsSurfacing",
    "StructuredBrainstorming", "Premortem", "ScenarioPlanning",
    "MindMapping", "OutsideInThinking", "WhatIfAnalysis",
    "AlternativeFuturesAnalysis", "SimpleScenarios", "ConeOfPlausibility",
    "ForceFieldAnalysis", "CausalFlowDiagram", "NetworkMapping", "CrossImpactAnalysis",
    "Delphi", "ExpertEstimate", "HILP", "InfluenceMatrix",
    "SAT_REGISTRY",
]
