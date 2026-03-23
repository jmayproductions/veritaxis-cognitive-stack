# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Governance Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional, Set
from enum import Enum
import uuid


class AuthorizationResult(str, Enum):
    """Authorization decision results."""
    ALLOWED = "allowed"
    DENIED = "denied"
    REQUIRES_ESCALATION = "requires_escalation"
    PENDING = "pending"


@dataclass
class GovernanceDecision:
    """A governance decision."""
    decision_id: str
    agent_id: str
    action: str
    resource: Optional[str]
    result: AuthorizationResult
    timestamp: datetime
    reason: str
    escalated_to: Optional[str] = None


@dataclass
class Policy:
    """A governance policy."""
    policy_id: str
    name: str
    description: str
    rules: List[Dict[str, Any]]
    priority: int = 0
    enabled: bool = True


class GovernanceEngine:
    """
    Manages authorization, policies, and governance decisions.
    
    Provides:
    - Permission checking
    - Policy enforcement
    - Authority management
    """
    
    def __init__(self):
        self._policies: Dict[str, Policy] = {}
        self._role_permissions: Dict[str, Set[str]] = {}
        self._decisions: List[GovernanceDecision] = []
        self._escalation_handlers: Dict[str, Callable] = {}
        self._overrides: Dict[str, Dict[str, bool]] = {}  # agent_id -> {action: allowed}
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Authorization
    # ═══════════════════════════════════════════════════════════════════════════
    
    def authorize(
        self,
        agent: Any,
        action: str,
        resource: Optional[str] = None,
    ) -> bool:
        """Check if an agent is authorized for an action."""
        agent_id = getattr(agent, "agent_id", str(agent))
        role_id = getattr(agent, "role_id", None)
        
        # Check overrides first
        if agent_id in self._overrides:
            if action in self._overrides[agent_id]:
                result = self._overrides[agent_id][action]
                self._record_decision(
                    agent_id, action, resource,
                    AuthorizationResult.ALLOWED if result else AuthorizationResult.DENIED,
                    "Override applied"
                )
                return result
        
        # Check role permissions
        if role_id and role_id in self._role_permissions:
            if action in self._role_permissions[role_id]:
                self._record_decision(
                    agent_id, action, resource,
                    AuthorizationResult.ALLOWED,
                    f"Role {role_id} grants permission"
                )
                return True
            
            # Check wildcard permission
            if "*" in self._role_permissions[role_id]:
                self._record_decision(
                    agent_id, action, resource,
                    AuthorizationResult.ALLOWED,
                    f"Role {role_id} has wildcard permission"
                )
                return True
        
        # Check policies
        for policy in sorted(
            self._policies.values(),
            key=lambda p: p.priority,
            reverse=True
        ):
            if not policy.enabled:
                continue
            
            result = self._evaluate_policy(policy, agent, action, resource)
            if result is not None:
                self._record_decision(
                    agent_id, action, resource,
                    AuthorizationResult.ALLOWED if result else AuthorizationResult.DENIED,
                    f"Policy {policy.name} applied"
                )
                return result
        
        # Default deny
        self._record_decision(
            agent_id, action, resource,
            AuthorizationResult.DENIED,
            "No matching policy or permission"
        )
        return False
    
    def _evaluate_policy(
        self,
        policy: Policy,
        agent: Any,
        action: str,
        resource: Optional[str],
    ) -> Optional[bool]:
        """Evaluate a policy against an action."""
        for rule in policy.rules:
            rule_action = rule.get("action")
            if rule_action and rule_action != action and rule_action != "*":
                continue
            
            rule_resource = rule.get("resource")
            if rule_resource and rule_resource != resource and rule_resource != "*":
                continue
            
            rule_roles = rule.get("roles", [])
            agent_role = getattr(agent, "role_id", None)
            if rule_roles and agent_role not in rule_roles:
                continue
            
            return rule.get("allow", False)
        
        return None
    
    def _record_decision(
        self,
        agent_id: str,
        action: str,
        resource: Optional[str],
        result: AuthorizationResult,
        reason: str,
    ) -> None:
        """Record a governance decision."""
        decision = GovernanceDecision(
            decision_id=str(uuid.uuid4()),
            agent_id=agent_id,
            action=action,
            resource=resource,
            result=result,
            timestamp=datetime.now(),
            reason=reason,
        )
        self._decisions.append(decision)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Policy Management
    # ═══════════════════════════════════════════════════════════════════════════
    
    def add_policy(
        self,
        name: str,
        rules: List[Dict[str, Any]],
        description: str = "",
        priority: int = 0,
    ) -> Policy:
        """Add a governance policy."""
        policy = Policy(
            policy_id=str(uuid.uuid4()),
            name=name,
            description=description,
            rules=rules,
            priority=priority,
        )
        self._policies[policy.policy_id] = policy
        return policy
    
    def remove_policy(self, policy_id: str) -> bool:
        """Remove a policy."""
        if policy_id in self._policies:
            del self._policies[policy_id]
            return True
        return False
    
    def enable_policy(self, policy_id: str) -> bool:
        """Enable a policy."""
        if policy_id in self._policies:
            self._policies[policy_id].enabled = True
            return True
        return False
    
    def disable_policy(self, policy_id: str) -> bool:
        """Disable a policy."""
        if policy_id in self._policies:
            self._policies[policy_id].enabled = False
            return True
        return False
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Role Permissions
    # ═══════════════════════════════════════════════════════════════════════════
    
    def grant_permission(self, role_id: str, permission: str) -> None:
        """Grant a permission to a role."""
        if role_id not in self._role_permissions:
            self._role_permissions[role_id] = set()
        self._role_permissions[role_id].add(permission)
    
    def revoke_permission(self, role_id: str, permission: str) -> bool:
        """Revoke a permission from a role."""
        if role_id in self._role_permissions:
            self._role_permissions[role_id].discard(permission)
            return True
        return False
    
    def get_permissions(self, role_id: str) -> Set[str]:
        """Get permissions for a role."""
        return self._role_permissions.get(role_id, set()).copy()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Overrides
    # ═══════════════════════════════════════════════════════════════════════════
    
    def set_override(
        self,
        agent_id: str,
        action: str,
        allowed: bool,
    ) -> None:
        """Set an authorization override for an agent."""
        if agent_id not in self._overrides:
            self._overrides[agent_id] = {}
        self._overrides[agent_id][action] = allowed
    
    def clear_override(self, agent_id: str, action: Optional[str] = None) -> None:
        """Clear overrides for an agent."""
        if agent_id in self._overrides:
            if action:
                self._overrides[agent_id].pop(action, None)
            else:
                del self._overrides[agent_id]
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Decisions
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_decisions(
        self,
        agent_id: Optional[str] = None,
        result: Optional[AuthorizationResult] = None,
        limit: int = 100,
    ) -> List[GovernanceDecision]:
        """Get governance decisions."""
        decisions = self._decisions
        
        if agent_id:
            decisions = [d for d in decisions if d.agent_id == agent_id]
        if result:
            decisions = [d for d in decisions if d.result == result]
        
        return decisions[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get governance statistics."""
        result_counts = {}
        for d in self._decisions:
            r = d.result.value
            result_counts[r] = result_counts.get(r, 0) + 1
        
        return {
            "total_policies": len(self._policies),
            "active_policies": sum(1 for p in self._policies.values() if p.enabled),
            "roles_with_permissions": len(self._role_permissions),
            "total_decisions": len(self._decisions),
            "decision_breakdown": result_counts,
            "active_overrides": sum(len(o) for o in self._overrides.values()),
        }
