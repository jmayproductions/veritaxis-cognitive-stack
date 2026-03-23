"""
Digital Diplomacy Intelligence Module

Analyzes diplomatic activities in the digital sphere including social media diplomacy,
digital public diplomacy, cyber influence operations, platform analytics, and digital
crisis response.

Based on: The Oxford Handbook of Digital Diplomacy (Bjola & Manor, 2025)

This module extends traditional diplomacy analysis into the digital realm, tracking
government social media accounts, analyzing digital propaganda campaigns, detecting
bot networks and disinformation, measuring platform algorithmic effects, and monitoring
digital crisis responses.

Integration Points:
- Diplomatic Intelligence: Combines traditional and digital diplomacy
- Political Intelligence: Political and diplomatic social media nexus
- Audio Intelligence: Multimedia diplomatic content analysis
- Bilderberg Intelligence: Elite digital influence networks
"""

# Social Media Diplomacy
from .social_media_diplomacy import (
    SocialPlatform,
    DiplomaticAccountType,
    HashtagDiplomacyType,
    EngagementStrategy,
    TweetType,
    ViralityMechanism,
    DiplomaticAccount,
    DiplomaticPost,
    HashtagCampaign,
    ViralDiplomaticContent,
    PlatformStrategy,
    SocialMediaDiplomacyAnalyzer,
)

# Digital Public Diplomacy
from .digital_public_diplomacy import (
    InfluenceCampaignType,
    AudienceSegment,
    NarrativeStrategy,
    EngagementTactic,
    ContentType,
    ReputationMetric,
    InfluenceCampaign,
    AudienceProfile,
    NarrativeFrame,
    DigitalContent,
    OnlineReputation,
    DigitalPublicDiplomacyAnalyzer,
)

# Cyber Influence Operations
from .cyber_influence import (
    DisinformationType,
    PropagandaTechnique,
    BotType,
    InformationWarfareTactic,
    CoordinationPattern,
    AttributionConfidence,
    DisinformationCampaign,
    BotNetwork,
    AstroturfingCampaign,
    InformationOperation,
    PropagandaContent,
    CyberInfluenceAnalyzer,
)

# Platform Analytics
from .platform_analytics import (
    AlgorithmType,
    NetworkEffectType,
    ViralityDriver,
    EchoChamberIndicator,
    AlgorithmAnalysis,
    NetworkMetrics,
    ViralContentAnalysis,
    EchoChamber,
    CrossPlatformCoordination,
    PlatformMetrics,
    PlatformAnalyticsEngine,
)

# Digital Crisis Response
from .digital_crisis_response import (
    CrisisType,
    CrisisSeverity,
    ResponseStrategy,
    CommunicationChannel,
    CrisisPhase,
    DigitalCrisis,
    CrisisResponse,
    RealTimeMonitoring,
    DamageControlAction,
    ReputationRecovery,
    DigitalCrisisResponseAnalyzer,
)

# Integration Layer
from .integration import (
    IntegrationType,
    DiplomaticDigitalHybrid,
    PoliticalDiplomaticSocialNexus,
    MultimediaContentAnalysis,
    EliteDigitalNetwork,
    DigitalDiplomacyIntegration,
)


__all__ = [
    # Social Media Diplomacy (12 exports)
    'SocialPlatform',
    'DiplomaticAccountType',
    'HashtagDiplomacyType',
    'EngagementStrategy',
    'TweetType',
    'ViralityMechanism',
    'DiplomaticAccount',
    'DiplomaticPost',
    'HashtagCampaign',
    'ViralDiplomaticContent',
    'PlatformStrategy',
    'SocialMediaDiplomacyAnalyzer',
    
    # Digital Public Diplomacy (12 exports)
    'InfluenceCampaignType',
    'AudienceSegment',
    'NarrativeStrategy',
    'EngagementTactic',
    'ContentType',
    'ReputationMetric',
    'InfluenceCampaign',
    'AudienceProfile',
    'NarrativeFrame',
    'DigitalContent',
    'OnlineReputation',
    'DigitalPublicDiplomacyAnalyzer',
    
    # Cyber Influence Operations (12 exports)
    'DisinformationType',
    'PropagandaTechnique',
    'BotType',
    'InformationWarfareTactic',
    'CoordinationPattern',
    'AttributionConfidence',
    'DisinformationCampaign',
    'BotNetwork',
    'AstroturfingCampaign',
    'InformationOperation',
    'PropagandaContent',
    'CyberInfluenceAnalyzer',
    
    # Platform Analytics (12 exports)
    'AlgorithmType',
    'NetworkEffectType',
    'ViralityDriver',
    'EchoChamberIndicator',
    'AlgorithmAnalysis',
    'NetworkMetrics',
    'ViralContentAnalysis',
    'EchoChamber',
    'CrossPlatformCoordination',
    'PlatformMetrics',
    'PlatformAnalyticsEngine',
    
    # Digital Crisis Response (12 exports)
    'CrisisType',
    'CrisisSeverity',
    'ResponseStrategy',
    'CommunicationChannel',
    'CrisisPhase',
    'DigitalCrisis',
    'CrisisResponse',
    'RealTimeMonitoring',
    'DamageControlAction',
    'ReputationRecovery',
    'DigitalCrisisResponseAnalyzer',
    
    # Integration (6 exports)
    'IntegrationType',
    'DiplomaticDigitalHybrid',
    'PoliticalDiplomaticSocialNexus',
    'MultimediaContentAnalysis',
    'EliteDigitalNetwork',
    'DigitalDiplomacyIntegration',
]

# Module metadata
__version__ = '1.0.0'
__author__ = 'Veritaxis OSINT Team'
__source__ = 'The Oxford Handbook of Digital Diplomacy (Bjola & Manor, 2025)'
__description__ = 'Digital diplomacy intelligence analysis for social media, cyber influence, and crisis response'
