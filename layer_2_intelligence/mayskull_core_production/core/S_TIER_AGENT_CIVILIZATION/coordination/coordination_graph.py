# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Coordination Graph
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import uuid


class NodeStatus(str, Enum):
    """Status of coordination node."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    BUSY = "busy"
    PAUSED = "paused"


class EdgeType(str, Enum):
    """Type of coordination edge."""
    DEPENDENCY = "dependency"
    COMMUNICATION = "communication"
    SUPERVISION = "supervision"
    COLLABORATION = "collaboration"


@dataclass
class CoordinationNode:
    """A node in the coordination graph."""
    node_id: str
    agent_id: str
    capabilities: Set[str] = field(default_factory=set)
    status: NodeStatus = NodeStatus.ACTIVE
    load: float = 0.0
    max_load: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CoordinationEdge:
    """An edge in the coordination graph."""
    edge_id: str
    source_id: str
    target_id: str
    edge_type: EdgeType
    weight: float = 1.0
    latency: float = 0.0
    active: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


class CoordinationGraph:
    """
    Graph for agent coordination relationships.
    
    Provides:
    - Node/edge management
    - Path finding
    - Cluster detection
    """
    
    def __init__(self):
        self._nodes: Dict[str, CoordinationNode] = {}
        self._edges: Dict[str, CoordinationEdge] = {}
        self._outgoing: Dict[str, List[str]] = {}
        self._incoming: Dict[str, List[str]] = {}
    
    def add_node(self, node: CoordinationNode) -> None:
        """Add a coordination node."""
        self._nodes[node.node_id] = node
        if node.node_id not in self._outgoing:
            self._outgoing[node.node_id] = []
        if node.node_id not in self._incoming:
            self._incoming[node.node_id] = []
    
    def add_edge(self, edge: CoordinationEdge) -> None:
        """Add a coordination edge."""
        self._edges[edge.edge_id] = edge
        
        if edge.source_id not in self._outgoing:
            self._outgoing[edge.source_id] = []
        self._outgoing[edge.source_id].append(edge.edge_id)
        
        if edge.target_id not in self._incoming:
            self._incoming[edge.target_id] = []
        self._incoming[edge.target_id].append(edge.edge_id)
    
    def create_node(
        self,
        agent_id: str,
        capabilities: Optional[Set[str]] = None,
    ) -> CoordinationNode:
        """Create and add a node."""
        node = CoordinationNode(
            node_id=str(uuid.uuid4()),
            agent_id=agent_id,
            capabilities=capabilities or set(),
        )
        self.add_node(node)
        return node
    
    def create_edge(
        self,
        source_id: str,
        target_id: str,
        edge_type: EdgeType,
        weight: float = 1.0,
    ) -> CoordinationEdge:
        """Create and add an edge."""
        edge = CoordinationEdge(
            edge_id=str(uuid.uuid4()),
            source_id=source_id,
            target_id=target_id,
            edge_type=edge_type,
            weight=weight,
        )
        self.add_edge(edge)
        return edge
    
    def get_node(self, node_id: str) -> Optional[CoordinationNode]:
        """Get a node by ID."""
        return self._nodes.get(node_id)
    
    def get_node_by_agent(self, agent_id: str) -> Optional[CoordinationNode]:
        """Get node for an agent."""
        for node in self._nodes.values():
            if node.agent_id == agent_id:
                return node
        return None
    
    def get_neighbors(self, node_id: str) -> List[CoordinationNode]:
        """Get neighboring nodes."""
        neighbors = []
        
        for edge_id in self._outgoing.get(node_id, []):
            edge = self._edges.get(edge_id)
            if edge and edge.active:
                neighbor = self._nodes.get(edge.target_id)
                if neighbor:
                    neighbors.append(neighbor)
        
        return neighbors
    
    def get_collaborators(self, node_id: str) -> List[CoordinationNode]:
        """Get collaborating nodes."""
        collaborators = []
        
        for edge_id in self._outgoing.get(node_id, []) + self._incoming.get(node_id, []):
            edge = self._edges.get(edge_id)
            if edge and edge.edge_type == EdgeType.COLLABORATION:
                other_id = edge.target_id if edge.source_id == node_id else edge.source_id
                other = self._nodes.get(other_id)
                if other:
                    collaborators.append(other)
        
        return list({n.node_id: n for n in collaborators}.values())
    
    def find_path(
        self,
        source_id: str,
        target_id: str,
        edge_types: Optional[List[EdgeType]] = None,
    ) -> Optional[List[str]]:
        """Find path between nodes."""
        if source_id == target_id:
            return [source_id]
        
        queue = [(source_id, [source_id])]
        visited = {source_id}
        
        while queue:
            current, path = queue.pop(0)
            
            for edge_id in self._outgoing.get(current, []):
                edge = self._edges.get(edge_id)
                if not edge or not edge.active:
                    continue
                if edge_types and edge.edge_type not in edge_types:
                    continue
                
                if edge.target_id == target_id:
                    return path + [target_id]
                
                if edge.target_id not in visited:
                    visited.add(edge.target_id)
                    queue.append((edge.target_id, path + [edge.target_id]))
        
        return None
    
    def find_nodes_with_capability(self, capability: str) -> List[CoordinationNode]:
        """Find nodes with a capability."""
        return [
            n for n in self._nodes.values()
            if capability in n.capabilities and n.status == NodeStatus.ACTIVE
        ]
    
    def get_available_nodes(self) -> List[CoordinationNode]:
        """Get nodes with capacity."""
        return [
            n for n in self._nodes.values()
            if n.status == NodeStatus.ACTIVE and n.load < n.max_load
        ]
    
    def update_load(self, node_id: str, delta: float) -> bool:
        """Update node load."""
        node = self._nodes.get(node_id)
        if not node:
            return False
        
        node.load = max(0.0, min(node.max_load, node.load + delta))
        return True
    
    def get_stats(self) -> Dict[str, Any]:
        """Get graph statistics."""
        active_nodes = sum(1 for n in self._nodes.values() if n.status == NodeStatus.ACTIVE)
        active_edges = sum(1 for e in self._edges.values() if e.active)
        
        return {
            "total_nodes": len(self._nodes),
            "active_nodes": active_nodes,
            "total_edges": len(self._edges),
            "active_edges": active_edges,
            "edge_types": {
                et.value: sum(1 for e in self._edges.values() if e.edge_type == et)
                for et in EdgeType
            },
        }
