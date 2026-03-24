"""
HITL Control Plane - Audit & Compliance Subsystem
==================================================

Litigation-ready audit architecture.

DESIGN PRINCIPLES:
- Immutable by construction
- Cryptographically verifiable
- Legally defensible
- GDPR compliant
- SOC2/HIPAA ready

NO DELETIONS. NO MODIFICATIONS. APPEND-ONLY.
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional, Set, Tuple, Union
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
import csv
import io
from pathlib import Path
import base64
import hmac


# ============================================================================
# ACTOR IDENTITY
# ============================================================================

class ActorType(Enum):
    """Type of actor performing action."""
    HUMAN = "human"
    AGENT = "agent"
    SYSTEM = "system"
    API = "api"
    SCHEDULED_JOB = "scheduled_job"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class ActorIdentity:
    """Immutable actor identity record."""
    
    actor_id: str
    actor_type: ActorType
    
    # Human attributes
    email: Optional[str] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    role: Optional[str] = None
    department: Optional[str] = None
    
    # Agent attributes
    agent_name: Optional[str] = None
    agent_version: Optional[str] = None
    model_id: Optional[str] = None
    
    # System attributes
    system_name: Optional[str] = None
    service_account: Optional[str] = None
    
    # Authentication
    authentication_method: str = "unknown"  # jwt, oauth, api_key, cert
    authentication_timestamp: Optional[datetime] = None
    session_id: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    
    # Authorization
    authorized_actions: Set[str] = field(default_factory=set)
    authorization_level: str = "basic"  # basic, elevated, admin, system
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['actor_type'] = self.actor_type.value
        data['authorized_actions'] = list(self.authorized_actions)
        if self.authentication_timestamp:
            data['authentication_timestamp'] = self.authentication_timestamp.isoformat()
        return data
    
    def compute_actor_hash(self) -> str:
        """Compute hash of actor identity."""
        actor_data = {
            'actor_id': self.actor_id,
            'actor_type': self.actor_type.value,
            'email': self.email,
            'username': self.username,
            'role': self.role,
            'authentication_method': self.authentication_method,
        }
        return hashlib.sha256(
            json.dumps(actor_data, sort_keys=True).encode()
        ).hexdigest()


# ============================================================================
# DECISION DIFFS
# ============================================================================

@dataclass(frozen=True)
class DecisionDiff:
    """Immutable record of decision changes."""
    
    diff_id: str
    workflow_id: str
    
    # Before state
    before_state: str
    before_decision: Any
    before_confidence: Optional[float]
    before_parameters: Dict[str, Any]
    before_timestamp: datetime
    
    # After state
    after_state: str
    after_decision: Any
    after_confidence: Optional[float]
    after_parameters: Dict[str, Any]
    after_timestamp: datetime
    
    # Change metadata
    change_type: str  # "override", "correction", "escalation", "rejection"
    change_reason: str
    changed_by: ActorIdentity
    
    # Diff details
    parameters_added: Dict[str, Any] = field(default_factory=dict)
    parameters_removed: Dict[str, Any] = field(default_factory=dict)
    parameters_modified: Dict[str, Tuple[Any, Any]] = field(default_factory=dict)
    
    def compute_diff_hash(self) -> str:
        """Compute hash of diff."""
        diff_data = {
            'diff_id': self.diff_id,
            'workflow_id': self.workflow_id,
            'before_state': self.before_state,
            'before_decision': json.dumps(self.before_decision, sort_keys=True),
            'after_state': self.after_state,
            'after_decision': json.dumps(self.after_decision, sort_keys=True),
            'change_type': self.change_type,
            'changed_by_hash': self.changed_by.compute_actor_hash(),
        }
        return hashlib.sha256(
            json.dumps(diff_data, sort_keys=True).encode()
        ).hexdigest()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'diff_id': self.diff_id,
            'workflow_id': self.workflow_id,
            'before_state': self.before_state,
            'before_decision': self.before_decision,
            'before_confidence': self.before_confidence,
            'before_parameters': self.before_parameters,
            'before_timestamp': self.before_timestamp.isoformat(),
            'after_state': self.after_state,
            'after_decision': self.after_decision,
            'after_confidence': self.after_confidence,
            'after_parameters': self.after_parameters,
            'after_timestamp': self.after_timestamp.isoformat(),
            'change_type': self.change_type,
            'change_reason': self.change_reason,
            'changed_by': self.changed_by.to_dict(),
            'parameters_added': self.parameters_added,
            'parameters_removed': self.parameters_removed,
            'parameters_modified': {
                k: {'old': v[0], 'new': v[1]} 
                for k, v in self.parameters_modified.items()
            },
            'diff_hash': self.compute_diff_hash(),
        }


# ============================================================================
# AUDIT LOG ENTRY
# ============================================================================

@dataclass(frozen=True)
class AuditLogEntry:
    """Immutable audit log entry with cryptographic verification."""
    
    # Identity
    entry_id: str
    entry_number: int  # Sequential number in log
    
    # Chaining (blockchain-like)
    previous_entry_hash: str
    
    # Event (required, no defaults before these)
    event_type: str
    event_category: str  # "workflow", "review", "override", "policy", "system"
    event_description: str
    
    # Actor
    actor: ActorIdentity
    
    # Timestamp (with defaults after required fields)
    timestamp: datetime = field(default_factory=lambda: datetime.utcnow())
    timestamp_source: str = "system_clock"  # or "ntp_server", "trusted_timestamping_authority"
    
    # Context
    workflow_id: Optional[str] = None
    control_state: Optional[str] = None
    
    # Data
    event_data: Dict[str, Any] = field(default_factory=dict)
    
    # Decision diff (if applicable)
    decision_diff: Optional[DecisionDiff] = None
    
    # Metadata
    severity: str = "info"  # debug, info, warning, error, critical
    tags: Set[str] = field(default_factory=set)
    
    # Compliance
    pii_present: bool = False
    pii_fields: Set[str] = field(default_factory=set)
    retention_category: str = "standard"  # standard, long_term, permanent
    
    # Cryptographic proof
    entry_hash: str = field(init=False)
    
    def __post_init__(self):
        """Compute entry hash on creation."""
        object.__setattr__(self, 'entry_hash', self._compute_entry_hash())
    
    def _compute_entry_hash(self) -> str:
        """Compute cryptographic hash of entry."""
        hash_input = {
            'entry_id': self.entry_id,
            'entry_number': self.entry_number,
            'previous_entry_hash': self.previous_entry_hash,
            'timestamp': self.timestamp.isoformat(),
            'event_type': self.event_type,
            'event_category': self.event_category,
            'event_description': self.event_description,
            'actor_hash': self.actor.compute_actor_hash(),
            'workflow_id': self.workflow_id,
            'control_state': self.control_state,
            'event_data': json.dumps(self.event_data, sort_keys=True),
            'decision_diff_hash': self.decision_diff.compute_diff_hash() if self.decision_diff else None,
        }
        return hashlib.sha256(
            json.dumps(hash_input, sort_keys=True).encode()
        ).hexdigest()
    
    def to_dict(self, include_pii: bool = False) -> Dict[str, Any]:
        """Convert to dictionary with optional PII redaction."""
        data = {
            'entry_id': self.entry_id,
            'entry_number': self.entry_number,
            'previous_entry_hash': self.previous_entry_hash,
            'timestamp': self.timestamp.isoformat(),
            'timestamp_source': self.timestamp_source,
            'event_type': self.event_type,
            'event_category': self.event_category,
            'event_description': self.event_description,
            'actor': self.actor.to_dict(),
            'workflow_id': self.workflow_id,
            'control_state': self.control_state,
            'event_data': self.event_data.copy(),
            'decision_diff': self.decision_diff.to_dict() if self.decision_diff else None,
            'severity': self.severity,
            'tags': list(self.tags),
            'pii_present': self.pii_present,
            'retention_category': self.retention_category,
            'entry_hash': self.entry_hash,
        }
        
        # Redact PII if requested
        if not include_pii and self.pii_present:
            for field in self.pii_fields:
                self._redact_field(data, field)
        
        return data
    
    def _redact_field(self, data: Dict[str, Any], field_path: str):
        """Redact a field in the data dictionary."""
        parts = field_path.split('.')
        current = data
        
        for part in parts[:-1]:
            if part in current and isinstance(current[part], dict):
                current = current[part]
            else:
                return
        
        if parts[-1] in current:
            current[parts[-1]] = "[REDACTED]"
    
    def verify_hash(self) -> bool:
        """Verify entry hash is correct."""
        return self.entry_hash == self._compute_entry_hash()
    
    def verify_chain(self, previous_entry: 'AuditLogEntry') -> bool:
        """Verify chain link to previous entry."""
        return self.previous_entry_hash == previous_entry.entry_hash


# ============================================================================
# IMMUTABLE AUDIT LOG
# ============================================================================

class ImmutableAuditLog:
    """
    Append-only audit log with cryptographic verification.
    
    INVARIANTS:
    - No deletions
    - No modifications
    - Sequential entry numbers
    - Hash chain integrity
    - Timestamp monotonicity
    """
    
    def __init__(self, log_id: str, signing_key: Optional[str] = None):
        """
        Initialize audit log.
        
        Args:
            log_id: Unique log identifier
            signing_key: Optional HMAC signing key for additional security
        """
        self.log_id = log_id
        self.signing_key = signing_key
        
        # Immutable entry list (append-only)
        self._entries: List[AuditLogEntry] = []
        
        # Genesis hash
        self._genesis_hash = self._compute_genesis_hash()
        
        # Quick lookups
        self._entry_by_id: Dict[str, AuditLogEntry] = {}
        self._entries_by_workflow: Dict[str, List[AuditLogEntry]] = {}
        self._entries_by_actor: Dict[str, List[AuditLogEntry]] = {}
        
        # Statistics
        self.stats = {
            'total_entries': 0,
            'entries_with_pii': 0,
            'human_actions': 0,
            'agent_actions': 0,
            'system_actions': 0,
            'overrides_recorded': 0,
            'policy_violations': 0,
        }
        
        # Compliance tracking
        self._redacted_entries: Set[str] = set()  # Entry IDs with redacted PII
        self._erasure_requests: List[Dict[str, Any]] = []  # GDPR erasure log
    
    def _compute_genesis_hash(self) -> str:
        """Compute genesis hash for log chain."""
        genesis_data = {
            'log_id': self.log_id,
            'log_type': 'hitl_control_plane_audit',
            'version': '1.0.0',
        }
        return hashlib.sha256(
            json.dumps(genesis_data, sort_keys=True).encode()
        ).hexdigest()
    
    def append(
        self,
        event_type: str,
        event_category: str,
        event_description: str,
        actor: ActorIdentity,
        workflow_id: Optional[str] = None,
        control_state: Optional[str] = None,
        event_data: Optional[Dict[str, Any]] = None,
        decision_diff: Optional[DecisionDiff] = None,
        severity: str = "info",
        tags: Optional[Set[str]] = None,
        pii_present: bool = False,
        pii_fields: Optional[Set[str]] = None,
    ) -> AuditLogEntry:
        """
        Append entry to audit log.
        
        This is the ONLY way to add entries. No other modification methods exist.
        """
        
        # Generate entry ID
        entry_id = f"{self.log_id}_{len(self._entries):08d}"
        entry_number = len(self._entries)
        
        # Get previous hash
        if self._entries:
            previous_hash = self._entries[-1].entry_hash
        else:
            previous_hash = self._genesis_hash
        
        # Create entry
        entry = AuditLogEntry(
            entry_id=entry_id,
            entry_number=entry_number,
            previous_entry_hash=previous_hash,
            timestamp=datetime.now(timezone.utc),
            event_type=event_type,
            event_category=event_category,
            event_description=event_description,
            actor=actor,
            workflow_id=workflow_id,
            control_state=control_state,
            event_data=event_data or {},
            decision_diff=decision_diff,
            severity=severity,
            tags=tags or set(),
            pii_present=pii_present,
            pii_fields=pii_fields or set(),
        )
        
        # Append (immutable operation)
        self._entries.append(entry)
        
        # Update indexes
        self._entry_by_id[entry_id] = entry
        
        if workflow_id:
            if workflow_id not in self._entries_by_workflow:
                self._entries_by_workflow[workflow_id] = []
            self._entries_by_workflow[workflow_id].append(entry)
        
        actor_key = f"{actor.actor_type.value}:{actor.actor_id}"
        if actor_key not in self._entries_by_actor:
            self._entries_by_actor[actor_key] = []
        self._entries_by_actor[actor_key].append(entry)
        
        # Update statistics
        self.stats['total_entries'] += 1
        if pii_present:
            self.stats['entries_with_pii'] += 1
        if actor.actor_type == ActorType.HUMAN:
            self.stats['human_actions'] += 1
        elif actor.actor_type == ActorType.AGENT:
            self.stats['agent_actions'] += 1
        elif actor.actor_type == ActorType.SYSTEM:
            self.stats['system_actions'] += 1
        
        if event_type == "manual_override":
            self.stats['overrides_recorded'] += 1
        if event_type == "policy_violation":
            self.stats['policy_violations'] += 1
        
        return entry
    
    def get_entry(self, entry_id: str) -> Optional[AuditLogEntry]:
        """Retrieve entry by ID."""
        return self._entry_by_id.get(entry_id)
    
    def get_entries_by_workflow(self, workflow_id: str) -> List[AuditLogEntry]:
        """Get all entries for a workflow."""
        return self._entries_by_workflow.get(workflow_id, [])
    
    def get_entries_by_actor(
        self, 
        actor_id: str, 
        actor_type: Optional[ActorType] = None
    ) -> List[AuditLogEntry]:
        """Get all entries for an actor."""
        if actor_type:
            actor_key = f"{actor_type.value}:{actor_id}"
            return self._entries_by_actor.get(actor_key, [])
        else:
            # Search all actor types
            entries = []
            for atype in ActorType:
                actor_key = f"{atype.value}:{actor_id}"
                entries.extend(self._entries_by_actor.get(actor_key, []))
            return entries
    
    def get_entries_by_time_range(
        self,
        start_time: datetime,
        end_time: datetime
    ) -> List[AuditLogEntry]:
        """Get entries within time range."""
        return [
            entry for entry in self._entries
            if start_time <= entry.timestamp <= end_time
        ]
    
    def verify_integrity(self) -> Tuple[bool, List[str]]:
        """
        Verify complete audit log integrity.
        
        Returns:
            (is_valid, error_messages)
        """
        errors = []
        
        if not self._entries:
            return True, []
        
        # Verify first entry links to genesis
        first_entry = self._entries[0]
        if first_entry.previous_entry_hash != self._genesis_hash:
            errors.append(
                f"First entry {first_entry.entry_id} does not link to genesis hash"
            )
        
        # Verify hash chain
        for i in range(len(self._entries)):
            entry = self._entries[i]
            
            # Verify entry hash
            if not entry.verify_hash():
                errors.append(f"Entry {entry.entry_id} hash verification failed")
            
            # Verify chain link
            if i > 0:
                prev_entry = self._entries[i - 1]
                if not entry.verify_chain(prev_entry):
                    errors.append(
                        f"Entry {entry.entry_id} chain link to {prev_entry.entry_id} broken"
                    )
            
            # Verify sequential numbering
            if entry.entry_number != i:
                errors.append(
                    f"Entry {entry.entry_id} has incorrect entry_number: "
                    f"{entry.entry_number} (expected {i})"
                )
        
        # Verify timestamp monotonicity
        for i in range(1, len(self._entries)):
            if self._entries[i].timestamp < self._entries[i - 1].timestamp:
                errors.append(
                    f"Timestamp non-monotonic at entry {self._entries[i].entry_id}"
                )
        
        return len(errors) == 0, errors
    
    def compute_log_signature(self) -> str:
        """Compute signature over entire log (if signing key provided)."""
        if not self.signing_key:
            raise ValueError("No signing key configured")
        
        if not self._entries:
            message = self._genesis_hash
        else:
            message = self._entries[-1].entry_hash
        
        signature = hmac.new(
            self.signing_key.encode(),
            message.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return signature
    
    # ========================================================================
    # REDACTION & RIGHT TO ERASURE (GDPR)
    # ========================================================================
    
    def redact_pii(
        self,
        entry_id: str,
        redaction_reason: str,
        redaction_actor: ActorIdentity
    ) -> bool:
        """
        Redact PII from entry (for future exports).
        
        NOTE: This does NOT modify the immutable entry. It marks the entry
        for PII redaction in future exports and creates an audit trail of
        the redaction request.
        """
        entry = self.get_entry(entry_id)
        if not entry:
            return False
        
        if not entry.pii_present:
            return False
        
        # Mark for redaction
        self._redacted_entries.add(entry_id)
        
        # Record redaction in audit log
        self.append(
            event_type="pii_redaction",
            event_category="compliance",
            event_description=f"PII redacted from entry {entry_id}",
            actor=redaction_actor,
            event_data={
                'redacted_entry_id': entry_id,
                'redaction_reason': redaction_reason,
                'pii_fields': list(entry.pii_fields),
            },
            severity="warning",
            tags={'compliance', 'gdpr', 'pii_redaction'},
        )
        
        return True
    
    def request_right_to_erasure(
        self,
        actor_id: str,
        actor_type: ActorType,
        erasure_reason: str,
        erasure_requester: ActorIdentity
    ) -> Dict[str, Any]:
        """
        Handle GDPR right to erasure request.
        
        Creates audit trail of erasure request and marks all relevant
        entries for redaction in future exports.
        
        Returns:
            Erasure report
        """
        # Find all entries for actor
        entries = self.get_entries_by_actor(actor_id, actor_type)
        
        erasure_request = {
            'request_id': f"erasure_{len(self._erasure_requests):08d}",
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'actor_id': actor_id,
            'actor_type': actor_type.value,
            'erasure_reason': erasure_reason,
            'requester': erasure_requester.to_dict(),
            'entries_found': len(entries),
            'entries_with_pii': sum(1 for e in entries if e.pii_present),
        }
        
        # Mark entries for redaction
        redacted_count = 0
        for entry in entries:
            if entry.pii_present:
                self._redacted_entries.add(entry.entry_id)
                redacted_count += 1
        
        erasure_request['entries_redacted'] = redacted_count
        
        # Record erasure request
        self._erasure_requests.append(erasure_request)
        
        # Create audit entry
        self.append(
            event_type="right_to_erasure",
            event_category="compliance",
            event_description=f"Right to erasure requested for {actor_type.value}:{actor_id}",
            actor=erasure_requester,
            event_data=erasure_request,
            severity="warning",
            tags={'compliance', 'gdpr', 'right_to_erasure'},
        )
        
        return erasure_request
    
    # ========================================================================
    # EXPORT FORMATS
    # ========================================================================
    
    def export_json(
        self,
        include_pii: bool = False,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        workflow_id: Optional[str] = None,
    ) -> str:
        """
        Export audit log to JSON format.
        
        Args:
            include_pii: Include PII fields (requires authorization)
            start_time: Filter start time
            end_time: Filter end time
            workflow_id: Filter by workflow
        """
        # Filter entries
        entries = self._filter_entries(start_time, end_time, workflow_id)
        
        # Convert to dict
        entries_data = []
        for entry in entries:
            # Check if redacted
            should_redact = entry.entry_id in self._redacted_entries
            include_pii_for_entry = include_pii and not should_redact
            
            entries_data.append(entry.to_dict(include_pii=include_pii_for_entry))
        
        # Create export
        export_data = {
            'log_id': self.log_id,
            'genesis_hash': self._genesis_hash,
            'export_timestamp': datetime.now(timezone.utc).isoformat(),
            'include_pii': include_pii,
            'filters': {
                'start_time': start_time.isoformat() if start_time else None,
                'end_time': end_time.isoformat() if end_time else None,
                'workflow_id': workflow_id,
            },
            'statistics': self.stats.copy(),
            'entry_count': len(entries_data),
            'entries': entries_data,
        }
        
        # Add integrity proof
        is_valid, errors = self.verify_integrity()
        export_data['integrity_verified'] = is_valid
        export_data['integrity_errors'] = errors
        
        return json.dumps(export_data, indent=2, default=str)
    
    def export_csv(
        self,
        include_pii: bool = False,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        workflow_id: Optional[str] = None,
    ) -> str:
        """Export audit log to CSV format for spreadsheet analysis."""
        entries = self._filter_entries(start_time, end_time, workflow_id)
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow([
            'Entry ID',
            'Entry Number',
            'Timestamp',
            'Event Type',
            'Event Category',
            'Event Description',
            'Actor Type',
            'Actor ID',
            'Actor Email',
            'Actor Role',
            'Workflow ID',
            'Control State',
            'Severity',
            'PII Present',
            'Entry Hash',
        ])
        
        # Rows
        for entry in entries:
            should_redact = entry.entry_id in self._redacted_entries
            
            actor_email = entry.actor.email if (include_pii and not should_redact) else "[REDACTED]"
            
            writer.writerow([
                entry.entry_id,
                entry.entry_number,
                entry.timestamp.isoformat(),
                entry.event_type,
                entry.event_category,
                entry.event_description,
                entry.actor.actor_type.value,
                entry.actor.actor_id,
                actor_email,
                entry.actor.role or '',
                entry.workflow_id or '',
                entry.control_state or '',
                entry.severity,
                'Yes' if entry.pii_present else 'No',
                entry.entry_hash,
            ])
        
        return output.getvalue()
    
    def export_legal_report(
        self,
        workflow_id: str,
        include_pii: bool = True,
    ) -> Dict[str, Any]:
        """
        Export comprehensive legal report for a workflow.
        
        Suitable for litigation discovery or regulatory review.
        """
        entries = self.get_entries_by_workflow(workflow_id)
        
        if not entries:
            return {'error': f'No entries found for workflow {workflow_id}'}
        
        # Collect all actors
        actors = {}
        for entry in entries:
            actor_key = entry.actor.actor_id
            if actor_key not in actors:
                actors[actor_key] = entry.actor.to_dict()
        
        # Collect all decision diffs
        diffs = []
        for entry in entries:
            if entry.decision_diff:
                diffs.append(entry.decision_diff.to_dict())
        
        # Timeline
        timeline = [
            {
                'timestamp': entry.timestamp.isoformat(),
                'event': entry.event_type,
                'description': entry.event_description,
                'actor': f"{entry.actor.actor_type.value}:{entry.actor.actor_id}",
                'state': entry.control_state,
            }
            for entry in entries
        ]
        
        # Integrity verification
        is_valid, errors = self.verify_integrity()
        
        report = {
            'report_type': 'legal_discovery',
            'workflow_id': workflow_id,
            'generated_at': datetime.now(timezone.utc).isoformat(),
            'log_id': self.log_id,
            
            'summary': {
                'total_events': len(entries),
                'human_actions': sum(1 for e in entries if e.actor.actor_type == ActorType.HUMAN),
                'agent_actions': sum(1 for e in entries if e.actor.actor_type == ActorType.AGENT),
                'system_actions': sum(1 for e in entries if e.actor.actor_type == ActorType.SYSTEM),
                'decision_changes': len(diffs),
                'overrides': sum(1 for e in entries if e.event_type == 'manual_override'),
                'policy_violations': sum(1 for e in entries if e.event_type == 'policy_violation'),
            },
            
            'actors': actors,
            'timeline': timeline,
            'decision_changes': diffs,
            
            'full_entries': [
                entry.to_dict(include_pii=include_pii) 
                for entry in entries
            ],
            
            'integrity': {
                'verified': is_valid,
                'errors': errors,
                'first_entry_hash': entries[0].entry_hash if entries else None,
                'last_entry_hash': entries[-1].entry_hash if entries else None,
            },
            
            'compliance': {
                'pii_present_in_log': any(e.pii_present for e in entries),
                'pii_redacted_entries': [
                    e.entry_id for e in entries 
                    if e.entry_id in self._redacted_entries
                ],
            },
        }
        
        return report
    
    def _filter_entries(
        self,
        start_time: Optional[datetime],
        end_time: Optional[datetime],
        workflow_id: Optional[str],
    ) -> List[AuditLogEntry]:
        """Filter entries based on criteria."""
        entries = self._entries
        
        if start_time or end_time:
            entries = [
                e for e in entries
                if (not start_time or e.timestamp >= start_time) and
                   (not end_time or e.timestamp <= end_time)
            ]
        
        if workflow_id:
            entries = [e for e in entries if e.workflow_id == workflow_id]
        
        return entries
    
    # ========================================================================
    # STATISTICS & REPORTING
    # ========================================================================
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get audit log statistics."""
        return {
            **self.stats,
            'log_id': self.log_id,
            'genesis_hash': self._genesis_hash,
            'latest_hash': self._entries[-1].entry_hash if self._entries else self._genesis_hash,
            'redacted_entries': len(self._redacted_entries),
            'erasure_requests': len(self._erasure_requests),
            'unique_workflows': len(self._entries_by_workflow),
            'unique_actors': len(self._entries_by_actor),
        }
    
    def get_actor_summary(self) -> List[Dict[str, Any]]:
        """Get summary of all actors in log."""
        summary = []
        
        for actor_key, entries in self._entries_by_actor.items():
            actor_type_str, actor_id = actor_key.split(':', 1)
            
            summary.append({
                'actor_id': actor_id,
                'actor_type': actor_type_str,
                'total_actions': len(entries),
                'first_action': entries[0].timestamp.isoformat(),
                'last_action': entries[-1].timestamp.isoformat(),
                'event_types': list(set(e.event_type for e in entries)),
            })
        
        return summary


# ============================================================================
# COMPLIANCE UTILITIES
# ============================================================================

def create_actor_from_user(
    user_id: str,
    email: str,
    role: str,
    authentication_method: str = "jwt",
    ip_address: Optional[str] = None,
) -> ActorIdentity:
    """Create ActorIdentity for human user."""
    return ActorIdentity(
        actor_id=user_id,
        actor_type=ActorType.HUMAN,
        email=email,
        role=role,
        authentication_method=authentication_method,
        authentication_timestamp=datetime.now(timezone.utc),
        ip_address=ip_address,
    )


def create_actor_from_agent(
    agent_name: str,
    agent_version: str,
    model_id: Optional[str] = None,
) -> ActorIdentity:
    """Create ActorIdentity for AI agent."""
    return ActorIdentity(
        actor_id=f"agent_{agent_name}_{agent_version}",
        actor_type=ActorType.AGENT,
        agent_name=agent_name,
        agent_version=agent_version,
        model_id=model_id,
        authentication_method="system",
        authentication_timestamp=datetime.now(timezone.utc),
    )


def create_system_actor(system_name: str) -> ActorIdentity:
    """Create ActorIdentity for system action."""
    return ActorIdentity(
        actor_id=f"system_{system_name}",
        actor_type=ActorType.SYSTEM,
        system_name=system_name,
        authentication_method="internal",
        authentication_timestamp=datetime.now(timezone.utc),
    )


def create_decision_diff(
    workflow_id: str,
    before_state: str,
    before_decision: Any,
    before_parameters: Dict[str, Any],
    after_state: str,
    after_decision: Any,
    after_parameters: Dict[str, Any],
    change_type: str,
    change_reason: str,
    changed_by: ActorIdentity,
    before_confidence: Optional[float] = None,
    after_confidence: Optional[float] = None,
) -> DecisionDiff:
    """Create decision diff record."""
    import uuid
    
    # Compute parameter changes
    before_keys = set(before_parameters.keys())
    after_keys = set(after_parameters.keys())
    
    added = {k: after_parameters[k] for k in after_keys - before_keys}
    removed = {k: before_parameters[k] for k in before_keys - after_keys}
    modified = {
        k: (before_parameters[k], after_parameters[k])
        for k in before_keys & after_keys
        if before_parameters[k] != after_parameters[k]
    }
    
    return DecisionDiff(
        diff_id=f"diff_{uuid.uuid4().hex[:12]}",
        workflow_id=workflow_id,
        before_state=before_state,
        before_decision=before_decision,
        before_confidence=before_confidence,
        before_parameters=before_parameters,
        before_timestamp=datetime.now(timezone.utc),
        after_state=after_state,
        after_decision=after_decision,
        after_confidence=after_confidence,
        after_parameters=after_parameters,
        after_timestamp=datetime.now(timezone.utc),
        change_type=change_type,
        change_reason=change_reason,
        changed_by=changed_by,
        parameters_added=added,
        parameters_removed=removed,
        parameters_modified=modified,
    )
