"""Drone Warfare Intelligence Engine (DWI) v1.0 — Layer 2, M-175. Defensive open-source analysis."""
__version__ = "1.0.0"; __module__ = "drone_warfare"; __layer__ = 2

from .drone_warfare_engine import (
    # Orchestrators
    DroneWarfareSystemicAnalysisEngine, DW_SAE_PSE, UnifiedLiveOpsIntelligenceSystem,
    create_drone_warfare_engine, create_pse, create_liveops_system,
    # Analyzers
    SwarmTacticsAnalyzer, DroneTargetingPatternExtractor,
    CountermeasureClassifier, CampaignTrajectoryModeler, BattleDamageAssessmentEngine,
    # Data types
    IncidentReport, SwarmTacticsProfile, TargetingPattern,
    CountermeasureAssessment, CampaignTrajectory, BattleDamageAssessment,
    DWIResult, EscalationSimResult, LiveOpsIntelligence,
    # Enums
    SwarmFormationType, CountermeasureType, ThreatCategory, EscalationTrajectory,
)

__all__ = [
    "DroneWarfareSystemicAnalysisEngine", "DW_SAE_PSE", "UnifiedLiveOpsIntelligenceSystem",
    "create_drone_warfare_engine", "create_pse", "create_liveops_system",
    "SwarmTacticsAnalyzer", "DroneTargetingPatternExtractor",
    "CountermeasureClassifier", "CampaignTrajectoryModeler", "BattleDamageAssessmentEngine",
    "IncidentReport", "SwarmTacticsProfile", "TargetingPattern",
    "CountermeasureAssessment", "CampaignTrajectory", "BattleDamageAssessment",
    "DWIResult", "EscalationSimResult", "LiveOpsIntelligence",
    "SwarmFormationType", "CountermeasureType", "ThreatCategory", "EscalationTrajectory",
]
