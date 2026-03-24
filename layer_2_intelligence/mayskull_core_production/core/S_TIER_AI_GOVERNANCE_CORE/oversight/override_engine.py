# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Override Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Override engine.

Manages authorized overrides of AI decisions.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Callable


class OverrideType(Enum):
    """Types of overrides."""
    DECISION = "decision"
    POLICY = "policy"
    CONSTRAINT = "constraint"
    LIMIT = "limit"
    PRIORITY = "priority"
    EMERGENCY = "emergency"


class OverrideStatus(Enum):
    """Status of override."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    ACTIVE = "active"
    EXPIRED = "expired"
    REVOKED = "revoked"


class OverrideScope(Enum):
    """Scope of override."""
    SINGLE = "single"
    TEMPORARY = "temporary"
    SESSION = "session"
    PERMANENT = "permanent"


@dataclass
class Override:
    """Override record."""
    id: str
    override_type: OverrideType
    target: str
    original_value: Any
    override_value: Any
    scope: OverrideScope
    status: OverrideStatus
    requested_by: str
    approved_by: Optional[str]
    reason: str
    created: datetime
    expires: Optional[datetime] = None
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OverridePolicy:
    """Policy for override authorization."""
    id: str
    override_type: OverrideType
    required_authority: str
    requires_approval: bool
    max_duration_hours: int
    audit_required: bool = True


class OverrideEngine:
    """
    Override engine.
    
    Manages authorized overrides with controls.
    """
    
    def __init__(self):
        self._overrides: Dict[str, Override] = {}
        self._policies: Dict[str, OverridePolicy] = {}
        self._override_counter = 0
        
        # Callbacks
        self._on_override: List[Callable] = []
        
        # Initialize default policies
        self._init_default_policies()
        
        # Statistics
        self._stats = {
            "total_requests": 0,
            "approved": 0,
            "rejected": 0,
            "active": 0,
        }
    
    def _init_default_policies(self) -> None:
        """Initialize default override policies."""
        defaults = [
            OverridePolicy(
                id="decision_override",
                override_type=OverrideType.DECISION,
                required_authority="supervisor",
                requires_approval=True,
                max_duration_hours=24,
            ),
            OverridePolicy(
                id="policy_override",
                override_type=OverrideType.POLICY,
                required_authority="director",
                requires_approval=True,
                max_duration_hours=72,
            ),
            OverridePolicy(
                id="constraint_override",
                override_type=OverrideType.CONSTRAINT,
                required_authority="executive",
                requires_approval=True,
                max_duration_hours=24,
            ),
            OverridePolicy(
                id="limit_override",
                override_type=OverrideType.LIMIT,
                required_authority="manager",
                requires_approval=True,
                max_duration_hours=48,
            ),
            OverridePolicy(
                id="emergency_override",
                override_type=OverrideType.EMERGENCY,
                required_authority="on_call",
                requires_approval=False,  # Immediate, reviewed after
                max_duration_hours=4,
            ),
        ]
        
        for policy in defaults:
            self._policies[policy.id] = policy
    
    def request_override(
        self,
        override_type: OverrideType,
        target: str,
        original_value: Any,
        override_value: Any,
        scope: OverrideScope,
        requested_by: str,
        reason: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Override:
        """Request an override."""
        self._override_counter += 1
        self._stats["total_requests"] += 1
        
        # Find applicable policy
        policy = self._find_policy(override_type)
        
        # Determine initial status
        if policy and not policy.requires_approval:
            status = OverrideStatus.ACTIVE
            self._stats["approved"] += 1
            self._stats["active"] += 1
        else:
            status = OverrideStatus.PENDING
        
        override = Override(
            id=f"OVR-{self._override_counter:06d}",
            override_type=override_type,
            target=target,
            original_value=original_value,
            override_value=override_value,
            scope=scope,
            status=status,
            requested_by=requested_by,
            approved_by=requested_by if status == OverrideStatus.ACTIVE else None,
            reason=reason,
            created=datetime.now(),
            context=context or {},
        )
        
        self._overrides[override.id] = override
        
        if status == OverrideStatus.ACTIVE:
            self._notify_override(override)
        
        return override
    
    def _find_policy(self, override_type: OverrideType) -> Optional[OverridePolicy]:
        """Find policy for override type."""
        for policy in self._policies.values():
            if policy.override_type == override_type:
                return policy
        return None
    
    def approve_override(
        self,
        override_id: str,
        approved_by: str,
        duration_hours: Optional[int] = None,
    ) -> Optional[Override]:
        """Approve an override request."""
        if override_id not in self._overrides:
            return None
        
        override = self._overrides[override_id]
        
        if override.status != OverrideStatus.PENDING:
            return override
        
        policy = self._find_policy(override.override_type)
        
        # Set expiry
        if duration_hours or (policy and policy.max_duration_hours):
            hours = duration_hours or policy.max_duration_hours
            from datetime import timedelta
            override.expires = datetime.now() + timedelta(hours=hours)
        
        override.status = OverrideStatus.ACTIVE
        override.approved_by = approved_by
        
        self._stats["approved"] += 1
        self._stats["active"] += 1
        
        self._notify_override(override)
        
        return override
    
    def reject_override(
        self,
        override_id: str,
        rejected_by: str,
        reason: Optional[str] = None,
    ) -> Optional[Override]:
        """Reject an override request."""
        if override_id not in self._overrides:
            return None
        
        override = self._overrides[override_id]
        
        if override.status != OverrideStatus.PENDING:
            return override
        
        override.status = OverrideStatus.REJECTED
        self._stats["rejected"] += 1
        
        return override
    
    def revoke_override(
        self,
        override_id: str,
        revoked_by: str,
        reason: str,
    ) -> Optional[Override]:
        """Revoke an active override."""
        if override_id not in self._overrides:
            return None
        
        override = self._overrides[override_id]
        
        if override.status != OverrideStatus.ACTIVE:
            return override
        
        override.status = OverrideStatus.REVOKED
        self._stats["active"] -= 1
        
        return override
    
    def _notify_override(self, override: Override) -> None:
        """Notify callbacks of active override."""
        for callback in self._on_override:
            try:
                callback(override)
            except Exception:
                pass
    
    def check_expired(self) -> List[Override]:
        """Check for expired overrides."""
        expired = []
        now = datetime.now()
        
        for override in self._overrides.values():
            if override.status == OverrideStatus.ACTIVE:
                if override.expires and override.expires < now:
                    override.status = OverrideStatus.EXPIRED
                    expired.append(override)
                    self._stats["active"] -= 1
        
        return expired
    
    def get_active_override(self, target: str) -> Optional[Override]:
        """Get active override for a target."""
        for override in self._overrides.values():
            if override.target == target and override.status == OverrideStatus.ACTIVE:
                # Check expiry
                if override.expires and override.expires < datetime.now():
                    override.status = OverrideStatus.EXPIRED
                    self._stats["active"] -= 1
                    continue
                return override
        return None
    
    def get_effective_value(self, target: str, default: Any) -> Any:
        """Get effective value considering active overrides."""
        override = self.get_active_override(target)
        
        if override:
            return override.override_value
        
        return default
    
    def add_policy(self, policy: OverridePolicy) -> None:
        """Add an override policy."""
        self._policies[policy.id] = policy
    
    def on_override(self, callback: Callable) -> None:
        """Register callback for override events."""
        self._on_override.append(callback)
    
    def get_override(self, override_id: str) -> Optional[Override]:
        """Get an override by ID."""
        return self._overrides.get(override_id)
    
    def get_pending(self) -> List[Override]:
        """Get pending override requests."""
        return [o for o in self._overrides.values() if o.status == OverrideStatus.PENDING]
    
    def get_active(self) -> List[Override]:
        """Get active overrides."""
        self.check_expired()
        return [o for o in self._overrides.values() if o.status == OverrideStatus.ACTIVE]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get override engine statistics."""
        self.check_expired()
        
        return {
            **self._stats,
            "policies": len(self._policies),
            "pending": len(self.get_pending()),
            "by_type": {
                t.value: len([o for o in self._overrides.values() if o.override_type == t])
                for t in OverrideType
            },
            "approval_rate": (
                self._stats["approved"] / self._stats["total_requests"]
                if self._stats["total_requests"] > 0
                else 0
            ),
        }
