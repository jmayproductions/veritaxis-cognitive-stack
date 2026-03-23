"""
Audit Trail System
==================

Immutable decision logging with tamper-evident hashing.

Features
--------
- **Immutable Logging**: Append-only audit trail
- **Tamper Detection**: SHA256 hash chain for integrity
- **Event Types**: Comprehensive event taxonomy
- **Query Interface**: Filter by time, event type, component
- **Compliance**: Audit-ready format with full traceability

Event Types
-----------
- WORKFLOW_SUBMITTED: New workflow entered system
- CONFIDENCE_EVALUATED: Confidence scores computed
- POLICY_APPLIED: Policy decision made
- HUMAN_REVIEW_REQUESTED: Routed to human
- HUMAN_DECISION: Human approved/rejected
- ESCALATION_TRIGGERED: Automatic escalation
- OVERRIDE_APPLIED: Manual override executed
- EXECUTION_STARTED: Workflow execution began
- EXECUTION_COMPLETED: Workflow finished
- ERROR_OCCURRED: Error during execution

Integration
-----------
Used by HITL Control Plane to log all decisions.
Provides compliance-ready audit trail for AI systems.

Example
-------
```python
from S_TIER_LLM_CORE.governance import AuditTrail, EventType

# Initialize audit trail
audit = AuditTrail(trail_id="production_trail")

# Log event
audit.log_event(
    event_type=EventType.WORKFLOW_SUBMITTED,
    component_id="llm_pipeline",
    description="User submitted code generation request",
    metadata={"confidence": 0.85, "user_id": "user@company.com"}
)

# Query events
events = audit.get_events(
    event_type=EventType.HUMAN_DECISION,
    start_time=datetime.now() - timedelta(days=7)
)

# Verify integrity
is_valid, error = audit.verify_integrity()
if not is_valid:
    logger.error(f"Audit trail tampered: {error}")
```
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum
import hashlib
import json
import uuid
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# ENUMS
# ============================================================================

class EventType(Enum):
    """Types of audit events."""
    # Workflow lifecycle
    WORKFLOW_SUBMITTED = "workflow_submitted"
    WORKFLOW_APPROVED = "workflow_approved"
    WORKFLOW_REJECTED = "workflow_rejected"
    WORKFLOW_COMPLETED = "workflow_completed"
    WORKFLOW_FAILED = "workflow_failed"
    WORKFLOW_CANCELLED = "workflow_cancelled"
    
    # Decision events
    CONFIDENCE_EVALUATED = "confidence_evaluated"
    POLICY_APPLIED = "policy_applied"
    ESCALATION_TRIGGERED = "escalation_triggered"
    
    # Human interaction
    HUMAN_REVIEW_REQUESTED = "human_review_requested"
    HUMAN_DECISION = "human_decision"
    HUMAN_OVERRIDE = "human_override"
    HUMAN_CORRECTION = "human_correction"
    
    # Execution
    EXECUTION_STARTED = "execution_started"
    EXECUTION_COMPLETED = "execution_completed"
    EXECUTION_INTERRUPTED = "execution_interrupted"
    
    # Errors
    ERROR_OCCURRED = "error_occurred"
    POLICY_VIOLATION = "policy_violation"
    SLA_VIOLATION = "sla_violation"
    
    # System
    SYSTEM_STARTED = "system_started"
    SYSTEM_STOPPED = "system_stopped"
    CONFIGURATION_CHANGED = "configuration_changed"


class EventSeverity(Enum):
    """Severity level for audit events."""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class AuditEntry:
    """
    Single audit trail entry.
    
    Immutable record of a system event with tamper-evident hashing.
    """
    
    entry_id: str
    timestamp: datetime
    event_type: EventType
    severity: EventSeverity
    
    # Event details
    component_id: Optional[str]
    workflow_id: Optional[str]
    user_id: Optional[str]
    
    description: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Tamper detection
    previous_hash: Optional[str] = None
    entry_hash: str = ""
    
    def __post_init__(self):
        """Compute entry hash after initialization."""
        if not self.entry_hash:
            self.entry_hash = self._compute_hash()
    
    def _compute_hash(self) -> str:
        """Compute SHA256 hash of entry for tamper detection."""
        entry_data = {
            "entry_id": self.entry_id,
            "timestamp": self.timestamp.isoformat(),
            "event_type": self.event_type.value,
            "severity": self.severity.value,
            "component_id": self.component_id,
            "workflow_id": self.workflow_id,
            "user_id": self.user_id,
            "description": self.description,
            "metadata": json.dumps(self.metadata, sort_keys=True),
            "previous_hash": self.previous_hash,
        }
        
        return hashlib.sha256(
            json.dumps(entry_data, sort_keys=True).encode()
        ).hexdigest()
    
    def verify_hash(self) -> bool:
        """Verify entry hash is correct."""
        expected_hash = self._compute_hash()
        return self.entry_hash == expected_hash
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "entry_id": self.entry_id,
            "timestamp": self.timestamp.isoformat(),
            "event_type": self.event_type.value,
            "severity": self.severity.value,
            "component_id": self.component_id,
            "workflow_id": self.workflow_id,
            "user_id": self.user_id,
            "description": self.description,
            "metadata": self.metadata,
            "previous_hash": self.previous_hash,
            "entry_hash": self.entry_hash,
        }


@dataclass
class AuditEvent:
    """
    High-level audit event (simplified view of AuditEntry).
    
    Used for queries and reporting.
    """
    
    event_type: EventType
    timestamp: datetime
    description: str
    component_id: Optional[str] = None
    workflow_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


# ============================================================================
# AUDIT TRAIL ENGINE
# ============================================================================

class AuditTrail:
    """
    Immutable audit trail with tamper-evident hashing.
    
    Provides append-only logging of all system decisions and events.
    Uses SHA256 hash chain to detect tampering.
    
    Features:
        - Immutable append-only logging
        - Tamper-evident hash chain
        - Event filtering and queries
        - Integrity verification
        - Compliance-ready format
    
    Thread Safety:
        Not thread-safe. Use external synchronization for concurrent writes.
    
    Storage:
        In-memory by default. Override save_entry() for persistent storage.
    """
    
    def __init__(
        self,
        trail_id: str,
        enable_integrity_checks: bool = True,
    ):
        """
        Initialize audit trail.
        
        Args:
            trail_id: Unique identifier for this trail
            enable_integrity_checks: Whether to verify hash chain on queries
        """
        self.trail_id = trail_id
        self.enable_integrity_checks = enable_integrity_checks
        
        # Entry storage (append-only)
        self.entries: List[AuditEntry] = []
        
        # Index for fast queries
        self._event_type_index: Dict[EventType, List[int]] = {}
        self._component_index: Dict[str, List[int]] = {}
        self._workflow_index: Dict[str, List[int]] = {}
        
        # Statistics
        self.stats = {
            "total_entries": 0,
            "errors_logged": 0,
            "human_decisions": 0,
        }
        
        # Log trail creation
        self._log_system_event("Audit trail initialized")
        
        logger.info(f"📝 Audit Trail initialized (id={trail_id})")
    
    def _log_system_event(self, description: str):
        """Log internal system event."""
        entry = AuditEntry(
            entry_id=f"sys_{uuid.uuid4().hex[:12]}",
            timestamp=datetime.now(),
            event_type=EventType.SYSTEM_STARTED,
            severity=EventSeverity.INFO,
            component_id="audit_trail",
            workflow_id=None,
            user_id=None,
            description=description,
            metadata={"trail_id": self.trail_id},
            previous_hash=self.entries[-1].entry_hash if self.entries else None,
        )
        self.entries.append(entry)
        self._update_indices(entry, len(self.entries) - 1)
    
    # ========================================================================
    # LOGGING
    # ========================================================================
    
    def log_event(
        self,
        event_type: EventType,
        description: str,
        component_id: Optional[str] = None,
        workflow_id: Optional[str] = None,
        user_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        severity: Optional[EventSeverity] = None,
    ) -> str:
        """
        Log audit event.
        
        Args:
            event_type: Type of event
            description: Human-readable description
            component_id: Optional component identifier
            workflow_id: Optional workflow identifier
            user_id: Optional user identifier
            metadata: Optional additional metadata
            severity: Optional severity (auto-inferred if not provided)
        
        Returns:
            entry_id: ID of created audit entry
        """
        # Auto-infer severity
        if severity is None:
            severity = self._infer_severity(event_type)
        
        # Create entry
        entry = AuditEntry(
            entry_id=f"aud_{uuid.uuid4().hex[:12]}",
            timestamp=datetime.now(),
            event_type=event_type,
            severity=severity,
            component_id=component_id,
            workflow_id=workflow_id,
            user_id=user_id,
            description=description,
            metadata=metadata or {},
            previous_hash=self.entries[-1].entry_hash if self.entries else None,
        )
        
        # Append to trail (immutable)
        self.entries.append(entry)
        entry_index = len(self.entries) - 1
        
        # Update indices
        self._update_indices(entry, entry_index)
        
        # Update statistics
        self.stats["total_entries"] += 1
        if event_type == EventType.ERROR_OCCURRED:
            self.stats["errors_logged"] += 1
        elif event_type == EventType.HUMAN_DECISION:
            self.stats["human_decisions"] += 1
        
        # Persist entry (override for external storage)
        self.save_entry(entry)
        
        logger.debug(
            f"Audit event logged: {event_type.value} "
            f"(workflow={workflow_id}, component={component_id})"
        )
        
        return entry.entry_id
    
    def _infer_severity(self, event_type: EventType) -> EventSeverity:
        """Infer severity from event type."""
        error_events = {
            EventType.ERROR_OCCURRED,
            EventType.POLICY_VIOLATION,
            EventType.SLA_VIOLATION,
            EventType.WORKFLOW_FAILED,
        }
        
        warning_events = {
            EventType.ESCALATION_TRIGGERED,
            EventType.HUMAN_OVERRIDE,
            EventType.WORKFLOW_REJECTED,
        }
        
        if event_type in error_events:
            return EventSeverity.ERROR
        elif event_type in warning_events:
            return EventSeverity.WARNING
        else:
            return EventSeverity.INFO
    
    def _update_indices(self, entry: AuditEntry, index: int):
        """Update query indices for fast lookups."""
        # Event type index
        if entry.event_type not in self._event_type_index:
            self._event_type_index[entry.event_type] = []
        self._event_type_index[entry.event_type].append(index)
        
        # Component index
        if entry.component_id:
            if entry.component_id not in self._component_index:
                self._component_index[entry.component_id] = []
            self._component_index[entry.component_id].append(index)
        
        # Workflow index
        if entry.workflow_id:
            if entry.workflow_id not in self._workflow_index:
                self._workflow_index[entry.workflow_id] = []
            self._workflow_index[entry.workflow_id].append(index)
    
    def save_entry(self, entry: AuditEntry):
        """
        Persist entry to storage.
        
        Override this method to implement external storage (database, file, etc.).
        Default implementation is no-op (in-memory only).
        """
        pass
    
    # ========================================================================
    # QUERIES
    # ========================================================================
    
    def get_events(
        self,
        event_type: Optional[EventType] = None,
        component_id: Optional[str] = None,
        workflow_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: Optional[int] = None,
    ) -> List[AuditEntry]:
        """
        Query audit events.
        
        Args:
            event_type: Filter by event type
            component_id: Filter by component
            workflow_id: Filter by workflow
            start_time: Filter by start time
            end_time: Filter by end time
            limit: Maximum number of results
        
        Returns:
            entries: Matching audit entries
        """
        # Start with all entries or use indices
        if event_type:
            indices = self._event_type_index.get(event_type, [])
            entries = [self.entries[i] for i in indices]
        elif component_id:
            indices = self._component_index.get(component_id, [])
            entries = [self.entries[i] for i in indices]
        elif workflow_id:
            indices = self._workflow_index.get(workflow_id, [])
            entries = [self.entries[i] for i in indices]
        else:
            entries = list(self.entries)
        
        # Apply filters
        if component_id and not component_id:
            entries = [e for e in entries if e.component_id == component_id]
        
        if workflow_id and not workflow_id:
            entries = [e for e in entries if e.workflow_id == workflow_id]
        
        if start_time:
            entries = [e for e in entries if e.timestamp >= start_time]
        
        if end_time:
            entries = [e for e in entries if e.timestamp <= end_time]
        
        # Sort by timestamp (most recent first)
        entries.sort(key=lambda e: e.timestamp, reverse=True)
        
        # Apply limit
        if limit:
            entries = entries[:limit]
        
        return entries
    
    def get_workflow_timeline(self, workflow_id: str) -> List[AuditEntry]:
        """Get complete timeline for workflow."""
        return self.get_events(workflow_id=workflow_id)
    
    def get_recent_errors(self, limit: int = 10) -> List[AuditEntry]:
        """Get recent error events."""
        return self.get_events(event_type=EventType.ERROR_OCCURRED, limit=limit)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get audit trail statistics."""
        return {
            **self.stats,
            "trail_id": self.trail_id,
            "total_entries": len(self.entries),
        }
    
    # ========================================================================
    # INTEGRITY VERIFICATION
    # ========================================================================
    
    def verify_integrity(self) -> tuple[bool, Optional[str]]:
        """
        Verify audit trail integrity.
        
        Checks:
            1. Each entry's hash is valid
            2. Hash chain is unbroken
        
        Returns:
            (is_valid, error_message): Verification result
        """
        if not self.entries:
            return (True, None)
        
        # Verify first entry has no previous hash
        if self.entries[0].previous_hash is not None:
            return (False, "First entry has previous_hash")
        
        # Verify each entry
        for i, entry in enumerate(self.entries):
            # Verify entry hash
            if not entry.verify_hash():
                return (False, f"Entry {i} hash mismatch")
            
            # Verify chain
            if i > 0:
                expected_prev_hash = self.entries[i - 1].entry_hash
                if entry.previous_hash != expected_prev_hash:
                    return (False, f"Entry {i} chain broken")
        
        return (True, None)
    
    def export_to_dict(self) -> Dict[str, Any]:
        """Export audit trail to dictionary."""
        return {
            "trail_id": self.trail_id,
            "entries": [e.to_dict() for e in self.entries],
            "stats": self.get_statistics(),
        }


__all__ = [
    "AuditTrail",
    "AuditEntry",
    "AuditEvent",
    "EventType",
    "EventSeverity",
]
