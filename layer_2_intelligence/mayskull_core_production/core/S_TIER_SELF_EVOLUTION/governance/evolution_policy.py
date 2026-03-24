# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Evolution Policy
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class PolicyType(str, Enum):
    """Types of evolution policies."""
    RESTRICTIVE = "restrictive"    # Strict constraints
    PERMISSIVE = "permissive"      # Loose constraints
    ADAPTIVE = "adaptive"          # Context-dependent
    GRADUATED = "graduated"        # Escalating permissions
    CONDITIONAL = "conditional"    # Condition-based


class PolicyDecision(str, Enum):
    """Policy decisions."""
    ALLOW = "allow"
    DENY = "deny"
    REVIEW = "review"
    DEFER = "defer"
    ESCALATE = "escalate"


@dataclass
class PolicyViolation:
    """A policy violation."""
    violation_id: str
    policy_name: str
    rule_violated: str
    action_attempted: str
    severity: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class PolicyRule:
    """A policy rule."""
    rule_id: str
    name: str
    condition: Callable[[Dict[str, Any]], bool]
    decision: PolicyDecision
    priority: int = 0


class EvolutionPolicy:
    """
    Policy engine for evolution governance.
    
    Controls:
    - What can evolve
    - When evolution is allowed
    - How evolution must occur
    - What requires approval
    """
    
    def __init__(self, policy_type: PolicyType = PolicyType.ADAPTIVE):
        self._policy_type = policy_type
        self._rules: List[PolicyRule] = []
        self._violations: List[PolicyViolation] = []
        self._decisions: List[Dict[str, Any]] = []
        self._rate_limits: Dict[str, int] = {}
        self._action_counts: Dict[str, int] = {}
    
    def add_rule(
        self,
        name: str,
        condition: Callable[[Dict[str, Any]], bool],
        decision: PolicyDecision,
        priority: int = 0,
    ) -> PolicyRule:
        """Add a policy rule."""
        rule = PolicyRule(
            rule_id=str(uuid.uuid4()),
            name=name,
            condition=condition,
            decision=decision,
            priority=priority,
        )
        self._rules.append(rule)
        self._rules.sort(key=lambda r: r.priority, reverse=True)
        return rule
    
    def set_rate_limit(self, action: str, max_per_hour: int) -> None:
        """Set rate limit for an action."""
        self._rate_limits[action] = max_per_hour
    
    def evaluate(self, context: Dict[str, Any]) -> PolicyDecision:
        """Evaluate policy for a context."""
        action = context.get("action", "unknown")
        
        # Check rate limit
        if action in self._rate_limits:
            current = self._action_counts.get(action, 0)
            if current >= self._rate_limits[action]:
                self._record_violation(
                    "rate_limit",
                    f"Rate limit exceeded for {action}",
                    action,
                    "high",
                )
                return PolicyDecision.DENY
        
        # Evaluate rules in priority order
        for rule in self._rules:
            try:
                if rule.condition(context):
                    decision = rule.decision
                    self._decisions.append({
                        "rule": rule.name,
                        "decision": decision.value,
                        "context": context,
                        "timestamp": datetime.now().isoformat(),
                    })
                    
                    # Update action count
                    if decision == PolicyDecision.ALLOW:
                        self._action_counts[action] = self._action_counts.get(action, 0) + 1
                    
                    return decision
            except Exception:
                continue
        
        # Default based on policy type
        return self._default_decision()
    
    def _default_decision(self) -> PolicyDecision:
        """Get default decision based on policy type."""
        defaults = {
            PolicyType.RESTRICTIVE: PolicyDecision.DENY,
            PolicyType.PERMISSIVE: PolicyDecision.ALLOW,
            PolicyType.ADAPTIVE: PolicyDecision.REVIEW,
            PolicyType.GRADUATED: PolicyDecision.REVIEW,
            PolicyType.CONDITIONAL: PolicyDecision.DEFER,
        }
        return defaults.get(self._policy_type, PolicyDecision.REVIEW)
    
    def _record_violation(
        self,
        policy_name: str,
        rule_violated: str,
        action: str,
        severity: str,
    ) -> None:
        """Record a policy violation."""
        violation = PolicyViolation(
            violation_id=str(uuid.uuid4()),
            policy_name=policy_name,
            rule_violated=rule_violated,
            action_attempted=action,
            severity=severity,
        )
        self._violations.append(violation)
    
    def check_evolution(
        self,
        evolution_type: str,
        target: str,
        risk_level: float,
    ) -> PolicyDecision:
        """Check if evolution is allowed."""
        context = {
            "action": "evolution",
            "type": evolution_type,
            "target": target,
            "risk": risk_level,
        }
        
        return self.evaluate(context)
    
    def get_violations(
        self,
        severity: Optional[str] = None,
    ) -> List[PolicyViolation]:
        """Get policy violations."""
        if severity:
            return [v for v in self._violations if v.severity == severity]
        return self._violations.copy()
    
    def reset_rate_limits(self) -> None:
        """Reset rate limit counters."""
        self._action_counts = {}
    
    def get_stats(self) -> Dict[str, Any]:
        """Get policy statistics."""
        by_decision = {}
        for d in self._decisions:
            decision = d["decision"]
            by_decision[decision] = by_decision.get(decision, 0) + 1
        
        return {
            "policy_type": self._policy_type.value,
            "total_rules": len(self._rules),
            "total_decisions": len(self._decisions),
            "total_violations": len(self._violations),
            "by_decision": by_decision,
            "rate_limits": self._rate_limits,
        }
