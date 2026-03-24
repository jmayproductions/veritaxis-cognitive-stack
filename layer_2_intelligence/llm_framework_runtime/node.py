"""
ExecutionNode - Atomic Unit of Action
=====================================

Nodes do not decide routing — the runtime does.
"""

from dataclasses import dataclass, field
from typing import Callable, List, Any, Optional, Dict
from enum import Enum
import time
import sys
from pathlib import Path

# Import exceptions for validation
_core_path = Path(__file__).parent.parent / "core"
if str(_core_path) not in sys.path:
    sys.path.insert(0, str(_core_path))
from exceptions import TypeMismatchError, ExecutionError


class NodeType(Enum):
    """Types of execution nodes."""
    AGENT = "agent"
    MODEL = "model"
    RULE = "rule"
    VALIDATOR = "validator"
    HUMAN = "human"
    TOOL = "tool"
    LOGIC = "logic"
    AGGREGATOR = "aggregator"


class NodeStatus(Enum):
    """Execution status of a node."""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILURE = "failure"
    UNCERTAIN = "uncertain"
    SKIPPED = "skipped"
    BLOCKED = "blocked"
    TIMEOUT = "timeout"


@dataclass
class NodeResult:
    """Result from node execution."""
    status: NodeStatus
    output: Any = None
    confidence: float = 0.0
    cost_usd: float = 0.0
    latency_ms: int = 0
    reason: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def is_success(self) -> bool:
        return self.status == NodeStatus.SUCCESS
    
    @property
    def is_failure(self) -> bool:
        return self.status == NodeStatus.FAILURE
    
    @property
    def is_uncertain(self) -> bool:
        return self.status == NodeStatus.UNCERTAIN


@dataclass
class ExecutionNode:
    """
    Atomic unit of action in the execution graph.
    
    Each node represents:
    - An agent call
    - A model invocation
    - A rules engine check
    - A validation step
    - A human escalation point
    """
    
    # Identity
    node_id: str
    name: str = ""
    type: NodeType = NodeType.AGENT
    
    # Execution function
    execute_fn: Optional[Callable] = None
    
    # Constraints
    min_confidence: float = 0.0
    max_cost: float = float('inf')
    max_latency_ms: int = 10000
    
    # Routing (node IDs)
    on_success: List[str] = field(default_factory=list)
    on_failure: List[str] = field(default_factory=list)
    on_uncertain: List[str] = field(default_factory=list)
    
    # Configuration
    required: bool = True
    retry_count: int = 0
    retry_delay_ms: int = 100
    
    # Metadata
    description: str = ""
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.name:
            self.name = self.node_id
    
    async def execute(self, context: Any, input_data: Any = None) -> NodeResult:
        """
        Execute the node with the given context and input.
        
        HARDENING (Phase 2):
        - Validates context is not None (RT-003)
        - Validates execute_fn is callable (RT-003)
        - Comprehensive exception handling (RT-004)
        - Returns NodeResult with error details on failure
        """
        # RT-003: Validate execute_fn is callable
        if self.execute_fn is None:
            return NodeResult(
                status=NodeStatus.FAILURE,
                reason="No execute function defined"
            )
        
        if not callable(self.execute_fn):
            return NodeResult(
                status=NodeStatus.FAILURE,
                reason=f"execute_fn is not callable: {type(self.execute_fn).__name__}"
            )
        
        # RT-003: Validate context is not None
        if context is None:
            return NodeResult(
                status=NodeStatus.FAILURE,
                reason="Context is required (cannot be None)"
            )
        
        start_time = time.time_ns()
        
        try:
            # RT-004: Validate execute_fn signature
            import asyncio
            import inspect
            
            # Check if async
            if asyncio.iscoroutinefunction(self.execute_fn):
                try:
                    result = await self.execute_fn(context, input_data)
                except Exception as e:
                    # RT-004: Catch and log exception, return FAILURE status
                    latency_ms = (time.time_ns() - start_time) // 1_000_000
                    return NodeResult(
                        status=NodeStatus.FAILURE,
                        reason=f"Async execution failed: {str(e)}",
                        latency_ms=latency_ms,
                        metadata={"exception_type": type(e).__name__}
                    )
            else:
                try:
                    result = self.execute_fn(context, input_data)
                except Exception as e:
                    # RT-004: Catch and log exception, return FAILURE status
                    latency_ms = (time.time_ns() - start_time) // 1_000_000
                    return NodeResult(
                        status=NodeStatus.FAILURE,
                        reason=f"Sync execution failed: {str(e)}",
                        latency_ms=latency_ms,
                        metadata={"exception_type": type(e).__name__}
                    )
            
            latency_ms = (time.time_ns() - start_time) // 1_000_000
            
            # Convert raw result to NodeResult if needed
            if isinstance(result, NodeResult):
                result.latency_ms = latency_ms
                return result
            
            return NodeResult(
                status=NodeStatus.SUCCESS,
                output=result,
                confidence=1.0,
                latency_ms=latency_ms
            )
            
        except Exception as e:
            # RT-004: Catch any unexpected exceptions
            latency_ms = (time.time_ns() - start_time) // 1_000_000
            return NodeResult(
                status=NodeStatus.FAILURE,
                reason=f"Unexpected execution error: {str(e)}",
                latency_ms=latency_ms,
                metadata={"exception_type": type(e).__name__}
            )
    
    def get_next_nodes(self, result: NodeResult) -> List[str]:
        """Get next node IDs based on result status."""
        if result.is_success:
            return self.on_success
        elif result.is_failure:
            return self.on_failure
        elif result.is_uncertain:
            return self.on_uncertain
        return []
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize node to dictionary."""
        return {
            "node_id": self.node_id,
            "name": self.name,
            "type": self.type.value,
            "min_confidence": self.min_confidence,
            "max_cost": self.max_cost,
            "max_latency_ms": self.max_latency_ms,
            "on_success": self.on_success,
            "on_failure": self.on_failure,
            "on_uncertain": self.on_uncertain,
            "required": self.required,
            "description": self.description,
            "tags": self.tags,
        }


def create_node(
    node_id: str,
    execute_fn: Callable,
    node_type: str = "agent",
    **kwargs
) -> ExecutionNode:
    """Factory function to create an ExecutionNode."""
    type_enum = NodeType(node_type) if isinstance(node_type, str) else node_type
    return ExecutionNode(
        node_id=node_id,
        type=type_enum,
        execute_fn=execute_fn,
        **kwargs
    )
