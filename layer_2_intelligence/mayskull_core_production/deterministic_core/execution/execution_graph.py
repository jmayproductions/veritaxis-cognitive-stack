# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Execution Graph
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional, Set
from enum import Enum
import uuid


class NodeStatus(str, Enum):
    """Execution node status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class GraphNode:
    """Node in the execution graph."""
    node_id: str
    name: str
    node_type: str
    status: NodeStatus = NodeStatus.PENDING
    input_data: Dict[str, Any] = field(default_factory=dict)
    output_data: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error: Optional[str] = None


@dataclass
class GraphEdge:
    """Edge connecting nodes in the graph."""
    edge_id: str
    source_id: str
    target_id: str
    edge_type: str = "dependency"
    condition: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class ExecutionGraph:
    """
    Represents execution as a directed acyclic graph.
    
    Execution = Graph (nodes, edges, state transitions, decision points)
    
    Provides:
    - Node and edge management
    - Topological ordering
    - Dependency tracking
    - Execution flow analysis
    """
    
    def __init__(self, graph_id: Optional[str] = None):
        self._graph_id = graph_id or str(uuid.uuid4())
        self._nodes: Dict[str, GraphNode] = {}
        self._edges: Dict[str, GraphEdge] = {}
        self._adjacency: Dict[str, List[str]] = {}  # node_id -> [target_ids]
        self._reverse_adjacency: Dict[str, List[str]] = {}  # node_id -> [source_ids]
        self._created_at = datetime.now()
    
    @property
    def graph_id(self) -> str:
        return self._graph_id
    
    def add_node(
        self,
        name: str,
        node_type: str,
        node_id: Optional[str] = None,
        input_data: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> GraphNode:
        """Add a node to the graph."""
        node_id = node_id or str(uuid.uuid4())
        
        node = GraphNode(
            node_id=node_id,
            name=name,
            node_type=node_type,
            input_data=input_data or {},
            metadata=metadata or {},
        )
        
        self._nodes[node_id] = node
        self._adjacency[node_id] = []
        self._reverse_adjacency[node_id] = []
        
        return node
    
    def add_edge(
        self,
        source_id: str,
        target_id: str,
        edge_type: str = "dependency",
        condition: Optional[str] = None,
        edge_id: Optional[str] = None,
    ) -> GraphEdge:
        """Add an edge between nodes."""
        if source_id not in self._nodes:
            raise ValueError(f"Source node {source_id} not found")
        if target_id not in self._nodes:
            raise ValueError(f"Target node {target_id} not found")
        
        edge_id = edge_id or str(uuid.uuid4())
        
        edge = GraphEdge(
            edge_id=edge_id,
            source_id=source_id,
            target_id=target_id,
            edge_type=edge_type,
            condition=condition,
        )
        
        self._edges[edge_id] = edge
        self._adjacency[source_id].append(target_id)
        self._reverse_adjacency[target_id].append(source_id)
        
        return edge
    
    def get_node(self, node_id: str) -> Optional[GraphNode]:
        """Get a node by ID."""
        return self._nodes.get(node_id)
    
    def get_edge(self, edge_id: str) -> Optional[GraphEdge]:
        """Get an edge by ID."""
        return self._edges.get(edge_id)
    
    def get_successors(self, node_id: str) -> List[GraphNode]:
        """Get nodes that depend on this node."""
        target_ids = self._adjacency.get(node_id, [])
        return [self._nodes[tid] for tid in target_ids if tid in self._nodes]
    
    def get_predecessors(self, node_id: str) -> List[GraphNode]:
        """Get nodes this node depends on."""
        source_ids = self._reverse_adjacency.get(node_id, [])
        return [self._nodes[sid] for sid in source_ids if sid in self._nodes]
    
    def get_root_nodes(self) -> List[GraphNode]:
        """Get nodes with no dependencies."""
        return [
            node for node_id, node in self._nodes.items()
            if not self._reverse_adjacency.get(node_id)
        ]
    
    def get_leaf_nodes(self) -> List[GraphNode]:
        """Get nodes with no dependents."""
        return [
            node for node_id, node in self._nodes.items()
            if not self._adjacency.get(node_id)
        ]
    
    def topological_sort(self) -> List[GraphNode]:
        """Return nodes in topological order."""
        in_degree = {node_id: 0 for node_id in self._nodes}
        
        for node_id in self._nodes:
            for target_id in self._adjacency.get(node_id, []):
                in_degree[target_id] += 1
        
        queue = [nid for nid, deg in in_degree.items() if deg == 0]
        result = []
        
        while queue:
            node_id = queue.pop(0)
            result.append(self._nodes[node_id])
            
            for target_id in self._adjacency.get(node_id, []):
                in_degree[target_id] -= 1
                if in_degree[target_id] == 0:
                    queue.append(target_id)
        
        if len(result) != len(self._nodes):
            raise RuntimeError("Graph has cycles")
        
        return result
    
    def has_cycle(self) -> bool:
        """Check if graph has cycles."""
        try:
            self.topological_sort()
            return False
        except RuntimeError:
            return True
    
    def update_node_status(
        self,
        node_id: str,
        status: NodeStatus,
        output_data: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None,
    ) -> None:
        """Update node status."""
        node = self._nodes.get(node_id)
        if not node:
            raise ValueError(f"Node {node_id} not found")
        
        node.status = status
        
        if status == NodeStatus.RUNNING:
            node.started_at = datetime.now()
        elif status in (NodeStatus.COMPLETED, NodeStatus.FAILED):
            node.completed_at = datetime.now()
        
        if output_data:
            node.output_data = output_data
        if error:
            node.error = error
    
    def get_ready_nodes(self) -> List[GraphNode]:
        """Get nodes ready for execution (all dependencies completed)."""
        ready = []
        
        for node_id, node in self._nodes.items():
            if node.status != NodeStatus.PENDING:
                continue
            
            # Check all predecessors completed
            predecessors = self.get_predecessors(node_id)
            if all(p.status == NodeStatus.COMPLETED for p in predecessors):
                ready.append(node)
        
        return ready
    
    def get_execution_stats(self) -> Dict[str, Any]:
        """Get execution statistics."""
        status_counts = {}
        for node in self._nodes.values():
            status = node.status.value
            status_counts[status] = status_counts.get(status, 0) + 1
        
        return {
            "total_nodes": len(self._nodes),
            "total_edges": len(self._edges),
            "status_counts": status_counts,
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "graph_id": self._graph_id,
            "nodes": [
                {
                    "node_id": n.node_id,
                    "name": n.name,
                    "type": n.node_type,
                    "status": n.status.value,
                }
                for n in self._nodes.values()
            ],
            "edges": [
                {
                    "edge_id": e.edge_id,
                    "source": e.source_id,
                    "target": e.target_id,
                    "type": e.edge_type,
                }
                for e in self._edges.values()
            ],
        }
