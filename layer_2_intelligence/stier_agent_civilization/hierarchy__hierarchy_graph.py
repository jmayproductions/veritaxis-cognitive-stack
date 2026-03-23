# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Hierarchy Graph
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import uuid


class NodeType(str, Enum):
    """Types of hierarchy nodes."""
    EXECUTIVE = "executive"
    MANAGER = "manager"
    COORDINATOR = "coordinator"
    WORKER = "worker"
    SPECIALIST = "specialist"
    SUPPORT = "support"


class EdgeType(str, Enum):
    """Types of hierarchy edges."""
    REPORTS_TO = "reports_to"
    SUPERVISES = "supervises"
    COORDINATES_WITH = "coordinates_with"
    ADVISES = "advises"
    SUPPORTS = "supports"


@dataclass
class HierarchyNode:
    """A node in the hierarchy."""
    node_id: str
    agent_id: str
    node_type: NodeType
    level: int
    title: str
    span_of_control: int = 0
    is_active: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class HierarchyEdge:
    """An edge in the hierarchy."""
    edge_id: str
    source_id: str
    target_id: str
    edge_type: EdgeType
    weight: float = 1.0
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


class HierarchyGraph:
    """
    Organizational hierarchy graph.
    
    Provides:
    - Node/edge management
    - Path finding
    - Span of control
    """
    
    def __init__(self):
        self._nodes: Dict[str, HierarchyNode] = {}
        self._edges: Dict[str, HierarchyEdge] = {}
        self._by_agent: Dict[str, str] = {}  # agent_id -> node_id
        self._children: Dict[str, Set[str]] = {}  # node_id -> child node_ids
        self._parents: Dict[str, Optional[str]] = {}  # node_id -> parent node_id
        self._root: Optional[str] = None
    
    def add_node(
        self,
        agent_id: str,
        node_type: NodeType,
        level: int,
        title: str,
    ) -> HierarchyNode:
        """Add a node to hierarchy."""
        node = HierarchyNode(
            node_id=str(uuid.uuid4()),
            agent_id=agent_id,
            node_type=node_type,
            level=level,
            title=title,
        )
        
        self._nodes[node.node_id] = node
        self._by_agent[agent_id] = node.node_id
        self._children[node.node_id] = set()
        self._parents[node.node_id] = None
        
        # Set as root if level 0
        if level == 0:
            self._root = node.node_id
        
        return node
    
    def add_edge(
        self,
        source_agent: str,
        target_agent: str,
        edge_type: EdgeType = EdgeType.REPORTS_TO,
    ) -> Optional[HierarchyEdge]:
        """Add an edge between nodes."""
        source_node = self._by_agent.get(source_agent)
        target_node = self._by_agent.get(target_agent)
        
        if not source_node or not target_node:
            return None
        
        edge = HierarchyEdge(
            edge_id=str(uuid.uuid4()),
            source_id=source_node,
            target_id=target_node,
            edge_type=edge_type,
        )
        
        self._edges[edge.edge_id] = edge
        
        # Update parent/child relationships for reports_to
        if edge_type == EdgeType.REPORTS_TO:
            self._parents[source_node] = target_node
            self._children[target_node].add(source_node)
            
            # Update span of control
            self._nodes[target_node].span_of_control = len(self._children[target_node])
        
        return edge
    
    def get_node(self, agent_id: str) -> Optional[HierarchyNode]:
        """Get node for an agent."""
        node_id = self._by_agent.get(agent_id)
        return self._nodes.get(node_id) if node_id else None
    
    def get_superior(self, agent_id: str) -> Optional[HierarchyNode]:
        """Get immediate superior."""
        node_id = self._by_agent.get(agent_id)
        if not node_id:
            return None
        
        parent_id = self._parents.get(node_id)
        return self._nodes.get(parent_id) if parent_id else None
    
    def get_subordinates(self, agent_id: str) -> List[HierarchyNode]:
        """Get immediate subordinates."""
        node_id = self._by_agent.get(agent_id)
        if not node_id:
            return []
        
        child_ids = self._children.get(node_id, set())
        return [self._nodes[cid] for cid in child_ids if cid in self._nodes]
    
    def get_chain_to_root(self, agent_id: str) -> List[HierarchyNode]:
        """Get chain from agent to root."""
        chain = []
        node_id = self._by_agent.get(agent_id)
        
        while node_id:
            if node_id in self._nodes:
                chain.append(self._nodes[node_id])
            node_id = self._parents.get(node_id)
        
        return chain
    
    def get_all_descendants(self, agent_id: str) -> List[HierarchyNode]:
        """Get all descendants of an agent."""
        descendants = []
        node_id = self._by_agent.get(agent_id)
        
        if not node_id:
            return descendants
        
        queue = list(self._children.get(node_id, set()))
        
        while queue:
            current = queue.pop(0)
            if current in self._nodes:
                descendants.append(self._nodes[current])
                queue.extend(self._children.get(current, set()))
        
        return descendants
    
    def get_level_peers(self, agent_id: str) -> List[HierarchyNode]:
        """Get nodes at same level."""
        node_id = self._by_agent.get(agent_id)
        if not node_id:
            return []
        
        level = self._nodes[node_id].level
        return [n for n in self._nodes.values() if n.level == level and n.node_id != node_id]
    
    def get_span_of_control(self, agent_id: str) -> int:
        """Get span of control for an agent."""
        node = self.get_node(agent_id)
        return node.span_of_control if node else 0
    
    def remove_node(self, agent_id: str) -> bool:
        """Remove a node and reassign children."""
        node_id = self._by_agent.get(agent_id)
        if not node_id:
            return False
        
        # Reassign children to parent
        parent_id = self._parents.get(node_id)
        children = self._children.get(node_id, set())
        
        for child_id in children:
            self._parents[child_id] = parent_id
            if parent_id:
                self._children[parent_id].add(child_id)
        
        # Remove from parent's children
        if parent_id and node_id in self._children.get(parent_id, set()):
            self._children[parent_id].discard(node_id)
        
        # Clean up
        del self._nodes[node_id]
        del self._by_agent[agent_id]
        del self._children[node_id]
        del self._parents[node_id]
        
        # Remove edges
        edges_to_remove = [
            eid for eid, e in self._edges.items()
            if e.source_id == node_id or e.target_id == node_id
        ]
        for eid in edges_to_remove:
            del self._edges[eid]
        
        return True
    
    def get_stats(self) -> Dict[str, Any]:
        """Get hierarchy statistics."""
        levels = {}
        for node in self._nodes.values():
            levels[node.level] = levels.get(node.level, 0) + 1
        
        total_span = sum(n.span_of_control for n in self._nodes.values())
        managers = sum(1 for n in self._nodes.values() if n.span_of_control > 0)
        
        return {
            "total_nodes": len(self._nodes),
            "total_edges": len(self._edges),
            "levels": len(levels),
            "by_level": levels,
            "avg_span_of_control": total_span / managers if managers else 0,
        }
