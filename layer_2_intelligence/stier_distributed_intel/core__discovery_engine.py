# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Discovery Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Node discovery engine.

Discovers and announces nodes in the distributed network.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class DiscoveryMethod(Enum):
    """Discovery methods."""
    BROADCAST = "broadcast"
    MULTICAST = "multicast"
    DNS = "dns"
    REGISTRY = "registry"
    GOSSIP = "gossip"
    MANUAL = "manual"


class NodeStatus(Enum):
    """Discovered node status."""
    DISCOVERED = "discovered"
    VERIFIED = "verified"
    ACTIVE = "active"
    STALE = "stale"
    UNREACHABLE = "unreachable"


@dataclass
class DiscoveredNode:
    """Discovered node information."""
    id: str
    address: str
    discovery_method: DiscoveryMethod
    status: NodeStatus
    capabilities: List[str]
    first_seen: datetime = field(default_factory=datetime.now)
    last_seen: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


class DiscoveryEngine:
    """
    Node discovery engine.
    
    Handles discovery and announcement of network nodes.
    """
    
    def __init__(self, node_id: str = "primary"):
        self._node_id = node_id
        self._discovered: Dict[str, DiscoveredNode] = {}
        self._registries: List[str] = []
        self._announce_interval = 30  # seconds
        
        # Discovery settings
        self._methods = {
            DiscoveryMethod.BROADCAST: True,
            DiscoveryMethod.GOSSIP: True,
            DiscoveryMethod.REGISTRY: False,
        }
        
        # Statistics
        self._stats = {
            "discoveries": 0,
            "announcements": 0,
            "verifications": 0,
        }
    
    def announce(
        self,
        capabilities: List[str],
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Announce this node to the network."""
        announcement = {
            "node_id": self._node_id,
            "capabilities": capabilities,
            "metadata": metadata or {},
            "timestamp": datetime.now().isoformat(),
        }
        
        self._stats["announcements"] += 1
        
        return {
            "announced": True,
            "methods": [m.value for m, v in self._methods.items() if v],
            "announcement": announcement,
        }
    
    def discover(
        self,
        method: DiscoveryMethod = DiscoveryMethod.BROADCAST,
        timeout_seconds: int = 5,
    ) -> List[DiscoveredNode]:
        """Discover nodes using specified method."""
        # Simulated discovery
        discovered = []
        
        self._stats["discoveries"] += 1
        
        return discovered
    
    def register_discovered(
        self,
        node_id: str,
        address: str,
        method: DiscoveryMethod,
        capabilities: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> DiscoveredNode:
        """Register a discovered node."""
        now = datetime.now()
        
        if node_id in self._discovered:
            node = self._discovered[node_id]
            node.last_seen = now
            node.status = NodeStatus.ACTIVE
        else:
            node = DiscoveredNode(
                id=node_id,
                address=address,
                discovery_method=method,
                status=NodeStatus.DISCOVERED,
                capabilities=capabilities or [],
                first_seen=now,
                last_seen=now,
                metadata=metadata or {},
            )
            self._discovered[node_id] = node
        
        return node
    
    def verify_node(
        self,
        node_id: str,
    ) -> Dict[str, Any]:
        """Verify a discovered node."""
        if node_id not in self._discovered:
            return {"verified": False, "reason": "node_not_found"}
        
        node = self._discovered[node_id]
        
        # Simulated verification
        node.status = NodeStatus.VERIFIED
        node.last_seen = datetime.now()
        
        self._stats["verifications"] += 1
        
        return {
            "verified": True,
            "node_id": node_id,
            "status": node.status.value,
        }
    
    def get_discovered(
        self,
        status: Optional[NodeStatus] = None,
        capabilities: Optional[List[str]] = None,
    ) -> List[DiscoveredNode]:
        """Get discovered nodes."""
        nodes = list(self._discovered.values())
        
        if status:
            nodes = [n for n in nodes if n.status == status]
        
        if capabilities:
            nodes = [
                n for n in nodes
                if all(c in n.capabilities for c in capabilities)
            ]
        
        return nodes
    
    def get_active_nodes(self) -> List[DiscoveredNode]:
        """Get active discovered nodes."""
        return self.get_discovered(status=NodeStatus.ACTIVE)
    
    def mark_unreachable(self, node_id: str) -> Dict[str, Any]:
        """Mark node as unreachable."""
        if node_id not in self._discovered:
            return {"marked": False, "reason": "node_not_found"}
        
        self._discovered[node_id].status = NodeStatus.UNREACHABLE
        
        return {"marked": True, "node_id": node_id}
    
    def prune_stale(
        self,
        max_age_seconds: int = 300,
    ) -> Dict[str, Any]:
        """Prune stale nodes."""
        now = datetime.now()
        cutoff = now - timedelta(seconds=max_age_seconds)
        
        stale = [
            nid for nid, node in self._discovered.items()
            if node.last_seen < cutoff
        ]
        
        for nid in stale:
            self._discovered[nid].status = NodeStatus.STALE
        
        return {
            "pruned": len(stale),
            "node_ids": stale,
        }
    
    def add_registry(self, registry_address: str) -> None:
        """Add discovery registry."""
        if registry_address not in self._registries:
            self._registries.append(registry_address)
    
    def enable_method(self, method: DiscoveryMethod) -> None:
        """Enable discovery method."""
        self._methods[method] = True
    
    def disable_method(self, method: DiscoveryMethod) -> None:
        """Disable discovery method."""
        self._methods[method] = False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get discovery statistics."""
        return {
            "discovered_nodes": len(self._discovered),
            "active_nodes": len(self.get_active_nodes()),
            "registries": len(self._registries),
            **self._stats,
        }
