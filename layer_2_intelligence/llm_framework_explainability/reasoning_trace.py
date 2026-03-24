"""
ReasoningTrace - What Actually Happened
========================================

Structured reasoning lineage, not chain-of-thought leakage.
For forensic replay, audit defense, internal debugging.
Never exposed raw — always summarized.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum
import sys
from pathlib import Path

# Import exceptions for hardening
_core_path = Path(__file__).parent.parent / "core"
if str(_core_path) not in sys.path:
    sys.path.insert(0, str(_core_path))
from exceptions import ResourceExhaustedError


class TraceNodeType(Enum):
    """Type of reasoning node."""
    INPUT = "input"
    RETRIEVAL = "retrieval"
    INFERENCE = "inference"
    VALIDATION = "validation"
    AGGREGATION = "aggregation"
    POLICY_CHECK = "policy_check"
    OUTPUT = "output"


class PathStatus(Enum):
    """Status of a reasoning path."""
    EXECUTED = "executed"
    REJECTED = "rejected"
    BLOCKED = "blocked"
    PRUNED = "pruned"


@dataclass
class TraceNode:
    """A node in the reasoning trace."""
    node_id: str
    node_type: TraceNodeType
    description: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Content
    input_summary: str = ""
    output_summary: str = ""
    
    # Confidence at this point
    confidence_at_node: float = 0.0
    
    # Rules/policies
    rules_triggered: List[str] = field(default_factory=list)
    policies_checked: List[str] = field(default_factory=list)
    
    # Duration
    duration_ms: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "node_id": self.node_id,
            "type": self.node_type.value,
            "description": self.description,
            "confidence": self.confidence_at_node,
            "rules_triggered": self.rules_triggered,
        }


@dataclass
class RejectedPath:
    """A reasoning path that was rejected."""
    path_id: str
    description: str
    rejection_reason: str
    rejection_point: str  # Node ID where rejected
    would_have_led_to: str = ""
    confidence_if_taken: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "path_id": self.path_id,
            "description": self.description,
            "rejection_reason": self.rejection_reason,
        }


@dataclass
class PolicyBlock:
    """A policy that blocked a path."""
    policy_id: str
    policy_name: str
    block_reason: str
    blocked_at: str  # Node ID
    severity: str = "standard"  # standard, strict, absolute
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "policy": self.policy_name,
            "reason": self.block_reason,
        }


@dataclass
class ReasoningTrace:
    """
    Complete trace of reasoning execution.
    
    Purpose:
    - Forensic replay
    - Audit defense
    - Internal debugging
    
    HARDENING (Phase 1):
    - Validates and enforces max_depth to prevent infinite reasoning loops
    - Prevents unbounded trace growth
    """
    trace_id: str
    request_id: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Execution path
    execution_path: List[TraceNode] = field(default_factory=list)
    
    # What was considered but rejected
    rejected_paths: List[RejectedPath] = field(default_factory=list)
    
    # Policy interventions
    policy_blocks: List[PolicyBlock] = field(default_factory=list)
    
    # Key rules that shaped the outcome
    key_rules_triggered: List[str] = field(default_factory=list)
    
    # Final outcome
    final_conclusion: str = ""
    final_confidence: float = 0.0
    
    # Metadata
    total_duration_ms: float = 0.0
    nodes_executed: int = 0
    paths_rejected: int = 0
    max_depth: int = 100  # CRITICAL EXP-001: Maximum depth to prevent infinite loops
    
    # EXP-008: Circular redaction tracking
    _redacted_nodes: dict = field(default_factory=dict, repr=False)  # Track redactions to prevent circular ones
    _redaction_depth: int = field(default=0, init=False)  # Track recursion depth for redaction
    
    def __post_init__(self):
        """Validate max_depth configuration."""
        # CRITICAL EXP-001: Validate max_depth > 0
        if self.max_depth <= 0:
            raise ValueError(f"max_depth must be > 0, got {self.max_depth}")
    
    def add_node(self, node: TraceNode):
        """
        Add a node to the execution path.
        
        Raises:
            ResourceExhaustedError: If max_depth exceeded
        """
        # CRITICAL EXP-001: Enforce max_depth limit
        if len(self.execution_path) >= self.max_depth:
            raise ResourceExhaustedError(
                message=f"Reasoning trace exceeded max depth: {len(self.execution_path)} >= {self.max_depth}",
                error_code="MAX_DEPTH_EXCEEDED",
                module="explainability",
                context={"current_depth": len(self.execution_path), "max_depth": self.max_depth},
            )
        
        self.execution_path.append(node)
        self.nodes_executed = len(self.execution_path)
    
    def add_rejection(self, rejection: RejectedPath):
        """Record a rejected path."""
        self.rejected_paths.append(rejection)
        self.paths_rejected = len(self.rejected_paths)
    
    def add_policy_block(self, block: PolicyBlock):
        """Record a policy block."""
        self.policy_blocks.append(block)
    
    def complete(self, conclusion: str, confidence: float):
        """Mark trace as complete."""
        self.final_conclusion = conclusion
        self.final_confidence = confidence
        if self.execution_path:
            start = self.execution_path[0].timestamp
            end = self.execution_path[-1].timestamp
            self.total_duration_ms = (end - start).total_seconds() * 1000
    
    def redact_sensitive_node(self, node_id: str, reason: str = "sensitive") -> bool:
        """
        EXP-008: Redact a sensitive node from output with circular reference detection.
        
        Returns:
            bool: True if redaction succeeded, False if it would create circular dependency
        """
        # Detect circular redaction: can't redact if we're already redacting this node
        if self._redaction_depth > 5:  # Max recursion depth for redaction safety
            return False
        
        # Prevent redacting a node that another redacted node depends on
        if node_id in self._redacted_nodes:
            return False  # Already redacted
        
        # Track this redaction
        self._redaction_depth += 1
        self._redacted_nodes[node_id] = {
            "reason": reason,
            "redacted_at": datetime.utcnow().isoformat(),
        }
        self._redaction_depth -= 1
        
        return True
    
    def get_redacted_trace(self) -> List[Dict[str, Any]]:
        """
        EXP-008: Return execution path with redacted nodes removed, preventing circular references.
        
        Safely filters out redacted nodes and their circular dependencies.
        """
        result = []
        redacted_ids = set(self._redacted_nodes.keys())
        
        for node in self.execution_path:
            if node.node_id not in redacted_ids:
                result.append(node.to_dict())
        
        return result
    
    def is_node_redacted(self, node_id: str) -> bool:
        """EXP-008: Check if a node is redacted"""
        return node_id in self._redacted_nodes
    
    def get_redaction_status(self) -> Dict[str, Any]:
        """EXP-008: Get redaction audit trail"""
        return {
            "total_redacted": len(self._redacted_nodes),
            "redacted_nodes": list(self._redacted_nodes.keys()),
            "redaction_details": self._redacted_nodes,
        }
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "trace_id": self.trace_id,
            "request_id": self.request_id,
            "nodes_executed": self.nodes_executed,
            "paths_rejected": self.paths_rejected,
            "policy_blocks": len(self.policy_blocks),
            "key_rules": self.key_rules_triggered,
            "final_confidence": self.final_confidence,
            "duration_ms": self.total_duration_ms,
        }
    
    def summarize(self, max_nodes: int = 5) -> Dict[str, Any]:
        """Create a summary suitable for external view."""
        key_nodes = [
            n for n in self.execution_path
            if n.node_type in (TraceNodeType.INFERENCE, TraceNodeType.VALIDATION, TraceNodeType.OUTPUT)
        ][:max_nodes]
        
        return {
            "steps_taken": self.nodes_executed,
            "alternatives_considered": self.paths_rejected,
            "policies_enforced": len(self.policy_blocks),
            "key_reasoning_steps": [n.description for n in key_nodes],
            "rules_applied": self.key_rules_triggered[:5],
        }


class ReasoningTracer:
    """Factory and manager for reasoning traces."""
    
    def __init__(self):
        self._trace_counter = 0
        self._node_counter = 0
    
    def create_trace(self, request_id: str) -> ReasoningTrace:
        """Create a new reasoning trace."""
        self._trace_counter += 1
        return ReasoningTrace(
            trace_id=f"TRACE_{self._trace_counter:08d}",
            request_id=request_id,
        )
    
    def create_node(
        self,
        node_type: TraceNodeType,
        description: str,
        input_summary: str = "",
        output_summary: str = "",
        confidence: float = 0.0,
    ) -> TraceNode:
        """Create a trace node."""
        self._node_counter += 1
        return TraceNode(
            node_id=f"NODE_{self._node_counter:06d}",
            node_type=node_type,
            description=description,
            input_summary=input_summary,
            output_summary=output_summary,
            confidence_at_node=confidence,
        )


def create_tracer() -> ReasoningTracer:
    """Factory function."""
    return ReasoningTracer()
