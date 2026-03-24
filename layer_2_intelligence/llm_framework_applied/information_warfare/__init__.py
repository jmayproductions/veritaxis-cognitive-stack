"""
Module 146: Information Warfare Detection
==========================================

Status: OPERATIONAL - 5 Domains - 25 Detection Rules (R60-R84)

Comprehensive detection of state-sponsored information warfare operations
across multiple domains: Cyber, Economic, Political, Proxy Networks, and Communications.

Source: "The Chinese Information War: Espionage, Cyberwar, Communications Control..."
By Dennis F. Poindexter (2nd Edition, 2018) - 416 pages, 12,354 lines extracted

Five Specialized Domains:
-------------------------
1. CYBER ATTRIBUTION (R60-R64) - 1,050 lines
   - APT group identification (APT1, APT3, APT28, APT29)
   - Infrastructure overlap analysis
   - TTPs consistency profiling (Fancy Bear vs Cozy Bear)
   - Target pattern alignment (DNC attacks, health data theft)
   - Temporal signatures (dwell time: "over a year undetected")
   - Language artifacts (character encoding, translation markers)
   - Output: CACS (Cyber Attribution Confidence Score) 0-100

2. ECONOMIC COERCION (R65-R69) - 1,000 lines
   - Systematic IP theft detection ("steal our technology")
   - Forced technology transfer (GE $2B program)
   - Bid rigging and contract manipulation
   - Currency manipulation ("lowered price a little each day")
   - Strategic acquisitions (critical infrastructure)
   - Output: ECSS (Economic Coercion Severity Score) 0-100

3. POLITICAL INFLUENCE (R70-R74) - 600 lines
   - Election manipulation (DNC/DCCC pattern: "disrupt election")
   - Political donation networks (EB-5 visa: 9,128 Chinese applicants)
   - Media narrative control
   - Think tank influence
   - Academic cooptation
   - Output: PIS (Political Influence Score) 0-100

4. PROXY NETWORKS (R75-R79) - 850 lines
   - Front company detection (FBI: 2,000-3,000 in US, PLA: 8,000-10,000)
   - State ownership obfuscation (rank removal, name changes)
   - Dual-use export tracking
   - Supply chain compromise
   - Consortium mapping (state-directed networks)
   - Output: PNSS (Proxy Network Suspicion Score) 0-100

5. COMMUNICATIONS CONTROL (R80-R84) - 400 lines
   - Censorship timing (preemptive suppression)
   - Media consolidation (Central Propaganda Department)
   - Platform control (Golden Shield: "monitor every citizen")
   - Content suppression ("Twitter, YouTube, Facebook off limits")
   - Alternative narrative denial
   - Output: CCS (Communications Control Score) 0-100

Master Score: IWTS (Information Warfare Threat Score) 0-100
Integrates all 5 domains with weighted average

Integration Points:
------------------
- Module 143 (Behavioral Deception): Corporate cover, "First Principle" denial
- Module 144 (Counterintelligence): APT tradecraft (APT1/3/28/29), espionage
- Module 145 (Plausible Deniability): "Not War" doctrine, state-business fusion

Key Concepts from Research:
---------------------------
- "First Principle of War is never to be at war with anyone"
- Plausible deniability through information warfare below war thresholds
- State-business fusion: PLA operates 8,000-10,000 businesses
- Attribution challenges as strategic advantage
- Multi-domain operations: Cyber + Economic + Political + Proxy + Comms

Version: 1.0.0
Total Code: 3,900+ lines across 4 modules
"""

# Cyber Attribution Domain (R60-R64)
from .cyber_attribution import (
    CyberAttributionAnalyzer,
    APTGroup,
    AttackPhase,
    TargetSector,
    InfrastructureIndicator,
    TTPProfile,
    TargetPattern,
    TemporalSignature,
    LanguageArtifact,
    InfrastructureAnalyzer,
    TTPAnalyzer,
    TargetPatternAnalyzer,
    TemporalAnalyzer,
    LanguageAnalyzer
)

# Economic Coercion Domain (R65-R69)
from .economic_coercion import (
    EconomicCoercionAnalyzer,
    IPTheftType,
    CoercionTactic,
    InfrastructureSector,
    IPTheftIndicator,
    ForcedTransfer,
    BidRigging,
    CurrencyManipulation,
    StrategicAcquisition,
    IPTheftAnalyzer,
    ForcedTransferAnalyzer,
    BidRiggingAnalyzer,
    CurrencyManipulationAnalyzer,
    StrategicAcquisitionAnalyzer
)

# Political Influence & Communications Control Domains (R70-R84)
from .political_comms import (
    PoliticalInfluenceAnalyzer,
    CommunicationsControlAnalyzer,
    InformationWarfareAnalyzer,
    ElectionTarget,
    ElectionManipulation,
    PoliticalDonation,
    CensorshipType,
    CensorshipEvent,
    MediaControl,
    PlatformControl
)

# Proxy Networks Domain (R75-R79)
from .proxy_networks import (
    ProxyNetworkAnalyzer,
    ProxyType,
    OwnershipType,
    FrontCompanyIndicator,
    StateOwnershipLink,
    DualUseExport,
    SupplyChainNode,
    FrontCompanyDetector,
    StateOwnershipDetector,
    DualUseExportAnalyzer,
    SupplyChainAnalyzer,
    ConsortiumMapper
)

__version__ = "1.0.0"
__status__ = "OPERATIONAL - 5 Domains - 25 Detection Rules (R60-R84)"

__all__ = [
    # Cyber Attribution (R60-R64)
    "CyberAttributionAnalyzer",
    "APTGroup",
    "AttackPhase",
    "TargetSector",
    "InfrastructureIndicator",
    "TTPProfile",
    "TargetPattern",
    "TemporalSignature",
    "LanguageArtifact",
    "InfrastructureAnalyzer",
    "TTPAnalyzer",
    "TargetPatternAnalyzer",
    "TemporalAnalyzer",
    "LanguageAnalyzer",
    
    # Economic Coercion (R65-R69)
    "EconomicCoercionAnalyzer",
    "IPTheftType",
    "CoercionTactic",
    "InfrastructureSector",
    "IPTheftIndicator",
    "ForcedTransfer",
    "BidRigging",
    "CurrencyManipulation",
    "StrategicAcquisition",
    "IPTheftAnalyzer",
    "ForcedTransferAnalyzer",
    "BidRiggingAnalyzer",
    "CurrencyManipulationAnalyzer",
    "StrategicAcquisitionAnalyzer",
    
    # Political Influence (R70-R74)
    "PoliticalInfluenceAnalyzer",
    "ElectionTarget",
    "ElectionManipulation",
    "PoliticalDonation",
    
    # Communications Control (R80-R84)
    "CommunicationsControlAnalyzer",
    "CensorshipType",
    "CensorshipEvent",
    "MediaControl",
    "PlatformControl",
    
    # Proxy Networks (R75-R79)
    "ProxyNetworkAnalyzer",
    "ProxyType",
    "OwnershipType",
    "FrontCompanyIndicator",
    "StateOwnershipLink",
    "DualUseExport",
    "SupplyChainNode",
    "FrontCompanyDetector",
    "StateOwnershipDetector",
    "DualUseExportAnalyzer",
    "SupplyChainAnalyzer",
    "ConsortiumMapper",
    
    # Unified Analyzer
    "InformationWarfareAnalyzer",
]

    R67_BidRigging,
    R68_CurrencyManipulation,
    R69_StrategicAcquisitions,
)

# Political Influence Domain (R70-R74)
from .political_influence import (
    PoliticalInfluenceAnalyzer,
    ElectionInterference,
    NarrativeControl,
    EliteCapturePatterns,
    PropagandaCampaigns,
    R70_ElectionManipulation,
    R71_PoliticalDonationNetworks,
    R72_MediaNarrativeControl,
    R73_ThinkTankInfluence,
    R74_AcademicCooptation,
)

# Proxy Networks Domain (R75-R79)
from .proxy_networks import (
    ProxyNetworkAnalyzer,
    FrontCompanyIdentifier,
    StateBusinessFusion,
    CommercialCoverAnalysis,
    SupplyChainInfiltration,
    R75_FrontCompanyIndicators,
    R76_StateOwnershipObfuscation,
    R77_DualUseExports,
    R78_SupplyChainCompromise,
    R79_ConsortiumMapping,
)

# Communications Control Domain (R80-R84)
from .communications_control import (
    CommunicationsControlAnalyzer,
    CensorshipPatterns,
    MediaDominance,
    InformationQuarantine,
    NarrativeHomogenization,
    R80_CensorshipTiming,
    R81_MediaConsolidation,
    R82_PlatformControl,
    R83_ContentSuppression,
    R84_AlternativeNarrativeDenial,
)

# Unified Information Warfare Analyzer
from .unified_infowar import (
    UnifiedInfoWarAnalyzer,
    CrossDomainInfoWarCorrelation,
    StateActorAttribution,
    CampaignIdentification,
)

__version__ = "1.0.0"
__status__ = "OPERATIONAL - 5 Domains - 25 Detection Rules - Integration with Modules 143-145"

__all__ = [
    # Core framework
    "InformationWarfareScore",
    "AttributionConfidence",
    "StateActorProfile",
    "APTIndicator",
    "ProxyPattern",
    
    # Cyber Attribution (R60-R64)
    "CyberAttributionAnalyzer",
    "APTGroupIdentifier",
    "TTPs_Profiler",
    "InfrastructureAnalysis",
    "MalwareGenealogy",
    "R60_InfrastructureOverlap",
    "R61_TTPs_Consistency",
    "R62_TargetPatternAlignment",
    "R63_TemporalSignatures",
    "R64_LanguageArtifacts",
    
    # Economic Coercion (R65-R69)
    "EconomicWarfareAnalyzer",
    "IPTheftDetector",
    "TechnologyTransferAnalysis",
    "TradeWarfarePatterns",
    "MarketManipulation",
    "R65_SystematicIPTheft",
    "R66_ForcedTechTransfer",
    "R67_BidRigging",
    "R68_CurrencyManipulation",
    "R69_StrategicAcquisitions",
    
    # Political Influence (R70-R74)
    "PoliticalInfluenceAnalyzer",
    "ElectionInterference",
    "NarrativeControl",
    "EliteCapturePatterns",
    "PropagandaCampaigns",
    "R70_ElectionManipulation",
    "R71_PoliticalDonationNetworks",
    "R72_MediaNarrativeControl",
    "R73_ThinkTankInfluence",
    "R74_AcademicCooptation",
    
    # Proxy Networks (R75-R79)
    "ProxyNetworkAnalyzer",
    "FrontCompanyIdentifier",
    "StateBusinessFusion",
    "CommercialCoverAnalysis",
    "SupplyChainInfiltration",
    "R75_FrontCompanyIndicators",
    "R76_StateOwnershipObfuscation",
    "R77_DualUseExports",
    "R78_SupplyChainCompromise",
    "R79_ConsortiumMapping",
    
    # Communications Control (R80-R84)
    "CommunicationsControlAnalyzer",
    "CensorshipPatterns",
    "MediaDominance",
    "InformationQuarantine",
    "NarrativeHomogenization",
    "R80_CensorshipTiming",
    "R81_MediaConsolidation",
    "R82_PlatformControl",
    "R83_ContentSuppression",
    "R84_AlternativeNarrativeDenial",
    
    # Unified Analysis
    "UnifiedInfoWarAnalyzer",
    "CrossDomainInfoWarCorrelation",
    "StateActorAttribution",
    "CampaignIdentification",
]
