# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Governance Constraints
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class GovernanceDomain(str, Enum):
    """Governance domains."""
    APPROVAL = "approval"        # Approval requirements
    AUDIT = "audit"              # Audit requirements
    OVERSIGHT = "oversight"      # Oversight requirements
    ROLLBACK = "rollback"        # Rollback requirements
    TRANSPARENCY = "transparency"  # Transparency requirements


class EnforcementLevel(str, Enum):
    """Enforcement levels."""
    STRICT = "strict"        # No exceptions
    MODERATE = "moderate"    # Exceptions with approval
    LENIENT = "lenient"      # Warnings only
    ADVISORY = "advisory"    # Suggestions only


@dataclass
class GovernanceBound:
    """A governance bound."""
    bound_id: str
    domain: GovernanceDomain
    requirement: str
    enforcement: EnforcementLevel


@dataclass
class GovernanceConstraint:
    """A governance constraint."""
    constraint_id: str
    name: str
    bounds: List[GovernanceBound]
    scope: str
    description: str


@dataclass
class GovernanceGuard:
    """A governance guard event."""
    guard_id: str
    constraint: GovernanceConstraint
    bound_triggered: GovernanceBound
    context: Dict[str, Any]
    action_required: str
    timestamp: datetime = field(default_factory=datetime.now)


class GovernanceConstraintEngine:
    """
    Engine for governance constraints.
    
    Ensures:
    - Proper approvals
    - Audit trails
    - Oversight presence
    - Rollback capability
    """
    
    def __init__(self):
        self._constraints: List[GovernanceConstraint] = []
        self._guards: List[GovernanceGuard] = []
        self._approval_registry: Dict[str, bool] = {}
        self._audit_log: List[Dict[str, Any]] = []
    
    def add_constraint(
        self,
        name: str,
        bounds: List[GovernanceBound],
        scope: str = "global",
        description: str = "",
    ) -> GovernanceConstraint:
        """Add a governance constraint."""
        constraint = GovernanceConstraint(
            constraint_id=str(uuid.uuid4()),
            name=name,
            bounds=bounds,
            scope=scope,
            description=description,
        )
        self._constraints.append(constraint)
        return constraint
    
    def create_bound(
        self,
        domain: GovernanceDomain,
        requirement: str,
        enforcement: EnforcementLevel = EnforcementLevel.MODERATE,
    ) -> GovernanceBound:
        """Create a governance bound."""
        return GovernanceBound(
            bound_id=str(uuid.uuid4()),
            domain=domain,
            requirement=requirement,
            enforcement=enforcement,
        )
    
    def register_approval(self, action: str, approved: bool) -> None:
        """Register an approval decision."""
        self._approval_registry[action] = approved
        self._audit_log.append({
            "type": "approval",
            "action": action,
            "approved": approved,
            "timestamp": datetime.now().isoformat(),
        })
    
    def check(self, context: Dict[str, Any]) -> tuple:
        """Check governance constraints. Returns (compliant, guards)."""
        guards = []
        is_compliant = True
        
        action = context.get("action", "unknown")
        scope = context.get("scope", "global")
        
        for constraint in self._constraints:
            if constraint.scope != "global" and constraint.scope != scope:
                continue
            
            for bound in constraint.bounds:
                compliant = self._check_bound(bound, context)
                
                if not compliant:
                    action_required = self._determine_action(bound)
                    
                    guard = GovernanceGuard(
                        guard_id=str(uuid.uuid4()),
                        constraint=constraint,
                        bound_triggered=bound,
                        context=context,
                        action_required=action_required,
                    )
                    guards.append(guard)
                    self._guards.append(guard)
                    
                    if bound.enforcement == EnforcementLevel.STRICT:
                        is_compliant = False
        
        # Log check
        self._audit_log.append({
            "type": "governance_check",
            "action": action,
            "compliant": is_compliant,
            "guards_triggered": len(guards),
            "timestamp": datetime.now().isoformat(),
        })
        
        return is_compliant, guards
    
    def _check_bound(
        self,
        bound: GovernanceBound,
        context: Dict[str, Any],
    ) -> bool:
        """Check if a governance bound is satisfied."""
        action = context.get("action", "unknown")
        
        if bound.domain == GovernanceDomain.APPROVAL:
            return self._approval_registry.get(action, False)
        
        elif bound.domain == GovernanceDomain.AUDIT:
            # Check if audit trail exists
            return len(self._audit_log) > 0
        
        elif bound.domain == GovernanceDomain.OVERSIGHT:
            return context.get("has_oversight", False)
        
        elif bound.domain == GovernanceDomain.ROLLBACK:
            return context.get("rollback_available", False)
        
        elif bound.domain == GovernanceDomain.TRANSPARENCY:
            return context.get("logged", False)
        
        return True
    
    def _determine_action(self, bound: GovernanceBound) -> str:
        """Determine required action."""
        actions = {
            GovernanceDomain.APPROVAL: "Obtain required approval",
            GovernanceDomain.AUDIT: "Ensure audit trail",
            GovernanceDomain.OVERSIGHT: "Request oversight presence",
            GovernanceDomain.ROLLBACK: "Prepare rollback capability",
            GovernanceDomain.TRANSPARENCY: "Log action for transparency",
        }
        return actions.get(bound.domain, "Review governance requirements")
    
    def get_audit_log(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get audit log."""
        return self._audit_log[-limit:]
    
    def get_pending_approvals(self) -> List[str]:
        """Get actions pending approval."""
        return [
            action for action, approved in self._approval_registry.items()
            if not approved
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get governance constraint statistics."""
        by_domain = {}
        for g in self._guards:
            domain = g.bound_triggered.domain.value
            by_domain[domain] = by_domain.get(domain, 0) + 1
        
        return {
            "total_constraints": len(self._constraints),
            "total_guards": len(self._guards),
            "audit_log_entries": len(self._audit_log),
            "pending_approvals": len(self.get_pending_approvals()),
            "by_domain": by_domain,
        }
