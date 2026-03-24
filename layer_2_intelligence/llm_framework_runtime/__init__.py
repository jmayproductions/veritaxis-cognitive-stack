"""
Runtime Execution Orchestrator
==============================

The Brainstem of the System.

This module provides deterministic, auditable, policy-driven runtime that can:
- Orchestrate agents, tools, models, and logic modules
- Enforce confidence, budget, latency, and risk constraints
- Support partial execution, early exits, abstentions
- Log why decisions were made, not just what

NON-NEGOTIABLE RUNTIME LAWS:
1. No node runs without policy approval
2. No output ships without confidence
3. No silent failures
4. Every abort is explained
5. Every decision is replayable
"""

from .runtime_context import (
    RuntimeContext,
    ExecutionMode,
    create_context,
)

from .node import (
    ExecutionNode,
    NodeResult,
    NodeType,
    NodeStatus,
    create_node,
)

from .edge import (
    ExecutionEdge,
    EdgeType,
    create_edge,
    # Condition factories
    confidence_above,
    confidence_below,
    has_flag,
    mode_is,
    cost_remaining_above,
    time_remaining_above,
    output_contains,
    always_true,
    always_false,
)

from .execution_graph import (
    ExecutionGraph,
    GraphExecutionResult,
    create_graph,
)

from .execution_trace import (
    ExecutionTrace,
    TraceEntry,
    create_trace,
)

from .policy_router import (
    PolicyRouter,
    Policy,
    PolicyDecision,
    PolicyResult,
    create_default_router,
    # Pre-built conditions
    low_confidence_in_legal_mode,
    high_risk_threshold,
    adversarial_detection,
    budget_exhausted,
)

from .budget_controller import (
    BudgetController,
    BudgetStatus,
    BudgetAction,
    create_budget_controller,
)

from .escalation_controller import (
    EscalationController,
    EscalationPayload,
    EscalationLevel,
    EscalationReason,
    create_default_escalation_controller,
    # Pre-built conditions
    confidence_below_floor,
    contradictory_outputs,
    adversarial_risk,
    legal_exposure,
)

from .scheduler import (
    Scheduler,
    ScheduledItem,
    ScheduleStatus,
    Priority,
    create_scheduler,
)


__all__ = [
    # Context
    'RuntimeContext',
    'ExecutionMode',
    'create_context',
    
    # Node
    'ExecutionNode',
    'NodeResult',
    'NodeType',
    'NodeStatus',
    'create_node',
    
    # Edge
    'ExecutionEdge',
    'EdgeType',
    'create_edge',
    'confidence_above',
    'confidence_below',
    'has_flag',
    'mode_is',
    'cost_remaining_above',
    'time_remaining_above',
    'output_contains',
    'always_true',
    'always_false',
    
    # Graph
    'ExecutionGraph',
    'GraphExecutionResult',
    'create_graph',
    
    # Trace
    'ExecutionTrace',
    'TraceEntry',
    'create_trace',
    
    # Policy
    'PolicyRouter',
    'Policy',
    'PolicyDecision',
    'PolicyResult',
    'create_default_router',
    'low_confidence_in_legal_mode',
    'high_risk_threshold',
    'adversarial_detection',
    'budget_exhausted',
    
    # Budget
    'BudgetController',
    'BudgetStatus',
    'BudgetAction',
    'create_budget_controller',
    
    # Escalation
    'EscalationController',
    'EscalationPayload',
    'EscalationLevel',
    'EscalationReason',
    'create_default_escalation_controller',
    'confidence_below_floor',
    'contradictory_outputs',
    'adversarial_risk',
    'legal_exposure',
    
    # Scheduler
    'Scheduler',
    'ScheduledItem',
    'ScheduleStatus',
    'Priority',
    'create_scheduler',
]

__version__ = "1.0.0"
