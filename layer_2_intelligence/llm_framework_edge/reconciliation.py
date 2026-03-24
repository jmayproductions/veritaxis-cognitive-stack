"""
Sync Reconciliation
===================

Robust reconciliation logic for edge-cloud synchronization.
Handles version conflicts, memory merges, security validation, and replay safety.

Designed for poor connectivity with:
- Idempotent operations
- Vector clock versioning
- Cryptographic integrity
- Replay attack prevention
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set, Tuple
import hashlib
import hmac
import json
import logging
import secrets
import threading
import uuid

from edge.exceptions import (
    SyncConflictError,
    EdgeRuntimeError,
)

logger = logging.getLogger(__name__)


# =============================================================================
# EXCEPTIONS
# =============================================================================

class SecurityValidationError(EdgeRuntimeError):
    """Security validation failed during sync."""
    pass


class ReplayAttackError(EdgeRuntimeError):
    """Potential replay attack detected."""
    pass


class IntegrityError(EdgeRuntimeError):
    """Data integrity check failed."""
    pass


class VersionConflictError(EdgeRuntimeError):
    """Irreconcilable version conflict."""
    
    def __init__(
        self,
        message: str,
        entity_key: str = "",
        local_clock: Dict[str, int] = None,
        remote_clock: Dict[str, int] = None,
        **kwargs
    ):
        super().__init__(message, **kwargs)
        self.entity_key = entity_key
        self.local_clock = local_clock or {}
        self.remote_clock = remote_clock or {}


# =============================================================================
# VECTOR CLOCK FOR VERSIONING
# =============================================================================

@dataclass
class VectorClock:
    """
    Vector clock for distributed versioning.
    
    Enables partial ordering of events across nodes,
    detecting concurrent modifications and causality.
    """
    
    clock: Dict[str, int] = field(default_factory=dict)
    
    def increment(self, node_id: str) -> "VectorClock":
        """Increment clock for a node."""
        new_clock = dict(self.clock)
        new_clock[node_id] = new_clock.get(node_id, 0) + 1
        return VectorClock(clock=new_clock)
    
    def merge(self, other: "VectorClock") -> "VectorClock":
        """Merge with another clock (take max of each component)."""
        merged = dict(self.clock)
        for node_id, count in other.clock.items():
            merged[node_id] = max(merged.get(node_id, 0), count)
        return VectorClock(clock=merged)
    
    def happens_before(self, other: "VectorClock") -> bool:
        """Check if this clock happens-before another (causality)."""
        if not self.clock:
            return bool(other.clock)
        
        at_least_one_less = False
        for node_id, count in self.clock.items():
            other_count = other.clock.get(node_id, 0)
            if count > other_count:
                return False
            if count < other_count:
                at_least_one_less = True
        
        # Check nodes only in other
        for node_id in other.clock:
            if node_id not in self.clock and other.clock[node_id] > 0:
                at_least_one_less = True
        
        return at_least_one_less
    
    def concurrent_with(self, other: "VectorClock") -> bool:
        """Check if clocks are concurrent (neither happens-before the other)."""
        return not self.happens_before(other) and not other.happens_before(self)
    
    def dominates(self, other: "VectorClock") -> bool:
        """Check if this clock dominates (happens-after) another."""
        return other.happens_before(self)
    
    def to_dict(self) -> Dict[str, int]:
        """Serialize to dictionary."""
        return dict(self.clock)
    
    @classmethod
    def from_dict(cls, data: Dict[str, int]) -> "VectorClock":
        """Deserialize from dictionary."""
        return cls(clock=dict(data))
    
    def __eq__(self, other: "VectorClock") -> bool:
        return self.clock == other.clock
    
    def __repr__(self) -> str:
        return f"VectorClock({self.clock})"


# =============================================================================
# SYNC ENVELOPE - SECURE TRANSPORT
# =============================================================================

@dataclass
class SyncEnvelope:
    """
    Secure envelope for sync payloads.
    
    Provides:
    - Integrity via HMAC
    - Replay protection via nonce and timestamp
    - Version tracking via vector clock
    """
    
    # Identity
    envelope_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    entity_key: str = ""
    
    # Payload
    payload: Dict[str, Any] = field(default_factory=dict)
    operation: str = "update"  # create, update, delete, merge
    
    # Versioning
    vector_clock: VectorClock = field(default_factory=VectorClock)
    sequence_number: int = 0
    
    # Security
    nonce: str = field(default_factory=lambda: secrets.token_hex(16))
    timestamp: datetime = field(default_factory=datetime.utcnow)
    source_node: str = ""
    
    # Integrity
    checksum: str = ""
    signature: str = ""
    
    def compute_checksum(self) -> str:
        """Compute payload checksum."""
        payload_json = json.dumps(self.payload, sort_keys=True, default=str)
        return hashlib.sha256(payload_json.encode()).hexdigest()
    
    def sign(self, secret_key: bytes) -> None:
        """Sign the envelope with HMAC."""
        self.checksum = self.compute_checksum()
        message = f"{self.envelope_id}:{self.entity_key}:{self.nonce}:{self.timestamp.isoformat()}:{self.checksum}"
        self.signature = hmac.new(
            secret_key,
            message.encode(),
            hashlib.sha256
        ).hexdigest()
    
    def verify(self, secret_key: bytes) -> bool:
        """Verify envelope signature."""
        if not self.signature:
            return False
        
        expected_checksum = self.compute_checksum()
        if expected_checksum != self.checksum:
            return False
        
        message = f"{self.envelope_id}:{self.entity_key}:{self.nonce}:{self.timestamp.isoformat()}:{self.checksum}"
        expected_sig = hmac.new(
            secret_key,
            message.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(self.signature, expected_sig)
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "envelope_id": self.envelope_id,
            "entity_key": self.entity_key,
            "payload": self.payload,
            "operation": self.operation,
            "vector_clock": self.vector_clock.to_dict(),
            "sequence_number": self.sequence_number,
            "nonce": self.nonce,
            "timestamp": self.timestamp.isoformat(),
            "source_node": self.source_node,
            "checksum": self.checksum,
            "signature": self.signature,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SyncEnvelope":
        """Deserialize from dictionary."""
        return cls(
            envelope_id=data["envelope_id"],
            entity_key=data["entity_key"],
            payload=data["payload"],
            operation=data.get("operation", "update"),
            vector_clock=VectorClock.from_dict(data.get("vector_clock", {})),
            sequence_number=data.get("sequence_number", 0),
            nonce=data["nonce"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            source_node=data.get("source_node", ""),
            checksum=data.get("checksum", ""),
            signature=data.get("signature", ""),
        )


# =============================================================================
# REPLAY PROTECTION
# =============================================================================

@dataclass
class ReplayProtectorConfig:
    """Configuration for replay protection."""
    
    # Window settings
    max_clock_drift_seconds: int = 300      # 5 minutes
    nonce_ttl_seconds: int = 3600           # 1 hour
    max_nonce_cache_size: int = 100000
    
    # Sequence settings
    allow_sequence_gap: int = 100           # Max gap in sequence numbers
    
    # Cleanup
    cleanup_interval_seconds: int = 300


class ReplayProtector:
    """
    Protects against replay attacks in sync operations.
    
    Features:
    - Nonce tracking (one-time use)
    - Timestamp validation (clock drift tolerance)
    - Sequence number tracking (per-entity)
    - Automatic cleanup of expired entries
    
    Example:
        protector = ReplayProtector()
        
        # Check incoming envelope
        if protector.is_replay(envelope):
            raise ReplayAttackError("Duplicate envelope detected")
        
        # Mark as seen
        protector.mark_seen(envelope)
    """
    
    def __init__(self, config: Optional[ReplayProtectorConfig] = None):
        self.config = config or ReplayProtectorConfig()
        
        # Nonce cache: nonce -> expiry time
        self._seen_nonces: Dict[str, datetime] = {}
        
        # Sequence tracking: entity_key -> last sequence
        self._sequences: Dict[str, int] = {}
        
        # Threading
        self._lock = threading.RLock()
        
        logger.info("[OK] ReplayProtector initialized")
    
    def is_replay(self, envelope: SyncEnvelope) -> bool:
        """
        Check if an envelope is a replay.
        
        Args:
            envelope: Incoming sync envelope
        
        Returns:
            True if this appears to be a replay attack
        """
        with self._lock:
            # Check 1: Timestamp validity
            if not self._is_timestamp_valid(envelope.timestamp):
                logger.warning(f"[WARN] Invalid timestamp for {envelope.envelope_id}")
                return True
            
            # Check 2: Nonce uniqueness
            if envelope.nonce in self._seen_nonces:
                logger.warning(f"[WARN] Duplicate nonce for {envelope.envelope_id}")
                return True
            
            # Check 3: Sequence number (if tracking this entity)
            if envelope.entity_key in self._sequences:
                last_seq = self._sequences[envelope.entity_key]
                if envelope.sequence_number <= last_seq:
                    # Allow some reordering within gap tolerance
                    if last_seq - envelope.sequence_number > self.config.allow_sequence_gap:
                        logger.warning(
                            f"[WARN] Sequence regression for {envelope.entity_key}: "
                            f"{envelope.sequence_number} <= {last_seq}"
                        )
                        return True
            
            return False
    
    def _is_timestamp_valid(self, timestamp: datetime) -> bool:
        """Check if timestamp is within acceptable drift."""
        now = datetime.utcnow()
        drift = abs((now - timestamp).total_seconds())
        return drift <= self.config.max_clock_drift_seconds
    
    def mark_seen(self, envelope: SyncEnvelope) -> None:
        """Mark envelope as seen (for future replay detection)."""
        with self._lock:
            # Cache nonce with expiry
            expiry = datetime.utcnow() + timedelta(seconds=self.config.nonce_ttl_seconds)
            self._seen_nonces[envelope.nonce] = expiry
            
            # Update sequence
            if envelope.entity_key:
                current = self._sequences.get(envelope.entity_key, 0)
                self._sequences[envelope.entity_key] = max(current, envelope.sequence_number)
            
            # Cleanup if needed
            if len(self._seen_nonces) > self.config.max_nonce_cache_size:
                self._cleanup()
    
    def _cleanup(self) -> None:
        """Remove expired nonces."""
        now = datetime.utcnow()
        expired = [
            nonce for nonce, expiry in self._seen_nonces.items()
            if expiry < now
        ]
        for nonce in expired:
            del self._seen_nonces[nonce]
        
        if expired:
            logger.debug(f"[OK] Cleaned up {len(expired)} expired nonces")
    
    def get_next_sequence(self, entity_key: str) -> int:
        """Get next sequence number for an entity."""
        with self._lock:
            current = self._sequences.get(entity_key, 0)
            next_seq = current + 1
            self._sequences[entity_key] = next_seq
            return next_seq
    
    def get_stats(self) -> Dict[str, Any]:
        """Get protection statistics."""
        with self._lock:
            return {
                "nonces_cached": len(self._seen_nonces),
                "entities_tracked": len(self._sequences),
                "max_cache_size": self.config.max_nonce_cache_size,
            }


# =============================================================================
# SECURITY VALIDATOR
# =============================================================================

@dataclass
class SecurityValidatorConfig:
    """Configuration for security validation."""
    
    # Key management
    require_signature: bool = True
    allow_unsigned_local: bool = True
    
    # Payload validation
    max_payload_size_bytes: int = 10_000_000  # 10MB
    allowed_operations: Set[str] = field(default_factory=lambda: {
        "create", "update", "delete", "merge", "patch"
    })
    
    # Entity validation
    require_entity_key: bool = True
    entity_key_pattern: Optional[str] = None  # Regex pattern


class SecurityValidator:
    """
    Validates security of sync envelopes.
    
    Features:
    - Signature verification
    - Payload size limits
    - Operation whitelisting
    - Entity key validation
    
    Example:
        validator = SecurityValidator(secret_key=b"secret")
        
        try:
            validator.validate(envelope)
        except SecurityValidationError as e:
            logger.error(f"Security check failed: {e}")
    """
    
    def __init__(
        self,
        secret_key: bytes,
        config: Optional[SecurityValidatorConfig] = None,
    ):
        self.secret_key = secret_key
        self.config = config or SecurityValidatorConfig()
        
        logger.info("[OK] SecurityValidator initialized")
    
    def validate(self, envelope: SyncEnvelope, is_local: bool = False) -> None:
        """
        Validate a sync envelope.
        
        Args:
            envelope: Envelope to validate
            is_local: Whether envelope originated locally
        
        Raises:
            SecurityValidationError: If validation fails
        """
        # Check signature
        if self.config.require_signature:
            if is_local and self.config.allow_unsigned_local:
                pass  # Skip signature check for local
            elif not envelope.verify(self.secret_key):
                raise SecurityValidationError(
                    message="Invalid signature",
                    error_code="INVALID_SIGNATURE",
                    module="edge.reconciliation"
                )
        
        # Check payload size
        payload_size = len(json.dumps(envelope.payload, default=str).encode())
        if payload_size > self.config.max_payload_size_bytes:
            raise SecurityValidationError(
                message=f"Payload too large: {payload_size} bytes",
                error_code="PAYLOAD_TOO_LARGE",
                module="edge.reconciliation"
            )
        
        # Check operation
        if envelope.operation not in self.config.allowed_operations:
            raise SecurityValidationError(
                message=f"Operation not allowed: {envelope.operation}",
                error_code="OPERATION_NOT_ALLOWED",
                module="edge.reconciliation"
            )
        
        # Check entity key
        if self.config.require_entity_key and not envelope.entity_key:
            raise SecurityValidationError(
                message="Entity key required",
                error_code="MISSING_ENTITY_KEY",
                module="edge.reconciliation"
            )
        
        # Pattern check
        if self.config.entity_key_pattern:
            import re
            if not re.match(self.config.entity_key_pattern, envelope.entity_key):
                raise SecurityValidationError(
                    message=f"Invalid entity key format: {envelope.entity_key}",
                    error_code="INVALID_ENTITY_KEY",
                    module="edge.reconciliation"
                )
    
    def sign_envelope(self, envelope: SyncEnvelope) -> SyncEnvelope:
        """Sign an outgoing envelope."""
        envelope.sign(self.secret_key)
        return envelope


# =============================================================================
# MEMORY MERGE STRATEGIES
# =============================================================================

class MemoryMergeType(Enum):
    """Types of memory data for merge strategies."""
    DECISION_RECORD = "decision_record"
    FEEDBACK = "feedback"
    CONFIDENCE_ADJUSTMENT = "confidence_adjustment"
    PATTERN = "pattern"
    VULNERABILITY = "vulnerability"
    CUSTOM = "custom"


@dataclass
class MemoryMergeResult:
    """Result of a memory merge operation."""
    
    merged_value: Any = None
    merge_type: MemoryMergeType = MemoryMergeType.CUSTOM
    
    # Tracking
    local_contribution: float = 0.5   # 0-1, how much local contributed
    remote_contribution: float = 0.5
    
    # Conflict info
    had_conflict: bool = False
    conflict_fields: List[str] = field(default_factory=list)
    
    # Audit
    merge_strategy: str = ""
    merge_timestamp: datetime = field(default_factory=datetime.utcnow)


class MemoryMerger:
    """
    Merges memory data from edge and cloud.
    
    Handles:
    - Decision records (append-only, no conflict)
    - Feedback (latest wins or aggregate)
    - Confidence adjustments (weighted average)
    - Patterns (union with deduplication)
    - Vulnerabilities (union, severity max)
    
    Example:
        merger = MemoryMerger()
        
        result = merger.merge(
            merge_type=MemoryMergeType.DECISION_RECORD,
            local_value=local_decisions,
            remote_value=remote_decisions,
        )
    """
    
    def __init__(self):
        # Custom merge handlers
        self._handlers: Dict[MemoryMergeType, Callable] = {}
        
        logger.info("[OK] MemoryMerger initialized")
    
    def register_handler(
        self,
        merge_type: MemoryMergeType,
        handler: Callable[[Any, Any], MemoryMergeResult],
    ) -> None:
        """Register custom merge handler."""
        self._handlers[merge_type] = handler
    
    def merge(
        self,
        merge_type: MemoryMergeType,
        local_value: Any,
        remote_value: Any,
        local_timestamp: Optional[datetime] = None,
        remote_timestamp: Optional[datetime] = None,
    ) -> MemoryMergeResult:
        """
        Merge local and remote memory values.
        
        Args:
            merge_type: Type of memory being merged
            local_value: Local version
            remote_value: Remote version
            local_timestamp: When local was modified
            remote_timestamp: When remote was modified
        
        Returns:
            MemoryMergeResult with merged value
        """
        # Check for custom handler
        if merge_type in self._handlers:
            return self._handlers[merge_type](local_value, remote_value)
        
        # Built-in strategies
        if merge_type == MemoryMergeType.DECISION_RECORD:
            return self._merge_decisions(local_value, remote_value)
        elif merge_type == MemoryMergeType.FEEDBACK:
            return self._merge_feedback(
                local_value, remote_value,
                local_timestamp, remote_timestamp
            )
        elif merge_type == MemoryMergeType.CONFIDENCE_ADJUSTMENT:
            return self._merge_confidence(local_value, remote_value)
        elif merge_type == MemoryMergeType.PATTERN:
            return self._merge_patterns(local_value, remote_value)
        elif merge_type == MemoryMergeType.VULNERABILITY:
            return self._merge_vulnerabilities(local_value, remote_value)
        else:
            return self._merge_generic(local_value, remote_value)
    
    def _merge_decisions(
        self,
        local_value: Any,
        remote_value: Any,
    ) -> MemoryMergeResult:
        """
        Merge decision records (append-only).
        
        Decisions are immutable once created, so we simply union
        all decisions from both sources.
        """
        local_decisions = local_value if isinstance(local_value, list) else [local_value]
        remote_decisions = remote_value if isinstance(remote_value, list) else [remote_value]
        
        # Deduplicate by decision_id
        seen_ids = set()
        merged = []
        
        for decision in local_decisions + remote_decisions:
            decision_id = decision.get("decision_id") if isinstance(decision, dict) else getattr(decision, "decision_id", str(decision))
            if decision_id not in seen_ids:
                seen_ids.add(decision_id)
                merged.append(decision)
        
        return MemoryMergeResult(
            merged_value=merged,
            merge_type=MemoryMergeType.DECISION_RECORD,
            local_contribution=len(local_decisions) / max(len(merged), 1),
            remote_contribution=len(remote_decisions) / max(len(merged), 1),
            had_conflict=False,
            merge_strategy="append_union",
        )
    
    def _merge_feedback(
        self,
        local_value: Any,
        remote_value: Any,
        local_timestamp: Optional[datetime],
        remote_timestamp: Optional[datetime],
    ) -> MemoryMergeResult:
        """
        Merge feedback (latest wins for same target, aggregate for different).
        """
        local_items = local_value if isinstance(local_value, list) else [local_value]
        remote_items = remote_value if isinstance(remote_value, list) else [remote_value]
        
        # Group by target
        by_target: Dict[str, List[Tuple[Any, datetime]]] = {}
        
        for item in local_items:
            target = item.get("target_id", str(item)) if isinstance(item, dict) else str(item)
            ts = local_timestamp or datetime.utcnow()
            if target not in by_target:
                by_target[target] = []
            by_target[target].append((item, ts))
        
        for item in remote_items:
            target = item.get("target_id", str(item)) if isinstance(item, dict) else str(item)
            ts = remote_timestamp or datetime.utcnow()
            if target not in by_target:
                by_target[target] = []
            by_target[target].append((item, ts))
        
        # Take latest for each target
        merged = []
        conflicts = []
        
        for target, items in by_target.items():
            if len(items) == 1:
                merged.append(items[0][0])
            else:
                # Multiple items - take latest
                items.sort(key=lambda x: x[1], reverse=True)
                merged.append(items[0][0])
                if len(items) > 1:
                    conflicts.append(target)
        
        return MemoryMergeResult(
            merged_value=merged,
            merge_type=MemoryMergeType.FEEDBACK,
            had_conflict=len(conflicts) > 0,
            conflict_fields=conflicts,
            merge_strategy="latest_per_target",
        )
    
    def _merge_confidence(
        self,
        local_value: Any,
        remote_value: Any,
    ) -> MemoryMergeResult:
        """
        Merge confidence adjustments (weighted average).
        """
        if isinstance(local_value, dict) and isinstance(remote_value, dict):
            merged = {}
            all_keys = set(local_value.keys()) | set(remote_value.keys())
            
            for key in all_keys:
                local_val = local_value.get(key, 0.0)
                remote_val = remote_value.get(key, 0.0)
                
                if key in local_value and key in remote_value:
                    # Weighted average
                    merged[key] = (local_val + remote_val) / 2
                elif key in local_value:
                    merged[key] = local_val
                else:
                    merged[key] = remote_val
            
            return MemoryMergeResult(
                merged_value=merged,
                merge_type=MemoryMergeType.CONFIDENCE_ADJUSTMENT,
                local_contribution=0.5,
                remote_contribution=0.5,
                merge_strategy="weighted_average",
            )
        
        # Numeric values
        if isinstance(local_value, (int, float)) and isinstance(remote_value, (int, float)):
            return MemoryMergeResult(
                merged_value=(local_value + remote_value) / 2,
                merge_type=MemoryMergeType.CONFIDENCE_ADJUSTMENT,
                merge_strategy="average",
            )
        
        # Fallback to local
        return MemoryMergeResult(
            merged_value=local_value,
            merge_type=MemoryMergeType.CONFIDENCE_ADJUSTMENT,
            local_contribution=1.0,
            remote_contribution=0.0,
            merge_strategy="local_fallback",
        )
    
    def _merge_patterns(
        self,
        local_value: Any,
        remote_value: Any,
    ) -> MemoryMergeResult:
        """
        Merge patterns (union with deduplication by pattern hash).
        """
        local_patterns = local_value if isinstance(local_value, list) else [local_value]
        remote_patterns = remote_value if isinstance(remote_value, list) else [remote_value]
        
        seen_hashes = set()
        merged = []
        
        def pattern_hash(p: Any) -> str:
            if isinstance(p, dict):
                return hashlib.sha256(
                    json.dumps(p, sort_keys=True).encode()
                ).hexdigest()[:16]
            return hashlib.sha256(str(p).encode()).hexdigest()[:16]
        
        for pattern in local_patterns + remote_patterns:
            h = pattern_hash(pattern)
            if h not in seen_hashes:
                seen_hashes.add(h)
                merged.append(pattern)
        
        return MemoryMergeResult(
            merged_value=merged,
            merge_type=MemoryMergeType.PATTERN,
            merge_strategy="hash_union",
        )
    
    def _merge_vulnerabilities(
        self,
        local_value: Any,
        remote_value: Any,
    ) -> MemoryMergeResult:
        """
        Merge vulnerabilities (union, take max severity for duplicates).
        """
        local_vulns = local_value if isinstance(local_value, list) else [local_value]
        remote_vulns = remote_value if isinstance(remote_value, list) else [remote_value]
        
        # Group by vulnerability ID
        by_id: Dict[str, Any] = {}
        
        severity_order = {"critical": 4, "high": 3, "medium": 2, "low": 1, "info": 0}
        
        for vuln in local_vulns + remote_vulns:
            vuln_id = vuln.get("vuln_id", str(vuln)) if isinstance(vuln, dict) else str(vuln)
            
            if vuln_id not in by_id:
                by_id[vuln_id] = vuln
            else:
                # Take higher severity
                existing = by_id[vuln_id]
                existing_sev = existing.get("severity", "low") if isinstance(existing, dict) else "low"
                new_sev = vuln.get("severity", "low") if isinstance(vuln, dict) else "low"
                
                if severity_order.get(new_sev, 0) > severity_order.get(existing_sev, 0):
                    by_id[vuln_id] = vuln
        
        return MemoryMergeResult(
            merged_value=list(by_id.values()),
            merge_type=MemoryMergeType.VULNERABILITY,
            merge_strategy="union_max_severity",
        )
    
    def _merge_generic(
        self,
        local_value: Any,
        remote_value: Any,
    ) -> MemoryMergeResult:
        """Generic merge fallback."""
        # For dicts, deep merge
        if isinstance(local_value, dict) and isinstance(remote_value, dict):
            merged = dict(remote_value)
            for key, val in local_value.items():
                if key in merged and isinstance(val, dict) and isinstance(merged[key], dict):
                    sub_result = self._merge_generic(val, merged[key])
                    merged[key] = sub_result.merged_value
                else:
                    merged[key] = val
            
            return MemoryMergeResult(
                merged_value=merged,
                merge_type=MemoryMergeType.CUSTOM,
                merge_strategy="deep_merge",
            )
        
        # For lists, union
        if isinstance(local_value, list) and isinstance(remote_value, list):
            return MemoryMergeResult(
                merged_value=list(set(local_value) | set(remote_value)) if all(
                    isinstance(x, (str, int, float)) for x in local_value + remote_value
                ) else local_value + [x for x in remote_value if x not in local_value],
                merge_type=MemoryMergeType.CUSTOM,
                merge_strategy="list_union",
            )
        
        # Default: prefer local
        return MemoryMergeResult(
            merged_value=local_value if local_value is not None else remote_value,
            merge_type=MemoryMergeType.CUSTOM,
            local_contribution=1.0 if local_value is not None else 0.0,
            remote_contribution=0.0 if local_value is not None else 1.0,
            merge_strategy="local_wins",
        )


# =============================================================================
# RECONCILIATION ENGINE
# =============================================================================

class ReconciliationOutcome(Enum):
    """Outcome of reconciliation."""
    ACCEPTED_LOCAL = "accepted_local"
    ACCEPTED_REMOTE = "accepted_remote"
    MERGED = "merged"
    CONFLICT = "conflict"
    REJECTED_SECURITY = "rejected_security"
    REJECTED_REPLAY = "rejected_replay"


@dataclass
class ReconciliationResult:
    """Result of a reconciliation operation."""
    
    outcome: ReconciliationOutcome
    entity_key: str
    
    # Result
    final_value: Any = None
    final_clock: Optional[VectorClock] = None
    
    # Merge info
    merge_result: Optional[MemoryMergeResult] = None
    
    # Errors
    error: Optional[str] = None
    
    # Audit
    reconciled_at: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "outcome": self.outcome.value,
            "entity_key": self.entity_key,
            "final_clock": self.final_clock.to_dict() if self.final_clock else None,
            "error": self.error,
            "reconciled_at": self.reconciled_at.isoformat(),
        }


@dataclass
class ReconciliationConfig:
    """Configuration for reconciliation engine."""
    
    # Node identity
    node_id: str = ""
    
    # Security
    secret_key: bytes = b""
    require_signatures: bool = True
    
    # Behavior
    prefer_local_on_concurrent: bool = True
    auto_merge_decisions: bool = True
    
    # Replay protection
    enable_replay_protection: bool = True
    
    # Limits
    max_reconciliation_depth: int = 10


class ReconciliationEngine:
    """
    Robust reconciliation engine for edge-cloud sync.
    
    Features:
    - Vector clock versioning
    - Security validation with HMAC
    - Replay attack protection
    - Memory-aware merge strategies
    - Idempotent operations
    
    Example:
        engine = ReconciliationEngine(config=ReconciliationConfig(
            node_id="edge-001",
            secret_key=b"shared-secret",
        ))
        
        # Prepare outgoing envelope
        envelope = engine.prepare_outgoing(
            entity_key="decision:abc123",
            payload={"decision_id": "abc123", ...},
            operation="update",
        )
        
        # Process incoming envelope
        result = engine.reconcile(
            local_value=local_decision,
            local_clock=local_vector_clock,
            incoming=remote_envelope,
        )
        
        if result.outcome == ReconciliationOutcome.MERGED:
            apply(result.final_value)
    """
    
    def __init__(self, config: ReconciliationConfig):
        self.config = config
        
        if not config.node_id:
            config.node_id = f"edge-{secrets.token_hex(4)}"
        
        # Components
        self.replay_protector = ReplayProtector() if config.enable_replay_protection else None
        self.security_validator = SecurityValidator(
            secret_key=config.secret_key,
            config=SecurityValidatorConfig(require_signature=config.require_signatures),
        ) if config.secret_key else None
        self.memory_merger = MemoryMerger()
        
        # State
        self._entity_clocks: Dict[str, VectorClock] = {}
        self._sequence_counters: Dict[str, int] = {}
        self._lock = threading.RLock()
        
        logger.info(f"[OK] ReconciliationEngine initialized (node: {config.node_id})")
    
    def get_clock(self, entity_key: str) -> VectorClock:
        """Get current vector clock for an entity."""
        with self._lock:
            if entity_key not in self._entity_clocks:
                self._entity_clocks[entity_key] = VectorClock()
            return self._entity_clocks[entity_key]
    
    def increment_clock(self, entity_key: str) -> VectorClock:
        """Increment clock for local modification."""
        with self._lock:
            clock = self.get_clock(entity_key)
            new_clock = clock.increment(self.config.node_id)
            self._entity_clocks[entity_key] = new_clock
            return new_clock
    
    def prepare_outgoing(
        self,
        entity_key: str,
        payload: Dict[str, Any],
        operation: str = "update",
        merge_type: Optional[MemoryMergeType] = None,
    ) -> SyncEnvelope:
        """
        Prepare an outgoing sync envelope.
        
        Args:
            entity_key: Entity identifier
            payload: Data to sync
            operation: Operation type
            merge_type: Optional merge type hint
        
        Returns:
            Signed SyncEnvelope ready for transmission
        """
        with self._lock:
            # Get sequence
            self._sequence_counters[entity_key] = self._sequence_counters.get(entity_key, 0) + 1
            seq = self._sequence_counters[entity_key]
            
            # Increment clock
            clock = self.increment_clock(entity_key)
            
            # Create envelope
            envelope = SyncEnvelope(
                entity_key=entity_key,
                payload=payload,
                operation=operation,
                vector_clock=clock,
                sequence_number=seq,
                source_node=self.config.node_id,
            )
            
            # Add merge type hint
            if merge_type:
                envelope.payload["_merge_type"] = merge_type.value
            
            # Sign
            if self.security_validator:
                self.security_validator.sign_envelope(envelope)
            
            return envelope
    
    def reconcile(
        self,
        local_value: Any,
        local_clock: VectorClock,
        incoming: SyncEnvelope,
        merge_type: Optional[MemoryMergeType] = None,
    ) -> ReconciliationResult:
        """
        Reconcile local state with incoming remote envelope.
        
        Args:
            local_value: Current local value
            local_clock: Current local vector clock
            incoming: Incoming sync envelope from remote
            merge_type: Type of memory for merge strategy
        
        Returns:
            ReconciliationResult with outcome and final value
        """
        entity_key = incoming.entity_key
        
        # Step 1: Security validation
        if self.security_validator:
            try:
                self.security_validator.validate(incoming, is_local=False)
            except SecurityValidationError as e:
                logger.error(f"[ERROR] Security validation failed for {entity_key}: {e}")
                return ReconciliationResult(
                    outcome=ReconciliationOutcome.REJECTED_SECURITY,
                    entity_key=entity_key,
                    error=str(e),
                )
        
        # Step 2: Replay protection
        if self.replay_protector:
            if self.replay_protector.is_replay(incoming):
                logger.warning(f"[WARN] Replay detected for {entity_key}")
                return ReconciliationResult(
                    outcome=ReconciliationOutcome.REJECTED_REPLAY,
                    entity_key=entity_key,
                    error="Potential replay attack detected",
                )
            self.replay_protector.mark_seen(incoming)
        
        # Step 3: Version comparison
        remote_clock = incoming.vector_clock
        
        if remote_clock.happens_before(local_clock):
            # Remote is outdated, keep local
            logger.debug(f"[INFO] Remote outdated for {entity_key}, keeping local")
            return ReconciliationResult(
                outcome=ReconciliationOutcome.ACCEPTED_LOCAL,
                entity_key=entity_key,
                final_value=local_value,
                final_clock=local_clock,
            )
        
        if local_clock.happens_before(remote_clock):
            # Local is outdated, accept remote
            logger.debug(f"[INFO] Local outdated for {entity_key}, accepting remote")
            
            with self._lock:
                self._entity_clocks[entity_key] = remote_clock
            
            return ReconciliationResult(
                outcome=ReconciliationOutcome.ACCEPTED_REMOTE,
                entity_key=entity_key,
                final_value=incoming.payload,
                final_clock=remote_clock,
            )
        
        # Step 4: Concurrent modifications - need to merge
        if local_clock.concurrent_with(remote_clock):
            logger.info(f"[INFO] Concurrent modification for {entity_key}, merging")
            
            # Determine merge type
            if merge_type is None:
                merge_type_str = incoming.payload.get("_merge_type")
                if merge_type_str:
                    merge_type = MemoryMergeType(merge_type_str)
                else:
                    merge_type = self._infer_merge_type(entity_key)
            
            # Perform merge
            merge_result = self.memory_merger.merge(
                merge_type=merge_type,
                local_value=local_value,
                remote_value=incoming.payload,
                local_timestamp=None,
                remote_timestamp=incoming.timestamp,
            )
            
            # Merge clocks
            merged_clock = local_clock.merge(remote_clock).increment(self.config.node_id)
            
            with self._lock:
                self._entity_clocks[entity_key] = merged_clock
            
            return ReconciliationResult(
                outcome=ReconciliationOutcome.MERGED,
                entity_key=entity_key,
                final_value=merge_result.merged_value,
                final_clock=merged_clock,
                merge_result=merge_result,
            )
        
        # Fallback: treat as concurrent
        if self.config.prefer_local_on_concurrent:
            return ReconciliationResult(
                outcome=ReconciliationOutcome.ACCEPTED_LOCAL,
                entity_key=entity_key,
                final_value=local_value,
                final_clock=local_clock,
            )
        else:
            return ReconciliationResult(
                outcome=ReconciliationOutcome.ACCEPTED_REMOTE,
                entity_key=entity_key,
                final_value=incoming.payload,
                final_clock=remote_clock,
            )
    
    def _infer_merge_type(self, entity_key: str) -> MemoryMergeType:
        """Infer merge type from entity key."""
        if entity_key.startswith("decision:"):
            return MemoryMergeType.DECISION_RECORD
        elif entity_key.startswith("feedback:"):
            return MemoryMergeType.FEEDBACK
        elif entity_key.startswith("confidence:"):
            return MemoryMergeType.CONFIDENCE_ADJUSTMENT
        elif entity_key.startswith("pattern:"):
            return MemoryMergeType.PATTERN
        elif entity_key.startswith("vuln:"):
            return MemoryMergeType.VULNERABILITY
        return MemoryMergeType.CUSTOM
    
    def batch_reconcile(
        self,
        local_state: Dict[str, Tuple[Any, VectorClock]],
        incoming_batch: List[SyncEnvelope],
    ) -> List[ReconciliationResult]:
        """
        Reconcile a batch of incoming envelopes.
        
        Processes in order, accumulating clock updates.
        """
        results = []
        
        for envelope in incoming_batch:
            entity_key = envelope.entity_key
            local_value, local_clock = local_state.get(
                entity_key,
                (None, VectorClock())
            )
            
            result = self.reconcile(
                local_value=local_value,
                local_clock=local_clock,
                incoming=envelope,
            )
            results.append(result)
            
            # Update local state for subsequent envelopes
            if result.outcome in (
                ReconciliationOutcome.ACCEPTED_REMOTE,
                ReconciliationOutcome.MERGED,
            ):
                local_state[entity_key] = (result.final_value, result.final_clock)
        
        return results
    
    def get_stats(self) -> Dict[str, Any]:
        """Get engine statistics."""
        return {
            "node_id": self.config.node_id,
            "entities_tracked": len(self._entity_clocks),
            "replay_stats": self.replay_protector.get_stats() if self.replay_protector else None,
        }
