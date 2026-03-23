# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Policy Enforcement
# ═══════════════════════════════════════════════════════════════════════════════

"""
Policy enforcement engine.

Enforces policies with configurable actions.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Callable
import fnmatch


class EnforcementAction(Enum):
    """Actions to take on policy violation."""
    ALLOW = "allow"
    DENY = "deny"
    WARN = "warn"
    LOG = "log"
    ESCALATE = "escalate"
    REQUIRE_APPROVAL = "require_approval"


class EnforcementLevel(Enum):
    """Enforcement strictness levels."""
    STRICT = "strict"
    STANDARD = "standard"
    LENIENT = "lenient"


@dataclass
class EnforcementResult:
    """Result of policy enforcement."""
    allowed: bool
    action: EnforcementAction
    policy_id: str
    rule_id: Optional[str]
    message: str
    details: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class EnforcementRule:
    """Policy enforcement rule."""
    id: str
    policy_id: str
    pattern: str
    action: EnforcementAction
    conditions: Dict[str, Any] = field(default_factory=dict)
    priority: int = 0
    enabled: bool = True


class PolicyEnforcement:
    """
    Policy enforcement engine.
    
    Enforces policies and executes configured actions.
    """
    
    def __init__(self, level: EnforcementLevel = EnforcementLevel.STANDARD):
        self._level = level
        self._rules: Dict[str, EnforcementRule] = {}
        self._hooks: Dict[EnforcementAction, List[Callable]] = {a: [] for a in EnforcementAction}
        self._history: List[EnforcementResult] = []
        
        # Statistics
        self._stats = {
            "total_enforcements": 0,
            "allowed": 0,
            "denied": 0,
            "escalated": 0,
        }
    
    def enforce(
        self,
        action: str,
        context: Dict[str, Any],
    ) -> EnforcementResult:
        """
        Enforce policies for an action.
        
        Returns enforcement result.
        """
        self._stats["total_enforcements"] += 1
        
        # Find matching rules
        matching_rules = self._find_matching_rules(action)
        
        if not matching_rules:
            # No rules match - default behavior based on level
            if self._level == EnforcementLevel.STRICT:
                result = EnforcementResult(
                    allowed=False,
                    action=EnforcementAction.DENY,
                    policy_id="default",
                    rule_id=None,
                    message="No explicit policy allows this action",
                )
            else:
                result = EnforcementResult(
                    allowed=True,
                    action=EnforcementAction.ALLOW,
                    policy_id="default",
                    rule_id=None,
                    message="Action allowed by default",
                )
            
            self._record_result(result)
            return result
        
        # Sort by priority (higher priority first)
        matching_rules.sort(key=lambda r: r.priority, reverse=True)
        
        # Apply highest priority rule
        rule = matching_rules[0]
        
        # Check conditions
        conditions_met = self._check_conditions(rule.conditions, context)
        
        if not conditions_met:
            result = EnforcementResult(
                allowed=True,
                action=EnforcementAction.ALLOW,
                policy_id=rule.policy_id,
                rule_id=rule.id,
                message="Conditions not met, rule not applied",
            )
        else:
            allowed = rule.action in (EnforcementAction.ALLOW, EnforcementAction.WARN, EnforcementAction.LOG)
            result = EnforcementResult(
                allowed=allowed,
                action=rule.action,
                policy_id=rule.policy_id,
                rule_id=rule.id,
                message=f"Policy enforced: {rule.action.value}",
                details={"conditions": rule.conditions},
            )
        
        # Execute hooks
        self._execute_hooks(result)
        self._record_result(result)
        
        return result
    
    def _find_matching_rules(self, action: str) -> List[EnforcementRule]:
        """Find rules matching the action."""
        matching = []
        
        for rule in self._rules.values():
            if not rule.enabled:
                continue
            
            if fnmatch.fnmatch(action, rule.pattern):
                matching.append(rule)
        
        return matching
    
    def _check_conditions(
        self,
        conditions: Dict[str, Any],
        context: Dict[str, Any],
    ) -> bool:
        """Check if conditions are met."""
        if not conditions:
            return True
        
        for key, expected in conditions.items():
            actual = context.get(key)
            
            if isinstance(expected, dict):
                # Complex condition
                op = expected.get("op", "eq")
                value = expected.get("value")
                
                if op == "eq" and actual != value:
                    return False
                elif op == "ne" and actual == value:
                    return False
                elif op == "gt" and not (actual and actual > value):
                    return False
                elif op == "lt" and not (actual and actual < value):
                    return False
                elif op == "in" and actual not in value:
                    return False
            else:
                if actual != expected:
                    return False
        
        return True
    
    def _execute_hooks(self, result: EnforcementResult) -> None:
        """Execute action hooks."""
        for hook in self._hooks.get(result.action, []):
            try:
                hook(result)
            except Exception:
                pass
    
    def _record_result(self, result: EnforcementResult) -> None:
        """Record enforcement result."""
        self._history.append(result)
        
        if result.allowed:
            self._stats["allowed"] += 1
        else:
            self._stats["denied"] += 1
        
        if result.action == EnforcementAction.ESCALATE:
            self._stats["escalated"] += 1
    
    def add_rule(self, rule: EnforcementRule) -> None:
        """Add an enforcement rule."""
        self._rules[rule.id] = rule
    
    def add_hook(self, action: EnforcementAction, hook: Callable) -> None:
        """Add a hook for an action type."""
        self._hooks[action].append(hook)
    
    def set_level(self, level: EnforcementLevel) -> None:
        """Set enforcement level."""
        self._level = level
    
    def get_history(
        self,
        policy_id: Optional[str] = None,
        limit: int = 100,
    ) -> List[EnforcementResult]:
        """Get enforcement history."""
        history = self._history
        
        if policy_id:
            history = [r for r in history if r.policy_id == policy_id]
        
        return history[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get enforcement statistics."""
        return {
            **self._stats,
            "level": self._level.value,
            "total_rules": len(self._rules),
            "active_rules": len([r for r in self._rules.values() if r.enabled]),
            "by_action": {
                a.value: len([r for r in self._history if r.action == a])
                for a in EnforcementAction
            },
        }
