"""
Diplomatic Intelligence Module - SAGE Handbook of Diplomacy (Constantinou 2025)

Provides comprehensive diplomatic intelligence capabilities including:
- Negotiation analysis and bargaining tactics
- Foreign policy framework mapping
- Diplomatic relations and protocol tracking
- Statecraft and soft power assessment
- International network analysis (UN, NATO, EU)
- Integration with Political, Bilderberg, Audio, and Financial Intelligence

Source: The SAGE Handbook of Diplomacy (723 pages)
Coverage: International relations, foreign policy, statecraft, negotiation theory
"""

from .negotiation_analysis import (
    NegotiationAnalyzer,
    NegotiationContext,
    BargainingTactic,
    PowerDynamics,
    NegotiationOutcome,
    ProtocolCompliance,
    NegotiationType,
    BargainingStrategy,
    PowerBalance,
    OutcomeType,
    ComplianceLevel
)

from .foreign_policy import (
    ForeignPolicyAnalyzer,
    PolicyFramework,
    StrategicInterest,
    BilateralRelation,
    MultilateralRelation,
    AllianceNetwork,
    PolicyType,
    InterestCategory,
    RelationType,
    AllianceStrength
)

from .diplomatic_relations import (
    DiplomaticRelationsMapper,
    EmbassyNetwork,
    DiplomaticChannel,
    ProtocolAnalysis,
    CrisisDiplomacy,
    DiplomaticRank,
    ChannelType,
    ProtocolLevel,
    CrisisType
)

from .statecraft import (
    StatecraftAnalyzer,
    SoftPowerAssessment,
    InfluenceOperation,
    PublicDiplomacy,
    CulturalDiplomacy,
    SoftPowerDimension,
    InfluenceMethod,
    DiplomacyChannel,
    CulturalAsset
)

from .international_networks import (
    InternationalNetworkMapper,
    UNStructure,
    NATOAlliance,
    EUDiplomacy,
    RegionalOrganization,
    NetworkNode,
    OrganizationType,
    MembershipStatus,
    VotingPower
)

from .integration import (
    DiplomaticIntelligenceIntegrator,
    PoliticalDiplomacyAnalyzer,
    BilderbergDiplomacyAnalyzer,
    DiplomaticSpeechAnalyzer,
    EconomicDiplomacyAnalyzer,
    DiplomaticOSINTEngine,
    demonstrate_diplomatic_intelligence
)

__all__ = [
    # Negotiation Analysis
    'NegotiationAnalyzer',
    'NegotiationContext',
    'BargainingTactic',
    'PowerDynamics',
    'NegotiationOutcome',
    'ProtocolCompliance',
    'NegotiationType',
    'BargainingStrategy',
    'PowerBalance',
    'OutcomeType',
    'ComplianceLevel',
    
    # Foreign Policy
    'ForeignPolicyAnalyzer',
    'PolicyFramework',
    'StrategicInterest',
    'BilateralRelation',
    'MultilateralRelation',
    'AllianceNetwork',
    'PolicyType',
    'InterestCategory',
    'RelationType',
    'AllianceStrength',
    
    # Diplomatic Relations
    'DiplomaticRelationsMapper',
    'EmbassyNetwork',
    'DiplomaticChannel',
    'ProtocolAnalysis',
    'CrisisDiplomacy',
    'DiplomaticRank',
    'ChannelType',
    'ProtocolLevel',
    'CrisisType',
    
    # Statecraft
    'StatecraftAnalyzer',
    'SoftPowerAssessment',
    'InfluenceOperation',
    'PublicDiplomacy',
    'CulturalDiplomacy',
    'SoftPowerDimension',
    'InfluenceMethod',
    'DiplomacyChannel',
    'CulturalAsset',
    
    # International Networks
    'InternationalNetworkMapper',
    'UNStructure',
    'NATOAlliance',
    'EUDiplomacy',
    'RegionalOrganization',
    'NetworkNode',
    'OrganizationType',
    'MembershipStatus',
    'VotingPower',
    
    # Integration
    'DiplomaticIntelligenceIntegrator',
    'PoliticalDiplomacyAnalyzer',
    'BilderbergDiplomacyAnalyzer',
    'DiplomaticSpeechAnalyzer',
    'EconomicDiplomacyAnalyzer',
    'DiplomaticOSINTEngine',
    'demonstrate_diplomatic_intelligence',
]

__version__ = '1.0.0'
__author__ = 'Veritaxis OSINT Team'
__source__ = 'SAGE Handbook of Diplomacy (Constantinou 2025)'
