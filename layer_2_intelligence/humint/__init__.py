"""
Intelligence Operations Module (Module 144)
===========================================

HUMINT Tradecraft, Covert Operations, and Counterintelligence

Comprehensive espionage tradecraft for:
- Human intelligence (HUMINT) collection
- Agent recruitment & handling
- Covert operations planning & execution
- Counterintelligence & mole hunting
- Operational security (OPSEC)
- Covert communication methods
- Elicitation & interrogation

Based on:
- CIA tradecraft methodology
- FBI counterintelligence procedures
- MI6 operational practices
- Historical intelligence operations
- "The Company" by Robert Littell (tradecraft principles)

Author: Veritaxis Framework
Date: November 4, 2025
"""

from .agent_recruitment import (
    AgentRecruitmentManager,
    RecruitmentVector,
    MICE_Profile,
    MotivationType,
    RecruitmentPhase,
    TargetAssessment,
    ApproachPlan
)

from .agent_handling import (
    AgentHandler,
    Agent,
    AgentStatus,
    AgentType,
    SecurityLevel,
    HandlerMeeting,
    TaskAssignment,
    AgentPerformance
)

from .covert_operations import (
    CovertOperationManager,
    CovertOperation,
    OperationType,
    OperationalPhase,
    CoverIdentity,
    OperationalPlan,
    ExfiltrationPlan
)

from .covert_communications import (
    CovertCommsManager,
    CommunicationMethod,
    DeadDrop,
    SignalSite,
    BrushPass,
    SafeHouse,
    CovertChannel
)

from .counterintelligence import (
    CounterIntelligenceUnit,
    MoleHunter,
    SuspectProfile,
    CompromiseIndicator,
    LeakDetector,
    DoubleAgentOperation
)

from .elicitation import (
    ElicitationSpecialist,
    ElicitationTechnique,
    InformationTarget,
    ConversationStrategy,
    PsychologicalProfile,
    ElicitationReport
)

from .operational_security import (
    OpSecManager,
    ThreatVector,
    SecurityVulnerability,
    CountermeasurePlan,
    CoverMaintenance,
    SurveillanceDetection
)

__all__ = [
    # Agent Recruitment
    'AgentRecruitmentManager',
    'RecruitmentVector',
    'MICE_Profile',
    'MotivationType',
    'RecruitmentPhase',
    'TargetAssessment',
    'ApproachPlan',
    
    # Agent Handling
    'AgentHandler',
    'Agent',
    'AgentStatus',
    'AgentType',
    'SecurityLevel',
    'HandlerMeeting',
    'TaskAssignment',
    'AgentPerformance',
    
    # Covert Operations
    'CovertOperationManager',
    'CovertOperation',
    'OperationType',
    'OperationalPhase',
    'CoverIdentity',
    'OperationalPlan',
    'ExfiltrationPlan',
    
    # Covert Communications
    'CovertCommsManager',
    'CommunicationMethod',
    'DeadDrop',
    'SignalSite',
    'BrushPass',
    'SafeHouse',
    'CovertChannel',
    
    # Counterintelligence
    'CounterIntelligenceUnit',
    'MoleHunter',
    'SuspectProfile',
    'CompromiseIndicator',
    'LeakDetector',
    'DoubleAgentOperation',
    
    # Elicitation
    'ElicitationSpecialist',
    'ElicitationTechnique',
    'InformationTarget',
    'ConversationStrategy',
    'PsychologicalProfile',
    'ElicitationReport',
    
    # Operational Security
    'OpSecManager',
    'ThreatVector',
    'SecurityVulnerability',
    'CountermeasurePlan',
    'CoverMaintenance',
    'SurveillanceDetection',
    
    # APT Tradecraft Extension (v1.0.1)
    'APTGroup',
    'EspionageTarget',
    'APTTradecraft',
    'EconomicEspionage',
    'HUMINTRecruitment',
    'MultiYearCampaign',
    'APTTradeAnalyzer',
    'EconomicEspionageAnalyzer',
    'HUMINTRecruitmentAnalyzer',
    'MultiYearCampaignAnalyzer',
    'APTAttributionCorrelator',
    'CounterIntelligenceExtension',
]

__version__ = '1.0.1'  # APT Tradecraft Extension
