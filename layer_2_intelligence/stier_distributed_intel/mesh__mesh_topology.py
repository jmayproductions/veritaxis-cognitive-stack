# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Mesh Topology
# ═══════════════════════════════════════════════════════════════════════════════

"""
Mesh topology management.

Manages mesh network topology.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple


class TopologyType(Enum):
    """Mesh topology types."""
    FULL_MESH = "full_mesh"
    PARTIAL_MESH = "partial_mesh"
    STAR = "star"
    RING = "ring"
    TREE = "tree"
    HYBRID = "hybrid"


class NodeRole(Enum):
    """Node role in topology."""
    CORE = "core"
    EDGE = "edge"
    BRIDGE = "bridge"
    LEAF = "leaf"


@dataclass
class TopologyNode:
    """Node in topology."""
    id: str
    role: NodeRole
    connections: Set[str] = field(default_factory=set)
    position: Tuple[float, float, float] = (0.0, 0.0, 0.0)


class MeshTopology:
    """
    Mesh topology manager.
    
    Manages the structure of the mesh network.
    """
    
    def __init__(self, topology_type: TopologyType = TopologyType.PARTIAL_MESH):
        self._type = topology_type
        self._nodes: Dict[str, TopologyNode] = {}
        self._edges: Set[Tuple[str, str]] = set()
        
        # Topology constraints
        self._max_connections = 10
        self._min_connections = 2
        
        # Statistics
        self._stats = {
            "nodes_added": 0,
            "edges_created": 0,
            "rebalances": 0,
        }
    
    @property
    def topology_type(self) -> TopologyType:
        """Get topology type."""
        return self._type
    
    def add_node(
        self,
        node_id: str,
        role: NodeRole = NodeRole.EDGE,
    ) -> TopologyNode:
        """Add node to topology."""
        node = TopologyNode(
            id=node_id,
            role=role,
        )
        
        self._nodes[node_id] = node
        self._stats["nodes_added"] += 1
        
        return node
    
    def remove_node(self, node_id: str) -> Dict[str, Any]:
        """Remove node from topology."""
        if node_id not in self._nodes:
            return {"removed": False, "reason": "not_found"}
        
        # Remove all edges
        edges_to_remove = [
            e for e in self._edges
            if node_id in e
        ]
        
        for edge in edges_to_remove:
            self._edges.remove(edge)
            # Update neighbor connections
            other = edge[0] if edge[1] == node_id else edge[1]
            if other in self._nodes:
                self._nodes[other].connections.discard(node_id)
        
        del self._nodes[node_id]
        
        return {
            "removed": True,
            "edges_removed": len(edges_to_remove),
        }
    
    def connect(
        self,
        node_a: str,
        node_b: str,
    ) -> Dict[str, Any]:
        """Create connection between nodes."""
        if node_a not in self._nodes or node_b not in self._nodes:
            return {"connected": False, "reason": "node_not_found"}
        
        if node_a == node_b:
            return {"connected": False, "reason": "self_connection"}
        
        # Normalize edge
        edge = tuple(sorted([node_a, node_b]))
        
        if edge in self._edges:
            return {"connected": False, "reason": "already_connected"}
        
        # Check connection limits
        if len(self._nodes[node_a].connections) >= self._max_connections:
            return {"connected": False, "reason": "node_a_at_limit"}
        
        if len(self._nodes[node_b].connections) >= self._max_connections:
            return {"connected": False, "reason": "node_b_at_limit"}
        
        self._edges.add(edge)
        self._nodes[node_a].connections.add(node_b)
        self._nodes[node_b].connections.add(node_a)
        self._stats["edges_created"] += 1
        
        return {
            "connected": True,
            "edge": edge,
        }
    
    def disconnect(
        self,
        node_a: str,
        node_b: str,
    ) -> Dict[str, Any]:
        """Remove connection between nodes."""
        edge = tuple(sorted([node_a, node_b]))
        
        if edge not in self._edges:
            return {"disconnected": False, "reason": "not_connected"}
        
        self._edges.remove(edge)
        
        if node_a in self._nodes:
            self._nodes[node_a].connections.discard(node_b)
        if node_b in self._nodes:
            self._nodes[node_b].connections.discard(node_a)
        
        return {"disconnected": True, "edge": edge}
    
    def get_node(self, node_id: str) -> Optional[TopologyNode]:
        """Get node by ID."""
        return self._nodes.get(node_id)
    
    def get_neighbors(self, node_id: str) -> Set[str]:
        """Get neighbors of node."""
        node = self._nodes.get(node_id)
        return node.connections.copy() if node else set()
    
    def get_path(
        self,
        source: str,
        target: str,
    ) -> List[str]:
        """Find path between nodes (BFS)."""
        if source not in self._nodes or target not in self._nodes:
            return []
        
        if source == target:
            return [source]
        
        visited = {source}
        queue = [(source, [source])]
        
        while queue:
            current, path = queue.pop(0)
            
            for neighbor in self._nodes[current].connections:
                if neighbor == target:
                    return path + [neighbor]
                
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        
        return []
    
    def get_diameter(self) -> int:
        """Calculate topology diameter."""
        if len(self._nodes) <= 1:
            return 0
        
        max_distance = 0
        
        for node_id in self._nodes:
            distances = self._bfs_distances(node_id)
            if distances:
                max_distance = max(max_distance, max(distances.values()))
        
        return max_distance
    
    def _bfs_distances(
        self,
        start: str,
    ) -> Dict[str, int]:
        """Calculate distances from start node."""
        distances = {start: 0}
        queue = [start]
        
        while queue:
            current = queue.pop(0)
            
            for neighbor in self._nodes[current].connections:
                if neighbor not in distances:
                    distances[neighbor] = distances[current] + 1
                    queue.append(neighbor)
        
        return distances
    
    def is_connected(self) -> bool:
        """Check if topology is connected."""
        if len(self._nodes) <= 1:
            return True
        
        start = next(iter(self._nodes))
        distances = self._bfs_distances(start)
        
        return len(distances) == len(self._nodes)
    
    def rebalance(self) -> Dict[str, Any]:
        """Rebalance topology."""
        self._stats["rebalances"] += 1
        
        # Find poorly connected nodes
        poorly_connected = [
            n for n in self._nodes.values()
            if len(n.connections) < self._min_connections
        ]
        
        connections_added = 0
        
        for node in poorly_connected:
            # Find well-connected nodes to link to
            candidates = [
                n for n in self._nodes.values()
                if n.id != node.id
                and n.id not in node.connections
                and len(n.connections) < self._max_connections
            ]
            
            for candidate in candidates[:self._min_connections]:
                if len(node.connections) >= self._min_connections:
                    break
                result = self.connect(node.id, candidate.id)
                if result.get("connected"):
                    connections_added += 1
        
        return {
            "rebalanced": True,
            "connections_added": connections_added,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get topology statistics."""
        return {
            "type": self._type.value,
            "nodes": len(self._nodes),
            "edges": len(self._edges),
            "connected": self.is_connected(),
            **self._stats,
        }
