"""
Corporate Power Analysis Engine (CPAE) v1.0
Layer 2 Intelligence — Stack AA: IME → CPAE → FSI → SAS → EOI

30+ entity-specific agent/decision/grok triples.
Spec: MODULE_REGISTRY.md M-171, polalgo.md
"""

__version__ = "1.0.0"
__module__  = "corporate_power"
__layer__   = 2

from .corporate_power_engine import (
    # Core orchestrator
    CorporatePowerAnalyzer,
    create_corporate_power_analyzer,
    get_entity_agent,

    # Entity agents (30+)
    FederalReserveAgent,
    NYSEAgent,
    BlackRockAgent,
    DeutscheBankAgent,
    LMAgent,
    RaytheonAgent,
    BlackwaterAgent,
    BoeingAgent,
    AmazonAgent,
    MetaAgent,
    GoogleAgent,
    TeslaAgent,
    ShellAgent,
    ChevronAgent,
    ExxonMobilAgent,
    BPAgent,
    SaudiAramcoAgent,
    CocaColaAgent,
    NikeAgent,
    WalmartAgent,
    CaterpillarAgent,
    FordAgent,
    GMAgent,
    FoxAgent,
    NBCUniversalAgent,
    TimeWarnerAgent,
    PurduePharmaAgent,
    DeBeersAgent,
    KochIndustriesAgent,
    USChamberAgent,

    # Decision / grok infrastructure
    CorporateAgentBase,
    CorporateDecisionEngine,
    EntityGrokInterface,

    # Sub-analyzers
    LSTMCorporateForecaster,
    ContractAnomalyDetector,
    ESGContradictionAnalyzer,
    PassiveInvestingNarrativeAnalyzer,

    # Models
    EntityInput,
    EntityDecision,
    CorporateAnalysisResult,
    ContractRecord,
    ContractAnomalyResult,
    ESGClaim,
    ESGContradictionReport,
    PassiveInvestingAnalysis,

    # Enums
    CorporateSector,
    PowerTier,
    ESGLabel,

    # Registry
    ENTITY_REGISTRY,
)

__all__ = [
    "CorporatePowerAnalyzer", "create_corporate_power_analyzer", "get_entity_agent",
    "FederalReserveAgent", "NYSEAgent", "BlackRockAgent", "DeutscheBankAgent",
    "LMAgent", "RaytheonAgent", "BlackwaterAgent", "BoeingAgent",
    "AmazonAgent", "MetaAgent", "GoogleAgent", "TeslaAgent",
    "ShellAgent", "ChevronAgent", "ExxonMobilAgent", "BPAgent", "SaudiAramcoAgent",
    "CocaColaAgent", "NikeAgent", "WalmartAgent", "CaterpillarAgent",
    "FordAgent", "GMAgent",
    "FoxAgent", "NBCUniversalAgent", "TimeWarnerAgent",
    "PurduePharmaAgent", "DeBeersAgent", "KochIndustriesAgent", "USChamberAgent",
    "CorporateAgentBase", "CorporateDecisionEngine", "EntityGrokInterface",
    "LSTMCorporateForecaster", "ContractAnomalyDetector",
    "ESGContradictionAnalyzer", "PassiveInvestingNarrativeAnalyzer",
    "EntityInput", "EntityDecision", "CorporateAnalysisResult",
    "ContractRecord", "ContractAnomalyResult",
    "ESGClaim", "ESGContradictionReport", "PassiveInvestingAnalysis",
    "CorporateSector", "PowerTier", "ESGLabel",
    "ENTITY_REGISTRY",
]
