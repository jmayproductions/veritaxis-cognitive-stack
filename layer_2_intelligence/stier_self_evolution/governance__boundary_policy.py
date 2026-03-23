# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Boundary Policy
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class BoundaryType(str, Enum):
    """Types of boundaries."""
    HARD = "hard"            # Cannot be crossed
    SOFT = "soft"            # Warning when crossed
    ELASTIC = "elastic"      # Expands under pressure
    VIRTUAL = "virtual"      # Logical boundary


class EnforcementAction(str, Enum):
    """Enforcement actions."""
    BLOCK = "block"
    WARN = "warn"
    LOG = "log"
    ROLLBACK = "rollback"
    THROTTLE = "throttle"


@dataclass
class BoundaryRule:
    """A boundary rule."""
    rule_id: str
    name: str
    boundary_type: BoundaryType
    domain: str
    limit: float
    enforcement: EnforcementAction
    description: str


@dataclass
class BoundaryEnforcement:
    """A boundary enforcement event."""
    enforcement_id: str
    rule: BoundaryRule
    action: EnforcementAction
    value_attempted: float
    limit: float
    blocked: bool
    timestamp: datetime = field(default_factory=datetime.now)


class BoundaryPolicy:
    """
    Boundary policy for evolution governance.
    
    Defines:
    - Resource boundaries
    - Scope boundaries
    - Rate boundaries
    - Capability boundaries
    """
    
    def __init__(self):
        self._rules: List[BoundaryRule] = []
        self._enforcements: List[BoundaryEnforcement] = []
        self._current_values: Dict[str, float] = {}
        self._elastic_expansion: Dict[str, float] = {}
    
    def add_rule(
        self,
        name: str,
        boundary_type: BoundaryType,
        domain: str,
        limit: float,
        enforcement: EnforcementAction = EnforcementAction.BLOCK,
        description: str = "",
    ) -> BoundaryRule:
        """Add a boundary rule."""
        rule = BoundaryRule(
            rule_id=str(uuid.uuid4()),
            name=name,
            boundary_type=boundary_type,
            domain=domain,
            limit=limit,
            enforcement=enforcement,
            description=description,
        )
        self._rules.append(rule)
        return rule
    
    def check(
        self,
        domain: str,
        value: float,
    ) -> tuple:
        """Check if value is within boundary. Returns (within, enforcements)."""
        enforcements = []
        
        for rule in self._rules:
            if rule.domain != domain:
                continue
            
            effective_limit = self._get_effective_limit(rule)
            
            if value > effective_limit:
                blocked = rule.enforcement == EnforcementAction.BLOCK
                
                enforcement = BoundaryEnforcement(
                    enforcement_id=str(uuid.uuid4()),
                    rule=rule,
                    action=rule.enforcement,
                    value_attempted=value,
                    limit=effective_limit,
                    blocked=blocked,
                )
                enforcements.append(enforcement)
                self._enforcements.append(enforcement)
                
                # Handle elastic boundaries
                if rule.boundary_type == BoundaryType.ELASTIC:
                    self._expand_boundary(rule, value)
        
        self._current_values[domain] = value
        
        # Determine if within all boundaries
        blocked = any(e.blocked for e in enforcements)
        return not blocked, enforcements
    
    def _get_effective_limit(self, rule: BoundaryRule) -> float:
        """Get effective limit considering elastic expansion."""
        base_limit = rule.limit
        expansion = self._elastic_expansion.get(rule.rule_id, 0.0)
        
        if rule.boundary_type == BoundaryType.ELASTIC:
            return base_limit + expansion
        return base_limit
    
    def _expand_boundary(self, rule: BoundaryRule, value: float) -> None:
        """Expand an elastic boundary."""
        current = self._elastic_expansion.get(rule.rule_id, 0.0)
        needed = value - rule.limit
        
        # Expand by up to 20% of original limit
        max_expansion = rule.limit * 0.2
        new_expansion = min(current + needed * 0.1, max_expansion)
        
        self._elastic_expansion[rule.rule_id] = new_expansion
    
    def contract_boundaries(self) -> None:
        """Contract elastic boundaries back towards original limits."""
        for rule_id in list(self._elastic_expansion.keys()):
            current = self._elastic_expansion[rule_id]
            self._elastic_expansion[rule_id] = current * 0.9  # Contract by 10%
            
            if self._elastic_expansion[rule_id] < 0.01:
                del self._elastic_expansion[rule_id]
    
    def get_rules_for_domain(self, domain: str) -> List[BoundaryRule]:
        """Get all rules for a domain."""
        return [r for r in self._rules if r.domain == domain]
    
    def get_current_usage(self, domain: str) -> Dict[str, Any]:
        """Get current usage for a domain."""
        rules = self.get_rules_for_domain(domain)
        current = self._current_values.get(domain, 0.0)
        
        usage = []
        for rule in rules:
            limit = self._get_effective_limit(rule)
            usage.append({
                "rule": rule.name,
                "type": rule.boundary_type.value,
                "current": current,
                "limit": limit,
                "usage_percent": (current / limit * 100) if limit > 0 else 0.0,
            })
        
        return {
            "domain": domain,
            "current_value": current,
            "rules": usage,
        }
    
    def get_recent_enforcements(
        self,
        limit: int = 10,
    ) -> List[BoundaryEnforcement]:
        """Get recent enforcement events."""
        return self._enforcements[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get boundary policy statistics."""
        by_action = {}
        for e in self._enforcements:
            action = e.action.value
            by_action[action] = by_action.get(action, 0) + 1
        
        by_type = {}
        for r in self._rules:
            btype = r.boundary_type.value
            by_type[btype] = by_type.get(btype, 0) + 1
        
        return {
            "total_rules": len(self._rules),
            "total_enforcements": len(self._enforcements),
            "elastic_expansions": len(self._elastic_expansion),
            "by_action": by_action,
            "by_type": by_type,
        }
