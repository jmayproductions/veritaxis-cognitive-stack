# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Node Model
# ═══════════════════════════════════════════════════════════════════════════════

"""
Core node model for distributed intelligence.

Defines the fundamental node entity.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class NodeType(Enum):
    """Types of cognitive nodes."""
    COMPUTE = "compute"
    MEMORY = "memory"
    REASONING = "reasoning"
    ORCHESTRATION = "orchestration"
    GATEWAY = "gateway"
    STORAGE = "storage"
    HYBRID = "hybrid"


class NodeRole(Enum):
    """Node roles in network."""
    LEADER = "leader"
    FOLLOWER = "follower"
    CANDIDATE = "candidate"
    OBSERVER = "observer"
    STANDBY = "standby"


@dataclass
class NodeModel:
    """
    Core cognitive node model.
    
    Represents a node in the distributed intelligence network.
    """
    id: str
    node_type: NodeType
    address: str
    role: NodeRole = NodeRole.FOLLOWER
    
    # Identity
    public_key: Optional[str] = None
    certificate: Optional[str] = None
    
    # Network
    peers: Set[str] = field(default_factory=set)
    federations: Set[str] = field(default_factory=set)
    
    # Capabilities
    capabilities: List[str] = field(default_factory=list)
    capacity: Dict[str, float] = field(default_factory=dict)
    
    # State
    state: str = "initialized"
    version: str = "1.0.0"
    
    # Metrics
    trust_score: float = 1.0
    cognitive_score: float = 1.0
    load: float = 0.0
    
    # Timestamps
    created_at: datetime = field(default_factory=datetime.now)
    last_seen: datetime = field(default_factory=datetime.now)
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def can_execute(self, task: Dict[str, Any]) -> bool:
        """Check if node can execute task."""
        required = task.get("required_capabilities", [])
        return all(cap in self.capabilities for cap in required)
    
    def trust(self, other: 'NodeModel') -> bool:
        """Check if this node trusts another."""
        # Trust based on score threshold
        return other.trust_score >= 0.5
    
    def update_last_seen(self) -> None:
        """Update last seen timestamp."""
        self.last_seen = datetime.now()
    
    def add_peer(self, peer_id: str) -> None:
        """Add peer connection."""
        self.peers.add(peer_id)
    
    def remove_peer(self, peer_id: str) -> None:
        """Remove peer connection."""
        self.peers.discard(peer_id)
    
    def join_federation(self, federation_id: str) -> None:
        """Join a federation."""
        self.federations.add(federation_id)
    
    def leave_federation(self, federation_id: str) -> None:
        """Leave a federation."""
        self.federations.discard(federation_id)
    
    def set_role(self, role: NodeRole) -> None:
        """Set node role."""
        self.role = role
    
    def update_load(self, load: float) -> None:
        """Update node load."""
        self.load = max(0.0, min(1.0, load))
    
    def add_capability(self, capability: str) -> None:
        """Add capability."""
        if capability not in self.capabilities:
            self.capabilities.append(capability)
    
    def remove_capability(self, capability: str) -> None:
        """Remove capability."""
        if capability in self.capabilities:
            self.capabilities.remove(capability)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "type": self.node_type.value,
            "address": self.address,
            "role": self.role.value,
            "state": self.state,
            "capabilities": self.capabilities,
            "trust_score": self.trust_score,
            "cognitive_score": self.cognitive_score,
            "load": self.load,
            "peers": list(self.peers),
            "federations": list(self.federations),
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'NodeModel':
        """Create from dictionary."""
        return cls(
            id=data["id"],
            node_type=NodeType(data.get("type", "hybrid")),
            address=data.get("address", ""),
            role=NodeRole(data.get("role", "follower")),
            state=data.get("state", "initialized"),
            capabilities=data.get("capabilities", []),
            trust_score=data.get("trust_score", 1.0),
            cognitive_score=data.get("cognitive_score", 1.0),
            load=data.get("load", 0.0),
            peers=set(data.get("peers", [])),
            federations=set(data.get("federations", [])),
        )
