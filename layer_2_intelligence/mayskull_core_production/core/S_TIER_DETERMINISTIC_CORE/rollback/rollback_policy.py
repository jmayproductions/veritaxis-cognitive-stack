# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Rollback Policy
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
import uuid


class RollbackTrigger(str, Enum):
    """Triggers for automatic rollback."""
    ERROR = "error"             # On any error
    VALIDATION_FAILURE = "validation_failure"
    TIMEOUT = "timeout"
    THRESHOLD_EXCEEDED = "threshold_exceeded"
    MANUAL = "manual"
    CONDITION = "condition"     # Custom condition


@dataclass
class PolicyRule:
    """A single policy rule."""
    rule_id: str
    trigger: RollbackTrigger
    target_point: Optional[str] = None
    condition: Optional[Callable[[Dict[str, Any]], bool]] = None
    enabled: bool = True
    priority: int = 0


@dataclass
class PolicyMatch:
    """Record of a policy match."""
    match_id: str
    rule_id: str
    trigger: RollbackTrigger
    matched_at: datetime
    context: Dict[str, Any]
    action_taken: str


class RollbackPolicy:
    """
    Defines policies for automatic rollback.
    
    Supports:
    - Error-based triggers
    - Condition-based triggers
    - Threshold triggers
    """
    
    def __init__(self):
        self._rules: Dict[str, PolicyRule] = {}
        self._matches: List[PolicyMatch] = []
        self._default_point: Optional[str] = None
    
    def add_rule(
        self,
        trigger: RollbackTrigger,
        target_point: Optional[str] = None,
        condition: Optional[Callable[[Dict[str, Any]], bool]] = None,
        priority: int = 0,
    ) -> PolicyRule:
        """Add a policy rule."""
        rule = PolicyRule(
            rule_id=str(uuid.uuid4()),
            trigger=trigger,
            target_point=target_point or self._default_point,
            condition=condition,
            priority=priority,
        )
        
        self._rules[rule.rule_id] = rule
        return rule
    
    def remove_rule(self, rule_id: str) -> bool:
        """Remove a policy rule."""
        if rule_id in self._rules:
            del self._rules[rule_id]
            return True
        return False
    
    def enable_rule(self, rule_id: str) -> bool:
        """Enable a policy rule."""
        if rule_id in self._rules:
            self._rules[rule_id].enabled = True
            return True
        return False
    
    def disable_rule(self, rule_id: str) -> bool:
        """Disable a policy rule."""
        if rule_id in self._rules:
            self._rules[rule_id].enabled = False
            return True
        return False
    
    def set_default_point(self, point_id: str) -> None:
        """Set the default rollback point."""
        self._default_point = point_id
    
    def evaluate(
        self,
        trigger: RollbackTrigger,
        context: Optional[Dict[str, Any]] = None,
    ) -> Optional[PolicyRule]:
        """
        Evaluate policies for a trigger.
        
        Returns:
            Matching rule or None
        """
        context = context or {}
        
        # Get rules for this trigger, sorted by priority
        matching_rules = [
            rule for rule in self._rules.values()
            if rule.trigger == trigger and rule.enabled
        ]
        matching_rules.sort(key=lambda r: r.priority, reverse=True)
        
        for rule in matching_rules:
            if rule.condition:
                try:
                    if not rule.condition(context):
                        continue
                except Exception:
                    continue
            
            # Record match
            match = PolicyMatch(
                match_id=str(uuid.uuid4()),
                rule_id=rule.rule_id,
                trigger=trigger,
                matched_at=datetime.now(),
                context=context,
                action_taken="rollback_triggered",
            )
            self._matches.append(match)
            
            return rule
        
        return None
    
    def on_error(
        self,
        target_point: Optional[str] = None,
        error_types: Optional[List[type]] = None,
    ) -> PolicyRule:
        """Add an error-triggered rollback rule."""
        def condition(ctx: Dict[str, Any]) -> bool:
            if not error_types:
                return True
            error = ctx.get("error")
            return isinstance(error, tuple(error_types))
        
        return self.add_rule(
            trigger=RollbackTrigger.ERROR,
            target_point=target_point,
            condition=condition if error_types else None,
        )
    
    def on_validation_failure(
        self,
        target_point: Optional[str] = None,
    ) -> PolicyRule:
        """Add a validation failure rollback rule."""
        return self.add_rule(
            trigger=RollbackTrigger.VALIDATION_FAILURE,
            target_point=target_point,
        )
    
    def on_threshold(
        self,
        metric: str,
        threshold: float,
        target_point: Optional[str] = None,
    ) -> PolicyRule:
        """Add a threshold-based rollback rule."""
        def condition(ctx: Dict[str, Any]) -> bool:
            value = ctx.get(metric, 0)
            return value > threshold
        
        return self.add_rule(
            trigger=RollbackTrigger.THRESHOLD_EXCEEDED,
            target_point=target_point,
            condition=condition,
        )
    
    def on_condition(
        self,
        condition: Callable[[Dict[str, Any]], bool],
        target_point: Optional[str] = None,
    ) -> PolicyRule:
        """Add a condition-based rollback rule."""
        return self.add_rule(
            trigger=RollbackTrigger.CONDITION,
            target_point=target_point,
            condition=condition,
        )
    
    def get_rules(
        self,
        trigger: Optional[RollbackTrigger] = None,
    ) -> List[PolicyRule]:
        """Get policy rules."""
        rules = list(self._rules.values())
        if trigger:
            rules = [r for r in rules if r.trigger == trigger]
        return rules
    
    def get_matches(self, limit: int = 100) -> List[PolicyMatch]:
        """Get policy matches."""
        return self._matches[-limit:]
    
    def clear_matches(self) -> None:
        """Clear match history."""
        self._matches.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get policy statistics."""
        trigger_counts = {}
        for rule in self._rules.values():
            t = rule.trigger.value
            trigger_counts[t] = trigger_counts.get(t, 0) + 1
        
        return {
            "total_rules": len(self._rules),
            "enabled_rules": sum(1 for r in self._rules.values() if r.enabled),
            "trigger_counts": trigger_counts,
            "total_matches": len(self._matches),
        }
