"""
Autonomous Supervisor Agent (ASA) Module

Multi-agent control, escalation logic, chain-of-command simulation,
and QAQC task orchestration.

From aidev.md specifications for StructureWave ASA system.
"""

from .core import (
    AutonomousSupervisorAgent,
    EscalationLevel,
    DecisionRoute,
    AgentStatus,
    QAAgentOutput,
    ASADecision,
    SupervisorReport
)

from .escalation import (
    EscalationManager,
    EscalationTask,
    EscalationStatus,
    EscalationNotification,
    NotificationPriority
)

from .trust_index import (
    TrustIndexTracker,
    TrustMetrics,
    TrustEvent,
    TrustTier
)

from .rationale_generator import (
    RationaleGenerator,
    DecisionRationale,
    ExplanationStyle
)

__all__ = [
    # Core ASA
    'AutonomousSupervisorAgent',
    'EscalationLevel',
    'DecisionRoute',
    'AgentStatus',
    'QAAgentOutput',
    'ASADecision',
    'SupervisorReport',
    
    # Escalation management
    'EscalationManager',
    'EscalationTask',
    'EscalationStatus',
    'EscalationNotification',
    'NotificationPriority',
    
    # Trust tracking
    'TrustIndexTracker',
    'TrustMetrics',
    'TrustEvent',
    'TrustTier',
    
    # Rationale generation
    'RationaleGenerator',
    'DecisionRationale',
    'ExplanationStyle',
]
