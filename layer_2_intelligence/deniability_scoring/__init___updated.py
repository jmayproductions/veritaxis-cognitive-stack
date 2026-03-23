"""
Module 145: Plausible Deniability Engine
=========================================

Comprehensive framework for detecting plausible deniability across multiple
operational domains including assassination, corporate misconduct, government
operations, authoritarian regimes, false flags, and black swan events.

Core Components:
- Evidence/Narrative/Sentiment scoring
- Deniability Suspicion Score (DSS)
- Legitimacy Score (LS)
- Multi-domain analyzers

Implemented Domains:
- Assassination (DSS) ✅
- Corporate (CDSS) ✅
- Government (GDSS) ✅
- Authoritarian (ADSS) ✅
- False Flag (FFPD) ✅
- Black Swan (BSPD) ✅

Unified Analysis:
- UnifiedPDAnalyzer ✅
- MultiDomainScorer ✅
- Cross-domain correlation detection ✅
"""

# Core scoring components
from .core_scoring import (
    ScoreCategory,
    ReviewAction,
    ConfidenceBand,
    ScoreThresholds,
    EvidenceStrength,
    NarrativeCohesion,
    PublicSentimentVeracity,
    DeniabilitySuspicionScore,
    LegitimacyScore,
    HumanReviewGate
)

# Assassination domain
from .assassination import (
    NarrativePattern,
    ForensicIndicatorType,
    LoneWolfPattern,
    RogueAgentPattern,
    AccidentPattern,
    FalseFlagPattern as AssassinationFalseFlagPattern,
    DetectionRule,
    R1_AttributionGap,
    R2_TimingPreemption,
    R3_TradecraftMismatch,
    R4_BenefitAlignment,
    DSS_Calculator,
    AssassinationPD
)

# Corporate domain
from .corporate import (
    ContractorFirewall,
    BoardIgnoranceShield,
    ESG_Deflection,
    ThirdPartyAuditBuffer,
    LegalCompartmentalization,
    R5_ShellOpacity,
    R6_TemporalDeflection,
    R7_AuditConflict,
    R8_SiloedInformation,
    R9_BenefitAlignmentCorporate,
    CDSS_Calculator,
    CorporatePD
)

# Government domain
from .government import (
    ClassificationLevel,
    InterAgencyFog,
    CompartmentalizedAuthorization,
    ProxyArmsLengthOperation,
    OversightDeflection,
    AfterActionSanitization,
    R10_ClassificationDensity,
    R11_BudgetaryShadow,
    R12_InterAgencyDiscrepancy,
    R13_ProxyOverlap,
    R14_OversightStall,
    GDSS_Calculator,
    GovernmentPD
)

# Authoritarian domain
from .authoritarian import (
    MediaControlLevel,
    ForeignSaboteurNarrative,
    PatrioticUnityCampaign,
    InformationQuarantine,
    MoralExonerationDoctrine,
    StatisticalObfuscation,
    R15_UniformitySpike,
    R16_CensorshipTiming,
    R17_PropagandaBurst,
    R18_StatisticalVoid,
    R19_RepressionFollowup,
    ADSS_Calculator,
    AuthoritarianPD
)

# False Flag domain
from .false_flag import (
    EvidenceType,
    TacticalSignature,
    LayerA_EvidenceIntegrity,
    LayerB_LogisticsAnomalies,
    LayerC_MediaDiffusionPatterns,
    LayerD_SignatureReuse,
    LayerE_OutcomeBenefits,
    R20_EvidencePlanting,
    R21_CapabilityMismatch,
    R22_PreemptiveAttribution,
    R23_TacticalSignatureMatch,
    R24_RapidBenefits,
    FFPD_Calculator,
    FalseFlagPD
)

# Black Swan domain
from .black_swan import (
    EventType,
    Layer1_EarlyWarningDrift,
    Layer2_MarketEconomicShock,
    Layer3_CrisisNarrativeDiffusion,
    Layer4_InstitutionalMemoryRewrites,
    Layer5_PostEventOpportunityIndex,
    R25_WarningSuppression,
    R26_MarketForeknowledge,
    R27_NarrativePreparation,
    R28_RecordSanitization,
    R29_CrisisExploitation,
    BSPD_Calculator,
    BlackSwanPD
)

# Unified analyzer
from .unified_analyzer import (
    AnalysisDomain,
    OverallAssessment,
    DomainResult,
    CrossDomainCorrelation,
    UnifiedPDAnalyzer,
    MultiDomainScorer
)

__all__ = [
    # Core scoring
    'ScoreCategory',
    'ReviewAction',
    'ConfidenceBand',
    'ScoreThresholds',
    'EvidenceStrength',
    'NarrativeCohesion',
    'PublicSentimentVeracity',
    'DeniabilitySuspicionScore',
    'LegitimacyScore',
    'HumanReviewGate',
    
    # Assassination domain
    'NarrativePattern',
    'ForensicIndicatorType',
    'LoneWolfPattern',
    'RogueAgentPattern',
    'AccidentPattern',
    'AssassinationFalseFlagPattern',
    'DetectionRule',
    'R1_AttributionGap',
    'R2_TimingPreemption',
    'R3_TradecraftMismatch',
    'R4_BenefitAlignment',
    'DSS_Calculator',
    'AssassinationPD',
    
    # Corporate domain
    'ContractorFirewall',
    'BoardIgnoranceShield',
    'ESG_Deflection',
    'ThirdPartyAuditBuffer',
    'LegalCompartmentalization',
    'R5_ShellOpacity',
    'R6_TemporalDeflection',
    'R7_AuditConflict',
    'R8_SiloedInformation',
    'R9_BenefitAlignmentCorporate',
    'CDSS_Calculator',
    'CorporatePD',
    
    # Government domain
    'ClassificationLevel',
    'InterAgencyFog',
    'CompartmentalizedAuthorization',
    'ProxyArmsLengthOperation',
    'OversightDeflection',
    'AfterActionSanitization',
    'R10_ClassificationDensity',
    'R11_BudgetaryShadow',
    'R12_InterAgencyDiscrepancy',
    'R13_ProxyOverlap',
    'R14_OversightStall',
    'GDSS_Calculator',
    'GovernmentPD',
    
    # Authoritarian domain
    'MediaControlLevel',
    'ForeignSaboteurNarrative',
    'PatrioticUnityCampaign',
    'InformationQuarantine',
    'MoralExonerationDoctrine',
    'StatisticalObfuscation',
    'R15_UniformitySpike',
    'R16_CensorshipTiming',
    'R17_PropagandaBurst',
    'R18_StatisticalVoid',
    'R19_RepressionFollowup',
    'ADSS_Calculator',
    'AuthoritarianPD',
    
    # False Flag domain
    'EvidenceType',
    'TacticalSignature',
    'LayerA_EvidenceIntegrity',
    'LayerB_LogisticsAnomalies',
    'LayerC_MediaDiffusionPatterns',
    'LayerD_SignatureReuse',
    'LayerE_OutcomeBenefits',
    'R20_EvidencePlanting',
    'R21_CapabilityMismatch',
    'R22_PreemptiveAttribution',
    'R23_TacticalSignatureMatch',
    'R24_RapidBenefits',
    'FFPD_Calculator',
    'FalseFlagPD',
    
    # Black Swan domain
    'EventType',
    'Layer1_EarlyWarningDrift',
    'Layer2_MarketEconomicShock',
    'Layer3_CrisisNarrativeDiffusion',
    'Layer4_InstitutionalMemoryRewrites',
    'Layer5_PostEventOpportunityIndex',
    'R25_WarningSuppression',
    'R26_MarketForeknowledge',
    'R27_NarrativePreparation',
    'R28_RecordSanitization',
    'R29_CrisisExploitation',
    'BSPD_Calculator',
    'BlackSwanPD',
    
    # Unified analyzer
    'AnalysisDomain',
    'OverallAssessment',
    'DomainResult',
    'CrossDomainCorrelation',
    'UnifiedPDAnalyzer',
    'MultiDomainScorer',
]
