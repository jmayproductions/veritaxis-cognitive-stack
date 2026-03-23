"""
Political Intelligence Module
Based on: Urdinez F. "R for Political Data Science. A Practical Guide" (2021)

Comprehensive political OSINT capabilities including:
- Electoral analysis and campaign finance tracking
- Political network mapping and power structure analysis
- Government data collection and public records
- Political social media monitoring and influence operations
- Legislative tracking and parliamentary analysis
- Political text mining and discourse analysis

Cross-integrates with financial_intelligence for institutional power analysis.
"""

from typing import TYPE_CHECKING

# Core political analysis
from .electoral_intelligence import (
    Election,
    ElectionResults,
    CampaignFinance,
    VotingPatternAnalysis,
    ElectoralIntelligenceAnalyzer,
    CandidateProfile,
    PoliticalParty,
    DonorAnalysis,
)

# Political network analysis
from .political_network_analysis import (
    PoliticalActor,
    PoliticalRelationship,
    PoliticalNetworkMapper,
    PowerStructureAnalysis,
    InfluenceScore,
    CoalitionAnalysis,
    LobbyingNetwork,
)

# Government data collection
from .government_data_collection import (
    GovernmentDataCollector,
    PublicRecordType,
    LegislativeTracker,
    RegulatoryFilingAnalysis,
    CongressionalVotingRecord,
    ParliamentaryActivity,
    CommitteeAssignment,
)

# Political social media monitoring
from .political_social_media import (
    PoliticalSocialMediaMonitor,
    PoliticalHashtagAnalysis,
    InfluenceOperationDetector,
    PoliticalSentimentTracker,
    TwitterPoliticalAPI,
    SocialMediaCampaign,
    AstroturfingDetection,
)

# Political text mining
from .political_text_mining import (
    PoliticalTextAnalyzer,
    PoliticalDiscourseAnalysis,
    SpeechAnalysis,
    PolicyDocumentAnalysis,
    PoliticalFramingAnalysis,
    RhetoricPatternDetector,
)

# Integration layer
from .integration import (
    PoliticalIntelligenceIntegrator,
    OSINTPoliticalFusion,
    FinancialPoliticalBridge,
    InstitutionalPowerAnalyzer,
)

__all__ = [
    # Electoral intelligence
    'Election',
    'ElectionResults',
    'CampaignFinance',
    'VotingPatternAnalysis',
    'ElectoralIntelligenceAnalyzer',
    'CandidateProfile',
    'PoliticalParty',
    'DonorAnalysis',
    
    # Political networks
    'PoliticalActor',
    'PoliticalRelationship',
    'PoliticalNetworkMapper',
    'PowerStructureAnalysis',
    'InfluenceScore',
    'CoalitionAnalysis',
    'LobbyingNetwork',
    
    # Government data
    'GovernmentDataCollector',
    'PublicRecordType',
    'LegislativeTracker',
    'RegulatoryFilingAnalysis',
    'CongressionalVotingRecord',
    'ParliamentaryActivity',
    'CommitteeAssignment',
    
    # Social media monitoring
    'PoliticalSocialMediaMonitor',
    'PoliticalHashtagAnalysis',
    'InfluenceOperationDetector',
    'PoliticalSentimentTracker',
    'TwitterPoliticalAPI',
    'SocialMediaCampaign',
    'AstroturfingDetection',
    
    # Text mining
    'PoliticalTextAnalyzer',
    'PoliticalDiscourseAnalysis',
    'SpeechAnalysis',
    'PolicyDocumentAnalysis',
    'PoliticalFramingAnalysis',
    'RhetoricPatternDetector',
    
    # Integration
    'PoliticalIntelligenceIntegrator',
    'OSINTPoliticalFusion',
    'FinancialPoliticalBridge',
    'InstitutionalPowerAnalyzer',
]

__version__ = '1.0.0'
__author__ = 'Veritaxis OSINT Team'
__source__ = 'Urdinez F. R for Political Data Science (2021)'
