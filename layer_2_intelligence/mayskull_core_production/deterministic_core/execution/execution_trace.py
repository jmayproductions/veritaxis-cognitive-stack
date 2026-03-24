# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Execution Trace
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid


@dataclass
class TraceEntry:
    """Single entry in an execution trace."""
    entry_id: str
    timestamp: datetime
    operation: str
    component: str
    input_hash: str
    output_hash: str
    duration_ms: float
    metadata: Dict[str, Any] = field(default_factory=dict)
    parent_entry: Optional[str] = None
    error: Optional[str] = None


class ExecutionTrace:
    """
    Complete trace of execution for replay and debugging.
    
    Provides:
    - Full execution history
    - Input/output tracking
    - Performance metrics
    - Causality chain
    """
    
    def __init__(self, execution_id: Optional[str] = None):
        self._execution_id = execution_id or str(uuid.uuid4())
        self._entries: List[TraceEntry] = []
        self._entry_index: Dict[str, TraceEntry] = {}
        self._component_traces: Dict[str, List[str]] = {}
        self._created_at = datetime.now()
        self._finalized = False
    
    @property
    def execution_id(self) -> str:
        return self._execution_id
    
    @property
    def entries(self) -> List[TraceEntry]:
        return self._entries.copy()
    
    def record(
        self,
        operation: str,
        component: str,
        input_data: Any,
        output_data: Any,
        duration_ms: float,
        metadata: Optional[Dict[str, Any]] = None,
        parent_entry: Optional[str] = None,
        error: Optional[str] = None,
    ) -> TraceEntry:
        """Record a trace entry."""
        import hashlib
        import json
        
        if self._finalized:
            raise RuntimeError("Trace is finalized")
        
        # Compute hashes
        input_raw = json.dumps(input_data, sort_keys=True, default=str).encode()
        input_hash = hashlib.sha256(input_raw).hexdigest()[:16]
        
        output_raw = json.dumps(output_data, sort_keys=True, default=str).encode()
        output_hash = hashlib.sha256(output_raw).hexdigest()[:16]
        
        entry = TraceEntry(
            entry_id=str(uuid.uuid4()),
            timestamp=datetime.now(),
            operation=operation,
            component=component,
            input_hash=input_hash,
            output_hash=output_hash,
            duration_ms=duration_ms,
            metadata=metadata or {},
            parent_entry=parent_entry,
            error=error,
        )
        
        self._entries.append(entry)
        self._entry_index[entry.entry_id] = entry
        
        if component not in self._component_traces:
            self._component_traces[component] = []
        self._component_traces[component].append(entry.entry_id)
        
        return entry
    
    def get_entry(self, entry_id: str) -> Optional[TraceEntry]:
        """Get a specific entry."""
        return self._entry_index.get(entry_id)
    
    def get_entries_by_component(self, component: str) -> List[TraceEntry]:
        """Get entries for a specific component."""
        entry_ids = self._component_traces.get(component, [])
        return [self._entry_index[eid] for eid in entry_ids if eid in self._entry_index]
    
    def get_entries_by_operation(self, operation: str) -> List[TraceEntry]:
        """Get entries for a specific operation."""
        return [e for e in self._entries if e.operation == operation]
    
    def get_error_entries(self) -> List[TraceEntry]:
        """Get entries with errors."""
        return [e for e in self._entries if e.error]
    
    def get_causality_chain(self, entry_id: str) -> List[TraceEntry]:
        """Get the chain of entries leading to this entry."""
        chain = []
        current_id = entry_id
        
        while current_id:
            entry = self._entry_index.get(current_id)
            if not entry:
                break
            chain.append(entry)
            current_id = entry.parent_entry
        
        chain.reverse()
        return chain
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary."""
        if not self._entries:
            return {"total_duration_ms": 0}
        
        total_duration = sum(e.duration_ms for e in self._entries)
        avg_duration = total_duration / len(self._entries)
        
        # By component
        component_durations = {}
        for component, entry_ids in self._component_traces.items():
            durations = [
                self._entry_index[eid].duration_ms
                for eid in entry_ids
                if eid in self._entry_index
            ]
            component_durations[component] = sum(durations)
        
        # Slowest operations
        sorted_entries = sorted(self._entries, key=lambda e: e.duration_ms, reverse=True)
        slowest = [
            {"operation": e.operation, "component": e.component, "duration_ms": e.duration_ms}
            for e in sorted_entries[:5]
        ]
        
        return {
            "total_duration_ms": total_duration,
            "average_duration_ms": avg_duration,
            "entry_count": len(self._entries),
            "component_durations": component_durations,
            "slowest_operations": slowest,
        }
    
    def finalize(self) -> None:
        """Finalize the trace (no more entries can be added)."""
        self._finalized = True
    
    @property
    def is_finalized(self) -> bool:
        return self._finalized
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "execution_id": self._execution_id,
            "created_at": self._created_at.isoformat(),
            "finalized": self._finalized,
            "entry_count": len(self._entries),
            "entries": [
                {
                    "entry_id": e.entry_id,
                    "timestamp": e.timestamp.isoformat(),
                    "operation": e.operation,
                    "component": e.component,
                    "input_hash": e.input_hash,
                    "output_hash": e.output_hash,
                    "duration_ms": e.duration_ms,
                    "error": e.error,
                }
                for e in self._entries
            ],
        }
    
    def export_for_replay(self) -> List[Dict[str, Any]]:
        """Export entries for replay."""
        return [
            {
                "entry_id": e.entry_id,
                "operation": e.operation,
                "component": e.component,
                "input_hash": e.input_hash,
                "output_hash": e.output_hash,
                "metadata": e.metadata,
            }
            for e in self._entries
        ]
