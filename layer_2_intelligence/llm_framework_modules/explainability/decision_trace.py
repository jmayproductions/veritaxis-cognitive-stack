"""
Decision Trace
==============

Trace and visualize decision-making paths.
"""

from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import uuid


@dataclass
class DecisionNode:
    """Node in decision path"""
    node_id: str
    name: str
    
    # Node type
    node_type: str = "decision"  # decision, action, condition
    
    # Decision details
    condition: Optional[str] = None
    action: Optional[str] = None
    result: Optional[Any] = None
    
    # Branching
    branches: List[str] = field(default_factory=list)  # Child node IDs
    parent: Optional[str] = None
    
    # Metadata
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PathStep:
    """Step in execution path"""
    step_number: int
    node_id: str
    description: str
    
    # Step details
    input_state: Dict[str, Any] = field(default_factory=dict)
    output_state: Dict[str, Any] = field(default_factory=dict)
    
    # Reasoning
    reasoning: str = ""
    confidence: float = 1.0
    
    # Alternatives considered
    alternatives: List[str] = field(default_factory=list)


@dataclass
class DecisionPath:
    """Path through decision tree"""
    path_id: str
    
    # Path steps
    steps: List[PathStep] = field(default_factory=list)
    
    # Start and end
    start_node: str = ""
    end_node: str = ""
    
    # Outcome
    outcome: Optional[Any] = None
    
    # Path properties
    total_confidence: float = 1.0
    is_complete: bool = False
    
    def add_step(self, step: PathStep):
        """Add step to path"""
        self.steps.append(step)
        
        # Update total confidence (product of step confidences)
        if self.steps:
            self.total_confidence = 1.0
            for s in self.steps:
                self.total_confidence *= s.confidence
    
    def get_step(self, step_number: int) -> Optional[PathStep]:
        """Get step by number"""
        for step in self.steps:
            if step.step_number == step_number:
                return step
        return None


@dataclass
class ExecutionTrace:
    """Complete execution trace"""
    trace_id: str
    
    # All nodes
    nodes: Dict[str, DecisionNode] = field(default_factory=dict)
    
    # Execution path
    execution_path: List[str] = field(default_factory=list)  # Node IDs
    
    # Timing
    started_at: datetime = field(default_factory=datetime.now)
    ended_at: Optional[datetime] = None
    
    # Results
    final_result: Optional[Any] = None
    
    def add_node(self, node: DecisionNode):
        """Add node to trace"""
        self.nodes[node.node_id] = node
    
    def record_execution(self, node_id: str):
        """Record node execution"""
        self.execution_path.append(node_id)
    
    def complete(self, result: Any):
        """Mark trace as complete"""
        self.ended_at = datetime.now()
        self.final_result = result


class DecisionTracer:
    """
    Trace decision-making process
    
    Records execution paths and decision points
    """
    
    def __init__(self):
        # Active traces
        self.traces: Dict[str, ExecutionTrace] = {}
        
        # Completed traces
        self.completed_traces: List[ExecutionTrace] = []
        
        # Statistics
        self.stats = {
            'total_traces': 0,
            'avg_path_length': 0.0,
            'total_nodes': 0
        }
    
    def start_trace(self, trace_id: Optional[str] = None) -> ExecutionTrace:
        """Start new trace"""
        if trace_id is None:
            trace_id = f"trace_{uuid.uuid4().hex[:8]}"
        
        trace = ExecutionTrace(trace_id=trace_id)
        self.traces[trace_id] = trace
        
        self.stats['total_traces'] += 1
        
        return trace
    
    def record_decision(
        self,
        trace_id: str,
        name: str,
        condition: str,
        branches: List[str],
        **kwargs
    ) -> DecisionNode:
        """Record decision node"""
        if trace_id not in self.traces:
            return None
        
        trace = self.traces[trace_id]
        
        node = DecisionNode(
            node_id=f"node_{len(trace.nodes)}",
            name=name,
            node_type="decision",
            condition=condition,
            branches=branches,
            **kwargs
        )
        
        trace.add_node(node)
        trace.record_execution(node.node_id)
        
        self.stats['total_nodes'] += 1
        
        return node
    
    def record_action(
        self,
        trace_id: str,
        name: str,
        action: str,
        result: Any,
        **kwargs
    ) -> DecisionNode:
        """Record action node"""
        if trace_id not in self.traces:
            return None
        
        trace = self.traces[trace_id]
        
        node = DecisionNode(
            node_id=f"node_{len(trace.nodes)}",
            name=name,
            node_type="action",
            action=action,
            result=result,
            **kwargs
        )
        
        trace.add_node(node)
        trace.record_execution(node.node_id)
        
        self.stats['total_nodes'] += 1
        
        return node
    
    def complete_trace(self, trace_id: str, result: Any):
        """Complete trace"""
        if trace_id in self.traces:
            trace = self.traces[trace_id]
            trace.complete(result)
            
            # Move to completed
            self.completed_traces.append(trace)
            del self.traces[trace_id]
            
            # Update stats
            path_length = len(trace.execution_path)
            n = len(self.completed_traces)
            prev_avg = self.stats['avg_path_length']
            self.stats['avg_path_length'] = (
                (prev_avg * (n - 1) + path_length) / n
            )
    
    def get_trace(self, trace_id: str) -> Optional[ExecutionTrace]:
        """Get trace"""
        return self.traces.get(trace_id) or self._find_completed_trace(trace_id)
    
    def _find_completed_trace(self, trace_id: str) -> Optional[ExecutionTrace]:
        """Find in completed traces"""
        for trace in self.completed_traces:
            if trace.trace_id == trace_id:
                return trace
        return None
    
    def build_decision_path(self, trace_id: str) -> Optional[DecisionPath]:
        """Build decision path from trace"""
        trace = self.get_trace(trace_id)
        
        if not trace:
            return None
        
        path = DecisionPath(
            path_id=f"path_{trace_id}",
            start_node=trace.execution_path[0] if trace.execution_path else "",
            end_node=trace.execution_path[-1] if trace.execution_path else "",
            outcome=trace.final_result
        )
        
        # Build steps
        for i, node_id in enumerate(trace.execution_path, 1):
            node = trace.nodes.get(node_id)
            
            if node:
                step = PathStep(
                    step_number=i,
                    node_id=node_id,
                    description=node.name,
                    reasoning=node.condition or node.action or ""
                )
                
                path.add_step(step)
        
        path.is_complete = trace.ended_at is not None
        
        return path
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get tracing statistics"""
        return self.stats.copy()


class TraceVisualizer:
    """
    Visualize decision traces
    
    Generates visualizations of decision paths
    """
    
    def __init__(self):
        pass
    
    def visualize_trace(
        self,
        trace: ExecutionTrace,
        format: str = "text"
    ) -> str:
        """
        Visualize trace
        
        Args:
            format: "text", "mermaid", "dot"
        """
        if format == "text":
            return self._visualize_text(trace)
        elif format == "mermaid":
            return self._visualize_mermaid(trace)
        elif format == "dot":
            return self._visualize_dot(trace)
        
        return ""
    
    def _visualize_text(self, trace: ExecutionTrace) -> str:
        """Text visualization"""
        lines = [f"Trace: {trace.trace_id}"]
        lines.append(f"Started: {trace.started_at}")
        
        if trace.ended_at:
            lines.append(f"Ended: {trace.ended_at}")
        
        lines.append(f"\nExecution Path ({len(trace.execution_path)} steps):")
        
        for i, node_id in enumerate(trace.execution_path, 1):
            node = trace.nodes.get(node_id)
            
            if node:
                indent = "  " * (i - 1)
                lines.append(f"{indent}{i}. {node.name}")
                
                if node.condition:
                    lines.append(f"{indent}   Condition: {node.condition}")
                
                if node.action:
                    lines.append(f"{indent}   Action: {node.action}")
                
                if node.result is not None:
                    lines.append(f"{indent}   Result: {node.result}")
        
        if trace.final_result is not None:
            lines.append(f"\nFinal Result: {trace.final_result}")
        
        return "\n".join(lines)
    
    def _visualize_mermaid(self, trace: ExecutionTrace) -> str:
        """Mermaid diagram"""
        lines = ["graph TD"]
        
        for node_id in trace.execution_path:
            node = trace.nodes.get(node_id)
            
            if node:
                # Node definition
                label = node.name
                if node.condition:
                    label = f"{label}<br/>{node.condition}"
                
                shape = "{}" if node.node_type == "decision" else "[]"
                lines.append(f"  {node_id}{shape[0]}{label}{shape[1]}")
                
                # Edges
                if node.parent:
                    lines.append(f"  {node.parent} --> {node_id}")
        
        return "\n".join(lines)
    
    def _visualize_dot(self, trace: ExecutionTrace) -> str:
        """GraphViz DOT format"""
        lines = ["digraph DecisionTrace {"]
        lines.append("  rankdir=TB;")
        
        for node_id in trace.execution_path:
            node = trace.nodes.get(node_id)
            
            if node:
                # Node
                shape = "diamond" if node.node_type == "decision" else "box"
                label = node.name
                
                lines.append(f'  {node_id} [label="{label}", shape={shape}];')
                
                # Edges
                if node.parent:
                    lines.append(f"  {node.parent} -> {node_id};")
        
        lines.append("}")
        
        return "\n".join(lines)
    
    def visualize_path(
        self,
        path: DecisionPath,
        include_reasoning: bool = True
    ) -> str:
        """Visualize decision path"""
        lines = [f"Decision Path: {path.path_id}"]
        lines.append(f"Steps: {len(path.steps)}")
        lines.append(f"Confidence: {path.total_confidence:.2%}")
        lines.append("")
        
        for step in path.steps:
            lines.append(f"Step {step.step_number}: {step.description}")
            
            if include_reasoning and step.reasoning:
                lines.append(f"  Reasoning: {step.reasoning}")
            
            if step.confidence < 1.0:
                lines.append(f"  Confidence: {step.confidence:.2%}")
            
            if step.alternatives:
                lines.append(f"  Alternatives: {', '.join(step.alternatives)}")
            
            lines.append("")
        
        if path.outcome is not None:
            lines.append(f"Outcome: {path.outcome}")
        
        return "\n".join(lines)
    
    def compare_paths(
        self,
        paths: List[DecisionPath]
    ) -> Dict[str, Any]:
        """Compare multiple decision paths"""
        # Find common steps
        common_steps = set()
        
        if paths:
            first_steps = {step.node_id for step in paths[0].steps}
            common_steps = first_steps.copy()
            
            for path in paths[1:]:
                path_steps = {step.node_id for step in path.steps}
                common_steps &= path_steps
        
        # Find divergence points
        divergence_points = []
        
        max_length = max((len(p.steps) for p in paths), default=0)
        
        for i in range(max_length):
            step_nodes = set()
            
            for path in paths:
                if i < len(path.steps):
                    step_nodes.add(path.steps[i].node_id)
            
            if len(step_nodes) > 1:
                divergence_points.append(i)
        
        return {
            'total_paths': len(paths),
            'common_steps': len(common_steps),
            'divergence_points': divergence_points,
            'avg_confidence': sum(p.total_confidence for p in paths) / len(paths) if paths else 0.0
        }
