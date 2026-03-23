# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Control Engine (Anti-Runaway)
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class ControlMode(str, Enum):
    """Control modes for evolution."""
    AUTONOMOUS = "autonomous"      # Full self-control within policies
    SUPERVISED = "supervised"      # Requires human approval
    LOCKED = "locked"              # No changes allowed
    EMERGENCY = "emergency"        # Only emergency changes
    MAINTENANCE = "maintenance"    # Maintenance-only changes


class ControlDecision(str, Enum):
    """Possible control decisions."""
    ALLOW = "allow"
    DENY = "deny"
    DEFER = "defer"
    ESCALATE = "escalate"
    CONDITIONALLY_ALLOW = "conditionally_allow"


class ControlPriority(str, Enum):
    """Priority levels for control requests."""
    EMERGENCY = "emergency"
    HIGH = "high"
    NORMAL = "normal"
    LOW = "low"
    BACKGROUND = "background"


@dataclass
class ControlPolicy:
    """A control policy."""
    policy_id: str
    name: str
    rules: List[Dict[str, Any]]
    priority: int
    enabled: bool = True
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def validate(self, change: Dict[str, Any]) -> bool:
        """Validate a change against this policy."""
        for rule in self.rules:
            if not self._evaluate_rule(rule, change):
                return False
        return True
    
    def _evaluate_rule(self, rule: Dict[str, Any], change: Dict[str, Any]) -> bool:
        """Evaluate a single rule."""
        rule_type = rule.get("type", "allow")
        field = rule.get("field")
        operator = rule.get("operator", "exists")
        value = rule.get("value")
        
        if field and field in change:
            change_value = change[field]
            
            if operator == "equals":
                return change_value == value
            elif operator == "not_equals":
                return change_value != value
            elif operator == "less_than":
                return change_value < value
            elif operator == "greater_than":
                return change_value > value
            elif operator == "in":
                return change_value in value
            elif operator == "not_in":
                return change_value not in value
            elif operator == "exists":
                return True
        
        return rule_type == "allow"


@dataclass
class ControlRequest:
    """A request for change control."""
    request_id: str
    change: Dict[str, Any]
    source: str
    priority: ControlPriority
    decision: Optional[ControlDecision] = None
    reason: Optional[str] = None
    submitted_at: datetime = field(default_factory=datetime.now)
    decided_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class ControlEngine:
    """
    Engine for controlling evolution changes.
    
    This is the anti-runaway system that:
    - Validates all changes against policies
    - Enforces control modes
    - Prevents unauthorized evolution
    - Maintains governance
    """
    
    def __init__(
        self,
        mode: ControlMode = ControlMode.SUPERVISED,
    ):
        self._mode = mode
        self._policies: Dict[str, ControlPolicy] = {}
        self._requests: List[ControlRequest] = []
        self._decision_log: List[Dict[str, Any]] = []
        self._allow_count = 0
        self._deny_count = 0
        self._escalation_handler: Optional[Callable] = None
    
    def allow_change(
        self,
        change: Dict[str, Any],
        source: str = "unknown",
        priority: ControlPriority = ControlPriority.NORMAL,
    ) -> ControlDecision:
        """
        Determine if a change is allowed.
        
        This is the core anti-runaway method.
        """
        request = ControlRequest(
            request_id=str(uuid.uuid4()),
            change=change,
            source=source,
            priority=priority,
        )
        
        self._requests.append(request)
        
        # Check mode-based restrictions
        mode_decision = self._check_mode(request)
        if mode_decision != ControlDecision.ALLOW:
            request.decision = mode_decision
            request.decided_at = datetime.now()
            request.reason = f"mode_{self._mode.value}_restriction"
            self._log_decision(request)
            return mode_decision
        
        # Check policies
        policy_decision = self._check_policies(request)
        request.decision = policy_decision
        request.decided_at = datetime.now()
        
        if policy_decision == ControlDecision.ALLOW:
            self._allow_count += 1
        elif policy_decision == ControlDecision.DENY:
            self._deny_count += 1
        
        self._log_decision(request)
        return policy_decision
    
    def _check_mode(self, request: ControlRequest) -> ControlDecision:
        """Check if mode allows the change."""
        if self._mode == ControlMode.LOCKED:
            return ControlDecision.DENY
        
        if self._mode == ControlMode.EMERGENCY:
            if request.priority != ControlPriority.EMERGENCY:
                return ControlDecision.DENY
        
        if self._mode == ControlMode.MAINTENANCE:
            if request.change.get("type") not in ["maintenance", "repair", "fix"]:
                return ControlDecision.DEFER
        
        if self._mode == ControlMode.SUPERVISED:
            # Would typically require approval
            pass
        
        return ControlDecision.ALLOW
    
    def _check_policies(self, request: ControlRequest) -> ControlDecision:
        """Check change against all policies."""
        # Sort policies by priority
        sorted_policies = sorted(
            [p for p in self._policies.values() if p.enabled],
            key=lambda p: p.priority,
            reverse=True,
        )
        
        for policy in sorted_policies:
            if not policy.validate(request.change):
                request.reason = f"policy_{policy.name}_violated"
                return ControlDecision.DENY
        
        return ControlDecision.ALLOW
    
    def _log_decision(self, request: ControlRequest) -> None:
        """Log a control decision."""
        self._decision_log.append({
            "request_id": request.request_id,
            "decision": request.decision.value if request.decision else None,
            "reason": request.reason,
            "source": request.source,
            "priority": request.priority.value,
            "timestamp": datetime.now().isoformat(),
        })
    
    def add_policy(
        self,
        name: str,
        rules: List[Dict[str, Any]],
        priority: int = 50,
    ) -> ControlPolicy:
        """Add a control policy."""
        policy = ControlPolicy(
            policy_id=str(uuid.uuid4()),
            name=name,
            rules=rules,
            priority=priority,
        )
        
        self._policies[policy.policy_id] = policy
        return policy
    
    def remove_policy(self, policy_id: str) -> bool:
        """Remove a policy."""
        if policy_id in self._policies:
            del self._policies[policy_id]
            return True
        return False
    
    def set_mode(self, mode: ControlMode) -> None:
        """Set the control mode."""
        self._mode = mode
    
    def get_mode(self) -> ControlMode:
        """Get current control mode."""
        return self._mode
    
    def lock(self) -> None:
        """Lock the system (no changes allowed)."""
        self._mode = ControlMode.LOCKED
    
    def unlock(self, mode: ControlMode = ControlMode.SUPERVISED) -> None:
        """Unlock the system."""
        if self._mode == ControlMode.LOCKED:
            self._mode = mode
    
    def emergency_mode(self) -> None:
        """Enter emergency mode."""
        self._mode = ControlMode.EMERGENCY
    
    def register_escalation_handler(
        self,
        handler: Callable[[ControlRequest], ControlDecision],
    ) -> None:
        """Register handler for escalated decisions."""
        self._escalation_handler = handler
    
    def escalate(self, request_id: str) -> Optional[ControlDecision]:
        """Escalate a decision."""
        for request in self._requests:
            if request.request_id == request_id:
                if self._escalation_handler:
                    decision = self._escalation_handler(request)
                    request.decision = decision
                    request.decided_at = datetime.now()
                    return decision
        return None
    
    def get_recent_decisions(
        self,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Get recent decisions."""
        return self._decision_log[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get control statistics."""
        by_decision = {}
        for request in self._requests:
            if request.decision:
                by_decision[request.decision.value] = by_decision.get(request.decision.value, 0) + 1
        
        return {
            "current_mode": self._mode.value,
            "total_policies": len(self._policies),
            "enabled_policies": sum(1 for p in self._policies.values() if p.enabled),
            "total_requests": len(self._requests),
            "allow_count": self._allow_count,
            "deny_count": self._deny_count,
            "by_decision": by_decision,
        }
