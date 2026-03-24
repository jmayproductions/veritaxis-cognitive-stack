# ═══════════════════════════════════════════════════════════════════════════════
# mayskull.core - Orchestration Package v2.0
# ═══════════════════════════════════════════════════════════════════════════════

"""
Orchestration and Workflow Systems

This package provides:
- Master Orchestration Hub (6-phase cycle)
- Pipeline orchestration
- State machine workflows
- Multi-agent coordination
- DAG-based workflow execution
- Graph-based execution
"""

from .pipeline_executor import PipelineExecutor
from .state_machine import StateMachine, State, Transition
from .coordinator import AgentCoordinator, CoordinationStrategy
from .workflow_engine import (
    WorkflowEngine,
    WorkflowStep,
    WorkflowCheckpoint,
    WorkflowResult,
    StepStatus,
    DecompositionStrategy,
)
from .master_hub import (
    MasterOrchestrationHub,
    OrchestrationMode,
    ExecutionPhase,
    EngineStatus,
    Priority,
    EngineConfig,
    PhaseResult,
    OrchestrationContext,
    OrchestrationResult,
    IOrchestrationEngine,
    BaseEngineAdapter,
)

__all__ = [
    "PipelineExecutor",
    "StateMachine",
    "State",
    "Transition",
    "AgentCoordinator",
    "CoordinationStrategy",
    # Workflow Engine v2.0
    "WorkflowEngine",
    "WorkflowStep",
    "WorkflowCheckpoint",
    "WorkflowResult",
    "StepStatus",
    "DecompositionStrategy",
    # Master Orchestration Hub v2.0
    "MasterOrchestrationHub",
    "OrchestrationMode",
    "ExecutionPhase",
    "EngineStatus",
    "Priority",
    "EngineConfig",
    "PhaseResult",
    "OrchestrationContext",
    "OrchestrationResult",
    "IOrchestrationEngine",
    "BaseEngineAdapter",
]
