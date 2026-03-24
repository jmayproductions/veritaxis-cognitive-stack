"""
Agent Supervision & Coordination Module

Multi-agent orchestration with supervisor patterns.
"""

from .core import (
    AgentSupervisionModule,
    SupervisorAgent,
    SupervisionStrategy,
    AgentAssignment,
    CoordinationResult
)
from .supervisor import (
    SupervisorEngine,
    SupervisorMode,
    AgentRouter,
    TaskDistributor,
    WorkloadBalancer
)
from .coordination import (
    CoordinationEngine,
    CoordinationPattern,
    AgentHandoff,
    CollaborationProtocol,
    ConflictResolver
)
from .interrupt_handling import (
    InterruptHandler,
    InterruptStrategy,
    StateRecovery,
    ConcurrentInputManager,
    PartialStateManager
)

__all__ = [
    # Core
    'AgentSupervisionModule',
    'SupervisorAgent',
    'SupervisionStrategy',
    'AgentAssignment',
    'CoordinationResult',
    # Supervisor
    'SupervisorEngine',
    'SupervisorMode',
    'AgentRouter',
    'TaskDistributor',
    'WorkloadBalancer',
    # Coordination
    'CoordinationEngine',
    'CoordinationPattern',
    'AgentHandoff',
    'CollaborationProtocol',
    'ConflictResolver',
    # Interrupt Handling
    'InterruptHandler',
    'InterruptStrategy',
    'StateRecovery',
    'ConcurrentInputManager',
    'PartialStateManager'
]
