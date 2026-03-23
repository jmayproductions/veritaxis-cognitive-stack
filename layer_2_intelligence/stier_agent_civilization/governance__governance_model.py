# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Governance Model
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class GovernanceScope(str, Enum):
    """Scope of governance rules."""
    GLOBAL = "global"
    DOMAIN = "domain"
    ROLE = "role"
    AGENT = "agent"
    ACTION = "action"


class RuleType(str, Enum):
    """Types of governance rules."""
    PERMISSION = "permission"
    RESTRICTION = "restriction"
    OBLIGATION = "obligation"
    PROHIBITION = "prohibition"
    CONDITIONAL = "conditional"


@dataclass
class GovernanceRule:
    """A governance rule."""
    rule_id: str
    name: str
    rule_type: RuleType
    scope: GovernanceScope
    condition: str
    effect: str
    priority: int = 50
    enabled: bool = True
    valid_from: Optional[datetime] = None
    valid_until: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RuleEvaluation:
    """Result of evaluating a governance rule."""
    rule_id: str
    rule_name: str
    matched: bool
    effect: str
    priority: int
    evaluated_at: datetime


class GovernanceModel:
    """
    Governance model for agent civilization.
    
    Provides:
    - Rule management
    - Policy evaluation
    - Governance decisions
    """
    
    def __init__(self):
        self._rules: Dict[str, GovernanceRule] = {}
        self._by_scope: Dict[GovernanceScope, List[str]] = {}
        self._by_type: Dict[RuleType, List[str]] = {}
        self._evaluators: Dict[str, Callable] = {}
        self._history: List[RuleEvaluation] = []
    
    def add_rule(self, rule: GovernanceRule) -> None:
        """Add a governance rule."""
        self._rules[rule.rule_id] = rule
        
        if rule.scope not in self._by_scope:
            self._by_scope[rule.scope] = []
        self._by_scope[rule.scope].append(rule.rule_id)
        
        if rule.rule_type not in self._by_type:
            self._by_type[rule.rule_type] = []
        self._by_type[rule.rule_type].append(rule.rule_id)
    
    def remove_rule(self, rule_id: str) -> bool:
        """Remove a governance rule."""
        if rule_id not in self._rules:
            return False
        
        rule = self._rules[rule_id]
        del self._rules[rule_id]
        
        if rule.scope in self._by_scope:
            self._by_scope[rule.scope].remove(rule_id)
        if rule.rule_type in self._by_type:
            self._by_type[rule.rule_type].remove(rule_id)
        
        return True
    
    def get_rule(self, rule_id: str) -> Optional[GovernanceRule]:
        """Get a rule by ID."""
        return self._rules.get(rule_id)
    
    def get_rules_by_scope(self, scope: GovernanceScope) -> List[GovernanceRule]:
        """Get all rules for a scope."""
        rule_ids = self._by_scope.get(scope, [])
        return [self._rules[rid] for rid in rule_ids if rid in self._rules]
    
    def get_rules_by_type(self, rule_type: RuleType) -> List[GovernanceRule]:
        """Get all rules of a type."""
        rule_ids = self._by_type.get(rule_type, [])
        return [self._rules[rid] for rid in rule_ids if rid in self._rules]
    
    def evaluate(
        self,
        context: Dict[str, Any],
        scope: Optional[GovernanceScope] = None,
    ) -> List[RuleEvaluation]:
        """Evaluate rules against a context."""
        evaluations = []
        now = datetime.now()
        
        rules = list(self._rules.values())
        if scope:
            rules = [r for r in rules if r.scope == scope]
        
        # Sort by priority
        rules.sort(key=lambda r: r.priority, reverse=True)
        
        for rule in rules:
            if not rule.enabled:
                continue
            
            # Check validity period
            if rule.valid_from and now < rule.valid_from:
                continue
            if rule.valid_until and now > rule.valid_until:
                continue
            
            # Evaluate condition
            matched = self._evaluate_condition(rule.condition, context)
            
            evaluation = RuleEvaluation(
                rule_id=rule.rule_id,
                rule_name=rule.name,
                matched=matched,
                effect=rule.effect if matched else "",
                priority=rule.priority,
                evaluated_at=now,
            )
            
            evaluations.append(evaluation)
            self._history.append(evaluation)
        
        return evaluations
    
    def _evaluate_condition(self, condition: str, context: Dict[str, Any]) -> bool:
        """Evaluate a condition against context."""
        # Check for custom evaluator
        if condition in self._evaluators:
            return self._evaluators[condition](context)
        
        # Simple pattern matching
        if condition == "*":
            return True
        
        if condition.startswith("has:"):
            key = condition[4:]
            return key in context
        
        if condition.startswith("equals:"):
            parts = condition[7:].split("=")
            if len(parts) == 2:
                return context.get(parts[0]) == parts[1]
        
        if condition.startswith("not:"):
            inner = condition[4:]
            return not self._evaluate_condition(inner, context)
        
        return False
    
    def register_evaluator(
        self,
        name: str,
        evaluator: Callable[[Dict[str, Any]], bool],
    ) -> None:
        """Register a custom condition evaluator."""
        self._evaluators[name] = evaluator
    
    def get_effective_rules(self, context: Dict[str, Any]) -> List[GovernanceRule]:
        """Get all rules that would apply to a context."""
        evaluations = self.evaluate(context)
        matched_ids = [e.rule_id for e in evaluations if e.matched]
        return [self._rules[rid] for rid in matched_ids]
    
    def create_rule(
        self,
        name: str,
        rule_type: RuleType,
        scope: GovernanceScope,
        condition: str,
        effect: str,
        priority: int = 50,
    ) -> GovernanceRule:
        """Create and add a new rule."""
        rule = GovernanceRule(
            rule_id=str(uuid.uuid4()),
            name=name,
            rule_type=rule_type,
            scope=scope,
            condition=condition,
            effect=effect,
            priority=priority,
        )
        self.add_rule(rule)
        return rule
    
    def get_stats(self) -> Dict[str, Any]:
        """Get governance model statistics."""
        return {
            "total_rules": len(self._rules),
            "by_scope": {s.value: len(ids) for s, ids in self._by_scope.items()},
            "by_type": {t.value: len(ids) for t, ids in self._by_type.items()},
            "evaluators": list(self._evaluators.keys()),
            "history_length": len(self._history),
        }
