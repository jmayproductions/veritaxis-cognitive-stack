# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Federation Model
# ═══════════════════════════════════════════════════════════════════════════════

"""
Federation model for cross-organization intelligence.

Defines federation structures and governance.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class FederationStatus(Enum):
    """Federation lifecycle status."""
    FORMING = "forming"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    DISSOLVING = "dissolving"
    DISSOLVED = "dissolved"


class FederationGovernance(Enum):
    """Federation governance models."""
    DEMOCRATIC = "democratic"
    CONSENSUS = "consensus"
    HIERARCHICAL = "hierarchical"
    DELEGATED = "delegated"


class MemberRole(Enum):
    """Member roles in federation."""
    FOUNDER = "founder"
    MEMBER = "member"
    OBSERVER = "observer"
    CANDIDATE = "candidate"


@dataclass
class FederationMember:
    """Federation member."""
    node_id: str
    role: MemberRole
    joined_at: datetime = field(default_factory=datetime.now)
    trust_score: float = 1.0
    voting_weight: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class FederationModel:
    """
    Federation model.
    
    Represents a federation of nodes.
    """
    id: str
    name: str
    governance: FederationGovernance
    status: FederationStatus = FederationStatus.FORMING
    
    # Membership
    members: Dict[str, FederationMember] = field(default_factory=dict)
    
    # Configuration
    min_members: int = 2
    max_members: int = 100
    quorum_threshold: float = 0.5
    
    # Policies
    policies: Dict[str, Any] = field(default_factory=dict)
    
    # History
    created_at: datetime = field(default_factory=datetime.now)
    modified_at: datetime = field(default_factory=datetime.now)
    
    def add_member(
        self,
        node_id: str,
        role: MemberRole = MemberRole.MEMBER,
    ) -> FederationMember:
        """Add member to federation."""
        member = FederationMember(
            node_id=node_id,
            role=role,
        )
        
        self.members[node_id] = member
        self.modified_at = datetime.now()
        
        if len(self.members) >= self.min_members:
            self.status = FederationStatus.ACTIVE
        
        return member
    
    def remove_member(self, node_id: str) -> bool:
        """Remove member from federation."""
        if node_id not in self.members:
            return False
        
        del self.members[node_id]
        self.modified_at = datetime.now()
        
        if len(self.members) < self.min_members:
            self.status = FederationStatus.DISSOLVING
        
        return True
    
    def get_member(self, node_id: str) -> Optional[FederationMember]:
        """Get member by node ID."""
        return self.members.get(node_id)
    
    def has_member(self, node_id: str) -> bool:
        """Check if node is member."""
        return node_id in self.members
    
    def get_members_by_role(
        self,
        role: MemberRole,
    ) -> List[FederationMember]:
        """Get members by role."""
        return [m for m in self.members.values() if m.role == role]
    
    def calculate_quorum(self) -> int:
        """Calculate quorum requirement."""
        return int(len(self.members) * self.quorum_threshold) + 1
    
    def has_quorum(self, votes: int) -> bool:
        """Check if quorum is met."""
        return votes >= self.calculate_quorum()
    
    def set_policy(self, key: str, value: Any) -> None:
        """Set federation policy."""
        self.policies[key] = value
        self.modified_at = datetime.now()
    
    def get_policy(self, key: str) -> Any:
        """Get federation policy."""
        return self.policies.get(key)
    
    def suspend(self) -> None:
        """Suspend federation."""
        self.status = FederationStatus.SUSPENDED
        self.modified_at = datetime.now()
    
    def activate(self) -> None:
        """Activate federation."""
        if len(self.members) >= self.min_members:
            self.status = FederationStatus.ACTIVE
            self.modified_at = datetime.now()
    
    def dissolve(self) -> None:
        """Dissolve federation."""
        self.status = FederationStatus.DISSOLVED
        self.modified_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "governance": self.governance.value,
            "status": self.status.value,
            "members": len(self.members),
            "policies": list(self.policies.keys()),
            "created_at": self.created_at.isoformat(),
        }
