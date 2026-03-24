"""
ExecutionTrace - Postmortem-Grade Logging
==========================================

Courtroom-ready logging. Every decision is replayable.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import uuid


@dataclass
class TraceEntry:
    """Single entry in the execution trace."""
    
    node_id: str
    start_time: datetime
    end_time: Optional[datetime] = None
    
    # Execution details
    status: str = "pending"
    cost_usd: float = 0.0
    confidence: float = 0.0
    latency_ms: int = 0
    
    # Decision audit
    decision_reason: str = ""
    policy_applied: str = ""
    constraints_checked: List[str] = field(default_factory=list)
    
    # Input/Output
    input_summary: str = ""
    output_summary: str = ""
    
    # Routing
    next_nodes: List[str] = field(default_factory=list)
    edge_taken: str = ""
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def complete(
        self,
        status: str,
        confidence: float = 0.0,
        cost_usd: float = 0.0,
        reason: str = ""
    ) -> None:
        """Mark entry as complete."""
        self.end_time = datetime.utcnow()
        self.status = status
        self.confidence = confidence
        self.cost_usd = cost_usd
        self.decision_reason = reason
        if self.end_time and self.start_time:
            self.latency_ms = int(
                (self.end_time - self.start_time).total_seconds() * 1000
            )
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "node_id": self.node_id,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "status": self.status,
            "cost_usd": self.cost_usd,
            "confidence": self.confidence,
            "latency_ms": self.latency_ms,
            "decision_reason": self.decision_reason,
            "policy_applied": self.policy_applied,
            "constraints_checked": self.constraints_checked,
            "input_summary": self.input_summary,
            "output_summary": self.output_summary,
            "next_nodes": self.next_nodes,
            "edge_taken": self.edge_taken,
            "metadata": self.metadata,
        }


@dataclass
class ExecutionTrace:
    """
    Complete execution trace for an entire run.
    
    Provides:
    - Full audit trail
    - Decision explanations
    - Cost/latency accounting
    - Replay capability
    """
    
    trace_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    request_id: str = ""
    
    # Timing
    start_time: datetime = field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    
    # Entries
    entries: List[TraceEntry] = field(default_factory=list)
    
    # Aggregates
    total_cost_usd: float = 0.0
    total_latency_ms: int = 0
    nodes_executed: int = 0
    nodes_skipped: int = 0
    nodes_failed: int = 0
    
    # Final outcome
    final_status: str = "pending"
    final_confidence: float = 0.0
    final_output: Any = None
    
    # Abort info
    aborted: bool = False
    abort_reason: str = ""
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def start_node(self, node_id: str) -> TraceEntry:
        """Start tracing a node execution."""
        entry = TraceEntry(
            node_id=node_id,
            start_time=datetime.utcnow()
        )
        self.entries.append(entry)
        return entry
    
    def complete_node(
        self,
        entry: TraceEntry,
        status: str,
        confidence: float = 0.0,
        cost_usd: float = 0.0,
        reason: str = ""
    ) -> None:
        """Complete a node trace entry."""
        entry.complete(status, confidence, cost_usd, reason)
        
        self.total_cost_usd += cost_usd
        self.total_latency_ms += entry.latency_ms
        
        if status == "success":
            self.nodes_executed += 1
        elif status == "failure":
            self.nodes_failed += 1
        elif status == "skipped":
            self.nodes_skipped += 1
    
    def complete(
        self,
        status: str,
        confidence: float = 0.0,
        output: Any = None
    ) -> None:
        """Complete the entire trace."""
        self.end_time = datetime.utcnow()
        self.final_status = status
        self.final_confidence = confidence
        self.final_output = output
    
    def abort(self, reason: str) -> None:
        """Abort the trace."""
        self.end_time = datetime.utcnow()
        self.aborted = True
        self.abort_reason = reason
        self.final_status = "aborted"
    
    def get_entry(self, node_id: str) -> Optional[TraceEntry]:
        """Get trace entry for a node."""
        for entry in reversed(self.entries):
            if entry.node_id == node_id:
                return entry
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "trace_id": self.trace_id,
            "request_id": self.request_id,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "entries": [e.to_dict() for e in self.entries],
            "total_cost_usd": self.total_cost_usd,
            "total_latency_ms": self.total_latency_ms,
            "nodes_executed": self.nodes_executed,
            "nodes_skipped": self.nodes_skipped,
            "nodes_failed": self.nodes_failed,
            "final_status": self.final_status,
            "final_confidence": self.final_confidence,
            "aborted": self.aborted,
            "abort_reason": self.abort_reason,
            "metadata": self.metadata,
        }
    
    def to_json(self, indent: int = 2) -> str:
        """Serialize to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, default=str)
    
    def summary(self) -> str:
        """Get human-readable summary."""
        duration = ""
        if self.end_time and self.start_time:
            duration = f" in {self.total_latency_ms}ms"
        
        return (
            f"Trace {self.trace_id[:8]}... "
            f"[{self.final_status}]{duration}: "
            f"{self.nodes_executed} executed, "
            f"{self.nodes_failed} failed, "
            f"{self.nodes_skipped} skipped, "
            f"${self.total_cost_usd:.4f} cost, "
            f"{self.final_confidence:.2f} confidence"
        )


def create_trace(request_id: str = "") -> ExecutionTrace:
    """Factory function to create an ExecutionTrace."""
    return ExecutionTrace(request_id=request_id)
