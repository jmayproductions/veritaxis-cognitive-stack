# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Policy Federation
# ═══════════════════════════════════════════════════════════════════════════════

"""
Policy federation management.

Manages policy synchronization across federations.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class PolicyScope(Enum):
    """Policy scope levels."""
    LOCAL = "local"
    FEDERATION = "federation"
    GLOBAL = "global"


class PolicyType(Enum):
    """Policy types."""
    ACCESS = "access"
    RESOURCE = "resource"
    GOVERNANCE = "governance"
    COMPLIANCE = "compliance"
    SECURITY = "security"


class PolicyPriority(Enum):
    """Policy priority levels."""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class FederatedPolicy:
    """Federated policy definition."""
    id: str
    policy_type: PolicyType
    scope: PolicyScope
    priority: PolicyPriority
    rules: Dict[str, Any]
    origin: str  # Node that created policy
    federations: Set[str] = field(default_factory=set)
    version: int = 1
    created_at: datetime = field(default_factory=datetime.now)


class PolicyFederation:
    """
    Policy federation manager.
    
    Manages policy sync across federations.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._policies: Dict[str, FederatedPolicy] = {}
        self._federation_policies: Dict[str, Set[str]] = {}
        
        # Policy resolution
        self._conflict_resolution = "priority"
        
        # Statistics
        self._stats = {
            "policies_created": 0,
            "policies_synced": 0,
            "conflicts_resolved": 0,
        }
    
    def create_policy(
        self,
        policy_type: PolicyType,
        rules: Dict[str, Any],
        scope: PolicyScope = PolicyScope.LOCAL,
        priority: PolicyPriority = PolicyPriority.NORMAL,
    ) -> FederatedPolicy:
        """Create a policy."""
        policy_id = f"POL-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        policy = FederatedPolicy(
            id=policy_id,
            policy_type=policy_type,
            scope=scope,
            priority=priority,
            rules=rules,
            origin=self._node_id,
        )
        
        self._policies[policy_id] = policy
        self._stats["policies_created"] += 1
        
        return policy
    
    def federate_policy(
        self,
        policy_id: str,
        federation_id: str,
    ) -> Dict[str, Any]:
        """Add policy to federation."""
        if policy_id not in self._policies:
            return {"federated": False, "reason": "policy_not_found"}
        
        policy = self._policies[policy_id]
        policy.federations.add(federation_id)
        policy.scope = PolicyScope.FEDERATION
        
        # Track in federation
        if federation_id not in self._federation_policies:
            self._federation_policies[federation_id] = set()
        self._federation_policies[federation_id].add(policy_id)
        
        return {
            "federated": True,
            "policy_id": policy_id,
            "federation_id": federation_id,
        }
    
    def sync_policy(
        self,
        policy: FederatedPolicy,
        source_node: str,
    ) -> Dict[str, Any]:
        """Sync policy from another node."""
        existing = self._policies.get(policy.id)
        
        if existing:
            if policy.version <= existing.version:
                return {"synced": False, "reason": "stale_version"}
            
            # Check conflicts
            if self._has_conflict(existing, policy):
                resolved = self._resolve_conflict(existing, policy)
                self._policies[policy.id] = resolved
                self._stats["conflicts_resolved"] += 1
            else:
                self._policies[policy.id] = policy
        else:
            self._policies[policy.id] = policy
        
        self._stats["policies_synced"] += 1
        
        return {
            "synced": True,
            "policy_id": policy.id,
            "version": policy.version,
        }
    
    def _has_conflict(
        self,
        local: FederatedPolicy,
        remote: FederatedPolicy,
    ) -> bool:
        """Check for policy conflict."""
        return local.rules != remote.rules
    
    def _resolve_conflict(
        self,
        local: FederatedPolicy,
        remote: FederatedPolicy,
    ) -> FederatedPolicy:
        """Resolve policy conflict."""
        if self._conflict_resolution == "priority":
            priorities = list(PolicyPriority)
            if priorities.index(remote.priority) > priorities.index(local.priority):
                return remote
            return local
        elif self._conflict_resolution == "latest":
            if remote.created_at > local.created_at:
                return remote
            return local
        else:
            return remote
    
    def get_policy(
        self,
        policy_id: str,
    ) -> Optional[FederatedPolicy]:
        """Get policy by ID."""
        return self._policies.get(policy_id)
    
    def get_policies(
        self,
        policy_type: Optional[PolicyType] = None,
        scope: Optional[PolicyScope] = None,
    ) -> List[FederatedPolicy]:
        """Get policies."""
        policies = list(self._policies.values())
        
        if policy_type:
            policies = [p for p in policies if p.policy_type == policy_type]
        
        if scope:
            policies = [p for p in policies if p.scope == scope]
        
        return policies
    
    def get_federation_policies(
        self,
        federation_id: str,
    ) -> List[FederatedPolicy]:
        """Get policies for federation."""
        policy_ids = self._federation_policies.get(federation_id, set())
        return [
            self._policies[pid]
            for pid in policy_ids
            if pid in self._policies
        ]
    
    def evaluate(
        self,
        policy_id: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Evaluate policy against context."""
        policy = self.get_policy(policy_id)
        
        if not policy:
            return {"allowed": False, "reason": "policy_not_found"}
        
        # Simplified evaluation
        allowed = True
        matched_rules = []
        
        for rule_key, rule_value in policy.rules.items():
            if rule_key in context:
                if context[rule_key] != rule_value:
                    allowed = False
                matched_rules.append(rule_key)
        
        return {
            "allowed": allowed,
            "policy_id": policy_id,
            "matched_rules": matched_rules,
        }
    
    def update_policy(
        self,
        policy_id: str,
        rules: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Update policy rules."""
        if policy_id not in self._policies:
            return {"updated": False, "reason": "policy_not_found"}
        
        policy = self._policies[policy_id]
        policy.rules.update(rules)
        policy.version += 1
        
        return {
            "updated": True,
            "policy_id": policy_id,
            "version": policy.version,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get policy federation statistics."""
        return {
            "node_id": self._node_id,
            "total_policies": len(self._policies),
            "federations": len(self._federation_policies),
            **self._stats,
        }
