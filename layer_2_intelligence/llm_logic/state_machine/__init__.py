"""
State Machine & Graph Execution Module

Graph-based workflow execution with state management:
- State graph definition and execution
- Node-based processing with edges
- Conditional routing and branching
- State reducers and transformations
- Checkpoint and recovery support
"""

from .core import (
    StateMachineModule,
    StateGraph,
    GraphNode,
    GraphEdge,
    GraphState,
    ExecutionResult,
    StateReducer
)
from .nodes import (
    NodeExecutor,
    NodeType,
    ConditionalNode,
    TransformNode,
    ActionNode
)
from .routing import (
    Router,
    RoutingCondition,
    ConditionalRouter,
    DynamicRouter
)
from .checkpointing import (
    CheckpointManager,
    Checkpoint,
    CheckpointStrategy,
    StateSnapshot
)

__all__ = [
    'StateMachineModule',
    'StateGraph',
    'GraphNode',
    'GraphEdge',
    'GraphState',
    'ExecutionResult',
    'StateReducer',
    'NodeExecutor',
    'NodeType',
    'ConditionalNode',
    'TransformNode',
    'ActionNode',
    'Router',
    'RoutingCondition',
    'ConditionalRouter',
    'DynamicRouter',
    'CheckpointManager',
    'Checkpoint',
    'CheckpointStrategy',
    'StateSnapshot'
]
