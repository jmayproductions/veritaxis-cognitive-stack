"""
GovernanceCore - Unified Lineage Framework
==========================================

Base lineage tracking framework for all lineage types.
"""

import asyncio
from datetime import datetime
from typing import Any, Dict, List, Optional, Set
from collections import defaultdict
import hashlib
import json

from .schemas import (
    LineageType,
    LineageNode,
    LineageGraph,
)


class LineageTracker:
    """
    Unified lineage tracking framework.
    
    Tracks provenance, dependencies, and transformations across:
    - Requests
    - Prompts  
    - Models
    - Memory operations
    - Context
    - Outputs
    - Decisions
    """
    
    def __init__(
        self,
        max_depth: int = 50,
        enable_checksums: bool = True,
        enable_signatures: bool = False
    ):
        """
        Initialize lineage tracker.
        
        Args:
            max_depth: Maximum lineage depth to track
            enable_checksums: Enable integrity checksums
            enable_signatures: Enable cryptographic signatures
        """
        self.max_depth = max_depth
        self.enable_checksums = enable_checksums
        self.enable_signatures = enable_signatures
        
        # Storage
        self._graphs: Dict[str, LineageGraph] = {}
        self._nodes: Dict[str, LineageNode] = {}
        self._node_index: Dict[str, Set[str]] = defaultdict(set)  # entity_id -> node_ids
        
        # Statistics
        self._stats = {
            "total_graphs": 0,
            "total_nodes": 0,
            "nodes_by_type": defaultdict(int)
        }
        
        # Lock for thread-safety
        self._lock = asyncio.Lock()
    
    async def create_node(
        self,
        lineage_type: LineageType,
        entity_type: str,
        entity_id: str,
        entity_version: str = "1.0.0",
        metadata: Optional[Dict[str, Any]] = None,
        attributes: Optional[Dict[str, Any]] = None,
        parent_nodes: Optional[List[str]] = None,
        source: str = "",
        operation: str = "",
        operator: str = ""
    ) -> LineageNode:
        """
        Create a lineage node.
        
        Args:
            lineage_type: Type of lineage
            entity_type: Type of entity
            entity_id: Entity identifier
            entity_version: Entity version
            metadata: Node metadata
            attributes: Node attributes
            parent_nodes: Parent node IDs
            source: Source system/component
            operation: Operation performed
            operator: Who/what performed operation
            
        Returns:
            Created lineage node
        """
        async with self._lock:
            node = LineageNode(
                lineage_type=lineage_type,
                entity_type=entity_type,
                entity_id=entity_id,
                entity_version=entity_version,
                metadata=metadata or {},
                attributes=attributes or {},
                parent_nodes=parent_nodes or [],
                source=source,
                operation=operation,
                operator=operator
            )
            
            # Compute checksum if enabled
            if self.enable_checksums:
                node.checksum = self._compute_checksum(node)
            
            # Store node
            self._nodes[node.node_id] = node
            self._node_index[entity_id].add(node.node_id)
            
            # Update statistics
            self._stats["total_nodes"] += 1
            self._stats["nodes_by_type"][lineage_type.value] += 1
            
            return node
    
    async def link_nodes(
        self,
        parent_node_id: str,
        child_node_id: str,
        relation_type: str = "derived_from"
    ) -> bool:
        """
        Create parent-child relationship between nodes.
        
        Args:
            parent_node_id: Parent node ID
            child_node_id: Child node ID
            relation_type: Type of relationship
            
        Returns:
            True if successful
        """
        async with self._lock:
            parent = self._nodes.get(parent_node_id)
            child = self._nodes.get(child_node_id)
            
            if not parent or not child:
                return False
            
            # Add relationships
            if child_node_id not in parent.child_nodes:
                parent.child_nodes.append(child_node_id)
            
            if parent_node_id not in child.parent_nodes:
                child.parent_nodes.append(parent_node_id)
            
            return True
    
    async def create_graph(
        self,
        root_node_id: str,
        name: str = ""
    ) -> LineageGraph:
        """
        Create a lineage graph starting from root node.
        
        Args:
            root_node_id: Root node ID
            name: Graph name
            
        Returns:
            Created lineage graph
        """
        async with self._lock:
            root_node = self._nodes.get(root_node_id)
            if not root_node:
                raise ValueError(f"Root node not found: {root_node_id}")
            
            # Build graph by traversing from root
            graph = LineageGraph(
                root_node_id=root_node_id
            )
            
            # Traverse and collect nodes
            visited = set()
            await self._traverse_graph(root_node_id, graph, visited, 0)
            
            # Compute graph properties
            graph.node_count = len(graph.nodes)
            graph.lineage_types = {node.lineage_type for node in graph.nodes.values()}
            
            # Compute checksum if enabled
            if self.enable_checksums:
                graph.checksum = self._compute_graph_checksum(graph)
            
            # Store graph
            self._graphs[graph.graph_id] = graph
            self._stats["total_graphs"] += 1
            
            return graph
    
    async def _traverse_graph(
        self,
        node_id: str,
        graph: LineageGraph,
        visited: Set[str],
        depth: int
    ):
        """Recursively traverse and build lineage graph."""
        if node_id in visited or depth >= self.max_depth:
            return
        
        visited.add(node_id)
        node = self._nodes.get(node_id)
        
        if not node:
            return
        
        # Add node to graph
        graph.nodes[node_id] = node
        graph.depth = max(graph.depth, depth)
        
        # Traverse parents
        for parent_id in node.parent_nodes:
            graph.edges.append((parent_id, node_id, "parent"))
            await self._traverse_graph(parent_id, graph, visited, depth + 1)
        
        # Traverse children
        for child_id in node.child_nodes:
            graph.edges.append((node_id, child_id, "child"))
            await self._traverse_graph(child_id, graph, visited, depth + 1)
    
    async def get_lineage(
        self,
        entity_id: str,
        lineage_type: Optional[LineageType] = None,
        direction: str = "both"  # "upstream", "downstream", "both"
    ) -> LineageGraph:
        """
        Get lineage graph for an entity.
        
        Args:
            entity_id: Entity identifier
            lineage_type: Filter by lineage type
            direction: Lineage direction
            
        Returns:
            Lineage graph
        """
        async with self._lock:
            # Find nodes for entity
            node_ids = self._node_index.get(entity_id, set())
            
            if not node_ids:
                return LineageGraph()  # Empty graph
            
            # Filter by type if specified
            if lineage_type:
                node_ids = {
                    nid for nid in node_ids
                    if self._nodes[nid].lineage_type == lineage_type
                }
            
            # Use most recent node as root
            if not node_ids:
                return LineageGraph()
            
            latest_node_id = max(
                node_ids,
                key=lambda nid: self._nodes[nid].timestamp
            )
            
            # Create graph
            return await self.create_graph(latest_node_id)
    
    async def trace_lineage_path(
        self,
        from_entity_id: str,
        to_entity_id: str
    ) -> List[LineageNode]:
        """
        Find lineage path between two entities.
        
        Args:
            from_entity_id: Source entity
            to_entity_id: Target entity
            
        Returns:
            List of nodes in path (empty if no path)
        """
        async with self._lock:
            # Find nodes
            from_nodes = self._node_index.get(from_entity_id, set())
            to_nodes = self._node_index.get(to_entity_id, set())
            
            if not from_nodes or not to_nodes:
                return []
            
            # BFS to find shortest path
            from_node_id = next(iter(from_nodes))
            to_node_id = next(iter(to_nodes))
            
            queue = [(from_node_id, [from_node_id])]
            visited = {from_node_id}
            
            while queue:
                current_id, path = queue.pop(0)
                
                if current_id == to_node_id:
                    # Found path - return nodes
                    return [self._nodes[nid] for nid in path]
                
                current_node = self._nodes.get(current_id)
                if not current_node:
                    continue
                
                # Explore neighbors
                neighbors = current_node.child_nodes + current_node.parent_nodes
                for neighbor_id in neighbors:
                    if neighbor_id not in visited:
                        visited.add(neighbor_id)
                        queue.append((neighbor_id, path + [neighbor_id]))
            
            return []  # No path found
    
    async def verify_integrity(
        self,
        graph_id: str
    ) -> Dict[str, Any]:
        """
        Verify integrity of lineage graph.
        
        Args:
            graph_id: Graph ID to verify
            
        Returns:
            Verification results
        """
        async with self._lock:
            graph = self._graphs.get(graph_id)
            if not graph:
                return {"verified": False, "error": "Graph not found"}
            
            results = {
                "verified": True,
                "graph_id": graph_id,
                "nodes_verified": 0,
                "nodes_failed": 0,
                "checksum_verified": False,
                "errors": []
            }
            
            # Verify node checksums
            for node_id, node in graph.nodes.items():
                if node.checksum:
                    computed = self._compute_checksum(node)
                    if computed == node.checksum:
                        results["nodes_verified"] += 1
                    else:
                        results["nodes_failed"] += 1
                        results["errors"].append(
                            f"Node {node_id} checksum mismatch"
                        )
            
            # Verify graph checksum
            if graph.checksum:
                computed = self._compute_graph_checksum(graph)
                results["checksum_verified"] = (computed == graph.checksum)
                if not results["checksum_verified"]:
                    results["errors"].append("Graph checksum mismatch")
            
            results["verified"] = (
                results["nodes_failed"] == 0 and
                results["checksum_verified"]
            )
            
            return results
    
    def _compute_checksum(self, node: LineageNode) -> str:
        """Compute checksum for a lineage node."""
        # Create deterministic representation
        data = {
            "node_id": node.node_id,
            "lineage_type": node.lineage_type.value,
            "timestamp": node.timestamp.isoformat(),
            "entity_type": node.entity_type,
            "entity_id": node.entity_id,
            "entity_version": node.entity_version,
            "metadata": node.metadata,
            "attributes": node.attributes,
            "parent_nodes": sorted(node.parent_nodes),
            "source": node.source,
            "operation": node.operation,
            "operator": node.operator
        }
        
        # Compute SHA-256
        json_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(json_str.encode()).hexdigest()
    
    def _compute_graph_checksum(self, graph: LineageGraph) -> str:
        """Compute checksum for entire lineage graph."""
        # Sort nodes by ID for deterministic ordering
        node_checksums = [
            self._nodes[nid].checksum
            for nid in sorted(graph.nodes.keys())
        ]
        
        # Compute checksum of checksums
        combined = "".join(node_checksums)
        return hashlib.sha256(combined.encode()).hexdigest()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get lineage tracking statistics."""
        return {
            "total_graphs": self._stats["total_graphs"],
            "total_nodes": self._stats["total_nodes"],
            "nodes_by_type": dict(self._stats["nodes_by_type"]),
            "unique_entities": len(self._node_index)
        }
