"""
Lineage Tracker - Provenance Graph Manager
===========================================

Manages the provenance graph with operations for:
    - Creating and linking nodes
    - Querying lineage paths
    - Impact analysis
    - Graph traversal
"""

from __future__ import annotations

import json
from collections import defaultdict, deque
from typing import Any, Dict, List, Optional, Set, Tuple

from .data_provenance import (
    NodeType,
    EdgeType,
    ProvenanceNode,
    ProvenanceEdge,
    ProvenanceMetadata,
    LineageQuery,
    LineagePath,
    DeletionImpactReport,
    EvidenceTrail,
)


class LineageTracker:
    """
    Manages the provenance graph for LLM data pipelines.
    
    Provides end-to-end traceability from source documents to model outputs.
    """
    
    def __init__(self):
        """Initialize the lineage tracker."""
        self.nodes: Dict[str, ProvenanceNode] = {}
        self.edges: Dict[str, ProvenanceEdge] = {}
        
        # Indexes for fast lookup
        self._nodes_by_type: Dict[NodeType, Set[str]] = defaultdict(set)
        self._nodes_by_hash: Dict[str, str] = {}  # content_hash -> node_id
        
        # Adjacency lists for graph traversal
        self._outgoing_edges: Dict[str, List[str]] = defaultdict(list)  # node_id -> edge_ids
        self._incoming_edges: Dict[str, List[str]] = defaultdict(list)  # node_id -> edge_ids
    
    # ========================================================================
    # Node Management
    # ========================================================================
    
    def add_node(self, node: ProvenanceNode) -> str:
        """
        Add a node to the provenance graph.
        
        Args:
            node: The node to add
            
        Returns:
            The node ID
        """
        self.nodes[node.node_id] = node
        self._nodes_by_type[node.node_type].add(node.node_id)
        
        if node.content_hash:
            self._nodes_by_hash[node.content_hash] = node.node_id
        
        return node.node_id
    
    def create_node(
        self,
        node_type: NodeType,
        content: Optional[str] = None,
        name: Optional[str] = None,
        description: Optional[str] = None,
        metadata: Optional[ProvenanceMetadata] = None,
        storage_uri: Optional[str] = None,
    ) -> ProvenanceNode:
        """
        Create and add a new node to the graph.
        
        Args:
            node_type: Type of node
            content: Actual content (for hashing)
            name: Node name
            description: Node description
            metadata: Provenance metadata
            storage_uri: URI where data is stored
            
        Returns:
            The created node
        """
        node = ProvenanceNode(
            node_type=node_type,
            name=name,
            description=description,
            metadata=metadata or ProvenanceMetadata(),
            storage_uri=storage_uri,
        )
        
        if content:
            node.compute_content_hash(content)
            node.set_content_preview(content)
        
        self.add_node(node)
        return node
    
    def get_node(self, node_id: str) -> Optional[ProvenanceNode]:
        """Get a node by ID."""
        return self.nodes.get(node_id)
    
    def get_node_by_hash(self, content_hash: str) -> Optional[ProvenanceNode]:
        """Get a node by content hash."""
        node_id = self._nodes_by_hash.get(content_hash)
        return self.nodes.get(node_id) if node_id else None
    
    def get_nodes_by_type(self, node_type: NodeType) -> List[ProvenanceNode]:
        """Get all nodes of a specific type."""
        node_ids = self._nodes_by_type.get(node_type, set())
        return [self.nodes[nid] for nid in node_ids if nid in self.nodes]
    
    def mark_deleted(self, node_id: str):
        """Mark a node as deleted (soft delete)."""
        if node_id in self.nodes:
            node = self.nodes[node_id]
            node.is_deleted = True
            from datetime import datetime
            node.deleted_at = datetime.utcnow().isoformat()
    
    # ========================================================================
    # Edge Management
    # ========================================================================
    
    def add_edge(self, edge: ProvenanceEdge) -> str:
        """
        Add an edge to the provenance graph.
        
        Args:
            edge: The edge to add
            
        Returns:
            The edge ID
        """
        self.edges[edge.edge_id] = edge
        
        # Update adjacency lists
        self._outgoing_edges[edge.source_id].append(edge.edge_id)
        self._incoming_edges[edge.target_id].append(edge.edge_id)
        
        # Update parent/child relationships in nodes
        if edge.source_id in self.nodes and edge.target_id in self.nodes:
            source_node = self.nodes[edge.source_id]
            target_node = self.nodes[edge.target_id]
            
            if edge.target_id not in source_node.child_ids:
                source_node.child_ids.append(edge.target_id)
            if edge.source_id not in target_node.parent_ids:
                target_node.parent_ids.append(edge.source_id)
        
        return edge.edge_id
    
    def create_edge(
        self,
        source_id: str,
        target_id: str,
        edge_type: EdgeType,
        metadata: Optional[ProvenanceMetadata] = None,
        weight: float = 1.0,
    ) -> Optional[ProvenanceEdge]:
        """
        Create and add a new edge to the graph.
        
        Args:
            source_id: Source node ID
            target_id: Target node ID
            edge_type: Type of relationship
            metadata: Edge metadata
            weight: Edge weight
            
        Returns:
            The created edge, or None if nodes don't exist
        """
        if source_id not in self.nodes or target_id not in self.nodes:
            return None
        
        edge = ProvenanceEdge(
            edge_type=edge_type,
            source_id=source_id,
            target_id=target_id,
            metadata=metadata or ProvenanceMetadata(),
            weight=weight,
        )
        
        self.add_edge(edge)
        return edge
    
    def get_edge(self, edge_id: str) -> Optional[ProvenanceEdge]:
        """Get an edge by ID."""
        return self.edges.get(edge_id)
    
    def get_edges_between(self, source_id: str, target_id: str) -> List[ProvenanceEdge]:
        """Get all edges between two nodes."""
        edge_ids = self._outgoing_edges.get(source_id, [])
        return [
            self.edges[eid]
            for eid in edge_ids
            if eid in self.edges and self.edges[eid].target_id == target_id
        ]
    
    # ========================================================================
    # High-Level Tracking Operations
    # ========================================================================
    
    def track_document_chunking(
        self,
        document_id: str,
        chunk_ids: List[str],
        metadata: Optional[ProvenanceMetadata] = None,
    ) -> List[str]:
        """
        Track the relationship between a document and its chunks.
        
        Args:
            document_id: Source document node ID
            chunk_ids: Chunk node IDs
            metadata: Metadata for the chunking operation
            
        Returns:
            List of created edge IDs
        """
        edge_ids = []
        for chunk_id in chunk_ids:
            edge = self.create_edge(
                document_id,
                chunk_id,
                EdgeType.CHUNKED_FROM,
                metadata=metadata,
            )
            if edge:
                edge_ids.append(edge.edge_id)
        return edge_ids
    
    def track_embedding_creation(
        self,
        chunk_id: str,
        embedding_id: str,
        metadata: Optional[ProvenanceMetadata] = None,
    ) -> Optional[str]:
        """
        Track the relationship between a chunk and its embedding.
        
        Args:
            chunk_id: Source chunk node ID
            embedding_id: Embedding node ID
            metadata: Metadata for the embedding operation
            
        Returns:
            Created edge ID or None
        """
        edge = self.create_edge(
            chunk_id,
            embedding_id,
            EdgeType.EMBEDDED_FROM,
            metadata=metadata,
        )
        return edge.edge_id if edge else None
    
    def track_retrieval(
        self,
        retrieved_ids: List[str],
        prompt_id: str,
        metadata: Optional[ProvenanceMetadata] = None,
    ) -> List[str]:
        """
        Track which documents/chunks were retrieved for a prompt.
        
        Args:
            retrieved_ids: IDs of retrieved nodes
            prompt_id: Prompt node ID
            metadata: Metadata for the retrieval operation
            
        Returns:
            List of created edge IDs
        """
        edge_ids = []
        for retrieved_id in retrieved_ids:
            edge = self.create_edge(
                retrieved_id,
                prompt_id,
                EdgeType.RETRIEVED_FOR,
                metadata=metadata,
            )
            if edge:
                edge_ids.append(edge.edge_id)
        return edge_ids
    
    def track_model_generation(
        self,
        prompt_id: str,
        model_version_id: str,
        output_id: str,
        metadata: Optional[ProvenanceMetadata] = None,
    ) -> Tuple[Optional[str], Optional[str]]:
        """
        Track model generation from prompt to output.
        
        Args:
            prompt_id: Prompt node ID
            model_version_id: Model version node ID
            output_id: Output node ID
            metadata: Metadata for the generation operation
            
        Returns:
            Tuple of (prompt->output edge ID, model->output edge ID)
        """
        prompt_edge = self.create_edge(
            prompt_id,
            output_id,
            EdgeType.USED_IN_PROMPT,
            metadata=metadata,
        )
        
        model_edge = self.create_edge(
            model_version_id,
            output_id,
            EdgeType.GENERATED_BY,
            metadata=metadata,
        )
        
        return (
            prompt_edge.edge_id if prompt_edge else None,
            model_edge.edge_id if model_edge else None,
        )
    
    # ========================================================================
    # Lineage Querying
    # ========================================================================
    
    def query_lineage(self, query: LineageQuery) -> List[LineagePath]:
        """
        Query the lineage graph.
        
        Args:
            query: Query parameters
            
        Returns:
            List of lineage paths
        """
        # Find starting nodes
        start_nodes = self._find_start_nodes(query)
        
        if not start_nodes:
            return []
        
        # Traverse the graph
        paths = []
        for start_node_id in start_nodes:
            if query.direction in ["upstream", "both"]:
                upstream_paths = self._traverse_upstream(
                    start_node_id,
                    query.max_depth,
                    query.edge_types,
                    query.include_deleted,
                )
                paths.extend(upstream_paths)
            
            if query.direction in ["downstream", "both"]:
                downstream_paths = self._traverse_downstream(
                    start_node_id,
                    query.max_depth,
                    query.edge_types,
                    query.include_deleted,
                )
                paths.extend(downstream_paths)
        
        return paths
    
    def _find_start_nodes(self, query: LineageQuery) -> List[str]:
        """Find nodes matching the query criteria."""
        if query.node_id:
            return [query.node_id] if query.node_id in self.nodes else []
        
        if query.content_hash:
            node_id = self._nodes_by_hash.get(query.content_hash)
            return [node_id] if node_id else []
        
        if query.node_type:
            return list(self._nodes_by_type.get(query.node_type, set()))
        
        return []
    
    def _traverse_upstream(
        self,
        start_node_id: str,
        max_depth: int,
        edge_types: Optional[List[EdgeType]],
        include_deleted: bool,
    ) -> List[LineagePath]:
        """Traverse upstream (towards sources)."""
        return self._bfs_traverse(
            start_node_id,
            max_depth,
            edge_types,
            include_deleted,
            direction="upstream",
        )
    
    def _traverse_downstream(
        self,
        start_node_id: str,
        max_depth: int,
        edge_types: Optional[List[EdgeType]],
        include_deleted: bool,
    ) -> List[LineagePath]:
        """Traverse downstream (towards outputs)."""
        return self._bfs_traverse(
            start_node_id,
            max_depth,
            edge_types,
            include_deleted,
            direction="downstream",
        )
    
    def _bfs_traverse(
        self,
        start_node_id: str,
        max_depth: int,
        edge_types: Optional[List[EdgeType]],
        include_deleted: bool,
        direction: str,
    ) -> List[LineagePath]:
        """
        BFS traversal of the graph.
        
        Args:
            start_node_id: Starting node
            max_depth: Maximum traversal depth
            edge_types: Filter by edge types
            include_deleted: Include deleted nodes
            direction: "upstream" or "downstream"
            
        Returns:
            List of paths
        """
        if start_node_id not in self.nodes:
            return []
        
        paths = []
        queue = deque([(start_node_id, [], [], 0)])  # (node_id, path_nodes, path_edges, depth)
        visited = set()
        
        while queue:
            current_id, path_nodes, path_edges, depth = queue.popleft()
            
            if depth > max_depth:
                continue
            
            if current_id in visited:
                continue
            
            visited.add(current_id)
            current_node = self.nodes[current_id]
            
            # Skip deleted nodes if not included
            if current_node.is_deleted and not include_deleted:
                continue
            
            # Add current node to path
            new_path_nodes = path_nodes + [current_node]
            
            # Get adjacent edges
            edge_ids = (
                self._incoming_edges[current_id]
                if direction == "upstream"
                else self._outgoing_edges[current_id]
            )
            
            # Filter edges by type
            if edge_types:
                edge_ids = [
                    eid
                    for eid in edge_ids
                    if eid in self.edges and self.edges[eid].edge_type in edge_types
                ]
            
            # If no more edges, this is a terminal path
            if not edge_ids:
                if len(new_path_nodes) > 1:  # Only include paths with at least 2 nodes
                    path = LineagePath(
                        nodes=new_path_nodes,
                        edges=path_edges,
                        total_hops=len(path_edges),
                    )
                    paths.append(path)
                continue
            
            # Continue traversal
            for edge_id in edge_ids:
                edge = self.edges[edge_id]
                next_id = edge.source_id if direction == "upstream" else edge.target_id
                
                if next_id not in visited:
                    new_path_edges = path_edges + [edge]
                    queue.append((next_id, new_path_nodes, new_path_edges, depth + 1))
        
        return paths
    
    def get_full_lineage(self, node_id: str, max_depth: int = 10) -> EvidenceTrail:
        """
        Get complete lineage for a node (both upstream and downstream).
        
        Args:
            node_id: Node to trace
            max_depth: Maximum traversal depth
            
        Returns:
            Evidence trail with complete lineage
        """
        query = LineageQuery(
            node_id=node_id,
            direction="both",
            max_depth=max_depth,
            include_deleted=False,
        )
        
        paths = self.query_lineage(query)
        
        # Collect all unique nodes and edges
        all_nodes = {}
        all_edges = {}
        node_type_counts = defaultdict(int)
        
        for path in paths:
            for node in path.nodes:
                if node.node_id not in all_nodes:
                    all_nodes[node.node_id] = node
                    node_type_counts[node.node_type] += 1
            
            for edge in path.edges:
                if edge.edge_id not in all_edges:
                    all_edges[edge.edge_id] = edge
        
        trail = EvidenceTrail(
            query_description=f"Full lineage for node {node_id}",
            root_node_ids=[node_id],
            paths=paths,
            all_nodes=all_nodes,
            all_edges=all_edges,
            total_nodes=len(all_nodes),
            total_edges=len(all_edges),
            node_type_counts=dict(node_type_counts),
        )
        
        return trail
    
    # ========================================================================
    # Deletion Impact Analysis
    # ========================================================================
    
    def analyze_deletion_impact(self, node_id: str) -> DeletionImpactReport:
        """
        Analyze the impact of deleting a node.
        
        Args:
            node_id: Node to analyze
            
        Returns:
            Deletion impact report
        """
        if node_id not in self.nodes:
            raise ValueError(f"Node {node_id} not found")
        
        target_node = self.nodes[node_id]
        report = DeletionImpactReport(
            target_node_id=node_id,
            target_node_type=target_node.node_type,
        )
        
        # Get direct children and parents
        report.direct_children = [
            self.nodes[cid] for cid in target_node.child_ids if cid in self.nodes
        ]
        report.direct_parents = [
            self.nodes[pid] for pid in target_node.parent_ids if pid in self.nodes
        ]
        
        # Analyze downstream impact
        downstream_query = LineageQuery(
            node_id=node_id,
            direction="downstream",
            max_depth=100,  # Deep search
            include_deleted=False,
        )
        downstream_paths = self.query_lineage(downstream_query)
        
        downstream_nodes = set()
        for path in downstream_paths:
            for node in path.nodes:
                if node.node_id != node_id:
                    downstream_nodes.add(node.node_id)
        
        report.downstream_affected = [self.nodes[nid] for nid in downstream_nodes]
        
        # Analyze upstream impact (less common, but possible)
        upstream_query = LineageQuery(
            node_id=node_id,
            direction="upstream",
            max_depth=100,
            include_deleted=False,
        )
        upstream_paths = self.query_lineage(upstream_query)
        
        upstream_nodes = set()
        for path in upstream_paths:
            for node in path.nodes:
                if node.node_id != node_id:
                    upstream_nodes.add(node.node_id)
        
        report.upstream_affected = [self.nodes[nid] for nid in upstream_nodes]
        
        # Calculate totals
        all_affected = (
            set([n.node_id for n in report.direct_children])
            | set([n.node_id for n in report.direct_parents])
            | downstream_nodes
            | upstream_nodes
        )
        report.total_affected_nodes = len(all_affected)
        
        # Count by type
        affected_by_type = defaultdict(int)
        for nid in all_affected:
            if nid in self.nodes:
                affected_by_type[self.nodes[nid].node_type] += 1
        report.affected_by_type = dict(affected_by_type)
        
        # Generate warnings
        if report.total_affected_nodes > 100:
            report.warnings.append(
                f"High impact: {report.total_affected_nodes} nodes would be affected"
            )
        
        if NodeType.OUTPUT in affected_by_type:
            report.warnings.append(
                f"{affected_by_type[NodeType.OUTPUT]} output nodes would be affected"
            )
        
        # Check for blocking conditions
        if target_node.metadata.classification == "critical":
            report.blocks_deletion = True
            report.blocking_reason = "Node is marked as critical"
        
        return report
    
    # ========================================================================
    # Export & Serialization
    # ========================================================================
    
    def export_evidence_trail(
        self,
        node_ids: List[str],
        description: str,
        exported_by: Optional[str] = None,
        export_reason: Optional[str] = None,
    ) -> EvidenceTrail:
        """
        Export evidence trail for multiple nodes.
        
        Args:
            node_ids: Nodes to include in trail
            description: Description of what this trail documents
            exported_by: User who exported
            export_reason: Reason for export
            
        Returns:
            Evidence trail
        """
        all_paths = []
        all_nodes = {}
        all_edges = {}
        node_type_counts = defaultdict(int)
        
        for node_id in node_ids:
            trail = self.get_full_lineage(node_id)
            all_paths.extend(trail.paths)
            all_nodes.update(trail.all_nodes)
            all_edges.update(trail.all_edges)
        
        for node in all_nodes.values():
            node_type_counts[node.node_type] += 1
        
        trail = EvidenceTrail(
            query_description=description,
            root_node_ids=node_ids,
            paths=all_paths,
            all_nodes=all_nodes,
            all_edges=all_edges,
            total_nodes=len(all_nodes),
            total_edges=len(all_edges),
            node_type_counts=dict(node_type_counts),
            exported_by=exported_by,
            export_reason=export_reason,
        )
        
        return trail
    
    def to_dict(self) -> Dict[str, Any]:
        """Export entire graph to dictionary."""
        return {
            "nodes": {nid: node.to_dict() for nid, node in self.nodes.items()},
            "edges": {eid: edge.to_dict() for eid, edge in self.edges.items()},
        }
    
    def to_json(self, pretty: bool = True) -> str:
        """Export entire graph to JSON."""
        if pretty:
            return json.dumps(self.to_dict(), indent=2, default=str)
        return json.dumps(self.to_dict(), default=str)
    
    def to_json_file(self, filepath: str):
        """Export entire graph to JSON file."""
        with open(filepath, "w") as f:
            f.write(self.to_json(pretty=True))
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LineageTracker":
        """Load graph from dictionary."""
        tracker = cls()
        
        # Load nodes
        for node_data in data.get("nodes", {}).values():
            node = ProvenanceNode(
                node_id=node_data["node_id"],
                node_type=NodeType(node_data["node_type"]),
                content_hash=node_data.get("content_hash"),
                content_preview=node_data.get("content_preview"),
                name=node_data.get("name"),
                description=node_data.get("description"),
                metadata=ProvenanceMetadata(**node_data.get("metadata", {})),
                parent_ids=node_data.get("parent_ids", []),
                child_ids=node_data.get("child_ids", []),
                storage_uri=node_data.get("storage_uri"),
                created_at=node_data.get("created_at"),
                updated_at=node_data.get("updated_at"),
                deleted_at=node_data.get("deleted_at"),
                is_deleted=node_data.get("is_deleted", False),
            )
            tracker.add_node(node)
        
        # Load edges
        for edge_data in data.get("edges", {}).values():
            edge = ProvenanceEdge(
                edge_id=edge_data["edge_id"],
                edge_type=EdgeType(edge_data["edge_type"]),
                source_id=edge_data["source_id"],
                target_id=edge_data["target_id"],
                metadata=ProvenanceMetadata(**edge_data.get("metadata", {})),
                weight=edge_data.get("weight", 1.0),
                created_at=edge_data.get("created_at"),
            )
            tracker.add_edge(edge)
        
        return tracker
    
    @classmethod
    def from_json_file(cls, filepath: str) -> "LineageTracker":
        """Load graph from JSON file."""
        with open(filepath, "r") as f:
            data = json.load(f)
        return cls.from_dict(data)


__all__ = ["LineageTracker"]
