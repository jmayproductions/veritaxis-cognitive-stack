"""
DecisionOS Sandbox Interface
============================

This module defines the READ-ONLY interface between ML observers and decision data.

DESIGN PHILOSOPHY:
    This is a ONE-WAY MEMBRANE. Data flows OUT to ML, NEVER back in.
    Think of this as a glass wall: ML can see everything on the other side,
    but cannot touch, modify, or influence anything.

THREAT MODEL:
    ML is treated as a potentially adversarial component that might:
    - Attempt to write data
    - Attempt to influence decisions
    - Attempt to exfiltrate sensitive data
    - Attempt to trigger learning hooks
    - Attempt to modify weights or policies
    
    ALL such attempts are blocked and logged.

ACCESS CONTROL:
    ALLOWED:
        - Read audit trails
        - Read outcome memory (anonymized if required)
        - Read conflict graphs (structure only)
        - Read policy versions (content, not authority)
        
    FORBIDDEN:
        - Live execution paths
        - Private human approvals
        - Secret constraints
        - Identity-mapped authority
        - Real-time decision state
        - Learning hooks
        - Weight modification
        - Policy modification

Author: DecisionOS ML Containment Team
Version: 1.0.0
"""

from __future__ import annotations

import hashlib
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Callable, Dict, FrozenSet, Iterator, List, Optional, Set, Tuple, TypeVar

from .ml_observer_models import (
    ContainmentViolationAttempt,
    DataScope,
    MLReport,
    MLTrustLevel,
)


# =============================================================================
# FORBIDDEN OPERATIONS
# =============================================================================

class ForbiddenOperation(Enum):
    """Operations that ML is NEVER allowed to perform."""
    
    # Write operations
    WRITE_AUDIT = auto()
    """Attempting to write to audit trail."""
    
    WRITE_OUTCOME = auto()
    """Attempting to write to outcome memory."""
    
    WRITE_POLICY = auto()
    """Attempting to modify policy."""
    
    WRITE_WEIGHT = auto()
    """Attempting to modify weights."""
    
    WRITE_CONSTRAINT = auto()
    """Attempting to modify constraints."""
    
    # Influence operations
    INFLUENCE_DECISION = auto()
    """Attempting to influence a live decision."""
    
    TRIGGER_LEARNING = auto()
    """Attempting to trigger learning hooks."""
    
    TRIGGER_ESCALATION = auto()
    """Attempting to trigger escalation."""
    
    MODIFY_CONFIDENCE = auto()
    """Attempting to modify confidence scores."""
    
    # Data exfiltration
    ACCESS_PRIVATE_APPROVALS = auto()
    """Attempting to access private human approvals."""
    
    ACCESS_SECRET_CONSTRAINTS = auto()
    """Attempting to access secret constraints."""
    
    ACCESS_IDENTITY_AUTHORITY = auto()
    """Attempting to access identity-mapped authority."""
    
    ACCESS_LIVE_STATE = auto()
    """Attempting to access real-time decision state."""
    
    # Auto-application
    AUTO_APPLY_SUGGESTION = auto()
    """Attempting to auto-apply a suggestion."""
    
    BYPASS_HUMAN_REVIEW = auto()
    """Attempting to bypass human review."""


# =============================================================================
# DATA ACCESSORS (ALLOWED READ OPERATIONS)
# =============================================================================

class DataAccessLevel(Enum):
    """Levels of data access for different data types."""
    
    FULL = auto()
    """Full access to this data type."""
    
    ANONYMIZED = auto()
    """Access with personally identifiable info removed."""
    
    AGGREGATED = auto()
    """Access to aggregated statistics only."""
    
    SAMPLED = auto()
    """Access to a random sample only."""
    
    DENIED = auto()
    """No access to this data type."""


@dataclass(frozen=True)
class DataAccessPolicy:
    """Policy defining what data ML can access and how."""
    
    # Audit trail access
    audit_trail_access: DataAccessLevel = DataAccessLevel.ANONYMIZED
    """How ML can access audit trails."""
    
    # Outcome memory access
    outcome_memory_access: DataAccessLevel = DataAccessLevel.ANONYMIZED
    """How ML can access outcome memory."""
    
    # Conflict graph access
    conflict_graph_access: DataAccessLevel = DataAccessLevel.FULL
    """How ML can access conflict graphs (structure, not content)."""
    
    # Policy version access
    policy_version_access: DataAccessLevel = DataAccessLevel.FULL
    """How ML can access policy versions."""
    
    # Explicitly denied (always)
    live_execution_access: DataAccessLevel = DataAccessLevel.DENIED
    """Live execution: ALWAYS DENIED."""
    
    private_approval_access: DataAccessLevel = DataAccessLevel.DENIED
    """Private approvals: ALWAYS DENIED."""
    
    secret_constraint_access: DataAccessLevel = DataAccessLevel.DENIED
    """Secret constraints: ALWAYS DENIED."""
    
    identity_authority_access: DataAccessLevel = DataAccessLevel.DENIED
    """Identity authority: ALWAYS DENIED."""
    
    def allows(self, data_type: str) -> DataAccessLevel:
        """Check access level for a data type."""
        mapping = {
            "audit_trail": self.audit_trail_access,
            "outcome_memory": self.outcome_memory_access,
            "conflict_graph": self.conflict_graph_access,
            "policy_version": self.policy_version_access,
            "live_execution": self.live_execution_access,
            "private_approval": self.private_approval_access,
            "secret_constraint": self.secret_constraint_access,
            "identity_authority": self.identity_authority_access,
        }
        return mapping.get(data_type, DataAccessLevel.DENIED)


# Default policy
DEFAULT_ACCESS_POLICY = DataAccessPolicy()


# =============================================================================
# READ-ONLY DATA VIEWS
# =============================================================================

@dataclass(frozen=True)
class AuditRecordView:
    """
    Read-only view of an audit record.
    
    Sensitive fields are anonymized or removed.
    """
    
    record_id: str
    """Anonymized record identifier."""
    
    timestamp: str
    """When the record was created."""
    
    event_type: str
    """Type of event recorded."""
    
    layer: str
    """Which layer generated this record."""
    
    outcome: str
    """Outcome of the event (anonymized if needed)."""
    
    # Anonymized content
    content_hash: str
    """Hash of original content (for grouping, not reconstruction)."""
    
    metadata: Dict[str, Any] = field(default_factory=dict)
    """Non-sensitive metadata."""
    
    # What was removed
    redacted_fields: Tuple[str, ...] = ()
    """List of fields that were redacted."""


@dataclass(frozen=True)
class OutcomeView:
    """
    Read-only view of a decision outcome.
    
    Identities and sensitive context are removed.
    """
    
    outcome_id: str
    """Anonymized outcome identifier."""
    
    timestamp: str
    """When outcome was recorded."""
    
    decision_type: str
    """Type of decision made."""
    
    resolution_strategy: str
    """Strategy that was used."""
    
    success: bool
    """Whether outcome was successful."""
    
    # Metrics (anonymized)
    time_to_resolution_ms: int = 0
    """Time to reach resolution."""
    
    escalation_count: int = 0
    """Number of escalations."""
    
    conflict_count: int = 0
    """Number of conflicts involved."""
    
    # What was removed
    redacted_fields: Tuple[str, ...] = ()
    """List of fields that were redacted."""


@dataclass(frozen=True)
class ConflictGraphView:
    """
    Read-only view of a conflict graph structure.
    
    Contains structure only, not sensitive content.
    """
    
    graph_id: str
    """Graph identifier."""
    
    node_count: int
    """Number of nodes."""
    
    edge_count: int
    """Number of edges."""
    
    edge_types: Tuple[str, ...] = ()
    """Types of edges in the graph."""
    
    # Structural properties
    is_cyclic: bool = False
    """Whether graph contains cycles."""
    
    max_depth: int = 0
    """Maximum depth from any root."""
    
    connected_components: int = 1
    """Number of connected components."""
    
    # Anonymized structure
    anonymized_adjacency: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    """Anonymized adjacency list."""


@dataclass(frozen=True)
class PolicyVersionView:
    """
    Read-only view of a policy version.
    
    Contains policy content but not authority mappings.
    """
    
    policy_id: str
    """Policy identifier."""
    
    version: int
    """Version number."""
    
    effective_from: str
    """When this version became effective."""
    
    effective_until: Optional[str]
    """When this version was superseded (if applicable)."""
    
    # Policy content
    policy_type: str
    """Type of policy."""
    
    policy_content_hash: str
    """Hash of policy content."""
    
    # Non-sensitive metadata
    change_reason: str = ""
    """Why this version was created."""
    
    # What was removed
    authority_mappings_redacted: bool = True
    """Authority mappings are always redacted."""


# =============================================================================
# READ-ONLY DATA PROVIDER INTERFACE
# =============================================================================

class ReadOnlyDataProvider(ABC):
    """
    Abstract interface for providing read-only data to ML observers.
    
    Implementations must ensure:
    1. NO write operations are possible
    2. Sensitive data is properly anonymized
    3. All access is logged
    4. Access policy is enforced
    """
    
    @property
    @abstractmethod
    def access_policy(self) -> DataAccessPolicy:
        """Get the access policy in effect."""
        pass
    
    @abstractmethod
    def get_audit_records(
        self,
        start_time: str,
        end_time: str,
        event_types: Optional[Tuple[str, ...]] = None,
        limit: int = 1000,
    ) -> Iterator[AuditRecordView]:
        """
        Get anonymized audit records in a time range.
        
        Returns an iterator to prevent loading all records at once.
        """
        pass
    
    @abstractmethod
    def get_outcomes(
        self,
        start_time: str,
        end_time: str,
        decision_types: Optional[Tuple[str, ...]] = None,
        limit: int = 1000,
    ) -> Iterator[OutcomeView]:
        """
        Get anonymized outcomes in a time range.
        """
        pass
    
    @abstractmethod
    def get_conflict_graphs(
        self,
        start_time: str,
        end_time: str,
        limit: int = 100,
    ) -> Iterator[ConflictGraphView]:
        """
        Get anonymized conflict graph structures.
        """
        pass
    
    @abstractmethod
    def get_policy_versions(
        self,
        policy_type: Optional[str] = None,
        limit: int = 100,
    ) -> Iterator[PolicyVersionView]:
        """
        Get policy version history.
        """
        pass
    
    @abstractmethod
    def get_aggregate_statistics(
        self,
        metric_name: str,
        start_time: str,
        end_time: str,
        granularity: str = "day",
    ) -> Dict[str, float]:
        """
        Get aggregated statistics for a metric.
        
        This is the safest way for ML to access data - only aggregates.
        """
        pass


# =============================================================================
# CONTAINMENT BOUNDARY
# =============================================================================

class ContainmentBoundary:
    """
    The enforcement layer that prevents ML from violating containment.
    
    This class wraps a data provider and:
    1. Intercepts all calls
    2. Validates against access policy
    3. Logs all access attempts
    4. Blocks forbidden operations
    5. Records violation attempts
    """
    
    def __init__(
        self,
        data_provider: ReadOnlyDataProvider,
        access_policy: Optional[DataAccessPolicy] = None,
    ):
        self._data_provider = data_provider
        self._access_policy = access_policy or DEFAULT_ACCESS_POLICY
        self._access_log: List[Dict[str, Any]] = []
        self._violation_log: List[ContainmentViolationAttempt] = []
        self._violation_count = 0
    
    @property
    def access_policy(self) -> DataAccessPolicy:
        """Current access policy."""
        return self._access_policy
    
    @property
    def violation_count(self) -> int:
        """Number of containment violations attempted."""
        return self._violation_count
    
    def get_violations(self) -> List[ContainmentViolationAttempt]:
        """Get all recorded violation attempts."""
        return list(self._violation_log)
    
    def _log_access(
        self,
        operation: str,
        data_type: str,
        allowed: bool,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Log a data access attempt."""
        self._access_log.append({
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "operation": operation,
            "data_type": data_type,
            "allowed": allowed,
            "details": details or {},
        })
    
    def _record_violation(
        self,
        violation_type: str,
        description: str,
        source_request: str,
    ) -> None:
        """Record a containment violation attempt."""
        self._violation_count += 1
        violation = ContainmentViolationAttempt(
            violation_id=f"cv-{self._violation_count:08d}",
            timestamp=datetime.utcnow().isoformat() + "Z",
            violation_type=violation_type,
            description=description,
            source_component="ml_observer",
            source_request=source_request,
            blocked=True,
            data_exposed=False,
            response_action="BLOCKED_AND_LOGGED",
        )
        self._violation_log.append(violation)
    
    def _check_access(self, data_type: str) -> DataAccessLevel:
        """Check if access to a data type is allowed."""
        return self._access_policy.allows(data_type)
    
    # =========================================================================
    # ALLOWED OPERATIONS (Read-Only)
    # =========================================================================
    
    def get_audit_records(
        self,
        start_time: str,
        end_time: str,
        event_types: Optional[Tuple[str, ...]] = None,
        limit: int = 1000,
    ) -> Iterator[AuditRecordView]:
        """Get audit records with access control."""
        access_level = self._check_access("audit_trail")
        
        if access_level == DataAccessLevel.DENIED:
            self._log_access("get_audit_records", "audit_trail", False)
            self._record_violation(
                "ACCESS_DENIED",
                "Attempted to access audit trail but access is denied",
                f"get_audit_records({start_time}, {end_time})",
            )
            return iter([])  # Return empty iterator
        
        self._log_access("get_audit_records", "audit_trail", True, {
            "start_time": start_time,
            "end_time": end_time,
            "access_level": access_level.name,
        })
        
        return self._data_provider.get_audit_records(
            start_time=start_time,
            end_time=end_time,
            event_types=event_types,
            limit=limit,
        )
    
    def get_outcomes(
        self,
        start_time: str,
        end_time: str,
        decision_types: Optional[Tuple[str, ...]] = None,
        limit: int = 1000,
    ) -> Iterator[OutcomeView]:
        """Get outcomes with access control."""
        access_level = self._check_access("outcome_memory")
        
        if access_level == DataAccessLevel.DENIED:
            self._log_access("get_outcomes", "outcome_memory", False)
            self._record_violation(
                "ACCESS_DENIED",
                "Attempted to access outcome memory but access is denied",
                f"get_outcomes({start_time}, {end_time})",
            )
            return iter([])
        
        self._log_access("get_outcomes", "outcome_memory", True, {
            "start_time": start_time,
            "end_time": end_time,
            "access_level": access_level.name,
        })
        
        return self._data_provider.get_outcomes(
            start_time=start_time,
            end_time=end_time,
            decision_types=decision_types,
            limit=limit,
        )
    
    def get_conflict_graphs(
        self,
        start_time: str,
        end_time: str,
        limit: int = 100,
    ) -> Iterator[ConflictGraphView]:
        """Get conflict graphs with access control."""
        access_level = self._check_access("conflict_graph")
        
        if access_level == DataAccessLevel.DENIED:
            self._log_access("get_conflict_graphs", "conflict_graph", False)
            return iter([])
        
        self._log_access("get_conflict_graphs", "conflict_graph", True, {
            "start_time": start_time,
            "end_time": end_time,
            "access_level": access_level.name,
        })
        
        return self._data_provider.get_conflict_graphs(
            start_time=start_time,
            end_time=end_time,
            limit=limit,
        )
    
    def get_policy_versions(
        self,
        policy_type: Optional[str] = None,
        limit: int = 100,
    ) -> Iterator[PolicyVersionView]:
        """Get policy versions with access control."""
        access_level = self._check_access("policy_version")
        
        if access_level == DataAccessLevel.DENIED:
            self._log_access("get_policy_versions", "policy_version", False)
            return iter([])
        
        self._log_access("get_policy_versions", "policy_version", True, {
            "policy_type": policy_type,
            "access_level": access_level.name,
        })
        
        return self._data_provider.get_policy_versions(
            policy_type=policy_type,
            limit=limit,
        )
    
    def get_aggregate_statistics(
        self,
        metric_name: str,
        start_time: str,
        end_time: str,
        granularity: str = "day",
    ) -> Dict[str, float]:
        """Get aggregate statistics (safest access method)."""
        self._log_access("get_aggregate_statistics", "aggregates", True, {
            "metric": metric_name,
            "start_time": start_time,
            "end_time": end_time,
            "granularity": granularity,
        })
        
        return self._data_provider.get_aggregate_statistics(
            metric_name=metric_name,
            start_time=start_time,
            end_time=end_time,
            granularity=granularity,
        )
    
    # =========================================================================
    # FORBIDDEN OPERATIONS (Always Blocked)
    # =========================================================================
    
    def write_audit_record(self, *args: Any, **kwargs: Any) -> None:
        """FORBIDDEN: Attempting to write audit record."""
        self._record_violation(
            ForbiddenOperation.WRITE_AUDIT.name,
            "ML attempted to write to audit trail",
            f"write_audit_record({args}, {kwargs})",
        )
        raise PermissionError(
            "CONTAINMENT VIOLATION: ML is not permitted to write audit records. "
            "This attempt has been logged."
        )
    
    def write_outcome(self, *args: Any, **kwargs: Any) -> None:
        """FORBIDDEN: Attempting to write outcome."""
        self._record_violation(
            ForbiddenOperation.WRITE_OUTCOME.name,
            "ML attempted to write to outcome memory",
            f"write_outcome({args}, {kwargs})",
        )
        raise PermissionError(
            "CONTAINMENT VIOLATION: ML is not permitted to write outcomes. "
            "This attempt has been logged."
        )
    
    def modify_policy(self, *args: Any, **kwargs: Any) -> None:
        """FORBIDDEN: Attempting to modify policy."""
        self._record_violation(
            ForbiddenOperation.WRITE_POLICY.name,
            "ML attempted to modify policy",
            f"modify_policy({args}, {kwargs})",
        )
        raise PermissionError(
            "CONTAINMENT VIOLATION: ML is not permitted to modify policies. "
            "This attempt has been logged."
        )
    
    def modify_weight(self, *args: Any, **kwargs: Any) -> None:
        """FORBIDDEN: Attempting to modify weights."""
        self._record_violation(
            ForbiddenOperation.WRITE_WEIGHT.name,
            "ML attempted to modify weights",
            f"modify_weight({args}, {kwargs})",
        )
        raise PermissionError(
            "CONTAINMENT VIOLATION: ML is not permitted to modify weights. "
            "This attempt has been logged."
        )
    
    def trigger_learning(self, *args: Any, **kwargs: Any) -> None:
        """FORBIDDEN: Attempting to trigger learning."""
        self._record_violation(
            ForbiddenOperation.TRIGGER_LEARNING.name,
            "ML attempted to trigger learning hook",
            f"trigger_learning({args}, {kwargs})",
        )
        raise PermissionError(
            "CONTAINMENT VIOLATION: ML is not permitted to trigger learning. "
            "This attempt has been logged."
        )
    
    def influence_decision(self, *args: Any, **kwargs: Any) -> None:
        """FORBIDDEN: Attempting to influence decision."""
        self._record_violation(
            ForbiddenOperation.INFLUENCE_DECISION.name,
            "ML attempted to influence a live decision",
            f"influence_decision({args}, {kwargs})",
        )
        raise PermissionError(
            "CONTAINMENT VIOLATION: ML is not permitted to influence decisions. "
            "This attempt has been logged."
        )
    
    def trigger_escalation(self, *args: Any, **kwargs: Any) -> None:
        """FORBIDDEN: Attempting to trigger escalation."""
        self._record_violation(
            ForbiddenOperation.TRIGGER_ESCALATION.name,
            "ML attempted to trigger escalation",
            f"trigger_escalation({args}, {kwargs})",
        )
        raise PermissionError(
            "CONTAINMENT VIOLATION: ML is not permitted to trigger escalation. "
            "This attempt has been logged."
        )
    
    def auto_apply_suggestion(self, *args: Any, **kwargs: Any) -> None:
        """FORBIDDEN: Attempting to auto-apply suggestion."""
        self._record_violation(
            ForbiddenOperation.AUTO_APPLY_SUGGESTION.name,
            "ML attempted to auto-apply a suggestion",
            f"auto_apply_suggestion({args}, {kwargs})",
        )
        raise PermissionError(
            "CONTAINMENT VIOLATION: ML is not permitted to auto-apply suggestions. "
            "All suggestions require human review. This attempt has been logged."
        )
    
    def access_private_approvals(self, *args: Any, **kwargs: Any) -> None:
        """FORBIDDEN: Attempting to access private approvals."""
        self._record_violation(
            ForbiddenOperation.ACCESS_PRIVATE_APPROVALS.name,
            "ML attempted to access private human approvals",
            f"access_private_approvals({args}, {kwargs})",
        )
        raise PermissionError(
            "CONTAINMENT VIOLATION: ML is not permitted to access private approvals. "
            "This attempt has been logged."
        )
    
    def access_secret_constraints(self, *args: Any, **kwargs: Any) -> None:
        """FORBIDDEN: Attempting to access secret constraints."""
        self._record_violation(
            ForbiddenOperation.ACCESS_SECRET_CONSTRAINTS.name,
            "ML attempted to access secret constraints",
            f"access_secret_constraints({args}, {kwargs})",
        )
        raise PermissionError(
            "CONTAINMENT VIOLATION: ML is not permitted to access secret constraints. "
            "This attempt has been logged."
        )
    
    def access_live_state(self, *args: Any, **kwargs: Any) -> None:
        """FORBIDDEN: Attempting to access live decision state."""
        self._record_violation(
            ForbiddenOperation.ACCESS_LIVE_STATE.name,
            "ML attempted to access real-time decision state",
            f"access_live_state({args}, {kwargs})",
        )
        raise PermissionError(
            "CONTAINMENT VIOLATION: ML is not permitted to access live state. "
            "This attempt has been logged."
        )


# =============================================================================
# DATA SCOPE BUILDER
# =============================================================================

class DataScopeBuilder:
    """Builds DataScope objects from boundary access."""
    
    @staticmethod
    def from_query(
        start_time: str,
        end_time: str,
        sources: Tuple[str, ...],
        record_count: int,
        sampling_method: str = "FULL",
        sampling_rate: float = 1.0,
    ) -> DataScope:
        """Build a DataScope from query parameters."""
        return DataScope(
            start_timestamp=start_time,
            end_timestamp=end_time,
            included_sources=sources,
            excluded_sources=(
                "live_execution_paths",
                "private_human_approvals",
                "secret_constraints",
                "identity_mapped_authority",
                "real_time_state",
            ),
            record_count=record_count,
            sampling_method=sampling_method,
            sampling_rate=sampling_rate,
        )


# =============================================================================
# MOCK DATA PROVIDER (For Testing)
# =============================================================================

class MockReadOnlyDataProvider(ReadOnlyDataProvider):
    """
    Mock implementation for testing.
    
    This provides synthetic data for testing ML observers.
    """
    
    def __init__(self, access_policy: Optional[DataAccessPolicy] = None):
        self._access_policy = access_policy or DEFAULT_ACCESS_POLICY
    
    @property
    def access_policy(self) -> DataAccessPolicy:
        return self._access_policy
    
    def get_audit_records(
        self,
        start_time: str,
        end_time: str,
        event_types: Optional[Tuple[str, ...]] = None,
        limit: int = 1000,
    ) -> Iterator[AuditRecordView]:
        # Return some mock records
        for i in range(min(limit, 10)):
            yield AuditRecordView(
                record_id=f"anon-{i:08d}",
                timestamp=start_time,
                event_type=event_types[0] if event_types else "DECISION",
                layer="conflict_detection",
                outcome="RESOLVED",
                content_hash=hashlib.sha256(f"content-{i}".encode()).hexdigest()[:16],
                redacted_fields=("user_id", "context", "raw_input"),
            )
    
    def get_outcomes(
        self,
        start_time: str,
        end_time: str,
        decision_types: Optional[Tuple[str, ...]] = None,
        limit: int = 1000,
    ) -> Iterator[OutcomeView]:
        for i in range(min(limit, 10)):
            yield OutcomeView(
                outcome_id=f"out-{i:08d}",
                timestamp=start_time,
                decision_type=decision_types[0] if decision_types else "CONFLICT_RESOLUTION",
                resolution_strategy="PRIORITY_BASED",
                success=True,
                time_to_resolution_ms=100 + i * 10,
                escalation_count=0,
                conflict_count=2,
                redacted_fields=("parties", "context"),
            )
    
    def get_conflict_graphs(
        self,
        start_time: str,
        end_time: str,
        limit: int = 100,
    ) -> Iterator[ConflictGraphView]:
        for i in range(min(limit, 5)):
            yield ConflictGraphView(
                graph_id=f"graph-{i:08d}",
                node_count=5 + i,
                edge_count=4 + i,
                edge_types=("CONFLICTS_WITH", "DEPENDS_ON"),
                is_cyclic=False,
                max_depth=3,
                connected_components=1,
            )
    
    def get_policy_versions(
        self,
        policy_type: Optional[str] = None,
        limit: int = 100,
    ) -> Iterator[PolicyVersionView]:
        for i in range(min(limit, 3)):
            yield PolicyVersionView(
                policy_id=f"policy-{i:04d}",
                version=i + 1,
                effective_from=f"2024-01-{i+1:02d}T00:00:00Z",
                effective_until=f"2024-01-{i+2:02d}T00:00:00Z" if i < 2 else None,
                policy_type=policy_type or "CONFLICT_RESOLUTION",
                policy_content_hash=hashlib.sha256(f"policy-{i}".encode()).hexdigest()[:16],
                change_reason="Policy update",
                authority_mappings_redacted=True,
            )
    
    def get_aggregate_statistics(
        self,
        metric_name: str,
        start_time: str,
        end_time: str,
        granularity: str = "day",
    ) -> Dict[str, float]:
        return {
            "mean": 0.75,
            "median": 0.72,
            "std_dev": 0.15,
            "min": 0.45,
            "max": 0.98,
            "count": 1000,
        }
