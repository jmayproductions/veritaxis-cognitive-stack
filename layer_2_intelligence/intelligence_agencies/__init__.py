# Intelligence Agencies — Layer 2 module
# Entity-level behavior simulators for CIA, FBI, NSA, DHS, MOSSAD
# live in politigon/entity_logic.py
from layer_2_intelligence.politigon.entity_logic import (
    EntityLogicBase,
    EntityLogicResult,
    EntityAction,
    EntityType,
    ILPOptimizer,
    get_entity,
    analyze_entity,
    analyze_all,
    ENTITY_IDS,
)

# Convenience: expose individual agency classes directly
from layer_2_intelligence.politigon.entity_logic import (
    EntityLogic_CIA,
    EntityLogic_FBI,
    EntityLogic_NSA,
    EntityLogic_DHS,
    EntityLogic_MOSSAD,
)

INTELLIGENCE_AGENCY_IDS = ["CIA", "FBI", "NSA", "DHS", "MOSSAD"]

# IAL v1.0 — full 10-agency engine (M-176)
from .intelligence_agencies_engine import (
    AgencyDecisionEngine, create_agency_decision_engine,
    TransparencyComplianceAnalyzer, create_transparency_analyzer,
    SignalsIntelligenceClassifier,
    CIAEntityLogicSystem, MI6EntityLogicSystem, GCHQEntityLogicSystem,
    GRUEntityLogicSystem, IRGCQudsLogicSystem, MSSLogicSystem,
    ICELogicSystem, CISALogicSystem, TSALogicSystem, FEMALogicSystem,
    AgencyDecision, AgencyProfile, TransparencyReport, SignalsIntelProfile, IALResult,
    AgencyTier, OperationalDoctrine, TransparencyLevel,
)

__all__ = [
    # IAL v1.0 10-agency engine
    "AgencyDecisionEngine", "create_agency_decision_engine",
    "TransparencyComplianceAnalyzer", "create_transparency_analyzer",
    "SignalsIntelligenceClassifier",
    "CIAEntityLogicSystem", "MI6EntityLogicSystem", "GCHQEntityLogicSystem",
    "GRUEntityLogicSystem", "IRGCQudsLogicSystem", "MSSLogicSystem",
    "ICELogicSystem", "CISALogicSystem", "TSALogicSystem", "FEMALogicSystem",
    "AgencyDecision", "AgencyProfile", "TransparencyReport", "SignalsIntelProfile", "IALResult",
    "AgencyTier", "OperationalDoctrine", "TransparencyLevel",
    # Legacy politigon re-exports
    "EntityLogicBase",
    "EntityLogicResult",
    "EntityAction",
    "EntityType",
    "ILPOptimizer",
    "get_entity",
    "analyze_entity",
    "analyze_all",
    "ENTITY_IDS",
    "INTELLIGENCE_AGENCY_IDS",
    "EntityLogic_CIA",
    "EntityLogic_FBI",
    "EntityLogic_NSA",
    "EntityLogic_DHS",
    "EntityLogic_MOSSAD",
]
