# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Governance Bridge
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class GovernanceLevel(str, Enum):
    """Governance levels."""
    LOCAL = "local"            # Component-level
    MODULE = "module"          # Module-level
    SYSTEM = "system"          # System-level
    GLOBAL = "global"          # Cross-system


class PolicyEnforcement(str, Enum):
    """Policy enforcement modes."""
    ADVISORY = "advisory"
    SOFT = "soft"
    HARD = "hard"
    CRITICAL = "critical"


@dataclass
class GovernanceLink:
    """Link to governance component."""
    link_id: str
    policy_name: str
    level: GovernanceLevel
    enforcement: PolicyEnforcement
    active: bool = True


@dataclass
class GovernanceSync:
    """A governance sync operation."""
    sync_id: str
    policies_checked: int
    violations_found: int
    evolution_allowed: bool
    blocking_policies: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


class GovernanceBridge:
    """
    Bridge to internal governance subsystem.
    
    Integrates:
    - Policy enforcement
    - Constraint checking
    - Approval workflows
    """
    
    def __init__(self):
        self._links: Dict[str, GovernanceLink] = {}
        self._syncs: List[GovernanceSync] = []
        self._policies: Dict[str, Dict[str, Any]] = {}
        self._violations: List[Dict[str, Any]] = []
    
    def link(
        self,
        policy_name: str,
        level: GovernanceLevel = GovernanceLevel.SYSTEM,
        enforcement: PolicyEnforcement = PolicyEnforcement.SOFT,
    ) -> GovernanceLink:
        """Link to a governance policy."""
        link = GovernanceLink(
            link_id=str(uuid.uuid4()),
            policy_name=policy_name,
            level=level,
            enforcement=enforcement,
        )
        
        self._links[policy_name] = link
        return link
    
    def register_policy(
        self,
        name: str,
        rules: List[Dict[str, Any]],
        level: GovernanceLevel = GovernanceLevel.SYSTEM,
        enforcement: PolicyEnforcement = PolicyEnforcement.SOFT,
    ) -> None:
        """Register a governance policy."""
        self._policies[name] = {
            "rules": rules,
            "level": level.value,
            "enforcement": enforcement.value,
            "active": True,
            "registered": datetime.now().isoformat(),
        }
        
        # Auto-link
        self.link(name, level, enforcement)
    
    def check_evolution(
        self,
        evolution: Dict[str, Any],
    ) -> GovernanceSync:
        """Check if evolution is allowed by governance."""
        violations = []
        blocking_policies = []
        
        for policy_name, policy in self._policies.items():
            if not policy.get("active"):
                continue
            
            # Check rules
            for rule in policy.get("rules", []):
                if not self._check_rule(rule, evolution):
                    violations.append({
                        "policy": policy_name,
                        "rule": rule.get("name", "unnamed"),
                        "enforcement": policy["enforcement"],
                    })
                    
                    if policy["enforcement"] in [PolicyEnforcement.HARD.value, PolicyEnforcement.CRITICAL.value]:
                        blocking_policies.append(policy_name)
        
        evolution_allowed = len(blocking_policies) == 0
        
        sync = GovernanceSync(
            sync_id=str(uuid.uuid4()),
            policies_checked=len(self._policies),
            violations_found=len(violations),
            evolution_allowed=evolution_allowed,
            blocking_policies=blocking_policies,
        )
        
        self._syncs.append(sync)
        self._violations.extend(violations)
        
        return sync
    
    def _check_rule(
        self,
        rule: Dict[str, Any],
        evolution: Dict[str, Any],
    ) -> bool:
        """Check a single rule against evolution."""
        rule_type = rule.get("type")
        
        if rule_type == "risk_limit":
            max_risk = rule.get("max_risk", 0.5)
            evolution_risk = evolution.get("risk", 0.0)
            return evolution_risk <= max_risk
        
        elif rule_type == "scope_limit":
            allowed_scopes = rule.get("allowed_scopes", [])
            evolution_scope = evolution.get("scope", "local")
            return evolution_scope in allowed_scopes or not allowed_scopes
        
        elif rule_type == "approval_required":
            return evolution.get("approved", False)
        
        elif rule_type == "rate_limit":
            # Would check rate limit in production
            return True
        
        return True
    
    def request_approval(
        self,
        evolution: Dict[str, Any],
        requester: str,
    ) -> Dict[str, Any]:
        """Request approval for an evolution."""
        request = {
            "request_id": str(uuid.uuid4()),
            "evolution": evolution,
            "requester": requester,
            "status": "pending",
            "timestamp": datetime.now().isoformat(),
        }
        
        # Check if any blocking policies require approval
        sync = self.check_evolution(evolution)
        
        if sync.evolution_allowed:
            request["status"] = "auto_approved"
        else:
            request["blocking_policies"] = sync.blocking_policies
        
        return request
    
    def override_policy(
        self,
        policy_name: str,
        override_key: str,
        reason: str,
    ) -> bool:
        """Override a policy (requires authorization)."""
        if policy_name not in self._policies:
            return False
        
        # In production, would verify override_key
        self._policies[policy_name]["active"] = False
        
        self._violations.append({
            "type": "policy_override",
            "policy": policy_name,
            "reason": reason,
            "timestamp": datetime.now().isoformat(),
        })
        
        return True
    
    def get_violations(
        self,
        policy_name: Optional[str] = None,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """Get policy violations."""
        if policy_name:
            violations = [v for v in self._violations if v.get("policy") == policy_name]
        else:
            violations = self._violations
        
        return violations[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get bridge statistics."""
        by_level = {}
        by_enforcement = {}
        
        for link in self._links.values():
            level = link.level.value
            enf = link.enforcement.value
            by_level[level] = by_level.get(level, 0) + 1
            by_enforcement[enf] = by_enforcement.get(enf, 0) + 1
        
        return {
            "total_links": len(self._links),
            "active_links": sum(1 for l in self._links.values() if l.active),
            "registered_policies": len(self._policies),
            "active_policies": sum(1 for p in self._policies.values() if p.get("active")),
            "total_syncs": len(self._syncs),
            "total_violations": len(self._violations),
            "by_level": by_level,
            "by_enforcement": by_enforcement,
        }
