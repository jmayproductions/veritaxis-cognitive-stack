"""
Approval Models - Governance Structures for Human-Approved Learning

This module defines data structures for the human approval system that
allows intervention WITHOUT violating determinism or auditability.

GOVERNANCE PHILOSOPHY:
- Humans approve changes, not outcomes
- No retroactive mutation of decisions
- Every approval creates a new version
- Every rejection is recorded
- Silence is not consent

Author: ITT++ Deterministic Decision Engine - Governance Layer
Version: 1.0.0
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import List, Dict, Set, Optional, Any
import hashlib


# ============================================================================
# APPROVAL ACTIONS
# ============================================================================

class ApprovalAction(Enum):
    """
    Legal approval actions.
    
    DESIGN PRINCIPLE:
    Only 5 actions are permitted. This is constitutional design.
    """
    
    APPROVE_SUGGESTION = "approve_suggestion"
    REJECT_SUGGESTION = "reject_suggestion"
    REQUEST_MORE_EVIDENCE = "request_more_evidence"
    DEFER_DECISION = "defer_decision"
    ROLLBACK_TO_VERSION = "rollback_to_version"


class ApprovalStatus(Enum):
    """Status of an approval request."""
    
    PENDING = "pending"  # Awaiting review
    APPROVED = "approved"  # Approved and activated
    REJECTED = "rejected"  # Rejected, no action taken
    DEFERRED = "deferred"  # Deferred to later
    MORE_EVIDENCE_NEEDED = "more_evidence_needed"  # Needs more data
    EXPIRED = "expired"  # Time limit passed


class VersionStatus(Enum):
    """Status of a policy version."""
    
    DRAFT = "draft"  # Being prepared
    PENDING_ACTIVATION = "pending_activation"  # Approved, not yet active
    ACTIVE = "active"  # Currently active
    SUPERSEDED = "superseded"  # Replaced by newer version
    ROLLED_BACK = "rolled_back"  # Rolled back to earlier version


class RiskLevel(Enum):
    """Risk level of a change."""
    
    MINIMAL = "minimal"  # Low impact, low risk
    LOW = "low"  # Some impact, low risk
    MODERATE = "moderate"  # Notable impact, moderate risk
    HIGH = "high"  # Significant impact, high risk
    CRITICAL = "critical"  # System-wide impact, critical risk


# ============================================================================
# REVIEWER IDENTITY
# ============================================================================

@dataclass(frozen=True)
class ReviewerIdentity:
    """
    Identity of a human reviewer.
    
    DESIGN PRINCIPLE:
    Explicit identity with authorization level. No anonymous approvals.
    """
    
    reviewer_id: str
    reviewer_name: str
    reviewer_role: str  # "admin", "operator", "auditor", etc.
    
    # Authorization
    authorized_actions: List[ApprovalAction]
    max_risk_level: RiskLevel
    
    # Audit
    identity_hash: str  # Hash of credentials
    verified: bool = False


@dataclass(frozen=True)
class ReviewerSignature:
    """
    Cryptographic signature from reviewer.
    
    DESIGN PRINCIPLE:
    Non-repudiation. Reviewers cannot deny approvals.
    """
    
    signature_id: str
    signature_timestamp: datetime
    reviewer_id: str
    signed_content_hash: str
    signature_data: str  # Would be actual crypto signature in production


# ============================================================================
# APPROVAL REQUEST
# ============================================================================

@dataclass(frozen=True)
class ApprovalRequest:
    """
    Request for human approval of a learning suggestion.
    
    DESIGN PRINCIPLE:
    All context needed for informed decision is provided.
    """
    
    # Identity
    request_id: str
    request_timestamp: datetime
    
    # Subject
    suggestion_id: str
    suggestion_summary: str
    
    # Context
    change_type: str
    target_entity_id: str
    current_value: float
    suggested_value: float
    
    # Risk assessment
    risk_level: RiskLevel
    risk_explanation: str
    
    # Impact
    affected_entities: List[str]
    scope_description: str
    
    # Evidence
    supporting_evidence: List[str]  # Evidence IDs
    confidence_score: float  # How confident is the system? (0.0-1.0)
    
    # Urgency
    priority: float  # 0.0-1.0
    expires_at: Optional[datetime] = None
    
    # Status
    status: ApprovalStatus = ApprovalStatus.PENDING


@dataclass
class ApprovalDecision:
    """
    Human decision on an approval request.
    
    DESIGN PRINCIPLE:
    Every decision is recorded, even rejections.
    """
    
    # Identity
    decision_id: str
    decision_timestamp: datetime
    
    # Request
    request_id: str
    suggestion_id: str
    
    # Decision
    action: ApprovalAction
    reviewer: ReviewerIdentity
    
    # Rationale
    decision_rationale: str
    risk_acknowledgement: str
    
    # Conditions (if approved)
    activation_conditions: Dict[str, Any] = field(default_factory=dict)
    rollback_policy: Optional[str] = None
    
    # Signature
    signature: Optional[ReviewerSignature] = None
    
    # Audit
    audit_hash: str = ""


# ============================================================================
# POLICY VERSIONING
# ============================================================================

@dataclass(frozen=True)
class PolicyChange:
    """
    A single change in a policy version.
    
    DESIGN PRINCIPLE:
    Changes are atomic and reversible.
    """
    
    change_id: str
    change_timestamp: datetime
    
    # What changed
    change_type: str  # "confidence_adjustment", "weight_update", etc.
    target_entity_id: str
    
    # Values
    old_value: Any
    new_value: Any
    
    # Source
    source_suggestion_id: str
    approved_by: str
    
    # Justification
    change_justification: str
    
    # Bounds
    bounded: bool = True
    min_value: Optional[float] = None
    max_value: Optional[float] = None


@dataclass
class PolicyVersion:
    """
    A version of system policy.
    
    DESIGN PRINCIPLE:
    Versions are immutable once activated. Rollback creates new version.
    """
    
    # Identity
    version_id: str
    version_number: int
    version_timestamp: datetime
    
    # Lineage
    parent_version_id: Optional[str] = None
    is_rollback: bool = False
    rolled_back_from: Optional[str] = None
    
    # Changes
    changes: List[PolicyChange] = field(default_factory=list)
    change_summary: str = ""
    
    # Approval
    approved_by: str = ""
    approval_decision_id: str = ""
    approval_reason: str = ""
    risk_acknowledgement: str = ""
    
    # Activation
    status: VersionStatus = VersionStatus.DRAFT
    activation_timestamp: Optional[datetime] = None
    activation_conditions: Dict[str, Any] = field(default_factory=dict)
    
    # Rollback
    rollback_policy: Optional[str] = None
    superseded_by: Optional[str] = None
    
    # Audit
    audit_hash: str = ""
    
    def compute_audit_hash(self) -> str:
        """Compute audit hash for version."""
        content = (
            f"{self.version_id}_{self.version_number}_{self.version_timestamp.isoformat()}_"
            f"{self.parent_version_id}_{len(self.changes)}_{self.approved_by}"
        )
        hash_obj = hashlib.sha256(content.encode())
        return hash_obj.hexdigest()


@dataclass
class VersionGraph:
    """
    Graph of all policy versions.
    
    DESIGN PRINCIPLE:
    Version history must be navigable and provable.
    """
    
    # Versions
    versions: Dict[str, PolicyVersion] = field(default_factory=dict)
    
    # Graph
    children: Dict[str, List[str]] = field(default_factory=dict)  # version_id -> child version_ids
    
    # Active
    active_version_id: Optional[str] = None
    
    def add_version(self, version: PolicyVersion):
        """Add version to graph."""
        self.versions[version.version_id] = version
        
        if version.parent_version_id:
            if version.parent_version_id not in self.children:
                self.children[version.parent_version_id] = []
            self.children[version.parent_version_id].append(version.version_id)
    
    def get_lineage(self, version_id: str) -> List[str]:
        """Get lineage from root to version."""
        lineage = []
        current = version_id
        
        while current:
            lineage.insert(0, current)
            version = self.versions.get(current)
            if not version:
                break
            current = version.parent_version_id
        
        return lineage
    
    def get_active_version(self) -> Optional[PolicyVersion]:
        """Get currently active version."""
        if self.active_version_id:
            return self.versions.get(self.active_version_id)
        return None


# ============================================================================
# EXPLAINABILITY DIFF
# ============================================================================

@dataclass(frozen=True)
class ValueDiff:
    """
    Difference between two values.
    
    DESIGN PRINCIPLE:
    Diffs are deterministic and human-readable.
    """
    
    entity_id: str
    entity_type: str
    property_name: str
    
    # Values
    before_value: Any
    after_value: Any
    
    # Change
    change_magnitude: float
    change_direction: str  # "increase", "decrease", "no_change"
    
    # Bounded?
    bounded: bool = True
    min_bound: Optional[float] = None
    max_bound: Optional[float] = None


@dataclass(frozen=True)
class ScopeDiff:
    """
    Scope of impact from a change.
    
    DESIGN PRINCIPLE:
    Show not just what changes, but what stays the same.
    """
    
    # Affected
    affected_entities: List[str]
    affected_count: int
    
    # Unaffected
    unaffected_entities: List[str]
    unaffected_count: int
    
    # Total
    total_entities: int
    impact_percentage: float


@dataclass(frozen=True)
class RiskDiff:
    """
    Change in risk profile.
    
    DESIGN PRINCIPLE:
    Risk must be quantified before and after.
    """
    
    risk_dimension: str  # "accuracy", "bias", "volatility", etc.
    
    # Before
    risk_before: float  # 0.0-1.0
    risk_before_explanation: str
    
    # After
    risk_after: float  # 0.0-1.0
    risk_after_explanation: str
    
    # Delta
    risk_delta: float
    risk_direction: str  # "increased", "decreased", "unchanged"


@dataclass(frozen=True)
class ExplainabilityDiff:
    """
    Complete explainability diff for a change.
    
    DESIGN PRINCIPLE:
    Humans need to see EXACTLY what would change and why.
    """
    
    # Identity
    diff_id: str
    diff_timestamp: datetime
    
    # Subject
    suggestion_id: str
    change_summary: str
    
    # Value changes
    value_diffs: List[ValueDiff]
    
    # Scope
    scope_diff: ScopeDiff
    
    # Risk changes
    risk_diffs: List[RiskDiff]
    
    # Constraints
    bounded: bool
    constraints_preserved: List[str]
    constraints_violated: List[str]
    
    # Reversibility
    reversible: bool
    rollback_cost: float  # 0.0-1.0
    
    # Confidence
    confidence_in_diff: float  # How sure are we this is accurate? (0.0-1.0)
    
    # Human-readable summary
    human_summary: str


# ============================================================================
# APPROVAL EVENT
# ============================================================================

@dataclass(frozen=True)
class ApprovalEvent:
    """
    Complete record of an approval event.
    
    DESIGN PRINCIPLE:
    Every approval is an event in an immutable ledger.
    """
    
    # Identity
    approval_event_id: str
    event_timestamp: datetime
    
    # Subject
    suggestion_id: str
    request_id: str
    
    # Action
    action_taken: ApprovalAction
    
    # Reviewer
    reviewer_identity: ReviewerIdentity
    decision_rationale: str
    
    # Diff
    diff_summary: ExplainabilityDiff
    
    # Version (if approved)
    version_created: Optional[str] = None
    
    # Rollback (if rollback)
    rollback_reference: Optional[str] = None
    rolled_back_to: Optional[str] = None
    
    # Audit
    audit_link: str = ""
    signature: Optional[ReviewerSignature] = None


# ============================================================================
# APPROVAL POLICY
# ============================================================================

@dataclass
class ApprovalPolicy:
    """
    Policy governing approval requirements.
    
    DESIGN PRINCIPLE:
    Approval requirements are explicit and enforced.
    """
    
    # Risk-based approval
    require_approval_for_risk: Dict[RiskLevel, bool] = field(default_factory=lambda: {
        RiskLevel.MINIMAL: False,
        RiskLevel.LOW: True,
        RiskLevel.MODERATE: True,
        RiskLevel.HIGH: True,
        RiskLevel.CRITICAL: True,
    })
    
    # Multi-reviewer requirements
    require_multiple_reviewers: Dict[RiskLevel, int] = field(default_factory=lambda: {
        RiskLevel.MINIMAL: 1,
        RiskLevel.LOW: 1,
        RiskLevel.MODERATE: 1,
        RiskLevel.HIGH: 2,
        RiskLevel.CRITICAL: 3,
    })
    
    # Timeout policy
    approval_timeout_days: int = 30
    defer_max_count: int = 3
    
    # Auto-actions
    auto_reject_on_timeout: bool = False
    auto_expire_on_timeout: bool = True
    
    # Constraints
    allow_emergency_rollback: bool = True
    require_signature: bool = True
    require_risk_acknowledgement: bool = True


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def generate_approval_request_id(suggestion_id: str, timestamp: datetime) -> str:
    """Generate unique ID for approval request."""
    content = f"approval_request_{suggestion_id}_{timestamp.isoformat()}"
    hash_obj = hashlib.sha256(content.encode())
    return f"req_{hash_obj.hexdigest()[:16]}"


def generate_approval_event_id(request_id: str, action: ApprovalAction, timestamp: datetime) -> str:
    """Generate unique ID for approval event."""
    content = f"approval_event_{request_id}_{action.value}_{timestamp.isoformat()}"
    hash_obj = hashlib.sha256(content.encode())
    return f"event_{hash_obj.hexdigest()[:16]}"


def generate_version_id(parent_version_id: Optional[str], version_number: int, timestamp: datetime) -> str:
    """Generate unique ID for policy version."""
    content = f"version_{parent_version_id}_{version_number}_{timestamp.isoformat()}"
    hash_obj = hashlib.sha256(content.encode())
    return f"v{version_number}_{hash_obj.hexdigest()[:12]}"


def generate_diff_id(suggestion_id: str, timestamp: datetime) -> str:
    """Generate unique ID for explainability diff."""
    content = f"diff_{suggestion_id}_{timestamp.isoformat()}"
    hash_obj = hashlib.sha256(content.encode())
    return f"diff_{hash_obj.hexdigest()[:16]}"


def assess_risk_level(
    change_magnitude: float,
    affected_entity_count: int,
    confidence: float
) -> RiskLevel:
    """
    Assess risk level of a change.
    
    Args:
        change_magnitude: How big is the change? (0.0-1.0)
        affected_entity_count: How many entities affected?
        confidence: How confident are we? (0.0-1.0)
    
    Returns:
        RiskLevel
    """
    # Compute risk score
    risk_score = (
        change_magnitude * 0.4 +
        (affected_entity_count / 100.0) * 0.3 +
        (1.0 - confidence) * 0.3
    )
    
    if risk_score < 0.2:
        return RiskLevel.MINIMAL
    elif risk_score < 0.4:
        return RiskLevel.LOW
    elif risk_score < 0.6:
        return RiskLevel.MODERATE
    elif risk_score < 0.8:
        return RiskLevel.HIGH
    else:
        return RiskLevel.CRITICAL


def compute_change_direction(old_value: float, new_value: float) -> str:
    """Compute direction of change."""
    if new_value > old_value:
        return "increase"
    elif new_value < old_value:
        return "decrease"
    else:
        return "no_change"


def verify_reviewer_authorization(
    reviewer: ReviewerIdentity,
    action: ApprovalAction,
    risk_level: RiskLevel
) -> bool:
    """
    Verify reviewer is authorized for action at risk level.
    
    Returns:
        True if authorized, False otherwise
    """
    # Check action authorization
    if action not in reviewer.authorized_actions:
        return False
    
    # Check risk level authorization
    risk_levels = [RiskLevel.MINIMAL, RiskLevel.LOW, RiskLevel.MODERATE, RiskLevel.HIGH, RiskLevel.CRITICAL]
    max_risk_index = risk_levels.index(reviewer.max_risk_level)
    action_risk_index = risk_levels.index(risk_level)
    
    if action_risk_index > max_risk_index:
        return False
    
    return True
