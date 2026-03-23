"""
Bilderberg Network Intelligence Module

Based on: Tucker, James P. "Bilderberg Diary: One Reporter's 25-Year Battle 
to Shine Light on the World Shadow Government" (2005)

Primary source intelligence on elite institutional networks, focusing on:
- Central banker participation and influence
- Political leader coordination
- Corporate-government nexus
- International policy consensus formation
- Power structure validation

This module provides ground truth data for testing institutional power analysis
models by tracking real-world elite coordination patterns across 25+ years.
"""

from .network_mapper import (
    BilderbergNetworkMapper,
    BilderbergAttendee,
    AttendeePosition,
    AttendeeSector,
    BilderbergMeeting,
    AttendanceRecord,
    NetworkAnalysis,
    PowerConcentration,
)

from .central_bank_tracking import (
    CentralBankBilderbergTracker,
    CentralBankerAttendance,
    MonetaryPolicyCoordination,
    CentralBankIndependenceAssessment,
    PolicyConsensusPattern,
)

from .political_coordination import (
    PoliticalCoordinationAnalyzer,
    PoliticalLeaderAttendance,
    PolicyAlignmentPattern,
    InternationalConsensusBuilding,
    GovernmentPolicyInfluence,
)

from .corporate_government_nexus import (
    CorporateGovernmentNexusAnalyzer,
    CorporateAttendance,
    RegulatoryInfluencePattern,
    CorporatePolicyAlignment,
    LobbyingEffectiveness,
)

from .power_structure_validation import (
    PowerStructureValidator,
    EliteCoordinationPattern,
    OligarchicRiskValidation,
    InstitutionalPowerConfirmation,
    ShadowGovernanceIndicator,
)

from .integration import (
    BilderbergIntelligenceIntegrator,
    FinancialBilderbergBridge,
    PoliticalBilderbergBridge,
    InstitutionalValidationEngine,
)

__all__ = [
    # Network Mapping
    "BilderbergNetworkMapper",
    "BilderbergAttendee",
    "AttendeePosition",
    "AttendeeSector",
    "BilderbergMeeting",
    "AttendanceRecord",
    "NetworkAnalysis",
    "PowerConcentration",
    
    # Central Bank Tracking
    "CentralBankBilderbergTracker",
    "CentralBankerAttendance",
    "MonetaryPolicyCoordination",
    "CentralBankIndependenceAssessment",
    "PolicyConsensusPattern",
    
    # Political Coordination
    "PoliticalCoordinationAnalyzer",
    "PoliticalLeaderAttendance",
    "PolicyAlignmentPattern",
    "InternationalConsensusBuilding",
    "GovernmentPolicyInfluence",
    
    # Corporate-Government Nexus
    "CorporateGovernmentNexusAnalyzer",
    "CorporateAttendance",
    "RegulatoryInfluencePattern",
    "CorporatePolicyAlignment",
    "LobbyingEffectiveness",
    
    # Power Structure Validation
    "PowerStructureValidator",
    "EliteCoordinationPattern",
    "OligarchicRiskValidation",
    "InstitutionalPowerConfirmation",
    "ShadowGovernanceIndicator",
    
    # Integration
    "BilderbergIntelligenceIntegrator",
    "FinancialBilderbergBridge",
    "PoliticalBilderbergBridge",
    "InstitutionalValidationEngine",
]
