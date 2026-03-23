# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Delegation Model
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class DelegationStatus(str, Enum):
    """Status of a delegation."""
    PENDING = "pending"
    ACTIVE = "active"
    COMPLETED = "completed"
    REJECTED = "rejected"
    REVOKED = "revoked"
    FAILED = "failed"


@dataclass
class Delegation:
    """A delegation of authority or work."""
    delegation_id: str
    delegator_id: str
    delegatee_id: str
    scope: str
    permissions: List[str]
    status: DelegationStatus = DelegationStatus.PENDING
    depth: int = 0
    parent_delegation: Optional[str] = None
    can_subdelegate: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DelegationChain:
    """Chain of delegations."""
    chain_id: str
    delegations: List[Delegation]
    root_delegator: str
    final_delegatee: str
    total_depth: int


class DelegationModel:
    """
    Model for delegation management.
    
    Provides:
    - Delegation tracking
    - Chain management
    - Sub-delegation control
    """
    
    def __init__(self, max_depth: int = 5):
        self._delegations: Dict[str, Delegation] = {}
        self._by_delegator: Dict[str, List[str]] = {}
        self._by_delegatee: Dict[str, List[str]] = {}
        self._max_depth = max_depth
    
    def create_delegation(
        self,
        delegator_id: str,
        delegatee_id: str,
        scope: str,
        permissions: List[str],
        can_subdelegate: bool = False,
        parent_delegation: Optional[str] = None,
        expires_at: Optional[datetime] = None,
    ) -> Delegation:
        """Create a new delegation."""
        # Calculate depth
        depth = 0
        if parent_delegation:
            parent = self._delegations.get(parent_delegation)
            if parent:
                depth = parent.depth + 1
                if depth > self._max_depth:
                    raise ValueError(f"Max delegation depth ({self._max_depth}) exceeded")
        
        delegation = Delegation(
            delegation_id=str(uuid.uuid4()),
            delegator_id=delegator_id,
            delegatee_id=delegatee_id,
            scope=scope,
            permissions=permissions,
            depth=depth,
            parent_delegation=parent_delegation,
            can_subdelegate=can_subdelegate,
            expires_at=expires_at,
        )
        
        self._delegations[delegation.delegation_id] = delegation
        
        if delegator_id not in self._by_delegator:
            self._by_delegator[delegator_id] = []
        self._by_delegator[delegator_id].append(delegation.delegation_id)
        
        if delegatee_id not in self._by_delegatee:
            self._by_delegatee[delegatee_id] = []
        self._by_delegatee[delegatee_id].append(delegation.delegation_id)
        
        return delegation
    
    def accept_delegation(self, delegation_id: str) -> bool:
        """Accept a delegation."""
        if delegation_id not in self._delegations:
            return False
        self._delegations[delegation_id].status = DelegationStatus.ACTIVE
        return True
    
    def reject_delegation(self, delegation_id: str) -> bool:
        """Reject a delegation."""
        if delegation_id not in self._delegations:
            return False
        self._delegations[delegation_id].status = DelegationStatus.REJECTED
        return True
    
    def revoke_delegation(self, delegation_id: str) -> bool:
        """Revoke a delegation."""
        if delegation_id not in self._delegations:
            return False
        
        # Revoke this and all sub-delegations
        self._delegations[delegation_id].status = DelegationStatus.REVOKED
        self._revoke_subdelegations(delegation_id)
        
        return True
    
    def _revoke_subdelegations(self, parent_id: str) -> None:
        """Revoke all sub-delegations."""
        for d in self._delegations.values():
            if d.parent_delegation == parent_id:
                d.status = DelegationStatus.REVOKED
                self._revoke_subdelegations(d.delegation_id)
    
    def get_delegation(self, delegation_id: str) -> Optional[Delegation]:
        """Get a delegation by ID."""
        return self._delegations.get(delegation_id)
    
    def get_delegations_from(
        self,
        agent_id: str,
        active_only: bool = True,
    ) -> List[Delegation]:
        """Get delegations made by an agent."""
        del_ids = self._by_delegator.get(agent_id, [])
        delegations = [self._delegations[did] for did in del_ids if did in self._delegations]
        
        if active_only:
            delegations = [d for d in delegations if d.status == DelegationStatus.ACTIVE]
        
        return delegations
    
    def get_delegations_to(
        self,
        agent_id: str,
        active_only: bool = True,
    ) -> List[Delegation]:
        """Get delegations received by an agent."""
        del_ids = self._by_delegatee.get(agent_id, [])
        delegations = [self._delegations[did] for did in del_ids if did in self._delegations]
        
        if active_only:
            delegations = [d for d in delegations if d.status == DelegationStatus.ACTIVE]
        
        return delegations
    
    def can_act(
        self,
        agent_id: str,
        permission: str,
        scope: Optional[str] = None,
    ) -> bool:
        """Check if agent has delegated permission."""
        delegations = self.get_delegations_to(agent_id, active_only=True)
        
        for d in delegations:
            if scope and d.scope != scope and d.scope != "*":
                continue
            if permission in d.permissions or "*" in d.permissions:
                return True
        
        return False
    
    def get_delegation_chain(
        self,
        delegation_id: str,
    ) -> Optional[DelegationChain]:
        """Get full delegation chain."""
        if delegation_id not in self._delegations:
            return None
        
        chain = []
        current = self._delegations[delegation_id]
        
        while current:
            chain.insert(0, current)
            if current.parent_delegation:
                current = self._delegations.get(current.parent_delegation)
            else:
                current = None
        
        return DelegationChain(
            chain_id=str(uuid.uuid4()),
            delegations=chain,
            root_delegator=chain[0].delegator_id,
            final_delegatee=chain[-1].delegatee_id,
            total_depth=len(chain),
        )
    
    def cleanup_expired(self) -> int:
        """Clean up expired delegations."""
        now = datetime.now()
        count = 0
        
        for d in self._delegations.values():
            if d.expires_at and d.expires_at < now and d.status == DelegationStatus.ACTIVE:
                d.status = DelegationStatus.REVOKED
                count += 1
        
        return count
    
    def get_stats(self) -> Dict[str, Any]:
        """Get delegation model statistics."""
        by_status = {}
        for d in self._delegations.values():
            s = d.status.value
            by_status[s] = by_status.get(s, 0) + 1
        
        return {
            "total_delegations": len(self._delegations),
            "by_status": by_status,
            "max_depth": self._max_depth,
            "delegators": len(self._by_delegator),
            "delegatees": len(self._by_delegatee),
        }
