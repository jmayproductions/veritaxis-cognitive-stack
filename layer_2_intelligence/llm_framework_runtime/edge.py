"""
ExecutionEdge - Conditional Transitions
=======================================

Enables confidence-based branching, failure fallbacks, and escalation routes.
"""

from dataclasses import dataclass, field
from typing import Callable, Any, Optional, Dict
from enum import Enum


class EdgeType(Enum):
    """Types of edges."""
    STANDARD = "standard"
    CONDITIONAL = "conditional"
    FALLBACK = "fallback"
    ESCALATION = "escalation"
    PARALLEL = "parallel"


@dataclass
class ExecutionEdge:
    """
    Conditional transition between execution nodes.
    
    Edges enable:
    - Confidence-based branching
    - Failure fallback paths
    - Escalation routes
    - Parallel execution
    """
    
    # Connection
    from_node: str
    to_node: str
    
    # Condition function: (context, last_output) -> bool
    condition: Optional[Callable] = None
    
    # Edge properties
    edge_type: EdgeType = EdgeType.STANDARD
    priority: int = 0  # Higher = evaluated first
    
    # Metadata
    name: str = ""
    description: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def evaluate(self, context: Any, last_output: Any = None) -> bool:
        """Evaluate if this edge should be taken."""
        if self.condition is None:
            return True
        
        try:
            return bool(self.condition(context, last_output))
        except Exception:
            return False
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize edge to dictionary."""
        return {
            "from_node": self.from_node,
            "to_node": self.to_node,
            "edge_type": self.edge_type.value,
            "priority": self.priority,
            "name": self.name,
            "description": self.description,
        }


# Common condition factories

def confidence_above(threshold: float) -> Callable:
    """Create condition: confidence > threshold."""
    def check(context, output):
        if hasattr(output, 'confidence'):
            return output.confidence > threshold
        return False
    return check


def confidence_below(threshold: float) -> Callable:
    """Create condition: confidence < threshold."""
    def check(context, output):
        if hasattr(output, 'confidence'):
            return output.confidence < threshold
        return False
    return check


def has_flag(flag: str) -> Callable:
    """Create condition: context has flag."""
    def check(context, output):
        return context.has_flag(flag)
    return check


def mode_is(mode: str) -> Callable:
    """Create condition: context mode matches."""
    def check(context, output):
        return context.mode.value == mode
    return check


def cost_remaining_above(threshold: float) -> Callable:
    """Create condition: remaining cost budget > threshold."""
    def check(context, output):
        return context.remaining_cost_usd() > threshold
    return check


def time_remaining_above(threshold_ms: int) -> Callable:
    """Create condition: remaining time budget > threshold."""
    def check(context, output):
        return context.remaining_time_ms() > threshold_ms
    return check


def output_contains(key: str) -> Callable:
    """Create condition: output contains key."""
    def check(context, output):
        if isinstance(output, dict):
            return key in output
        if hasattr(output, 'output') and isinstance(output.output, dict):
            return key in output.output
        return False
    return check


def always_true() -> Callable:
    """Always take this edge."""
    return lambda ctx, out: True


def always_false() -> Callable:
    """Never take this edge."""
    return lambda ctx, out: False


def create_edge(
    from_node: str,
    to_node: str,
    condition: Optional[Callable] = None,
    edge_type: str = "standard",
    priority: int = 0,
    **kwargs
) -> ExecutionEdge:
    """Factory function to create an ExecutionEdge."""
    type_enum = EdgeType(edge_type) if isinstance(edge_type, str) else edge_type
    return ExecutionEdge(
        from_node=from_node,
        to_node=to_node,
        condition=condition,
        edge_type=type_enum,
        priority=priority,
        **kwargs
    )
