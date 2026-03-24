"""
Immutable Audit Trail for Resolution Decisions

This module implements an append-only, hash-linked audit trail for
resolution decisions, providing legal defensibility and replay protection.

ARCHITECTURE PRINCIPLE:
The audit trail is a BLOCKCHAIN-LIKE STRUCTURE where:
- Each entry is cryptographically linked to the previous entry
- No entry can be modified after creation
- Replay attacks are detectable
- Complete decision history is preserved

CORE INVARIANTS:
1. Audit trail is append-only (no deletions, no modifications)
2. Each entry is hash-linked to previous entry
3. All rejected strategies are preserved
4. Trail is deterministic (same inputs = same hashes)
5. Trail is human-reviewable AND machine-verifiable

USE CASES:
- Legal review of AI decisions
- Regulatory compliance audits
- Replay attack detection
- Root cause analysis
- System debugging

THREAT MODEL:
- Replay attacks (same input, altered outcome)
- History tampering (modifying past decisions)
- Decision laundering (hiding rejected strategies)
- Outcome manipulation (claiming different result)

Author: ITT++ Deterministic Decision Engine
Version: 1.0.0
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Set
from datetime import datetime
import hashlib
import json


# ============================================================================
# AUDIT ENTRY STRUCTURES
# ============================================================================

@dataclass(frozen=True)
class AuditEntry:
    """
    A single entry in the audit trail.
    
    DESIGN PRINCIPLE:
    Entry is IMMUTABLE and COMPLETE - contains everything needed
    to understand this decision in isolation.
    
    Each entry is cryptographically linked to the previous entry,
    creating a tamper-evident chain.
    """
    
    # Identity & Chaining
    entry_id: str  # Unique ID for this entry
    previous_entry_hash: str  # Hash of previous entry (or "genesis")
    entry_timestamp: datetime
    
    # Resolution Decision
    resolution_id: str
    selected_strategy: str
    execution_authorized: bool
    
    # Outcomes
    winning_entity_ids: List[str]
    losing_entity_ids: List[str]
    
    # Strategy Evaluation Trail
    evaluated_strategies: List[Dict[str, Any]]  # All evaluated strategies with rejection reasons
    
    # Context
    conflict_ids: List[str]
    applied_constraints: List[Dict[str, str]]
    
    # Uncertainty & Confidence
    overall_confidence: float
    uncertainty_acceptable: bool
    
    # Provenance
    engine_version: str
    reproducibility_hash: str  # Hash of the actual decision
    
    # Audit Metadata
    audit_reason: Optional[str] = None  # Why this decision was made
    audit_notes: Optional[str] = None  # Additional context
    
    # Entry Hash (computed)
    entry_hash: str = field(init=False)
    
    def __post_init__(self):
        """Compute entry hash on creation."""
        object.__setattr__(self, 'entry_hash', self._compute_entry_hash())
    
    def _compute_entry_hash(self) -> str:
        """
        Compute cryptographic hash of this entry.
        
        DESIGN PRINCIPLE:
        Hash includes:
        - All decision data
        - Previous entry hash (for chaining)
        - Timestamp (for ordering)
        
        This makes the entry tamper-evident.
        """
        hash_input = {
            'entry_id': self.entry_id,
            'previous_hash': self.previous_entry_hash,
            'timestamp': self.entry_timestamp.isoformat(),
            'resolution_id': self.resolution_id,
            'selected_strategy': self.selected_strategy,
            'execution_authorized': self.execution_authorized,
            'winning_entities': sorted(self.winning_entity_ids),
            'losing_entities': sorted(self.losing_entity_ids),
            'evaluated_strategies': self.evaluated_strategies,
            'conflict_ids': sorted(self.conflict_ids),
            'confidence': self.overall_confidence,
            'reproducibility_hash': self.reproducibility_hash,
            'engine_version': self.engine_version,
        }
        
        hash_json = json.dumps(hash_input, sort_keys=True)
        return hashlib.sha256(hash_json.encode()).hexdigest()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'entry_id': self.entry_id,
            'previous_entry_hash': self.previous_entry_hash,
            'entry_timestamp': self.entry_timestamp.isoformat(),
            'entry_hash': self.entry_hash,
            'resolution_id': self.resolution_id,
            'selected_strategy': self.selected_strategy,
            'execution_authorized': self.execution_authorized,
            'winning_entity_ids': self.winning_entity_ids,
            'losing_entity_ids': self.losing_entity_ids,
            'evaluated_strategies': self.evaluated_strategies,
            'conflict_ids': self.conflict_ids,
            'applied_constraints': self.applied_constraints,
            'overall_confidence': self.overall_confidence,
            'uncertainty_acceptable': self.uncertainty_acceptable,
            'engine_version': self.engine_version,
            'reproducibility_hash': self.reproducibility_hash,
            'audit_reason': self.audit_reason,
            'audit_notes': self.audit_notes,
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'AuditEntry':
        """Reconstruct entry from dictionary."""
        return AuditEntry(
            entry_id=data['entry_id'],
            previous_entry_hash=data['previous_entry_hash'],
            entry_timestamp=datetime.fromisoformat(data['entry_timestamp']),
            resolution_id=data['resolution_id'],
            selected_strategy=data['selected_strategy'],
            execution_authorized=data['execution_authorized'],
            winning_entity_ids=data['winning_entity_ids'],
            losing_entity_ids=data['losing_entity_ids'],
            evaluated_strategies=data['evaluated_strategies'],
            conflict_ids=data['conflict_ids'],
            applied_constraints=data['applied_constraints'],
            overall_confidence=data['overall_confidence'],
            uncertainty_acceptable=data['uncertainty_acceptable'],
            engine_version=data['engine_version'],
            reproducibility_hash=data['reproducibility_hash'],
            audit_reason=data.get('audit_reason'),
            audit_notes=data.get('audit_notes'),
        )


@dataclass(frozen=True)
class AuditTrailMetadata:
    """
    Metadata about the audit trail as a whole.
    
    DESIGN PRINCIPLE:
    Trail metadata enables validation and replay detection.
    """
    
    trail_id: str  # Unique identifier for this trail
    creation_timestamp: datetime
    entry_count: int
    genesis_hash: str  # Hash of first entry
    latest_hash: str  # Hash of latest entry
    
    # Statistics
    total_resolutions: int
    authorized_executions: int
    rejected_executions: int
    
    # Integrity
    chain_verified: bool  # Whether hash chain is valid
    last_verification_timestamp: Optional[datetime] = None


# ============================================================================
# AUDIT TRAIL IMPLEMENTATION
# ============================================================================

class AuditTrail:
    """
    Append-only, hash-linked audit trail for resolution decisions.
    
    DESIGN PRINCIPLE:
    This is a BLOCKCHAIN-LIKE structure where:
    - Entries are append-only
    - Each entry links to previous entry via hash
    - Tampering is detectable
    - Complete history is preserved
    
    GUARANTEES:
    - No entry can be modified after creation
    - No entry can be deleted
    - Chain integrity is verifiable
    - Replay attacks are detectable
    """
    
    def __init__(self, trail_id: str = "default"):
        """
        Initialize new audit trail.
        
        Args:
            trail_id: Unique identifier for this trail
        """
        self.trail_id = trail_id
        self.creation_timestamp = datetime.utcnow()
        self._entries: List[AuditEntry] = []
        self._resolution_ids: Set[str] = set()  # For replay detection
        self._genesis_hash = "genesis"
    
    @property
    def entries(self) -> List[AuditEntry]:
        """Get all entries (read-only)."""
        return list(self._entries)  # Return copy to prevent modification
    
    @property
    def latest_entry(self) -> Optional[AuditEntry]:
        """Get most recent entry."""
        return self._entries[-1] if self._entries else None
    
    @property
    def latest_hash(self) -> str:
        """Get hash of latest entry."""
        return self.latest_entry.entry_hash if self.latest_entry else self._genesis_hash
    
    def append(
        self,
        resolution_decision: Any,  # ResolutionDecision from resolution_models
        audit_reason: Optional[str] = None,
        audit_notes: Optional[str] = None
    ) -> AuditEntry:
        """
        Append new entry to audit trail.
        
        DESIGN PRINCIPLE:
        This is the ONLY way to add entries.
        No other method modifies the trail.
        
        Args:
            resolution_decision: Complete ResolutionDecision
            audit_reason: Optional reason for this decision
            audit_notes: Optional additional context
        
        Returns:
            Created AuditEntry
        
        Raises:
            ValueError: If resolution_id already exists (replay detection)
        """
        # Replay detection
        if resolution_decision.resolution_id in self._resolution_ids:
            raise ValueError(
                f"Resolution ID already exists in audit trail: {resolution_decision.resolution_id}. "
                f"This may indicate a replay attack or duplicate resolution attempt."
            )
        
        # Build evaluated strategies summary
        evaluated_strategies_data = [
            {
                'strategy': eval.strategy.value,
                'applicable': eval.is_applicable,
                'rejected': eval.rejection_reason.value if eval.rejection_reason else None,
                'confidence': eval.confidence_score,
            }
            for eval in resolution_decision.evaluated_strategies
        ]
        
        # Build applied constraints summary
        constraints_data = [
            {
                'type': c.constraint_type,
                'source': c.constraint_source,
                'description': c.constraint_description,
            }
            for c in resolution_decision.applied_constraints
        ]
        
        # Create entry
        entry = AuditEntry(
            entry_id=f"entry_{len(self._entries) + 1:06d}",
            previous_entry_hash=self.latest_hash,
            entry_timestamp=datetime.utcnow(),
            resolution_id=resolution_decision.resolution_id,
            selected_strategy=resolution_decision.selected_strategy.value,
            execution_authorized=resolution_decision.execution_authorized,
            winning_entity_ids=[e.entity_id for e in resolution_decision.outcome.winning_entities],
            losing_entity_ids=[e.entity_id for e in resolution_decision.outcome.losing_entities],
            evaluated_strategies=evaluated_strategies_data,
            conflict_ids=resolution_decision.conflict_ids,
            applied_constraints=constraints_data,
            overall_confidence=resolution_decision.uncertainty_summary.overall_confidence,
            uncertainty_acceptable=resolution_decision.uncertainty_summary.uncertainty_acceptable,
            engine_version=resolution_decision.engine_version,
            reproducibility_hash=resolution_decision.reproducibility_hash,
            audit_reason=audit_reason,
            audit_notes=audit_notes,
        )
        
        # Append entry
        self._entries.append(entry)
        self._resolution_ids.add(resolution_decision.resolution_id)
        
        return entry
    
    def verify_chain_integrity(self) -> bool:
        """
        Verify that the hash chain is intact.
        
        DESIGN PRINCIPLE:
        This detects any tampering with the audit trail.
        
        Returns:
            True if chain is valid, False if tampering detected
        """
        if not self._entries:
            return True  # Empty chain is valid
        
        # Check genesis entry
        if self._entries[0].previous_entry_hash != self._genesis_hash:
            return False
        
        # Check each entry links to previous
        for i in range(1, len(self._entries)):
            current_entry = self._entries[i]
            previous_entry = self._entries[i - 1]
            
            if current_entry.previous_entry_hash != previous_entry.entry_hash:
                return False
        
        return True
    
    def get_metadata(self) -> AuditTrailMetadata:
        """Get metadata about this audit trail."""
        authorized_count = sum(
            1 for e in self._entries if e.execution_authorized
        )
        rejected_count = len(self._entries) - authorized_count
        
        return AuditTrailMetadata(
            trail_id=self.trail_id,
            creation_timestamp=self.creation_timestamp,
            entry_count=len(self._entries),
            genesis_hash=self._genesis_hash,
            latest_hash=self.latest_hash,
            total_resolutions=len(self._entries),
            authorized_executions=authorized_count,
            rejected_executions=rejected_count,
            chain_verified=self.verify_chain_integrity(),
            last_verification_timestamp=datetime.utcnow(),
        )
    
    def get_entry_by_resolution_id(
        self,
        resolution_id: str
    ) -> Optional[AuditEntry]:
        """
        Look up entry by resolution ID.
        
        Args:
            resolution_id: Resolution ID to find
        
        Returns:
            AuditEntry if found, None otherwise
        """
        for entry in self._entries:
            if entry.resolution_id == resolution_id:
                return entry
        return None
    
    def get_entries_by_conflict_id(
        self,
        conflict_id: str
    ) -> List[AuditEntry]:
        """
        Find all entries that involved a specific conflict.
        
        Args:
            conflict_id: Conflict ID to search for
        
        Returns:
            List of matching entries
        """
        return [
            entry for entry in self._entries
            if conflict_id in entry.conflict_ids
        ]
    
    def get_entries_by_entity(
        self,
        entity_id: str
    ) -> List[AuditEntry]:
        """
        Find all entries where an entity was involved.
        
        Args:
            entity_id: Entity ID to search for
        
        Returns:
            List of matching entries
        """
        return [
            entry for entry in self._entries
            if entity_id in entry.winning_entity_ids or entity_id in entry.losing_entity_ids
        ]
    
    def get_entries_by_strategy(
        self,
        strategy: str
    ) -> List[AuditEntry]:
        """
        Find all entries that used a specific strategy.
        
        Args:
            strategy: Strategy name to search for
        
        Returns:
            List of matching entries
        """
        return [
            entry for entry in self._entries
            if entry.selected_strategy == strategy
        ]
    
    def export_to_json(self) -> str:
        """
        Export entire audit trail to JSON.
        
        DESIGN PRINCIPLE:
        Export is COMPLETE - includes all entries and metadata.
        Can be used for archival or transfer.
        
        Returns:
            JSON string
        """
        metadata = self.get_metadata()
        
        export_data = {
            'metadata': {
                'trail_id': metadata.trail_id,
                'creation_timestamp': metadata.creation_timestamp.isoformat(),
                'entry_count': metadata.entry_count,
                'genesis_hash': metadata.genesis_hash,
                'latest_hash': metadata.latest_hash,
                'total_resolutions': metadata.total_resolutions,
                'authorized_executions': metadata.authorized_executions,
                'rejected_executions': metadata.rejected_executions,
                'chain_verified': metadata.chain_verified,
            },
            'entries': [entry.to_dict() for entry in self._entries],
        }
        
        return json.dumps(export_data, indent=2)
    
    @staticmethod
    def import_from_json(json_str: str) -> 'AuditTrail':
        """
        Import audit trail from JSON.
        
        DESIGN PRINCIPLE:
        Import reconstructs complete trail with verification.
        
        Args:
            json_str: JSON string from export_to_json()
        
        Returns:
            Reconstructed AuditTrail
        
        Raises:
            ValueError: If chain integrity verification fails
        """
        data = json.loads(json_str)
        
        # Create trail
        trail = AuditTrail(trail_id=data['metadata']['trail_id'])
        trail.creation_timestamp = datetime.fromisoformat(
            data['metadata']['creation_timestamp']
        )
        
        # Reconstruct entries
        for entry_data in data['entries']:
            entry = AuditEntry.from_dict(entry_data)
            trail._entries.append(entry)
            trail._resolution_ids.add(entry.resolution_id)
        
        # Verify integrity
        if not trail.verify_chain_integrity():
            raise ValueError(
                "Imported audit trail failed integrity verification. "
                "Chain may have been tampered with."
            )
        
        return trail


# ============================================================================
# AUDIT TRAIL VALIDATOR
# ============================================================================

class AuditTrailValidator:
    """
    Validates audit trail integrity and detects anomalies.
    
    DESIGN PRINCIPLE:
    Validator is STATELESS - operates on complete trail.
    """
    
    @staticmethod
    def validate_trail(trail: AuditTrail) -> Dict[str, Any]:
        """
        Perform comprehensive validation of audit trail.
        
        Returns:
            Validation report with findings
        """
        findings = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'statistics': {},
        }
        
        # Check chain integrity
        if not trail.verify_chain_integrity():
            findings['valid'] = False
            findings['errors'].append("Hash chain integrity violated")
        
        # Check for duplicate resolution IDs
        resolution_ids = [e.resolution_id for e in trail.entries]
        if len(resolution_ids) != len(set(resolution_ids)):
            findings['valid'] = False
            findings['errors'].append("Duplicate resolution IDs found")
        
        # Check timestamp ordering
        timestamps = [e.entry_timestamp for e in trail.entries]
        if timestamps != sorted(timestamps):
            findings['warnings'].append("Entry timestamps not monotonically increasing")
        
        # Collect statistics
        findings['statistics'] = {
            'total_entries': len(trail.entries),
            'authorized_executions': sum(1 for e in trail.entries if e.execution_authorized),
            'rejected_executions': sum(1 for e in trail.entries if not e.execution_authorized),
            'unique_conflicts': len(set(
                cid for e in trail.entries for cid in e.conflict_ids
            )),
            'strategies_used': list(set(e.selected_strategy for e in trail.entries)),
        }
        
        return findings
    
    @staticmethod
    def detect_replay_attempts(trail: AuditTrail) -> List[Dict[str, Any]]:
        """
        Detect potential replay attacks.
        
        DESIGN PRINCIPLE:
        Replay attack = same conflict IDs but different outcome.
        
        Returns:
            List of suspected replay attempts
        """
        # Group entries by conflict set
        conflict_groups: Dict[str, List[AuditEntry]] = {}
        
        for entry in trail.entries:
            conflict_key = ','.join(sorted(entry.conflict_ids))
            if conflict_key not in conflict_groups:
                conflict_groups[conflict_key] = []
            conflict_groups[conflict_key].append(entry)
        
        # Find groups with inconsistent outcomes
        replay_suspects = []
        
        for conflict_key, entries in conflict_groups.items():
            if len(entries) <= 1:
                continue
            
            # Check if outcomes differ
            strategies = set(e.selected_strategy for e in entries)
            if len(strategies) > 1:
                replay_suspects.append({
                    'conflict_ids': conflict_key.split(','),
                    'entry_count': len(entries),
                    'different_strategies': list(strategies),
                    'entry_ids': [e.entry_id for e in entries],
                    'suspicion_level': 'high' if len(strategies) > 2 else 'medium',
                })
        
        return replay_suspects
    
    @staticmethod
    def check_decision_consistency(trail: AuditTrail) -> List[Dict[str, Any]]:
        """
        Check for inconsistent decisions.
        
        DESIGN PRINCIPLE:
        Inconsistency = similar contexts but different strategies.
        
        Returns:
            List of potentially inconsistent decisions
        """
        inconsistencies = []
        
        # Simple check: same strategy should have consistent authorization
        strategy_authorizations: Dict[str, List[bool]] = {}
        
        for entry in trail.entries:
            strategy = entry.selected_strategy
            if strategy not in strategy_authorizations:
                strategy_authorizations[strategy] = []
            strategy_authorizations[strategy].append(entry.execution_authorized)
        
        # Find strategies with mixed authorization
        for strategy, authorizations in strategy_authorizations.items():
            if len(set(authorizations)) > 1:
                auth_rate = sum(authorizations) / len(authorizations)
                inconsistencies.append({
                    'strategy': strategy,
                    'total_uses': len(authorizations),
                    'authorization_rate': auth_rate,
                    'issue': f"Strategy authorized {auth_rate:.1%} of the time",
                })
        
        return inconsistencies


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def create_audit_entry(
    resolution_decision: Any,
    previous_hash: str = "genesis",
    audit_reason: Optional[str] = None
) -> AuditEntry:
    """
    Create standalone audit entry from resolution decision.
    
    Args:
        resolution_decision: ResolutionDecision to audit
        previous_hash: Hash of previous entry (or "genesis")
        audit_reason: Optional reason for this decision
    
    Returns:
        AuditEntry
    """
    evaluated_strategies_data = [
        {
            'strategy': eval.strategy.value,
            'applicable': eval.is_applicable,
            'rejected': eval.rejection_reason.value if eval.rejection_reason else None,
            'confidence': eval.confidence_score,
        }
        for eval in resolution_decision.evaluated_strategies
    ]
    
    constraints_data = [
        {
            'type': c.constraint_type,
            'source': c.constraint_source,
            'description': c.constraint_description,
        }
        for c in resolution_decision.applied_constraints
    ]
    
    return AuditEntry(
        entry_id=f"standalone_{resolution_decision.resolution_id}",
        previous_entry_hash=previous_hash,
        entry_timestamp=datetime.utcnow(),
        resolution_id=resolution_decision.resolution_id,
        selected_strategy=resolution_decision.selected_strategy.value,
        execution_authorized=resolution_decision.execution_authorized,
        winning_entity_ids=[e.entity_id for e in resolution_decision.outcome.winning_entities],
        losing_entity_ids=[e.entity_id for e in resolution_decision.outcome.losing_entities],
        evaluated_strategies=evaluated_strategies_data,
        conflict_ids=resolution_decision.conflict_ids,
        applied_constraints=constraints_data,
        overall_confidence=resolution_decision.uncertainty_summary.overall_confidence,
        uncertainty_acceptable=resolution_decision.uncertainty_summary.uncertainty_acceptable,
        engine_version=resolution_decision.engine_version,
        reproducibility_hash=resolution_decision.reproducibility_hash,
        audit_reason=audit_reason,
    )


def verify_audit_chain(entries: List[AuditEntry]) -> bool:
    """
    Verify hash chain for a list of entries.
    
    Args:
        entries: List of audit entries in order
    
    Returns:
        True if chain is valid, False otherwise
    """
    if not entries:
        return True
    
    for i in range(1, len(entries)):
        if entries[i].previous_entry_hash != entries[i - 1].entry_hash:
            return False
    
    return True
