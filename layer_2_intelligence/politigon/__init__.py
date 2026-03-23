"""
Politigon — Political Actor Intelligence System
Layer 2: Actor-level ideology and corruption analysis

Sub-systems:
    IdeologyEngine   — GNN embeddings, multipolar polarization, temporal drift
    CorruptionEngine — CCHI, LPR, PVI, VMM, GFS, PLSI, SVSS scoring
    FallaxCore v1.1  — 13 fallacies (F01-F13), 6 cognitive biases (CB01-CB06)

Source documents:
    polalgo.md         — ideology system specification
    veritlogicaddon1.md — corruption scoring suite

Integration:
    geo_pol/           — nation-level context
    znie/              — narrative scoring feeds
    psych_module/      — identity and virality inputs
"""

__version__ = "2.0.0"
__module__ = "politigon"
__layer__ = 2

from .ideology_engine import IdeologyEngine
from .corruption_engine import CorruptionEngine, PolitigonCard
from .network_engine import NetworkEngine, ActorGraph, EpsteinGraphLoader
from .entity_logic import (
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
from .political_scores import (
    VoterManipulationMatrix,
    VMMInput,
    GrassrootsFacadeScore,
    GFSInput,
    PolicyLipServiceIndex,
    PLSIInput,
    SocialMediaVirtueSignalScanner,
    SVSSInput,
    PerformativeVirtueIndex,
    PVIInput,
    LobbyistPowerRankings,
    LPRInput,
    CampaignContributionHungerIndex,
    CCHIInput,
    PolitigonScorer,
    ScoreResult,
)
from .multidimensional_metrics import (
    MultidimensionalAnalyzer,
    MultidimensionalResult,
    SNAMetrics,
    SNAResult,
    GraphMetrics,
    GraphMetricsResult,
    NetworkFlowMetrics,
    NetworkFlowResult,
    ActorGraph,
    ActorNode,
    ActorEdge,
)
from .argus_evidence import (
    ArgusEvidenceEngine,
    EvidencePacket,
    Claim,
    Source,
    EvidenceTier,
    EvidenceStatus,
    ClaimType,
    quick_source,
    quick_claim,
)
from .fallaxcore import (
    FallaxCore,
    create_fallaxcore,
    FallaxReport,
    FallacyHit,
    BiasHit,
    FallacySeverity,
    FallacyFlag,
    RegionalVariant,
    FallacySpec,
    BiasSpec,
    FALLACY_REGISTRY,
    BIAS_REGISTRY,
    SEVERITY_WEIGHT,
)
from .soft_authoritarianism import (
    SoftAuthoritarianismAnalyzer,
    SoftAuthoritarianismResult,
    CreditScoreControl,
    CreditScoreInput,
    CreditScoreResult,
    SocialCreditSystem,
    SocialCreditInput,
    SocialCreditResult,
    CancelCultureSystem,
    CancelEvent,
    CancelCultureResult,
    SAControlType,
    SAImpactLevel,
)

__all__ = [
    # Core engines
    "IdeologyEngine",
    "CorruptionEngine",
    "PolitigonCard",
    "NetworkEngine",
    "ActorGraph",
    "EpsteinGraphLoader",
    # FALLAXCORE v1.1
    "FallaxCore",
    "create_fallaxcore",
    "FallaxReport",
    "FallacyHit",
    "BiasHit",
    "FallacySeverity",
    "FallacyFlag",
    "RegionalVariant",
    "FallacySpec",
    "BiasSpec",
    "FALLACY_REGISTRY",
    "BIAS_REGISTRY",
    "SEVERITY_WEIGHT",
    # EntityLogic Suite
    "EntityLogicBase",
    "EntityLogicResult",
    "EntityAction",
    "EntityType",
    "ILPOptimizer",
    "get_entity",
    "analyze_entity",
    "analyze_all",
    "ENTITY_IDS",
    # Political Scoring Suite
    "VoterManipulationMatrix", "VMMInput",
    "GrassrootsFacadeScore", "GFSInput",
    "PolicyLipServiceIndex", "PLSIInput",
    "SocialMediaVirtueSignalScanner", "SVSSInput",
    "PerformativeVirtueIndex", "PVIInput",
    "LobbyistPowerRankings", "LPRInput",
    "CampaignContributionHungerIndex", "CCHIInput",
    "PolitigonScorer", "ScoreResult",
    # Multidimensional Metrics
    "MultidimensionalAnalyzer",
    "MultidimensionalResult",
    "SNAMetrics",
    "SNAResult",
    "GraphMetrics",
    "GraphMetricsResult",
    "NetworkFlowMetrics",
    "NetworkFlowResult",
    "ActorGraph",
    "ActorNode",
    "ActorEdge",
    # Argus Evidence Engine
    "ArgusEvidenceEngine",
    "EvidencePacket",
    "Claim",
    "Source",
    "EvidenceTier",
    "EvidenceStatus",
    "ClaimType",
    "quick_source",
    "quick_claim",
    # Soft Authoritarianism Framework
    "SoftAuthoritarianismAnalyzer",
    "SoftAuthoritarianismResult",
    "CreditScoreControl",
    "CreditScoreInput",
    "CreditScoreResult",
    "SocialCreditSystem",
    "SocialCreditInput",
    "SocialCreditResult",
    "CancelCultureSystem",
    "CancelEvent",
    "CancelCultureResult",
    "SAControlType",
    "SAImpactLevel",
]
