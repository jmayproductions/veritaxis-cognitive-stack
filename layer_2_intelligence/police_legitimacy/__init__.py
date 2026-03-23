"""
Police Legitimacy Module

Comprehensive police legitimacy system covering procedural justice theory, community
policing strategies, and counterterrorism operations while maintaining legitimacy.

Based on: "Policing in Israel" by Jonathan-Zamir, Weisburd, and Hasisi (457 pages total)
          Research on police legitimacy, procedural justice, and community relations

Modules:
    - legitimacy_core: Legitimacy theory, procedural justice, public trust
    - community_policing: Community programs, partnerships, feedback
    - counterterrorism_policing: CT operations, intelligence, minority policing

Total Exports: 42 components
"""

# Legitimacy core
from .legitimacy_core import (
    PoliceLegitimacy,
    ProceduralJustice,
    PublicTrust,
    CommunityRelations,
    LegitimacyAssessment,
    LegitimacyDimension,
    JusticePrinciple,
    TrustLevel,
    CommunityType,
    EngagementType
)

# Community policing
from .community_policing import (
    CommunityProgram,
    CitizenEngagement,
    PartnershipBuilding,
    CommunityFeedback,
    NeighborhoodWatch,
    ProgramType,
    PartnershipLevel,
    FeedbackChannel,
    ProgramStatus,
    create_community_program,
    calculate_community_satisfaction
)

# Counterterrorism policing
from .counterterrorism_policing import (
    TerrorismThreat,
    CounterterrorismOperation,
    IntelligenceLedPolicing,
    MinorityPolicing,
    SecurityMeasure,
    ThreatLevel,
    ThreatType,
    OperationType,
    MinorityConcern,
    IntelligenceSource,
    balance_security_legitimacy,
    calculate_community_cooperation_score
)

__all__ = [
    # Legitimacy Core (10)
    "PoliceLegitimacy",
    "ProceduralJustice",
    "PublicTrust",
    "CommunityRelations",
    "LegitimacyAssessment",
    "LegitimacyDimension",
    "JusticePrinciple",
    "TrustLevel",
    "CommunityType",
    "EngagementType",
    
    # Community Policing (11)
    "CommunityProgram",
    "CitizenEngagement",
    "PartnershipBuilding",
    "CommunityFeedback",
    "NeighborhoodWatch",
    "ProgramType",
    "PartnershipLevel",
    "FeedbackChannel",
    "ProgramStatus",
    "create_community_program",
    "calculate_community_satisfaction",
    
    # Counterterrorism Policing (12)
    "TerrorismThreat",
    "CounterterrorismOperation",
    "IntelligenceLedPolicing",
    "MinorityPolicing",
    "SecurityMeasure",
    "ThreatLevel",
    "ThreatType",
    "OperationType",
    "MinorityConcern",
    "IntelligenceSource",
    "balance_security_legitimacy",
    "calculate_community_cooperation_score",
]
