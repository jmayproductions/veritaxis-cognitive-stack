"""
DecisionMemory - What The System Decided
=========================================

Stores decisions, not documents.
Enables decision replay and pattern extraction.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
from datetime import datetime
from enum import Enum
import hashlib
import json
import sys
from pathlib import Path
import threading

# Import exceptions for hardening
_core_path = Path(__file__).parent.parent / "core"
if str(_core_path) not in sys.path:
    sys.path.insert(0, str(_core_path))
from exceptions import ResourceExhaustedError
from synchronization import RWLock


class DecisionOutcome(Enum):
    """Observed outcome of a decision."""
    PENDING = "pending"
    CORRECT = "correct"
    INCORRECT = "incorrect"
    PARTIALLY_CORRECT = "partially_correct"
    UNKNOWN = "unknown"
    OVERRIDDEN = "overridden"


@dataclass
class ContextSnapshot:
    """Snapshot of context at decision time."""
    mode: str = "default"
    domain: str = ""
    request_type: str = ""
    input_hash: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "mode": self.mode,
            "domain": self.domain,
            "request_type": self.request_type,
            "input_hash": self.input_hash,
            "metadata": self.metadata,
        }


@dataclass
class ConfidenceSnapshot:
    """Snapshot of confidence at decision time."""
    overall: float = 0.0
    source_quality: float = 0.0
    reasoning_strength: float = 0.0
    domain_expertise: float = 0.0
    temporal_validity: float = 0.0
    consensus: float = 0.0
    adversarial_robustness: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "overall": self.overall,
            "source_quality": self.source_quality,
            "reasoning_strength": self.reasoning_strength,
            "domain_expertise": self.domain_expertise,
            "temporal_validity": self.temporal_validity,
            "consensus": self.consensus,
            "adversarial_robustness": self.adversarial_robustness,
        }
    
    @classmethod
    def from_envelope(cls, envelope: Any) -> "ConfidenceSnapshot":
        """Create from ConfidenceEnvelope."""
        if hasattr(envelope, 'overall'):
            return cls(
                overall=getattr(envelope, 'overall', 0.0),
                source_quality=getattr(envelope, 'source_quality', 0.0),
                reasoning_strength=getattr(envelope, 'reasoning_strength', 0.0),
                domain_expertise=getattr(envelope, 'domain_expertise', 0.0),
                temporal_validity=getattr(envelope, 'temporal_validity', 0.0),
                consensus=getattr(envelope, 'consensus', 0.0),
                adversarial_robustness=getattr(envelope, 'adversarial_robustness', 0.0),
            )
        return cls(overall=float(envelope) if isinstance(envelope, (int, float)) else 0.0)


@dataclass
class DecisionRecord:
    """A record of a system decision."""
    decision_id: str
    request_id: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # What was decided
    output_summary: str = ""
    output_hash: str = ""
    
    # Context
    context_snapshot: ContextSnapshot = field(default_factory=ContextSnapshot)
    
    # Confidence at decision time
    confidence_snapshot: ConfidenceSnapshot = field(default_factory=ConfidenceSnapshot)
    
    # Execution structure
    execution_graph_hash: str = ""
    components_used: List[str] = field(default_factory=list)
    
    # Outcome (updated later)
    outcome: DecisionOutcome = DecisionOutcome.PENDING
    outcome_verified_at: Optional[datetime] = None
    outcome_notes: str = ""
    
    # Linking
    parent_decision_id: Optional[str] = None
    child_decision_ids: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "decision_id": self.decision_id,
            "request_id": self.request_id,
            "timestamp": self.timestamp.isoformat(),
            "output_summary": self.output_summary,
            "output_hash": self.output_hash,
            "context": self.context_snapshot.to_dict(),
            "confidence": self.confidence_snapshot.to_dict(),
            "execution_graph_hash": self.execution_graph_hash,
            "components_used": self.components_used,
            "outcome": self.outcome.value,
            "outcome_verified_at": self.outcome_verified_at.isoformat() if self.outcome_verified_at else None,
        }
    
    @property
    def time_to_verification(self) -> Optional[float]:
        """Seconds from decision to verification."""
        if self.outcome_verified_at and self.timestamp:
            return (self.outcome_verified_at - self.timestamp).total_seconds()
        return None


class DecisionMemory:
    """
    Stores and retrieves decision records.
    
    Decisions are immutable once created.
    Only outcome can be updated.
    
    HARDENING (Phase 1):
    - Validates max_size to prevent unbounded memory growth
    - Implements proper LRU eviction when limit reached
    - Thread-safe access to records (MEM-007)
    """
    
    def __init__(self, max_records: int = 100000):
        """
        Initialize DecisionMemory.
        
        Args:
            max_records: CRITICAL MEM-001 - Maximum records (>0)
        
        Raises:
            ValueError: If max_records <= 0
        """
        # CRITICAL MEM-001: Validate max_records > 0
        if max_records <= 0:
            raise ValueError(f"max_records must be > 0, got {max_records}")
        
        self.max_records = max_records
        self._records: Dict[str, DecisionRecord] = {}
        self._by_request: Dict[str, List[str]] = {}
        self._by_domain: Dict[str, List[str]] = {}
        self._decision_counter = 0
        self._access_order: List[str] = []  # Track LRU order
        
        # CRITICAL MEM-007: Thread-safe lock for memory operations
        self._memory_lock = RWLock()
    
    def _next_id(self) -> str:
        self._decision_counter += 1
        return f"DEC_{self._decision_counter:08d}"
    
    def record(
        self,
        request_id: str,
        output: Any,
        context: Any = None,
        confidence_envelope: Any = None,
        execution_graph: Any = None,
    ) -> DecisionRecord:
        """Record a decision. Thread-safe."""
        with self._memory_lock.write():
            decision_id = self._next_id()
            
            # Build context snapshot
            ctx_snapshot = ContextSnapshot(
                mode=getattr(context, 'mode', 'default') if context else 'default',
                domain=getattr(context, 'domain', '') if context else '',
                input_hash=self._hash(getattr(context, 'input', '')) if context else '',
            )
            
            # Build confidence snapshot
            conf_snapshot = ConfidenceSnapshot.from_envelope(confidence_envelope) if confidence_envelope else ConfidenceSnapshot()
            
            # Build record
            record = DecisionRecord(
                decision_id=decision_id,
                request_id=request_id,
                output_summary=self._summarize(output),
                output_hash=self._hash(output),
                context_snapshot=ctx_snapshot,
                confidence_snapshot=conf_snapshot,
                execution_graph_hash=self._hash(execution_graph) if execution_graph else "",
            )
            
            # Store
            self._records[decision_id] = record
            self._access_order.append(decision_id)  # Track for LRU
            
            # Index by request
            if request_id not in self._by_request:
                self._by_request[request_id] = []
            self._by_request[request_id].append(decision_id)
            
            # Index by domain
            domain = ctx_snapshot.domain
            if domain:
                if domain not in self._by_domain:
                    self._by_domain[domain] = []
                self._by_domain[domain].append(decision_id)
            
            # Enforce max records
            self._enforce_limit()
            
            return record
            self._by_domain[domain].append(decision_id)
        
        # Enforce max records
        self._enforce_limit()
        
        return record
    
    def update_outcome(
        self,
        decision_id: str,
        outcome: DecisionOutcome,
        notes: str = ""
    ) -> bool:
        """Update decision outcome."""
        if decision_id not in self._records:
            return False
        
        record = self._records[decision_id]
        record.outcome = outcome
        record.outcome_verified_at = datetime.utcnow()
        record.outcome_notes = notes
        return True
    
    def get(self, decision_id: str) -> Optional[DecisionRecord]:
        """Get decision by ID. Updates LRU tracking. Thread-safe."""
        with self._memory_lock.write():
            if decision_id in self._records:
                # Update LRU - move to end of access order
                if decision_id in self._access_order:
                    self._access_order.remove(decision_id)
                    self._access_order.append(decision_id)
                return self._records.get(decision_id)
        return None
    
    def get_by_request(self, request_id: str) -> List[DecisionRecord]:
        """Get all decisions for a request."""
        ids = self._by_request.get(request_id, [])
        return [self._records[did] for did in ids if did in self._records]
    
    def get_by_domain(self, domain: str, limit: int = 100) -> List[DecisionRecord]:
        """Get recent decisions for a domain."""
        ids = self._by_domain.get(domain, [])[-limit:]
        return [self._records[did] for did in ids if did in self._records]
    
    def get_incorrect(self, limit: int = 100) -> List[DecisionRecord]:
        """Get decisions marked incorrect."""
        incorrect = [
            r for r in self._records.values()
            if r.outcome == DecisionOutcome.INCORRECT
        ]
        return sorted(incorrect, key=lambda x: x.timestamp, reverse=True)[:limit]
    
    def count(self) -> int:
        return len(self._records)
    
    def _hash(self, obj: Any) -> str:
        if obj is None:
            return ""
        text = json.dumps(obj, default=str, sort_keys=True) if not isinstance(obj, str) else obj
        return hashlib.sha256(text.encode()).hexdigest()[:16]
    
    def _summarize(self, output: Any, max_len: int = 200) -> str:
        text = str(output)
        return text[:max_len] + "..." if len(text) > max_len else text
    
    def _enforce_limit(self):
        """
        CRITICAL MEM-001: Enforce max_records limit with proper LRU eviction.
        Removes least-recently-used records when limit exceeded.
        """
        if len(self._records) > self.max_records:
            # Need to evict (max_records * 10%) to get back to limit
            evict_count = len(self._records) - self.max_records + int(self.max_records * 0.1)
            
            # Evict least-recently-used records from the access order
            for _ in range(evict_count):
                if self._access_order:
                    decision_id = self._access_order.pop(0)
                    if decision_id in self._records:
                        record = self._records[decision_id]
                        del self._records[decision_id]
                        
                        # Clean up indexes
                        request_id = record.request_id
                        if request_id in self._by_request:
                            self._by_request[request_id] = [
                                did for did in self._by_request[request_id] 
                                if did != decision_id
                            ]
                        
                        domain = record.context_snapshot.domain
                        if domain and domain in self._by_domain:
                            self._by_domain[domain] = [
                                did for did in self._by_domain[domain] 
                                if did != decision_id
                            ]


def create_decision_memory(max_records: int = 100000) -> DecisionMemory:
    """Factory function."""
    return DecisionMemory(max_records=max_records)
