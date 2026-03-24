"""
Graph Nodes

Specialized node types for state graph execution.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum


class NodeType(Enum):
    """Types of graph nodes"""
    ACTION = "action"
    CONDITIONAL = "conditional"
    TRANSFORM = "transform"
    ROUTER = "router"
    AGGREGATOR = "aggregator"
    VALIDATOR = "validator"


@dataclass
class NodeExecutor:
    """Base node executor"""
    node_id: str
    node_type: NodeType
    execute_function: Callable
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute node"""
        return self.execute_function(state)


class ConditionalNode:
    """
    Node with conditional execution.
    
    Executes different functions based on condition evaluation.
    """
    
    def __init__(
        self,
        node_id: str,
        condition: Callable[[Dict[str, Any]], bool],
        true_function: Callable,
        false_function: Optional[Callable] = None
    ):
        self.node_id = node_id
        self.condition = condition
        self.true_function = true_function
        self.false_function = false_function
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute based on condition"""
        if self.condition(state):
            return self.true_function(state)
        elif self.false_function:
            return self.false_function(state)
        else:
            return {}


class TransformNode:
    """
    Node that transforms state.
    
    Applies transformation function to specific fields.
    """
    
    def __init__(
        self,
        node_id: str,
        transform_fields: List[str],
        transform_function: Callable
    ):
        self.node_id = node_id
        self.transform_fields = transform_fields
        self.transform_function = transform_function
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Transform specified fields"""
        result = {}
        
        for field in self.transform_fields:
            if field in state:
                result[field] = self.transform_function(state[field])
        
        return result


class ActionNode:
    """
    Node that performs an action.
    
    Executes action and returns state updates.
    """
    
    def __init__(
        self,
        node_id: str,
        action_function: Callable,
        output_fields: Optional[List[str]] = None
    ):
        self.node_id = node_id
        self.action_function = action_function
        self.output_fields = output_fields or []
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute action"""
        result = self.action_function(state)
        
        # Filter to output fields if specified
        if self.output_fields and isinstance(result, dict):
            return {k: v for k, v in result.items() if k in self.output_fields}
        
        return result if isinstance(result, dict) else {}
