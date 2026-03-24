"""
ExecutionGraph - The Conductor
==============================

DAG+FSM Hybrid for dependency clarity and state transitions.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Set
import logging
import asyncio
import threading
import sys
from pathlib import Path

# Import synchronization utilities
_core_path = Path(__file__).parent.parent / "core"
if str(_core_path) not in sys.path:
    sys.path.insert(0, str(_core_path))
from synchronization import RWLock

from .node import ExecutionNode, NodeResult, NodeStatus
from .edge import ExecutionEdge
from .runtime_context import RuntimeContext
from .execution_trace import ExecutionTrace, create_trace
from .policy_router import PolicyRouter, PolicyDecision, create_default_router
from .budget_controller import BudgetController, BudgetAction, create_budget_controller
from .escalation_controller import EscalationController, create_default_escalation_controller
from .scheduler import Scheduler, Priority, create_scheduler

logger = logging.getLogger(__name__)


@dataclass
class GraphExecutionResult:
    """Result of graph execution."""
    success: bool
    final_output: Any = None
    final_confidence: float = 0.0
    trace: Optional[ExecutionTrace] = None
    aborted: bool = False
    abort_reason: str = ""


class ExecutionGraph:
    """
    The conductor of execution.
    
    Rules:
    - Must be acyclic per execution pass
    - Cycles allowed only via explicit retry controller
    - Terminal nodes must emit confidence envelopes
    
    HARDENING (Phase 1):
    - Thread-safe access to nodes and edges (RT-006)
    
    HARDENING (Phase 2):
    - Depth limit enforcement prevents infinite loops (RT-005)
    """
    
    # RT-005: Maximum execution depth (prevent infinite loops)
    MAX_EXECUTION_DEPTH = 1000
    
    def __init__(self):
        self.nodes: Dict[str, ExecutionNode] = {}
        self.edges: List[ExecutionEdge] = []
        self.entry_node: Optional[str] = None
        self.terminal_nodes: List[str] = []
        
        # CRITICAL RT-006: Reader-writer lock for thread-safe graph access
        self._graph_lock = RWLock()
        
        # Controllers
        self.policy_router: PolicyRouter = create_default_router()
        self.budget_controller: BudgetController = create_budget_controller()
        self.escalation_controller: EscalationController = create_default_escalation_controller()
        self.scheduler: Scheduler = create_scheduler()
    
    def add_node(self, node: ExecutionNode) -> None:
        """Add a node to the graph. Thread-safe."""
        with self._graph_lock.write():
            self.nodes[node.node_id] = node
            
            if self.entry_node is None:
                self.entry_node = node.node_id
    
    def add_edge(self, edge: ExecutionEdge) -> None:
        """Add an edge to the graph. Thread-safe."""
        with self._graph_lock.write():
            self.edges.append(edge)
    
    def set_entry(self, node_id: str) -> None:
        """Set the entry node."""
        if node_id not in self.nodes:
            raise ValueError(f"Node {node_id} not in graph")
        self.entry_node = node_id
    
    def set_terminal(self, node_ids: List[str]) -> None:
        """Set terminal nodes."""
        for node_id in node_ids:
            if node_id not in self.nodes:
                raise ValueError(f"Node {node_id} not in graph")
        self.terminal_nodes = node_ids
    
    def get_outgoing_edges(self, node_id: str) -> List[ExecutionEdge]:
        """Get edges leaving a node. Thread-safe."""
        with self._graph_lock.read():
            return [e for e in self.edges if e.from_node == node_id]
    
    def get_next_node(
        self,
        current_node: str,
        context: RuntimeContext,
        result: NodeResult
    ) -> Optional[str]:
        """Determine next node based on result and edges. Thread-safe."""
        with self._graph_lock.read():
            # First check node's built-in routing
            node = self.nodes.get(current_node)
            if node:
                next_nodes = node.get_next_nodes(result)
                if next_nodes:
                    return next_nodes[0]
            
            # Then check edges
            edges = self.get_outgoing_edges(current_node)
            edges.sort(key=lambda e: -e.priority)
            
            for edge in edges:
                if edge.evaluate(context, result):
                    return edge.to_node
        
        return None
    
    async def execute(
        self,
        context: RuntimeContext,
        input_data: Any = None
    ) -> GraphExecutionResult:
        """Execute the graph."""
        if not self.entry_node:
            return GraphExecutionResult(
                success=False,
                abort_reason="No entry node defined"
            )
        
        trace = create_trace(context.request_id)
        current_node_id = self.entry_node
        current_input = input_data
        last_result: Optional[NodeResult] = None
        visited: Set[str] = set()
        execution_depth = 0
        
        while current_node_id:
            # RT-005: Check execution depth limit
            execution_depth += 1
            if execution_depth > self.MAX_EXECUTION_DEPTH:
                logger.error(f"Execution depth {execution_depth} exceeds limit {self.MAX_EXECUTION_DEPTH}")
                trace.abort(f"Execution depth limit exceeded ({execution_depth} > {self.MAX_EXECUTION_DEPTH})")
                return GraphExecutionResult(
                    success=False,
                    trace=trace,
                    aborted=True,
                    abort_reason=f"Execution depth limit exceeded"
                )
            
            # Cycle detection
            if current_node_id in visited:
                logger.warning(f"Cycle detected at {current_node_id}, breaking")
                break
            visited.add(current_node_id)
            
            node = self.nodes.get(current_node_id)
            if not node:
                trace.abort(f"Node {current_node_id} not found")
                return GraphExecutionResult(
                    success=False,
                    trace=trace,
                    aborted=True,
                    abort_reason=f"Node {current_node_id} not found"
                )
            
            # Budget check
            budget_status = self.budget_controller.check(context, node)
            if budget_status.action == BudgetAction.ABORT:
                trace.abort(budget_status.reason)
                return GraphExecutionResult(
                    success=False,
                    trace=trace,
                    aborted=True,
                    abort_reason=budget_status.reason
                )
            
            # Policy check
            policy_result = self.policy_router.evaluate(node, context)
            if policy_result.decision == PolicyDecision.BLOCK:
                entry = trace.start_node(current_node_id)
                trace.complete_node(entry, "blocked", reason=policy_result.reason)
                
                # Try fallback
                if node.on_failure:
                    current_node_id = node.on_failure[0]
                    continue
                break
            
            if policy_result.decision == PolicyDecision.REROUTE:
                current_node_id = policy_result.reroute_to
                continue
            
            if policy_result.decision == PolicyDecision.ESCALATE:
                self.escalation_controller.escalate(
                    context, last_result,
                    message=policy_result.reason,
                    node_id=current_node_id
                )
            
            # Execute node
            entry = trace.start_node(current_node_id)
            context.record_node(current_node_id)
            
            try:
                result = await node.execute(context, current_input)
                
                # Update context costs
                context.add_cost(result.cost_usd)
                
                # Complete trace entry
                trace.complete_node(
                    entry,
                    result.status.value,
                    result.confidence,
                    result.cost_usd,
                    result.reason
                )
                
                last_result = result
                current_input = result.output
                
                # Check for escalation
                if self.escalation_controller.should_escalate(context, result):
                    self.escalation_controller.escalate(
                        context, result,
                        node_id=current_node_id
                    )
                
                # Terminal check
                if current_node_id in self.terminal_nodes:
                    break
                
                # Get next node
                current_node_id = self.get_next_node(current_node_id, context, result)
                
            except Exception as e:
                trace.complete_node(entry, "failure", reason=str(e))
                logger.error(f"Node {current_node_id} failed: {e}")
                
                if node.on_failure:
                    current_node_id = node.on_failure[0]
                else:
                    trace.abort(str(e))
                    return GraphExecutionResult(
                        success=False,
                        trace=trace,
                        aborted=True,
                        abort_reason=str(e)
                    )
        
        # Complete execution
        final_confidence = last_result.confidence if last_result else 0.0
        final_output = last_result.output if last_result else None
        success = last_result.is_success if last_result else False
        
        trace.complete("success" if success else "failure", final_confidence, final_output)
        
        return GraphExecutionResult(
            success=success,
            final_output=final_output,
            final_confidence=final_confidence,
            trace=trace
        )
    
    def validate(self) -> List[str]:
        """Validate graph structure."""
        errors = []
        
        if not self.entry_node:
            errors.append("No entry node defined")
        elif self.entry_node not in self.nodes:
            errors.append(f"Entry node {self.entry_node} not in graph")
        
        for edge in self.edges:
            if edge.from_node not in self.nodes:
                errors.append(f"Edge from unknown node: {edge.from_node}")
            if edge.to_node not in self.nodes:
                errors.append(f"Edge to unknown node: {edge.to_node}")
        
        for node_id in self.terminal_nodes:
            if node_id not in self.nodes:
                errors.append(f"Terminal node {node_id} not in graph")
        
        return errors
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize graph to dictionary."""
        return {
            "nodes": {k: v.to_dict() for k, v in self.nodes.items()},
            "edges": [e.to_dict() for e in self.edges],
            "entry_node": self.entry_node,
            "terminal_nodes": self.terminal_nodes,
        }


def create_graph() -> ExecutionGraph:
    """Factory function."""
    return ExecutionGraph()
