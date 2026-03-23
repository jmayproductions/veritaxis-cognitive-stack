# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Policy Sync
# ═══════════════════════════════════════════════════════════════════════════════

"""
Policy synchronization.

Synchronizes policies across federated nodes.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class PolicyDomain(Enum):
    """Policy domains."""
    SECURITY = "security"
    GOVERNANCE = "governance"
    COMPLIANCE = "compliance"
    OPERATIONAL = "operational"
    TRUST = "trust"


class PolicyScope(Enum):
    """Policy scope."""
    NODE = "node"
    FEDERATION = "federation"
    GLOBAL = "global"


@dataclass
class SyncablePolicy:
    """Syncable policy."""
    id: str
    name: str
    domain: PolicyDomain
    scope: PolicyScope
    rules: Dict[str, Any]
    version: int = 1
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class PolicySyncResult:
    """Policy sync result."""
    policy_id: str
    target: str
    success: bool
    reason: str = ""
    timestamp: datetime = field(default_factory=datetime.now)


class PolicySync:
    """
    Policy synchronization engine.
    
    Synchronizes policies across federation.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._policies: Dict[str, SyncablePolicy] = {}
        self._sync_results: List[PolicySyncResult] = []
        
        # Federation peers
        self._federation_peers: Set[str] = set()
        
        # Statistics
        self._stats = {
            "policies_synced": 0,
            "sync_failures": 0,
            "policies_received": 0,
        }
    
    def register_policy(
        self,
        name: str,
        domain: PolicyDomain,
        scope: PolicyScope,
        rules: Dict[str, Any],
    ) -> SyncablePolicy:
        """Register policy."""
        policy_id = f"pol-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        
        policy = SyncablePolicy(
            id=policy_id,
            name=name,
            domain=domain,
            scope=scope,
            rules=rules,
        )
        
        self._policies[policy_id] = policy
        
        return policy
    
    def update_policy(
        self,
        policy_id: str,
        rules: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Update policy rules."""
        if policy_id not in self._policies:
            return {"updated": False, "reason": "not_found"}
        
        policy = self._policies[policy_id]
        policy.rules = rules
        policy.version += 1
        policy.updated_at = datetime.now()
        
        return {"updated": True, "version": policy.version}
    
    def sync_policy(
        self,
        policy_id: str,
        targets: Optional[List[str]] = None,
    ) -> List[PolicySyncResult]:
        """Sync policy to targets."""
        if policy_id not in self._policies:
            return [PolicySyncResult(
                policy_id=policy_id,
                target="",
                success=False,
                reason="policy_not_found",
            )]
        
        policy = self._policies[policy_id]
        
        # Determine targets
        if targets is None:
            if policy.scope == PolicyScope.FEDERATION:
                targets = list(self._federation_peers)
            elif policy.scope == PolicyScope.GLOBAL:
                targets = list(self._federation_peers)
            else:
                targets = []
        
        results = []
        
        for target in targets:
            # Simulate sync (in production, would send to peer)
            result = PolicySyncResult(
                policy_id=policy_id,
                target=target,
                success=True,
            )
            results.append(result)
            self._stats["policies_synced"] += 1
        
        self._sync_results.extend(results)
        
        return results
    
    def receive_policy(
        self,
        policy_data: Dict[str, Any],
        source: str,
    ) -> Dict[str, Any]:
        """Receive policy from peer."""
        policy_id = policy_data.get("id")
        name = policy_data.get("name", "")
        version = policy_data.get("version", 1)
        
        # Check if exists
        if policy_id in self._policies:
            existing = self._policies[policy_id]
            if existing.version >= version:
                return {"accepted": False, "reason": "local_newer"}
            
            # Update
            existing.rules = policy_data.get("rules", {})
            existing.version = version
            existing.updated_at = datetime.now()
            
            self._stats["policies_received"] += 1
            return {"accepted": True, "action": "updated"}
        
        # Create new
        policy = SyncablePolicy(
            id=policy_id,
            name=name,
            domain=PolicyDomain(policy_data.get("domain", "operational")),
            scope=PolicyScope(policy_data.get("scope", "node")),
            rules=policy_data.get("rules", {}),
            version=version,
        )
        
        self._policies[policy_id] = policy
        self._stats["policies_received"] += 1
        
        return {"accepted": True, "action": "created"}
    
    def add_federation_peer(
        self,
        peer_id: str,
    ) -> Dict[str, Any]:
        """Add federation peer."""
        self._federation_peers.add(peer_id)
        return {"added": True, "peer_id": peer_id}
    
    def sync_all(
        self,
        domain: Optional[PolicyDomain] = None,
    ) -> Dict[str, Any]:
        """Sync all policies."""
        synced = 0
        
        for policy_id, policy in self._policies.items():
            if domain and policy.domain != domain:
                continue
            
            if policy.scope == PolicyScope.NODE:
                continue
            
            results = self.sync_policy(policy_id)
            synced += len([r for r in results if r.success])
        
        return {"synced": synced}
    
    def get_policy(
        self,
        policy_id: str,
    ) -> Optional[SyncablePolicy]:
        """Get policy."""
        return self._policies.get(policy_id)
    
    def list_policies(
        self,
        domain: Optional[PolicyDomain] = None,
        scope: Optional[PolicyScope] = None,
    ) -> List[SyncablePolicy]:
        """List policies."""
        policies = list(self._policies.values())
        
        if domain:
            policies = [p for p in policies if p.domain == domain]
        
        if scope:
            policies = [p for p in policies if p.scope == scope]
        
        return policies
    
    def export_policy(
        self,
        policy_id: str,
    ) -> Optional[Dict[str, Any]]:
        """Export policy for sync."""
        policy = self._policies.get(policy_id)
        if not policy:
            return None
        
        return {
            "id": policy.id,
            "name": policy.name,
            "domain": policy.domain.value,
            "scope": policy.scope.value,
            "rules": policy.rules,
            "version": policy.version,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get sync statistics."""
        return {
            "node_id": self._node_id,
            "total_policies": len(self._policies),
            "federation_peers": len(self._federation_peers),
            **self._stats,
        }
