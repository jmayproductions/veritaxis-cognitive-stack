"""
MaySkull System Graph Engine v1.0.0

Unified system graph where every module is a node,
every interaction is an edge, every data flow is typed.
"""

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Set, Tuple, Callable, Iterator
from uuid import UUID, uuid4
from dataclasses import dataclass, field
import asyncio
import threading
import json
from collections import defaultdict

from .schemas import (
    GraphNode, GraphEdge, SystemGraph, NodeType, EdgeType,
    FusionState, FusionResult, DiscoveryResult, DiscoveryMethod
)


class SystemGraphEngine:
    """
    MaySkull System Graph Engine
    
    Creates and maintains a unified system graph where:
    - Every module is a node
    - Every interaction is an edge
    - Every data flow is a typed relationship
    - Every dependency is explicit
    - Every authority chain is defined
    """
    
    def __init__(self, graph_name: str = "mayskull-system-graph"):
        self.graph = SystemGraph(
            graph_id=uuid4(),
            name=graph_name,
            version="1.0.0"
        )
        self._lock = threading.RLock()
        self._event_handlers: Dict[str, List[Callable]] = defaultdict(list)
        self._traversal_cache: Dict[str, Any] = {}
        self._initialized = False
    
    # =========================================================================
    # NODE OPERATIONS
    # =========================================================================
    
    def add_node(
        self,
        name: str,
        node_type: NodeType,
        namespace: str = "mayskull",
        version: str = "1.0.0",
        properties: Optional[Dict[str, Any]] = None,
        capabilities: Optional[List[str]] = None,
        dependencies: Optional[List[UUID]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> GraphNode:
        """Add a node to the system graph"""
        with self._lock:
            node = GraphNode(
                node_id=uuid4(),
                node_type=node_type,
                name=name,
                namespace=namespace,
                version=version,
                properties=properties or {},
                capabilities=capabilities or [],
                dependencies=dependencies or [],
                metadata=metadata or {}
            )
            
            self.graph.nodes[node.node_id] = node
            self.graph.adjacency[node.node_id] = set()
            self.graph.reverse_adjacency[node.node_id] = set()
            
            # Update indices
            qualified_name = f"{namespace}.{name}"
            self.graph.node_index[qualified_name] = node.node_id
            
            if node_type not in self.graph.type_index:
                self.graph.type_index[node_type] = set()
            self.graph.type_index[node_type].add(node.node_id)
            
            if namespace not in self.graph.namespace_index:
                self.graph.namespace_index[namespace] = set()
            self.graph.namespace_index[namespace].add(node.node_id)
            
            self.graph.updated_at = datetime.utcnow()
            self._invalidate_cache()
            self._emit_event("node_added", node)
            
            return node
    
    def get_node(self, node_id: UUID) -> Optional[GraphNode]:
        """Get node by ID"""
        return self.graph.nodes.get(node_id)
    
    def get_node_by_name(self, name: str, namespace: str = "mayskull") -> Optional[GraphNode]:
        """Get node by qualified name"""
        qualified_name = f"{namespace}.{name}"
        node_id = self.graph.node_index.get(qualified_name)
        if node_id:
            return self.graph.nodes.get(node_id)
        return None
    
    def get_nodes_by_type(self, node_type: NodeType) -> List[GraphNode]:
        """Get all nodes of a specific type"""
        node_ids = self.graph.type_index.get(node_type, set())
        return [self.graph.nodes[nid] for nid in node_ids if nid in self.graph.nodes]
    
    def get_nodes_by_namespace(self, namespace: str) -> List[GraphNode]:
        """Get all nodes in a namespace"""
        node_ids = self.graph.namespace_index.get(namespace, set())
        return [self.graph.nodes[nid] for nid in node_ids if nid in self.graph.nodes]
    
    def update_node(
        self,
        node_id: UUID,
        properties: Optional[Dict[str, Any]] = None,
        capabilities: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Optional[GraphNode]:
        """Update node properties"""
        with self._lock:
            node = self.graph.nodes.get(node_id)
            if not node:
                return None
            
            if properties:
                node.properties.update(properties)
            if capabilities:
                node.capabilities = capabilities
            if metadata:
                node.metadata.update(metadata)
            
            node.updated_at = datetime.utcnow()
            self.graph.updated_at = datetime.utcnow()
            self._emit_event("node_updated", node)
            
            return node
    
    def remove_node(self, node_id: UUID) -> bool:
        """Remove node and all connected edges"""
        with self._lock:
            if node_id not in self.graph.nodes:
                return False
            
            node = self.graph.nodes[node_id]
            
            # Remove connected edges
            edges_to_remove = []
            for edge_id, edge in self.graph.edges.items():
                if edge.source_id == node_id or edge.target_id == node_id:
                    edges_to_remove.append(edge_id)
            
            for edge_id in edges_to_remove:
                self._remove_edge_internal(edge_id)
            
            # Remove from indices
            qualified_name = f"{node.namespace}.{node.name}"
            self.graph.node_index.pop(qualified_name, None)
            
            if node.node_type in self.graph.type_index:
                self.graph.type_index[node.node_type].discard(node_id)
            
            if node.namespace in self.graph.namespace_index:
                self.graph.namespace_index[node.namespace].discard(node_id)
            
            # Remove node
            del self.graph.nodes[node_id]
            del self.graph.adjacency[node_id]
            del self.graph.reverse_adjacency[node_id]
            
            self.graph.updated_at = datetime.utcnow()
            self._invalidate_cache()
            self._emit_event("node_removed", node)
            
            return True
    
    # =========================================================================
    # EDGE OPERATIONS
    # =========================================================================
    
    def add_edge(
        self,
        source_id: UUID,
        target_id: UUID,
        edge_type: EdgeType,
        weight: float = 1.0,
        bidirectional: bool = False,
        metadata: Optional[Dict[str, Any]] = None,
        constraints: Optional[Dict[str, Any]] = None
    ) -> Optional[GraphEdge]:
        """Add an edge between nodes"""
        with self._lock:
            if source_id not in self.graph.nodes or target_id not in self.graph.nodes:
                return None
            
            edge = GraphEdge(
                edge_id=uuid4(),
                edge_type=edge_type,
                source_id=source_id,
                target_id=target_id,
                weight=weight,
                bidirectional=bidirectional,
                metadata=metadata or {},
                constraints=constraints or {}
            )
            
            self.graph.edges[edge.edge_id] = edge
            self.graph.adjacency[source_id].add(target_id)
            self.graph.reverse_adjacency[target_id].add(source_id)
            
            if bidirectional:
                self.graph.adjacency[target_id].add(source_id)
                self.graph.reverse_adjacency[source_id].add(target_id)
            
            self.graph.updated_at = datetime.utcnow()
            self._invalidate_cache()
            self._emit_event("edge_added", edge)
            
            return edge
    
    def get_edge(self, edge_id: UUID) -> Optional[GraphEdge]:
        """Get edge by ID"""
        return self.graph.edges.get(edge_id)
    
    def get_edges_between(self, source_id: UUID, target_id: UUID) -> List[GraphEdge]:
        """Get all edges between two nodes"""
        return [
            edge for edge in self.graph.edges.values()
            if edge.source_id == source_id and edge.target_id == target_id
        ]
    
    def get_outgoing_edges(self, node_id: UUID) -> List[GraphEdge]:
        """Get all outgoing edges from a node"""
        return [
            edge for edge in self.graph.edges.values()
            if edge.source_id == node_id
        ]
    
    def get_incoming_edges(self, node_id: UUID) -> List[GraphEdge]:
        """Get all incoming edges to a node"""
        return [
            edge for edge in self.graph.edges.values()
            if edge.target_id == node_id
        ]
    
    def _remove_edge_internal(self, edge_id: UUID) -> None:
        """Internal edge removal without lock"""
        edge = self.graph.edges.get(edge_id)
        if not edge:
            return
        
        self.graph.adjacency[edge.source_id].discard(edge.target_id)
        self.graph.reverse_adjacency[edge.target_id].discard(edge.source_id)
        
        if edge.bidirectional:
            self.graph.adjacency[edge.target_id].discard(edge.source_id)
            self.graph.reverse_adjacency[edge.source_id].discard(edge.target_id)
        
        del self.graph.edges[edge_id]
    
    def remove_edge(self, edge_id: UUID) -> bool:
        """Remove an edge"""
        with self._lock:
            if edge_id not in self.graph.edges:
                return False
            
            edge = self.graph.edges[edge_id]
            self._remove_edge_internal(edge_id)
            
            self.graph.updated_at = datetime.utcnow()
            self._invalidate_cache()
            self._emit_event("edge_removed", edge)
            
            return True
    
    # =========================================================================
    # GRAPH TRAVERSAL
    # =========================================================================
    
    def get_neighbors(self, node_id: UUID) -> List[GraphNode]:
        """Get all neighboring nodes"""
        neighbor_ids = self.graph.adjacency.get(node_id, set())
        return [self.graph.nodes[nid] for nid in neighbor_ids if nid in self.graph.nodes]
    
    def get_predecessors(self, node_id: UUID) -> List[GraphNode]:
        """Get all predecessor nodes"""
        pred_ids = self.graph.reverse_adjacency.get(node_id, set())
        return [self.graph.nodes[nid] for nid in pred_ids if nid in self.graph.nodes]
    
    def find_path(
        self,
        source_id: UUID,
        target_id: UUID,
        max_depth: int = 10
    ) -> Optional[List[UUID]]:
        """Find shortest path between nodes using BFS"""
        cache_key = f"path:{source_id}:{target_id}"
        if cache_key in self._traversal_cache:
            return self._traversal_cache[cache_key]
        
        if source_id == target_id:
            return [source_id]
        
        visited = {source_id}
        queue = [(source_id, [source_id])]
        
        while queue:
            current, path = queue.pop(0)
            
            if len(path) > max_depth:
                continue
            
            for neighbor_id in self.graph.adjacency.get(current, set()):
                if neighbor_id == target_id:
                    result = path + [neighbor_id]
                    self._traversal_cache[cache_key] = result
                    return result
                
                if neighbor_id not in visited:
                    visited.add(neighbor_id)
                    queue.append((neighbor_id, path + [neighbor_id]))
        
        return None
    
    def find_all_paths(
        self,
        source_id: UUID,
        target_id: UUID,
        max_depth: int = 10
    ) -> List[List[UUID]]:
        """Find all paths between nodes using DFS"""
        paths = []
        
        def dfs(current: UUID, path: List[UUID], visited: Set[UUID]):
            if len(path) > max_depth:
                return
            
            if current == target_id:
                paths.append(path.copy())
                return
            
            for neighbor_id in self.graph.adjacency.get(current, set()):
                if neighbor_id not in visited:
                    visited.add(neighbor_id)
                    path.append(neighbor_id)
                    dfs(neighbor_id, path, visited)
                    path.pop()
                    visited.remove(neighbor_id)
        
        dfs(source_id, [source_id], {source_id})
        return paths
    
    def get_subgraph(
        self,
        root_id: UUID,
        depth: int = 3,
        edge_types: Optional[List[EdgeType]] = None
    ) -> SystemGraph:
        """Extract subgraph rooted at a node"""
        subgraph = SystemGraph(
            graph_id=uuid4(),
            name=f"subgraph-{root_id}",
            version=self.graph.version
        )
        
        visited = set()
        queue = [(root_id, 0)]
        
        while queue:
            node_id, current_depth = queue.pop(0)
            
            if node_id in visited or current_depth > depth:
                continue
            
            visited.add(node_id)
            
            node = self.graph.nodes.get(node_id)
            if node:
                subgraph.nodes[node_id] = node
            
            if current_depth < depth:
                for neighbor_id in self.graph.adjacency.get(node_id, set()):
                    # Check edge type filter
                    if edge_types:
                        edges = self.get_edges_between(node_id, neighbor_id)
                        if not any(e.edge_type in edge_types for e in edges):
                            continue
                    
                    queue.append((neighbor_id, current_depth + 1))
        
        # Add edges between subgraph nodes
        for edge in self.graph.edges.values():
            if edge.source_id in subgraph.nodes and edge.target_id in subgraph.nodes:
                subgraph.edges[edge.edge_id] = edge
        
        return subgraph
    
    def topological_sort(self) -> List[UUID]:
        """Topological sort of the graph"""
        in_degree = {nid: 0 for nid in self.graph.nodes}
        
        for edge in self.graph.edges.values():
            if edge.target_id in in_degree:
                in_degree[edge.target_id] += 1
        
        queue = [nid for nid, degree in in_degree.items() if degree == 0]
        result = []
        
        while queue:
            node_id = queue.pop(0)
            result.append(node_id)
            
            for neighbor_id in self.graph.adjacency.get(node_id, set()):
                if neighbor_id in in_degree:
                    in_degree[neighbor_id] -= 1
                    if in_degree[neighbor_id] == 0:
                        queue.append(neighbor_id)
        
        return result
    
    def detect_cycles(self) -> List[List[UUID]]:
        """Detect cycles in the graph"""
        cycles = []
        visited = set()
        rec_stack = set()
        
        def dfs(node_id: UUID, path: List[UUID]) -> None:
            visited.add(node_id)
            rec_stack.add(node_id)
            path.append(node_id)
            
            for neighbor_id in self.graph.adjacency.get(node_id, set()):
                if neighbor_id not in visited:
                    dfs(neighbor_id, path.copy())
                elif neighbor_id in rec_stack:
                    # Found cycle
                    cycle_start = path.index(neighbor_id)
                    cycles.append(path[cycle_start:] + [neighbor_id])
            
            rec_stack.remove(node_id)
        
        for node_id in self.graph.nodes:
            if node_id not in visited:
                dfs(node_id, [])
        
        return cycles
    
    # =========================================================================
    # GRAPH ANALYSIS
    # =========================================================================
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get graph statistics"""
        return {
            "total_nodes": len(self.graph.nodes),
            "total_edges": len(self.graph.edges),
            "namespaces": len(self.graph.namespace_index),
            "node_types": {
                nt.value: len(ids)
                for nt, ids in self.graph.type_index.items()
            },
            "avg_degree": sum(len(adj) for adj in self.graph.adjacency.values()) / max(len(self.graph.nodes), 1),
            "created_at": self.graph.created_at.isoformat(),
            "updated_at": self.graph.updated_at.isoformat()
        }
    
    def find_strongly_connected_components(self) -> List[Set[UUID]]:
        """Find strongly connected components using Kosaraju's algorithm"""
        # First DFS to get finish order
        visited = set()
        finish_order = []
        
        def dfs1(node_id: UUID):
            visited.add(node_id)
            for neighbor_id in self.graph.adjacency.get(node_id, set()):
                if neighbor_id not in visited:
                    dfs1(neighbor_id)
            finish_order.append(node_id)
        
        for node_id in self.graph.nodes:
            if node_id not in visited:
                dfs1(node_id)
        
        # Second DFS on reverse graph
        visited.clear()
        components = []
        
        def dfs2(node_id: UUID, component: Set[UUID]):
            visited.add(node_id)
            component.add(node_id)
            for neighbor_id in self.graph.reverse_adjacency.get(node_id, set()):
                if neighbor_id not in visited:
                    dfs2(neighbor_id, component)
        
        for node_id in reversed(finish_order):
            if node_id not in visited:
                component: Set[UUID] = set()
                dfs2(node_id, component)
                components.append(component)
        
        return components
    
    # =========================================================================
    # SERIALIZATION
    # =========================================================================
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize graph to dictionary"""
        return {
            "graph_id": str(self.graph.graph_id),
            "name": self.graph.name,
            "version": self.graph.version,
            "nodes": {
                str(nid): {
                    "node_id": str(node.node_id),
                    "node_type": node.node_type.value,
                    "name": node.name,
                    "namespace": node.namespace,
                    "version": node.version,
                    "properties": node.properties,
                    "capabilities": node.capabilities,
                    "dependencies": [str(d) for d in node.dependencies],
                    "metadata": node.metadata,
                    "active": node.active
                }
                for nid, node in self.graph.nodes.items()
            },
            "edges": {
                str(eid): {
                    "edge_id": str(edge.edge_id),
                    "edge_type": edge.edge_type.value,
                    "source_id": str(edge.source_id),
                    "target_id": str(edge.target_id),
                    "weight": edge.weight,
                    "bidirectional": edge.bidirectional,
                    "metadata": edge.metadata,
                    "constraints": edge.constraints
                }
                for eid, edge in self.graph.edges.items()
            },
            "metadata": self.graph.metadata,
            "created_at": self.graph.created_at.isoformat(),
            "updated_at": self.graph.updated_at.isoformat()
        }
    
    def save(self, path: Path) -> None:
        """Save graph to file"""
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)
    
    def load(self, path: Path) -> None:
        """Load graph from file"""
        with open(path, "r") as f:
            data = json.load(f)
        
        self.graph = SystemGraph(
            graph_id=UUID(data["graph_id"]),
            name=data["name"],
            version=data["version"],
            metadata=data.get("metadata", {}),
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"])
        )
        
        # Load nodes
        for node_data in data["nodes"].values():
            node = GraphNode(
                node_id=UUID(node_data["node_id"]),
                node_type=NodeType(node_data["node_type"]),
                name=node_data["name"],
                namespace=node_data["namespace"],
                version=node_data["version"],
                properties=node_data.get("properties", {}),
                capabilities=node_data.get("capabilities", []),
                dependencies=[UUID(d) for d in node_data.get("dependencies", [])],
                metadata=node_data.get("metadata", {}),
                active=node_data.get("active", True)
            )
            self.graph.nodes[node.node_id] = node
            self.graph.adjacency[node.node_id] = set()
            self.graph.reverse_adjacency[node.node_id] = set()
            
            qualified_name = f"{node.namespace}.{node.name}"
            self.graph.node_index[qualified_name] = node.node_id
            
            if node.node_type not in self.graph.type_index:
                self.graph.type_index[node.node_type] = set()
            self.graph.type_index[node.node_type].add(node.node_id)
            
            if node.namespace not in self.graph.namespace_index:
                self.graph.namespace_index[node.namespace] = set()
            self.graph.namespace_index[node.namespace].add(node.node_id)
        
        # Load edges
        for edge_data in data["edges"].values():
            edge = GraphEdge(
                edge_id=UUID(edge_data["edge_id"]),
                edge_type=EdgeType(edge_data["edge_type"]),
                source_id=UUID(edge_data["source_id"]),
                target_id=UUID(edge_data["target_id"]),
                weight=edge_data.get("weight", 1.0),
                bidirectional=edge_data.get("bidirectional", False),
                metadata=edge_data.get("metadata", {}),
                constraints=edge_data.get("constraints", {})
            )
            self.graph.edges[edge.edge_id] = edge
            self.graph.adjacency[edge.source_id].add(edge.target_id)
            self.graph.reverse_adjacency[edge.target_id].add(edge.source_id)
            
            if edge.bidirectional:
                self.graph.adjacency[edge.target_id].add(edge.source_id)
                self.graph.reverse_adjacency[edge.source_id].add(edge.target_id)
    
    # =========================================================================
    # EVENTS
    # =========================================================================
    
    def on(self, event: str, handler: Callable) -> None:
        """Register event handler"""
        self._event_handlers[event].append(handler)
    
    def _emit_event(self, event: str, data: Any) -> None:
        """Emit event to handlers"""
        for handler in self._event_handlers.get(event, []):
            try:
                handler(data)
            except Exception:
                pass
    
    def _invalidate_cache(self) -> None:
        """Invalidate traversal cache"""
        self._traversal_cache.clear()
