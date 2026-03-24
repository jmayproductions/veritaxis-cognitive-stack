# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Policy Router
# ═══════════════════════════════════════════════════════════════════════════════

"""
Policy router.

Routes requests to appropriate policies based on rules.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import fnmatch


class RoutingPriority(Enum):
    """Routing priority levels."""
    HIGHEST = 1
    HIGH = 2
    NORMAL = 3
    LOW = 4
    LOWEST = 5


@dataclass
class RoutingRule:
    """Policy routing rule."""
    id: str
    name: str
    pattern: str
    target_policies: List[str]
    priority: RoutingPriority = RoutingPriority.NORMAL
    conditions: Dict[str, Any] = field(default_factory=dict)
    enabled: bool = True


@dataclass
class RoutingDecision:
    """Result of routing decision."""
    rule_id: str
    policies: List[str]
    matched: bool
    reason: str
    context: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


class PolicyRouter:
    """
    Policy router.
    
    Routes requests to appropriate policies.
    """
    
    def __init__(self):
        self._rules: List[RoutingRule] = []
        self._default_policies: List[str] = []
        self._decisions: List[RoutingDecision] = []
        
        # Statistics
        self._stats = {
            "total_routes": 0,
            "matched": 0,
            "defaulted": 0,
        }
    
    def route(
        self,
        action: str,
        context: Dict[str, Any],
    ) -> RoutingDecision:
        """
        Route an action to appropriate policies.
        
        Returns routing decision with target policies.
        """
        self._stats["total_routes"] += 1
        
        # Sort rules by priority
        sorted_rules = sorted(
            [r for r in self._rules if r.enabled],
            key=lambda r: r.priority.value,
        )
        
        # Find first matching rule
        for rule in sorted_rules:
            if self._matches_rule(rule, action, context):
                decision = RoutingDecision(
                    rule_id=rule.id,
                    policies=rule.target_policies.copy(),
                    matched=True,
                    reason=f"Matched rule: {rule.name}",
                    context=context,
                )
                self._decisions.append(decision)
                self._stats["matched"] += 1
                return decision
        
        # No match - use default policies
        decision = RoutingDecision(
            rule_id="default",
            policies=self._default_policies.copy(),
            matched=False,
            reason="No matching rule, using defaults",
            context=context,
        )
        self._decisions.append(decision)
        self._stats["defaulted"] += 1
        
        return decision
    
    def _matches_rule(
        self,
        rule: RoutingRule,
        action: str,
        context: Dict[str, Any],
    ) -> bool:
        """Check if action matches routing rule."""
        # Check pattern
        if not fnmatch.fnmatch(action, rule.pattern):
            return False
        
        # Check conditions
        for key, expected in rule.conditions.items():
            actual = context.get(key)
            
            if isinstance(expected, list):
                if actual not in expected:
                    return False
            elif actual != expected:
                return False
        
        return True
    
    def add_rule(self, rule: RoutingRule) -> None:
        """Add a routing rule."""
        self._rules.append(rule)
    
    def remove_rule(self, rule_id: str) -> bool:
        """Remove a routing rule."""
        for i, rule in enumerate(self._rules):
            if rule.id == rule_id:
                self._rules.pop(i)
                return True
        return False
    
    def set_defaults(self, policies: List[str]) -> None:
        """Set default policies."""
        self._default_policies = policies
    
    def get_rules_for_action(self, action: str) -> List[RoutingRule]:
        """Get all rules that would match an action."""
        return [
            rule for rule in self._rules
            if rule.enabled and fnmatch.fnmatch(action, rule.pattern)
        ]
    
    def get_rule(self, rule_id: str) -> Optional[RoutingRule]:
        """Get a rule by ID."""
        for rule in self._rules:
            if rule.id == rule_id:
                return rule
        return None
    
    def enable_rule(self, rule_id: str) -> bool:
        """Enable a routing rule."""
        rule = self.get_rule(rule_id)
        if rule:
            rule.enabled = True
            return True
        return False
    
    def disable_rule(self, rule_id: str) -> bool:
        """Disable a routing rule."""
        rule = self.get_rule(rule_id)
        if rule:
            rule.enabled = False
            return True
        return False
    
    def analyze_coverage(
        self,
        actions: List[str],
    ) -> Dict[str, Any]:
        """Analyze routing coverage for a set of actions."""
        covered = []
        uncovered = []
        
        for action in actions:
            rules = self.get_rules_for_action(action)
            if rules:
                covered.append({"action": action, "rules": [r.id for r in rules]})
            else:
                uncovered.append(action)
        
        return {
            "total_actions": len(actions),
            "covered": len(covered),
            "uncovered": len(uncovered),
            "coverage_rate": len(covered) / len(actions) if actions else 0,
            "uncovered_actions": uncovered,
        }
    
    def get_decisions(self, limit: int = 100) -> List[RoutingDecision]:
        """Get recent routing decisions."""
        return self._decisions[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get router statistics."""
        return {
            **self._stats,
            "total_rules": len(self._rules),
            "enabled_rules": len([r for r in self._rules if r.enabled]),
            "default_policies": len(self._default_policies),
            "by_priority": {
                p.name: len([r for r in self._rules if r.priority == p])
                for p in RoutingPriority
            },
        }
