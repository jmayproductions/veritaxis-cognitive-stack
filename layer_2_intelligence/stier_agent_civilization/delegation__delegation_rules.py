# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Delegation Rules
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class RuleOperator(str, Enum):
    """Operators for rule conditions."""
    EQUALS = "equals"
    NOT_EQUALS = "not_equals"
    GREATER_THAN = "greater_than"
    LESS_THAN = "less_than"
    CONTAINS = "contains"
    IN = "in"
    MATCHES = "matches"


@dataclass
class RuleCondition:
    """A condition in a delegation rule."""
    field: str
    operator: RuleOperator
    value: Any
    
    def evaluate(self, context: Dict[str, Any]) -> bool:
        """Evaluate condition against context."""
        actual = context.get(self.field)
        
        if self.operator == RuleOperator.EQUALS:
            return actual == self.value
        elif self.operator == RuleOperator.NOT_EQUALS:
            return actual != self.value
        elif self.operator == RuleOperator.GREATER_THAN:
            return actual is not None and actual > self.value
        elif self.operator == RuleOperator.LESS_THAN:
            return actual is not None and actual < self.value
        elif self.operator == RuleOperator.CONTAINS:
            return self.value in (actual or [])
        elif self.operator == RuleOperator.IN:
            return actual in (self.value or [])
        elif self.operator == RuleOperator.MATCHES:
            import re
            return bool(re.match(self.value, str(actual or "")))
        
        return False


@dataclass
class DelegationRule:
    """A rule for delegation decisions."""
    rule_id: str
    name: str
    conditions: List[RuleCondition]
    target_selector: str  # How to select target
    priority: int = 50
    max_depth: int = 3
    require_all_conditions: bool = True
    enabled: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


class DelegationRules:
    """
    Rule engine for delegation decisions.
    
    Provides:
    - Rule definition
    - Condition evaluation
    - Target selection
    """
    
    def __init__(self):
        self._rules: Dict[str, DelegationRule] = {}
        self._selectors: Dict[str, Callable] = {}
        self._evaluation_history: List[Dict[str, Any]] = []
    
    def add_rule(self, rule: DelegationRule) -> None:
        """Add a delegation rule."""
        self._rules[rule.rule_id] = rule
    
    def create_rule(
        self,
        name: str,
        conditions: List[RuleCondition],
        target_selector: str,
        priority: int = 50,
    ) -> DelegationRule:
        """Create and add a rule."""
        rule = DelegationRule(
            rule_id=str(uuid.uuid4()),
            name=name,
            conditions=conditions,
            target_selector=target_selector,
            priority=priority,
        )
        self.add_rule(rule)
        return rule
    
    def register_selector(
        self,
        name: str,
        selector: Callable[[Dict[str, Any]], Optional[str]],
    ) -> None:
        """Register a target selector."""
        self._selectors[name] = selector
    
    def evaluate(
        self,
        context: Dict[str, Any],
    ) -> List[DelegationRule]:
        """Evaluate all rules against context."""
        matching = []
        
        for rule in sorted(
            self._rules.values(),
            key=lambda r: r.priority,
            reverse=True,
        ):
            if not rule.enabled:
                continue
            
            if self._evaluate_rule(rule, context):
                matching.append(rule)
        
        self._evaluation_history.append({
            "context": context,
            "matching_rules": [r.rule_id for r in matching],
            "evaluated_at": datetime.now(),
        })
        
        return matching
    
    def _evaluate_rule(
        self,
        rule: DelegationRule,
        context: Dict[str, Any],
    ) -> bool:
        """Evaluate a single rule."""
        results = [c.evaluate(context) for c in rule.conditions]
        
        if rule.require_all_conditions:
            return all(results)
        return any(results)
    
    def select_target(
        self,
        rule: DelegationRule,
        context: Dict[str, Any],
    ) -> Optional[str]:
        """Select delegation target using rule's selector."""
        selector = self._selectors.get(rule.target_selector)
        if selector:
            return selector(context)
        
        # Built-in selectors
        if rule.target_selector == "context.target":
            return context.get("target")
        elif rule.target_selector.startswith("context."):
            key = rule.target_selector[8:]
            return context.get(key)
        
        return None
    
    def find_best_rule(
        self,
        context: Dict[str, Any],
    ) -> Optional[DelegationRule]:
        """Find highest priority matching rule."""
        matching = self.evaluate(context)
        return matching[0] if matching else None
    
    def remove_rule(self, rule_id: str) -> bool:
        """Remove a rule."""
        if rule_id in self._rules:
            del self._rules[rule_id]
            return True
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get rules engine statistics."""
        return {
            "total_rules": len(self._rules),
            "enabled_rules": sum(1 for r in self._rules.values() if r.enabled),
            "selectors": list(self._selectors.keys()),
            "evaluations": len(self._evaluation_history),
        }
