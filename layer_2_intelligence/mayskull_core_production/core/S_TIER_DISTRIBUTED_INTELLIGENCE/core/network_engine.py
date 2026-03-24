# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Network Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Core network engine for distributed intelligence.

Manages the cognitive network topology and operations.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class NetworkMode(Enum):
    """Network operating modes."""
    STANDALONE = "standalone"
    FEDERATED = "federated"
    MESH = "mesh"
    HYBRID = "hybrid"


class NetworkState(Enum):
    """Network states."""
    INITIALIZING = "initializing"
    ACTIVE = "active"
    DEGRADED = "degraded"
    PARTITIONED = "partitioned"
    RECOVERING = "recovering"
    OFFLINE = "offline"


@dataclass
class NetworkNode:
    """Node in the cognitive network."""
    id: str
    address: str
    capabilities: List[str]
    trust_score: float = 1.0
    state: str = "active"
    peers: Set[str] = field(default_factory=set)
    metadata: Dict[str, Any] = field(default_factory=dict)


class NetworkEngine:
    """
    Core network engine.
    
    Manages distributed intelligence network operations.
    """
    
    def __init__(self, node_id: str = "primary"):
        self._node_id = node_id
        self._mode = NetworkMode.STANDALONE
        self._state = NetworkState.INITIALIZING
        
        self._nodes: Dict[str, NetworkNode] = {}
        self._routes: Dict[str, List[str]] = {}
        self._partitions: Dict[str, Set[str]] = {}
        
        # Network metrics
        self._metrics = {
            "messages_sent": 0,
            "messages_received": 0,
            "routes_calculated": 0,
            "partitions_detected": 0,
        }
        
        # Initialize self
        self._state = NetworkState.ACTIVE
    
    @property
    def node_id(self) -> str:
        """Get local node ID."""
        return self._node_id
    
    @property
    def mode(self) -> NetworkMode:
        """Get network mode."""
        return self._mode
    
    @property
    def state(self) -> NetworkState:
        """Get network state."""
        return self._state
    
    def register_node(self, node: NetworkNode) -> Dict[str, Any]:
        """Register a node in the network."""
        if node.id in self._nodes:
            return {
                "registered": False,
                "reason": "node_already_exists",
            }
        
        self._nodes[node.id] = node
        
        # Update mode if needed
        if len(self._nodes) > 1 and self._mode == NetworkMode.STANDALONE:
            self._mode = NetworkMode.FEDERATED
        
        return {
            "registered": True,
            "node_id": node.id,
            "network_size": len(self._nodes),
        }
    
    def unregister_node(self, node_id: str) -> Dict[str, Any]:
        """Remove a node from the network."""
        if node_id not in self._nodes:
            return {"unregistered": False, "reason": "node_not_found"}
        
        del self._nodes[node_id]
        
        # Clean up routes
        self._routes = {
            dest: [n for n in path if n != node_id]
            for dest, path in self._routes.items()
            if dest != node_id
        }
        
        # Update mode
        if len(self._nodes) <= 1:
            self._mode = NetworkMode.STANDALONE
        
        return {"unregistered": True, "node_id": node_id}
    
    def get_node(self, node_id: str) -> Optional[NetworkNode]:
        """Get node by ID."""
        return self._nodes.get(node_id)
    
    def get_nodes(
        self,
        capabilities: Optional[List[str]] = None,
        min_trust: float = 0.0,
    ) -> List[NetworkNode]:
        """Get nodes matching criteria."""
        nodes = list(self._nodes.values())
        
        if capabilities:
            nodes = [
                n for n in nodes
                if all(c in n.capabilities for c in capabilities)
            ]
        
        if min_trust > 0:
            nodes = [n for n in nodes if n.trust_score >= min_trust]
        
        return sorted(nodes, key=lambda n: n.trust_score, reverse=True)
    
    def route_task(
        self,
        task: Dict[str, Any],
        required_capabilities: Optional[List[str]] = None,
    ) -> Optional[NetworkNode]:
        """Route task to best available node."""
        self._metrics["routes_calculated"] += 1
        
        eligible = self.get_nodes(
            capabilities=required_capabilities,
            min_trust=task.get("min_trust", 0.5),
        )
        
        if not eligible:
            return None
        
        # Select by trust score and load
        for node in eligible:
            if node.state == "active":
                return node
        
        return eligible[0] if eligible else None
    
    def send_message(
        self,
        target_id: str,
        message: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Send message to node."""
        if target_id not in self._nodes:
            return {"sent": False, "reason": "target_not_found"}
        
        self._metrics["messages_sent"] += 1
        
        return {
            "sent": True,
            "target": target_id,
            "message_id": f"MSG-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
        }
    
    def broadcast(
        self,
        message: Dict[str, Any],
        exclude: Optional[Set[str]] = None,
    ) -> Dict[str, Any]:
        """Broadcast message to all nodes."""
        exclude = exclude or set()
        targets = [n for n in self._nodes.keys() if n not in exclude]
        
        for target in targets:
            self.send_message(target, message)
        
        return {
            "broadcast": True,
            "targets": len(targets),
        }
    
    def calculate_route(
        self,
        source: str,
        destination: str,
    ) -> List[str]:
        """Calculate route between nodes."""
        if source == destination:
            return [source]
        
        if destination not in self._nodes:
            return []
        
        # Simple path (direct or via peers)
        source_node = self._nodes.get(source)
        if not source_node:
            return []
        
        if destination in source_node.peers:
            return [source, destination]
        
        # Find via common peer
        dest_node = self._nodes.get(destination)
        if dest_node:
            common = source_node.peers & dest_node.peers
            if common:
                via = list(common)[0]
                return [source, via, destination]
        
        return []
    
    def detect_partitions(self) -> List[Set[str]]:
        """Detect network partitions."""
        if not self._nodes:
            return []
        
        visited = set()
        partitions = []
        
        for node_id in self._nodes:
            if node_id not in visited:
                partition = self._traverse(node_id, visited)
                partitions.append(partition)
        
        if len(partitions) > 1:
            self._state = NetworkState.PARTITIONED
            self._metrics["partitions_detected"] += 1
        
        return partitions
    
    def _traverse(self, start: str, visited: Set[str]) -> Set[str]:
        """Traverse connected nodes."""
        partition = set()
        stack = [start]
        
        while stack:
            node_id = stack.pop()
            if node_id in visited:
                continue
            
            visited.add(node_id)
            partition.add(node_id)
            
            node = self._nodes.get(node_id)
            if node:
                for peer in node.peers:
                    if peer not in visited and peer in self._nodes:
                        stack.append(peer)
        
        return partition
    
    def set_mode(self, mode: NetworkMode) -> None:
        """Set network mode."""
        self._mode = mode
    
    def get_topology(self) -> Dict[str, Any]:
        """Get network topology."""
        return {
            "nodes": len(self._nodes),
            "edges": sum(len(n.peers) for n in self._nodes.values()) // 2,
            "mode": self._mode.value,
            "state": self._state.value,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get network statistics."""
        return {
            "node_id": self._node_id,
            "mode": self._mode.value,
            "state": self._state.value,
            "nodes": len(self._nodes),
            "routes": len(self._routes),
            **self._metrics,
        }
