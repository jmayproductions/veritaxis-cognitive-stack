"""
PSYCH_MODULE - Psychological Analysis and Behavioral Modeling Framework

A comprehensive framework for computational psychology, behavioral analysis,
and integration with LLM systems.

Features:
- Cognitive bias detection and modeling
- Behavioral finance psychology (Psychology of Money)
- Identity and narrative systems (from "Wrong")
- Emotional processing and regulation
- Social dynamics and polarization models
- LLM integration for deep analysis
- Dark psychology and persuasion tactics
- HUMINT tradecraft and social engineering
- Misinformation tracking and debunking
- Digital diplomacy and crisis management
- Advanced diplomatic systems (DCMS, SPNS, RT-DCS, GSDE, MFDF)
- Narrative warfare engines
- Interrogation and radicalization systems
- Gamified psychological profiling (Spook Chat)

Quick Start:
    from PSYCH_MODULE import PsychAnalyzer, BiasDetector
    
    analyzer = PsychAnalyzer()
    profile = analyzer.create_profile("Sample text to analyze")
    print(profile.to_dict())
    
    # Quick bias detection
    biases = analyzer.detect_biases("This is definitely the best option")
    
    # Emotion analysis
    emotions = analyzer.analyze_emotions("I'm so frustrated with this situation")

Integration with LLM_FRAMEWORK:
    from PSYCH_MODULE.integration import LLMPsychAnalyzer, create_llm_analyzer
    
    # Using LLM-powered analysis
    llm_analyzer = create_llm_analyzer(provider_type="openai")
    result = llm_analyzer.analyze({"text": "Deep text for analysis"})

Advanced Modules:
    # Dark psychology and manipulation detection
    from PSYCH_MODULE.persuasion import ManipulationDetector, PersuasionResistanceTrainer
    
    # HUMINT and social engineering
    from PSYCH_MODULE.tradecraft import MICEAnalyzer, AssetCultivationLifecycle
    
    # Misinformation analysis
    from PSYCH_MODULE.misinformation import TruthSandwich, InoculationTheory
    
    # Advanced diplomatic crisis systems
    from PSYCH_MODULE.advanced_diplomacy import DCMS, SPNS, RTDCS, GSDE, MFDF
    
    # Narrative warfare
    from PSYCH_MODULE.narrative_warfare import IdentityNarrativeMisinformationEngine
    
    # Interrogation systems (research/training only)
    from PSYCH_MODULE.interrogation_systems import InterrogationCollapseTree
    
    # Psychological profiling game
    from PSYCH_MODULE.game import SpookChatEngine
"""

__version__ = "1.0.0"
__author__ = "AI Psychology Systems"

# Core components
from .core.base import (
    PsychModel,
    PsychOutput,
    AnalysisResult,
    AnalysisDomain,
    RiskLevel,
    CompositeModel,
)
from .core.schemas import (
    EmotionState,
    BiasMatch,
    IdentityMarker,
    BehaviorPattern,
    RiskAssessment,
    NarrativeFrame,
    TraumaIndicator,
    InfluenceVector,
    BiasCategory,
    EmotionCategory,
    IdentityType,
)
from .core.metrics import (
    PsychMetrics,
)

# Cognitive models
from .cognitive.biases import (
    BiasDetector,
    CognitiveBias,
    BIAS_CATALOG,
)
from .cognitive.decision import (
    DecisionAnalyzer,
    DecisionContext,
    DecisionOption,
    DecisionAnalysis,
    DecisionType,
    RiskTolerance,
)
from .cognitive.reasoning import (
    ReasoningAnalyzer,
    FallacyType,
    ReasoningType,
    FALLACY_CATALOG,
)

# Behavioral models
from .behavioral.finance import (
    FinancialBehaviorAnalyzer,
    FinancialProfile,
    WealthSchema,
    WealthMindset,
    FinancialBehavior,
    SpendingDriver,
    FINANCIAL_BIASES,
)
from .behavioral.habits import (
    HabitLoop,
    HabitAnalyzer,
    BehaviorChange,
    HabitStrength,
    ChangeStage,
    HabitType,
)
from .behavioral.resilience import (
    ResilienceAnalyzer,
    ResilienceProfile,
    CopingMechanism,
    StressResponse,
    CopingStyle,
    StressLevel,
    ResilienceFactor,
    MALADAPTIVE_PATTERNS,
)

# Identity models
from .identity.narrative import (
    NarrativeAnalyzer,
    PersonalNarrative,
    NarrativeConflict,
    NarrativeType,
    NarrativeTheme,
    WorldviewType,
    NARRATIVE_ARCHETYPES,
)
from .identity.polarization import (
    PolarizationAnalyzer,
    PolarizationProfile,
    EchoChamber,
    BeliefSystem,
    PolarizationType,
    EchoChamberStrength,
    POLARIZATION_MECHANISMS,
)
from .identity.mega_identity import (
    MegaIdentityEngine,
    MegaIdentity,
    IdentityComponent,
    SharedReality,
    IdentityFusionLevel,
    IdentityThreatType,
)

# Emotional models
from .emotional.emotion_detection import (
    EmotionAnalyzer,
    EmotionalProfile,
    EmotionIntensity,
    AffectQuadrant,
    EMOTION_LEXICON,
)

# Social models
from .social.influence import (
    SocialInfluenceAnalyzer,
    InfluenceProfile,
    SocialNetwork,
    InfluenceType,
    ConformityLevel,
    GroupRole,
    INFLUENCE_TACTICS,
)

# Integration layer
from .integration.llm_analyzer import (
    LLMPsychAnalyzer,
    LLMConfig,
    LLMProviderInterface,
    create_llm_analyzer,
    SYSTEM_PROMPTS,
)

# Persuasion and dark psychology
from .persuasion import (
    TacticCategory,
    ManipulationSeverity,
    PERSUASION_TACTICS,
    FearAppeal,
    GuiltAppeal,
    ConfidenceMultiplier,
    FramingEffect,
    ManipulationDetector,
    PersuasionResistanceTrainer,
    ReinforcementSchedule,
    IntermittentReinforcement,
    VariableRatioSchedule,
    ConditioningModel,
    TraumaticConditioning,
)

# Tradecraft and HUMINT
from .tradecraft import (
    TargetVulnerability,
    OperationalPhase,
    TargetProfile,
    OperationalPlan,
    MICEAnalyzer,
    SocialEngineeringPipeline,
    OSINTCollector,
    CounterSocialEngineering,
    AssetType,
    AssetStatus,
    LoyaltyLevel,
    Asset,
    DefectionRisk,
    AssetCultivationLifecycle,
)

# Misinformation analysis
from .misinformation import (
    MisinformationType,
    ViralityStage,
    MisinformationClaim,
    DebunkingEffort,
    FactCheckingEffectivenessIndex,
    DebunkingReachRatio,
    MisinformationSpreadIndex,
    CorrectionAcceptanceRate,
    AudienceTrustIndex,
    BehavioralConsistencyIndex,
    DebunkingStrategy,
    CorrectionTiming,
    TruthSandwich,
    InoculationTheory,
    NarrativeReplacement,
    EmpathyFirstCorrection,
    DebunkingStrategySelector,
    ContentType,
    EmotionalValence,
    ViralContent,
    ViralityPredictor,
    CascadeSimulator,
    EchoChamberDynamics,
    SocialProofCascade,
)

# Diplomacy and influence operations
from .diplomacy import (
    CrisisLevel,
    DiplomaticTone,
    CommunicationChannel,
    DiplomaticContext,
    CrisisEvent,
    DigitalDiplomacyDisruptionEngine,
    NetworkedNarrativeCombatSimulator,
    DiplomaticCrisisModulationSystem,
    StrategicPressureNavigationSystem,
    GlobalSentimentDiplomacyEngine,
    InfluenceActorType,
    InfluenceObjective,
    InfluenceVector,
    InfluenceOperation,
    InfluenceOperationAnalyzer,
    SoftPowerCalculator,
    PublicDiplomacyOptimizer,
)

# Game module (Spook Chat)
from .game import (
    AgentArchetype,
    MoralAlignment,
    PlayerProfile,
    MissionScenario,
    Choice,
    SpookChatEngine,
    ContradictionDetector,
    EthicalScoringSystem,
)

# Main analyzer
from .analyzer import PsychAnalyzer, ComprehensiveProfile

__all__ = [
    # Core
    "PsychModel",
    "PsychOutput",
    "AnalysisResult",
    "AnalysisDomain",
    "RiskLevel",
    "CompositeModel",
    "EmotionState",
    "BiasMatch",
    "IdentityMarker",
    "BehaviorPattern",
    "RiskAssessment",
    "NarrativeFrame",
    "TraumaIndicator",
    "InfluenceVector",
    "BiasCategory",
    "EmotionCategory",
    "IdentityType",
    "PsychMetrics",
    
    # Cognitive
    "BiasDetector",
    "CognitiveBias",
    "BIAS_CATALOG",
    "DecisionAnalyzer",
    "DecisionContext",
    "DecisionOption",
    "DecisionAnalysis",
    "DecisionType",
    "RiskTolerance",
    "ReasoningAnalyzer",
    "FallacyType",
    "ReasoningType",
    "FALLACY_CATALOG",
    
    # Behavioral
    "FinancialBehaviorAnalyzer",
    "FinancialProfile",
    "WealthSchema",
    "WealthMindset",
    "FinancialBehavior",
    "SpendingDriver",
    "FINANCIAL_BIASES",
    "HabitLoop",
    "HabitAnalyzer",
    "BehaviorChange",
    "HabitStrength",
    "ChangeStage",
    "HabitType",
    "ResilienceAnalyzer",
    "ResilienceProfile",
    "CopingMechanism",
    "StressResponse",
    "CopingStyle",
    "StressLevel",
    "ResilienceFactor",
    "MALADAPTIVE_PATTERNS",
    
    # Identity
    "NarrativeAnalyzer",
    "PersonalNarrative",
    "NarrativeConflict",
    "NarrativeType",
    "NarrativeTheme",
    "WorldviewType",
    "NARRATIVE_ARCHETYPES",
    "PolarizationAnalyzer",
    "PolarizationProfile",
    "EchoChamber",
    "BeliefSystem",
    "PolarizationType",
    "EchoChamberStrength",
    "POLARIZATION_MECHANISMS",
    "MegaIdentityEngine",
    "MegaIdentity",
    "IdentityComponent",
    "SharedReality",
    "IdentityFusionLevel",
    "IdentityThreatType",
    
    # Emotional
    "EmotionAnalyzer",
    "EmotionalProfile",
    "EmotionIntensity",
    "AffectQuadrant",
    "EMOTION_LEXICON",
    
    # Social
    "SocialInfluenceAnalyzer",
    "InfluenceProfile",
    "SocialNetwork",
    "InfluenceType",
    "ConformityLevel",
    "GroupRole",
    "INFLUENCE_TACTICS",
    
    # Integration
    "LLMPsychAnalyzer",
    "LLMConfig",
    "LLMProviderInterface",
    "create_llm_analyzer",
    "SYSTEM_PROMPTS",
    
    # Persuasion
    "TacticCategory",
    "ManipulationSeverity",
    "PERSUASION_TACTICS",
    "FearAppeal",
    "GuiltAppeal",
    "ConfidenceMultiplier",
    "FramingEffect",
    "ManipulationDetector",
    "PersuasionResistanceTrainer",
    "ReinforcementSchedule",
    "IntermittentReinforcement",
    "VariableRatioSchedule",
    "ConditioningModel",
    "TraumaticConditioning",
    
    # Tradecraft
    "TargetVulnerability",
    "OperationalPhase",
    "TargetProfile",
    "OperationalPlan",
    "MICEAnalyzer",
    "SocialEngineeringPipeline",
    "OSINTCollector",
    "CounterSocialEngineering",
    "AssetType",
    "AssetStatus",
    "LoyaltyLevel",
    "Asset",
    "DefectionRisk",
    "AssetCultivationLifecycle",
    
    # Misinformation
    "MisinformationType",
    "ViralityStage",
    "MisinformationClaim",
    "DebunkingEffort",
    "FactCheckingEffectivenessIndex",
    "DebunkingReachRatio",
    "MisinformationSpreadIndex",
    "CorrectionAcceptanceRate",
    "AudienceTrustIndex",
    "BehavioralConsistencyIndex",
    "DebunkingStrategy",
    "CorrectionTiming",
    "TruthSandwich",
    "InoculationTheory",
    "NarrativeReplacement",
    "EmpathyFirstCorrection",
    "DebunkingStrategySelector",
    "ContentType",
    "EmotionalValence",
    "ViralContent",
    "ViralityPredictor",
    "CascadeSimulator",
    "EchoChamberDynamics",
    "SocialProofCascade",
    
    # Diplomacy
    "CrisisLevel",
    "DiplomaticTone",
    "CommunicationChannel",
    "DiplomaticContext",
    "CrisisEvent",
    "DigitalDiplomacyDisruptionEngine",
    "NetworkedNarrativeCombatSimulator",
    "DiplomaticCrisisModulationSystem",
    "StrategicPressureNavigationSystem",
    "GlobalSentimentDiplomacyEngine",
    "InfluenceActorType",
    "InfluenceObjective",
    "InfluenceVector",
    "InfluenceOperation",
    "InfluenceOperationAnalyzer",
    "SoftPowerCalculator",
    "PublicDiplomacyOptimizer",
    
    # Game
    "AgentArchetype",
    "MoralAlignment",
    "PlayerProfile",
    "MissionScenario",
    "Choice",
    "SpookChatEngine",
    "ContradictionDetector",
    "EthicalScoringSystem",
    
    # Main Analyzer
    "PsychAnalyzer",
    "ComprehensiveProfile",
]

# Version info
LLM_AVAILABLE = True  # Integration module is included
