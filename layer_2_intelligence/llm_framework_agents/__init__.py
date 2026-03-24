"""
Advanced Agents Module - Orchestration, Collaboration, and Autonomy

This module brings together all advanced agent capabilities including:
- Multi-agent orchestration and collaboration
- Autonomous supervisor patterns
- Agentic workflows with state management
- Tool integration and execution
- Agent-to-agent communication

Features:
  • Full agent orchestration framework
  • Agent collaboration patterns
  • Autonomous supervisor for multi-agent systems
  • Agentic workflow definitions
  • Integration with reasoning and tool execution
"""

__version__ = "1.0.0"

try:
    from .agent_orchestration import (
        AgentOrchestrationModule,
        AgentStep,
        WorkflowCheckpoint,
        AgentState,
        AgentConfig
    )
except ImportError:
    AgentOrchestrationModule = None

try:
    from .agent_collaboration import (
        AgentCollaborationModule,
        CollaborationPattern,
        AgentTeam
    )
except ImportError:
    AgentCollaborationModule = None

try:
    from .agentic_workflows import (
        AgenticWorkflowModule,
        WorkflowDefinition,
        WorkflowExecutor
    )
except ImportError:
    AgenticWorkflowModule = None

try:
    from .autonomous_supervisor import (
        AutonomousSupervisor,
        SupervisorConfig,
        SupervisionStrategy
    )
except ImportError:
    AutonomousSupervisor = None


def get_orchestrator():
    """Get an agent orchestration module instance."""
    if AgentOrchestrationModule is None:
        raise ImportError("AgentOrchestrationModule not available")
    return AgentOrchestrationModule()


def get_collaborator():
    """Get an agent collaboration module instance."""
    if AgentCollaborationModule is None:
        raise ImportError("AgentCollaborationModule not available")
    return AgentCollaborationModule()


def get_workflow_engine():
    """Get an agentic workflow module instance."""
    if AgenticWorkflowModule is None:
        raise ImportError("AgenticWorkflowModule not available")
    return AgenticWorkflowModule()


def get_supervisor():
    """Get an autonomous supervisor instance."""
    if AutonomousSupervisor is None:
        raise ImportError("AutonomousSupervisor not available")
    return AutonomousSupervisor()


__all__ = [
    "AgentOrchestrationModule",
    "AgentCollaborationModule",
    "AgenticWorkflowModule",
    "AutonomousSupervisor",
    "AgentStep",
    "WorkflowCheckpoint",
    "get_orchestrator",
    "get_collaborator",
    "get_workflow_engine",
    "get_supervisor",
]
