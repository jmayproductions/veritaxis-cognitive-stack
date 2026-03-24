# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Federation Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Federation engine for cross-organization intelligence.

Manages trust-based federation of autonomous nodes.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class FederationType(Enum):
    """Types of federation."""
    BILATERAL = "bilateral"
    MULTILATERAL = "multilateral"
    HIERARCHICAL = "hierarchical"
    MESH = "mesh"
    CONSORTIUM = "consortium"


class FederationState(Enum):
    """Federation states."""
    PROPOSED = "proposed"
    NEGOTIATING = "negotiating"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    TERMINATED = "terminated"


@dataclass
class FederationAgreement:
    """Federation agreement between nodes."""
    id: str
    members: Set[str]
    federation_type: FederationType
    state: FederationState
    policies: Dict[str, Any]
    created_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None


class FederationEngine:
    """
    Federation engine.
    
    Manages trust-based federation of distributed nodes.
    """
    
    def __init__(self):
        self._federations: Dict[str, FederationAgreement] = {}
        self._node_federations: Dict[str, Set[str]] = {}
        self._pending_proposals: Dict[str, Dict[str, Any]] = {}
        
        # Federation policies
        self._default_policies = {
            "resource_sharing": True,
            "task_routing": True,
            "memory_sync": False,
            "policy_sync": True,
            "governance_alignment": True,
        }
        
        # Statistics
        self._stats = {
            "federations_created": 0,
            "federations_active": 0,
            "proposals_sent": 0,
            "proposals_accepted": 0,
        }
    
    def propose_federation(
        self,
        proposer: str,
        target: str,
        federation_type: FederationType = FederationType.BILATERAL,
        policies: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Propose federation to another node."""
        proposal_id = f"FED-PROP-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        self._pending_proposals[proposal_id] = {
            "proposer": proposer,
            "target": target,
            "type": federation_type,
            "policies": policies or self._default_policies.copy(),
            "proposed_at": datetime.now(),
        }
        
        self._stats["proposals_sent"] += 1
        
        return {
            "proposal_id": proposal_id,
            "status": "pending",
            "target": target,
        }
    
    def accept_proposal(
        self,
        proposal_id: str,
        acceptor: str,
        policy_modifications: Optional[Dict[str, Any]] = None,
    ) -> Optional[FederationAgreement]:
        """Accept federation proposal."""
        if proposal_id not in self._pending_proposals:
            return None
        
        proposal = self._pending_proposals.pop(proposal_id)
        
        if acceptor != proposal["target"]:
            return None
        
        # Merge policies
        final_policies = proposal["policies"].copy()
        if policy_modifications:
            final_policies.update(policy_modifications)
        
        # Create federation
        federation = self._create_federation(
            members={proposal["proposer"], acceptor},
            federation_type=proposal["type"],
            policies=final_policies,
        )
        
        self._stats["proposals_accepted"] += 1
        
        return federation
    
    def reject_proposal(
        self,
        proposal_id: str,
        reason: str,
    ) -> Dict[str, Any]:
        """Reject federation proposal."""
        if proposal_id not in self._pending_proposals:
            return {"rejected": False, "reason": "proposal_not_found"}
        
        proposal = self._pending_proposals.pop(proposal_id)
        
        return {
            "rejected": True,
            "proposal_id": proposal_id,
            "reason": reason,
        }
    
    def _create_federation(
        self,
        members: Set[str],
        federation_type: FederationType,
        policies: Dict[str, Any],
    ) -> FederationAgreement:
        """Create new federation."""
        fed_id = f"FED-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        federation = FederationAgreement(
            id=fed_id,
            members=members,
            federation_type=federation_type,
            state=FederationState.ACTIVE,
            policies=policies,
        )
        
        self._federations[fed_id] = federation
        
        # Track node memberships
        for member in members:
            if member not in self._node_federations:
                self._node_federations[member] = set()
            self._node_federations[member].add(fed_id)
        
        self._stats["federations_created"] += 1
        self._stats["federations_active"] += 1
        
        return federation
    
    def federate(
        self,
        node_a: str,
        node_b: str,
        trust_verified: bool = True,
    ) -> Optional[FederationAgreement]:
        """Direct federation between two nodes."""
        if not trust_verified:
            return None
        
        return self._create_federation(
            members={node_a, node_b},
            federation_type=FederationType.BILATERAL,
            policies=self._default_policies.copy(),
        )
    
    def join_federation(
        self,
        federation_id: str,
        node_id: str,
        sponsor: str,
    ) -> Dict[str, Any]:
        """Join existing federation."""
        if federation_id not in self._federations:
            return {"joined": False, "reason": "federation_not_found"}
        
        federation = self._federations[federation_id]
        
        if sponsor not in federation.members:
            return {"joined": False, "reason": "sponsor_not_member"}
        
        # Add member
        federation.members.add(node_id)
        
        if node_id not in self._node_federations:
            self._node_federations[node_id] = set()
        self._node_federations[node_id].add(federation_id)
        
        return {
            "joined": True,
            "federation_id": federation_id,
            "members": len(federation.members),
        }
    
    def leave_federation(
        self,
        federation_id: str,
        node_id: str,
    ) -> Dict[str, Any]:
        """Leave a federation."""
        if federation_id not in self._federations:
            return {"left": False, "reason": "federation_not_found"}
        
        federation = self._federations[federation_id]
        
        if node_id not in federation.members:
            return {"left": False, "reason": "not_a_member"}
        
        federation.members.remove(node_id)
        
        if node_id in self._node_federations:
            self._node_federations[node_id].discard(federation_id)
        
        # Dissolve if too few members
        if len(federation.members) < 2:
            return self.dissolve_federation(federation_id)
        
        return {
            "left": True,
            "federation_id": federation_id,
            "remaining_members": len(federation.members),
        }
    
    def dissolve_federation(
        self,
        federation_id: str,
    ) -> Dict[str, Any]:
        """Dissolve a federation."""
        if federation_id not in self._federations:
            return {"dissolved": False, "reason": "federation_not_found"}
        
        federation = self._federations[federation_id]
        federation.state = FederationState.TERMINATED
        
        # Remove from node tracking
        for member in federation.members:
            if member in self._node_federations:
                self._node_federations[member].discard(federation_id)
        
        self._stats["federations_active"] -= 1
        
        return {
            "dissolved": True,
            "federation_id": federation_id,
        }
    
    def get_federation(
        self,
        federation_id: str,
    ) -> Optional[FederationAgreement]:
        """Get federation by ID."""
        return self._federations.get(federation_id)
    
    def get_node_federations(
        self,
        node_id: str,
    ) -> List[FederationAgreement]:
        """Get all federations for a node."""
        fed_ids = self._node_federations.get(node_id, set())
        return [
            self._federations[fid]
            for fid in fed_ids
            if fid in self._federations
        ]
    
    def are_federated(
        self,
        node_a: str,
        node_b: str,
    ) -> bool:
        """Check if two nodes are federated."""
        a_feds = self._node_federations.get(node_a, set())
        b_feds = self._node_federations.get(node_b, set())
        
        common = a_feds & b_feds
        
        for fed_id in common:
            fed = self._federations.get(fed_id)
            if fed and fed.state == FederationState.ACTIVE:
                return True
        
        return False
    
    def get_federated_peers(
        self,
        node_id: str,
    ) -> Set[str]:
        """Get all federated peers of a node."""
        peers = set()
        
        for fed in self.get_node_federations(node_id):
            if fed.state == FederationState.ACTIVE:
                peers.update(fed.members)
        
        peers.discard(node_id)
        return peers
    
    def update_policy(
        self,
        federation_id: str,
        policy_key: str,
        policy_value: Any,
    ) -> Dict[str, Any]:
        """Update federation policy."""
        if federation_id not in self._federations:
            return {"updated": False, "reason": "federation_not_found"}
        
        self._federations[federation_id].policies[policy_key] = policy_value
        
        return {
            "updated": True,
            "federation_id": federation_id,
            "policy": policy_key,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get federation statistics."""
        return {
            **self._stats,
            "total_federations": len(self._federations),
            "nodes_federated": len(self._node_federations),
        }
