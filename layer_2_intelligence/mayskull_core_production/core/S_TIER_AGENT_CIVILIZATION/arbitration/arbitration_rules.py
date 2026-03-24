# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Arbitration Rules
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid

from .conflict_detector import ConflictType


class RuleOutcome(str, Enum):
    """Possible outcomes of rule application."""
    GRANT_FIRST = "grant_first"
    GRANT_SECOND = "grant_second"
    SHARE = "share"
    DENY_BOTH = "deny_both"
    ESCALATE = "escalate"
    DEFER = "defer"


@dataclass
class ArbitrationRule:
    """A rule for arbitration."""
    rule_id: str
    name: str
    conflict_types: List[ConflictType]
    condition: str
    outcome: RuleOutcome
    priority: int = 50
    explanation: str = ""
    enabled: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RuleApplication:
    """Record of rule application."""
    application_id: str
    rule_id: str
    conflict_id: str
    outcome: RuleOutcome
    applied_at: datetime
    context: Dict[str, Any]


class ArbitrationRules:
    """
    Rule-based arbitration system.
    
    Provides:
    - Rule definition
    - Rule matching
    - Outcome determination
    """
    
    def __init__(self):
        self._rules: Dict[str, ArbitrationRule] = {}
        self._by_type: Dict[ConflictType, List[str]] = {}
        self._evaluators: Dict[str, Callable] = {}
        self._applications: List[RuleApplication] = []
    
    def add_rule(self, rule: ArbitrationRule) -> None:
        """Add an arbitration rule."""
        self._rules[rule.rule_id] = rule
        
        for ct in rule.conflict_types:
            if ct not in self._by_type:
                self._by_type[ct] = []
            self._by_type[ct].append(rule.rule_id)
    
    def create_rule(
        self,
        name: str,
        conflict_types: List[ConflictType],
        condition: str,
        outcome: RuleOutcome,
        priority: int = 50,
        explanation: str = "",
    ) -> ArbitrationRule:
        """Create and add a rule."""
        rule = ArbitrationRule(
            rule_id=str(uuid.uuid4()),
            name=name,
            conflict_types=conflict_types,
            condition=condition,
            outcome=outcome,
            priority=priority,
            explanation=explanation,
        )
        self.add_rule(rule)
        return rule
    
    def register_evaluator(
        self,
        name: str,
        evaluator: Callable[[Dict[str, Any]], bool],
    ) -> None:
        """Register condition evaluator."""
        self._evaluators[name] = evaluator
    
    def find_applicable_rules(
        self,
        conflict_type: ConflictType,
        context: Dict[str, Any],
    ) -> List[ArbitrationRule]:
        """Find rules applicable to conflict."""
        applicable = []
        
        rule_ids = self._by_type.get(conflict_type, [])
        
        for rid in rule_ids:
            rule = self._rules.get(rid)
            if not rule or not rule.enabled:
                continue
            
            if self._evaluate_condition(rule.condition, context):
                applicable.append(rule)
        
        # Sort by priority
        return sorted(applicable, key=lambda r: r.priority, reverse=True)
    
    def _evaluate_condition(
        self,
        condition: str,
        context: Dict[str, Any],
    ) -> bool:
        """Evaluate a rule condition."""
        if condition == "*" or condition == "always":
            return True
        
        # Check for custom evaluator
        if condition in self._evaluators:
            return self._evaluators[condition](context)
        
        # Simple pattern matching
        if condition.startswith("has:"):
            key = condition[4:]
            return key in context
        
        if condition.startswith("priority_diff>"):
            threshold = int(condition[14:])
            priorities = context.get("priorities", {})
            if len(priorities) >= 2:
                values = list(priorities.values())
                return max(values) - min(values) > threshold
        
        if condition.startswith("trust_diff>"):
            threshold = float(condition[11:])
            trusts = context.get("trust_scores", {})
            if len(trusts) >= 2:
                values = list(trusts.values())
                return max(values) - min(values) > threshold
        
        return False
    
    def apply(
        self,
        conflict_type: ConflictType,
        conflict_id: str,
        context: Dict[str, Any],
    ) -> Optional[RuleOutcome]:
        """Apply rules to get outcome."""
        rules = self.find_applicable_rules(conflict_type, context)
        
        if not rules:
            return None
        
        # Use highest priority rule
        rule = rules[0]
        
        application = RuleApplication(
            application_id=str(uuid.uuid4()),
            rule_id=rule.rule_id,
            conflict_id=conflict_id,
            outcome=rule.outcome,
            applied_at=datetime.now(),
            context=context,
        )
        self._applications.append(application)
        
        return rule.outcome
    
    def get_explanation(
        self,
        conflict_type: ConflictType,
        context: Dict[str, Any],
    ) -> Optional[str]:
        """Get explanation for outcome."""
        rules = self.find_applicable_rules(conflict_type, context)
        
        if not rules:
            return None
        
        rule = rules[0]
        return rule.explanation or f"Applied rule: {rule.name}"
    
    def remove_rule(self, rule_id: str) -> bool:
        """Remove a rule."""
        if rule_id not in self._rules:
            return False
        
        rule = self._rules[rule_id]
        del self._rules[rule_id]
        
        for ct in rule.conflict_types:
            if ct in self._by_type:
                self._by_type[ct].remove(rule_id)
        
        return True
    
    def get_stats(self) -> Dict[str, Any]:
        """Get rules statistics."""
        by_outcome = {}
        for app in self._applications:
            o = app.outcome.value
            by_outcome[o] = by_outcome.get(o, 0) + 1
        
        return {
            "total_rules": len(self._rules),
            "enabled_rules": sum(1 for r in self._rules.values() if r.enabled),
            "applications": len(self._applications),
            "by_outcome": by_outcome,
        }
