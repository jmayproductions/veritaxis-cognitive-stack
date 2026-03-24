"""
Provenance Query Interface
===========================

High-level interface for querying data lineage and provenance.

Provides intuitive methods for:
    - Tracing data origins
    - Finding downstream impacts
    - Answering "where did this come from?"
    - Answering "where is this used?"
"""

from __future__ import annotations

from typing import List, Optional, Dict, Any

from .data_provenance import (
    NodeType,
    EdgeType,
    ProvenanceNode,
    LineageQuery,
    LineagePath,
    DeletionImpactReport,
    EvidenceTrail,
)
from .lineage_tracker import LineageTracker


class ProvenanceQueryInterface:
    """
    High-level interface for provenance queries.
    
    Provides intuitive methods for common lineage questions.
    """
    
    def __init__(self, tracker: LineageTracker):
        """
        Initialize the query interface.
        
        Args:
            tracker: The lineage tracker to query
        """
        self.tracker = tracker
    
    # ========================================================================
    # Origin Tracing
    # ========================================================================
    
    def trace_to_source(
        self,
        node_id: str,
        max_depth: int = 10,
    ) -> List[ProvenanceNode]:
        """
        Trace a node back to its source documents.
        
        Args:
            node_id: Node to trace
            max_depth: Maximum traversal depth
            
        Returns:
            List of source document nodes
        """
        query = LineageQuery(
            node_id=node_id,
            direction="upstream",
            max_depth=max_depth,
        )
        
        paths = self.tracker.query_lineage(query)
        
        # Extract source documents (terminal nodes in upstream traversal)
        sources = []
        for path in paths:
            if path.nodes:
                # The last node in upstream traversal is the source
                terminal_node = path.nodes[-1]
                if terminal_node.node_type == NodeType.SOURCE_DOCUMENT:
                    sources.append(terminal_node)
        
        # Deduplicate by node_id
        unique_sources = {node.node_id: node for node in sources}
        return list(unique_sources.values())
    
    def get_origin_summary(self, node_id: str) -> Dict[str, Any]:
        """
        Get a summary of where a node came from.
        
        Args:
            node_id: Node to analyze
            
        Returns:
            Summary dictionary with origin information
        """
        node = self.tracker.get_node(node_id)
        if not node:
            return {"error": f"Node {node_id} not found"}
        
        sources = self.trace_to_source(node_id)
        
        # Get immediate parents
        parents = [
            self.tracker.get_node(pid)
            for pid in node.parent_ids
            if self.tracker.get_node(pid)
        ]
        
        return {
            "node_id": node_id,
            "node_type": node.node_type.value,
            "immediate_parents": [
                {"id": p.node_id, "type": p.node_type.value, "name": p.name}
                for p in parents
            ],
            "source_documents": [
                {"id": s.node_id, "name": s.name, "hash": s.content_hash}
                for s in sources
            ],
            "total_sources": len(sources),
        }
    
    # ========================================================================
    # Impact Analysis
    # ========================================================================
    
    def find_downstream_outputs(
        self,
        node_id: str,
        max_depth: int = 10,
    ) -> List[ProvenanceNode]:
        """
        Find all outputs that depend on a node.
        
        Args:
            node_id: Node to analyze
            max_depth: Maximum traversal depth
            
        Returns:
            List of output nodes
        """
        query = LineageQuery(
            node_id=node_id,
            direction="downstream",
            max_depth=max_depth,
        )
        
        paths = self.tracker.query_lineage(query)
        
        # Extract output nodes
        outputs = []
        for path in paths:
            for node in path.nodes:
                if node.node_type == NodeType.OUTPUT:
                    outputs.append(node)
        
        # Deduplicate
        unique_outputs = {node.node_id: node for node in outputs}
        return list(unique_outputs.values())
    
    def get_usage_summary(self, node_id: str) -> Dict[str, Any]:
        """
        Get a summary of where a node is used.
        
        Args:
            node_id: Node to analyze
            
        Returns:
            Summary dictionary with usage information
        """
        node = self.tracker.get_node(node_id)
        if not node:
            return {"error": f"Node {node_id} not found"}
        
        outputs = self.find_downstream_outputs(node_id)
        
        # Get immediate children
        children = [
            self.tracker.get_node(cid)
            for cid in node.child_ids
            if self.tracker.get_node(cid)
        ]
        
        # Count by type
        children_by_type = {}
        for child in children:
            child_type = child.node_type.value
            children_by_type[child_type] = children_by_type.get(child_type, 0) + 1
        
        return {
            "node_id": node_id,
            "node_type": node.node_type.value,
            "immediate_children": [
                {"id": c.node_id, "type": c.node_type.value, "name": c.name}
                for c in children
            ],
            "children_by_type": children_by_type,
            "downstream_outputs": [
                {"id": o.node_id, "name": o.name, "created_at": o.created_at}
                for o in outputs
            ],
            "total_outputs_affected": len(outputs),
        }
    
    # ========================================================================
    # Specific Lineage Questions
    # ========================================================================
    
    def what_sources_influenced_output(self, output_id: str) -> List[ProvenanceNode]:
        """
        Find all source documents that influenced an output.
        
        Args:
            output_id: Output node ID
            
        Returns:
            List of source documents
        """
        return self.trace_to_source(output_id)
    
    def what_outputs_used_source(self, source_id: str) -> List[ProvenanceNode]:
        """
        Find all outputs that used a source document.
        
        Args:
            source_id: Source document node ID
            
        Returns:
            List of output nodes
        """
        return self.find_downstream_outputs(source_id)
    
    def what_chunks_from_document(self, document_id: str) -> List[ProvenanceNode]:
        """
        Get all chunks created from a document.
        
        Args:
            document_id: Document node ID
            
        Returns:
            List of chunk nodes
        """
        node = self.tracker.get_node(document_id)
        if not node:
            return []
        
        chunks = []
        for child_id in node.child_ids:
            child = self.tracker.get_node(child_id)
            if child and child.node_type == NodeType.CHUNK:
                chunks.append(child)
        
        return chunks
    
    def what_embeddings_from_chunk(self, chunk_id: str) -> List[ProvenanceNode]:
        """
        Get all embeddings created from a chunk.
        
        Args:
            chunk_id: Chunk node ID
            
        Returns:
            List of embedding nodes
        """
        node = self.tracker.get_node(chunk_id)
        if not node:
            return []
        
        embeddings = []
        for child_id in node.child_ids:
            child = self.tracker.get_node(child_id)
            if child and child.node_type == NodeType.EMBEDDING:
                embeddings.append(child)
        
        return embeddings
    
    def what_was_retrieved_for_prompt(self, prompt_id: str) -> List[ProvenanceNode]:
        """
        Get all nodes that were retrieved for a prompt.
        
        Args:
            prompt_id: Prompt node ID
            
        Returns:
            List of retrieved nodes
        """
        node = self.tracker.get_node(prompt_id)
        if not node:
            return []
        
        # Look for incoming RETRIEVED_FOR edges
        retrieved = []
        for parent_id in node.parent_ids:
            edges = self.tracker.get_edges_between(parent_id, prompt_id)
            for edge in edges:
                if edge.edge_type == EdgeType.RETRIEVED_FOR:
                    parent = self.tracker.get_node(parent_id)
                    if parent:
                        retrieved.append(parent)
                    break
        
        return retrieved
    
    def what_model_generated_output(self, output_id: str) -> Optional[ProvenanceNode]:
        """
        Get the model version that generated an output.
        
        Args:
            output_id: Output node ID
            
        Returns:
            Model version node or None
        """
        node = self.tracker.get_node(output_id)
        if not node:
            return None
        
        # Look for incoming GENERATED_BY edges
        for parent_id in node.parent_ids:
            edges = self.tracker.get_edges_between(parent_id, output_id)
            for edge in edges:
                if edge.edge_type == EdgeType.GENERATED_BY:
                    model = self.tracker.get_node(parent_id)
                    if model and model.node_type == NodeType.MODEL_VERSION:
                        return model
        
        return None
    
    # ========================================================================
    # Deletion & Compliance
    # ========================================================================
    
    def can_safely_delete(self, node_id: str, max_affected: int = 10) -> bool:
        """
        Check if a node can be safely deleted.
        
        Args:
            node_id: Node to check
            max_affected: Maximum acceptable affected nodes
            
        Returns:
            True if safe to delete
        """
        report = self.tracker.analyze_deletion_impact(node_id)
        
        if report.blocks_deletion:
            return False
        
        if report.total_affected_nodes > max_affected:
            return False
        
        return True
    
    def get_deletion_preview(self, node_id: str) -> DeletionImpactReport:
        """
        Get a preview of what would be affected by deletion.
        
        Args:
            node_id: Node to analyze
            
        Returns:
            Deletion impact report
        """
        return self.tracker.analyze_deletion_impact(node_id)
    
    def find_nodes_with_pii(self) -> List[ProvenanceNode]:
        """
        Find all nodes marked as containing PII.
        
        Returns:
            List of nodes with PII classification
        """
        nodes_with_pii = []
        for node in self.tracker.nodes.values():
            if node.metadata.classification == "PII":
                nodes_with_pii.append(node)
        
        return nodes_with_pii
    
    def find_nodes_by_data_source(self, data_source: str) -> List[ProvenanceNode]:
        """
        Find all nodes from a specific data source.
        
        Args:
            data_source: Data source identifier
            
        Returns:
            List of nodes from that source
        """
        matching_nodes = []
        for node in self.tracker.nodes.values():
            if node.metadata.data_source == data_source:
                matching_nodes.append(node)
        
        return matching_nodes
    
    # ========================================================================
    # Audit & Evidence
    # ========================================================================
    
    def generate_audit_trail(
        self,
        node_id: str,
        reason: str,
        auditor: str,
    ) -> EvidenceTrail:
        """
        Generate an audit trail for a node.
        
        Args:
            node_id: Node to audit
            reason: Reason for audit
            auditor: User performing audit
            
        Returns:
            Evidence trail
        """
        trail = self.tracker.get_full_lineage(node_id)
        trail.export_reason = reason
        trail.exported_by = auditor
        
        return trail
    
    def generate_compliance_report(
        self,
        node_ids: List[str],
        report_type: str,
        auditor: str,
    ) -> EvidenceTrail:
        """
        Generate a compliance report for multiple nodes.
        
        Args:
            node_ids: Nodes to include
            report_type: Type of compliance report
            auditor: User generating report
            
        Returns:
            Evidence trail
        """
        return self.tracker.export_evidence_trail(
            node_ids=node_ids,
            description=f"Compliance report: {report_type}",
            exported_by=auditor,
            export_reason=f"Regulatory compliance: {report_type}",
        )
    
    # ========================================================================
    # Visualization & Debugging
    # ========================================================================
    
    def get_node_neighborhood(
        self,
        node_id: str,
        radius: int = 1,
    ) -> Dict[str, Any]:
        """
        Get the immediate neighborhood of a node.
        
        Args:
            node_id: Center node
            radius: How many hops to include
            
        Returns:
            Dictionary with nodes and edges in neighborhood
        """
        node = self.tracker.get_node(node_id)
        if not node:
            return {"error": f"Node {node_id} not found"}
        
        # BFS to collect neighborhood
        visited_nodes = {node_id: node}
        visited_edges = {}
        
        queue = [(node_id, 0)]
        visited = {node_id}
        
        while queue:
            current_id, depth = queue.popleft()
            
            if depth >= radius:
                continue
            
            current = self.tracker.get_node(current_id)
            if not current:
                continue
            
            # Add parents
            for parent_id in current.parent_ids:
                if parent_id not in visited:
                    visited.add(parent_id)
                    parent = self.tracker.get_node(parent_id)
                    if parent:
                        visited_nodes[parent_id] = parent
                        queue.append((parent_id, depth + 1))
                
                # Add edges
                edges = self.tracker.get_edges_between(parent_id, current_id)
                for edge in edges:
                    visited_edges[edge.edge_id] = edge
            
            # Add children
            for child_id in current.child_ids:
                if child_id not in visited:
                    visited.add(child_id)
                    child = self.tracker.get_node(child_id)
                    if child:
                        visited_nodes[child_id] = child
                        queue.append((child_id, depth + 1))
                
                # Add edges
                edges = self.tracker.get_edges_between(current_id, child_id)
                for edge in edges:
                    visited_edges[edge.edge_id] = edge
        
        return {
            "center_node": node_id,
            "radius": radius,
            "nodes": {nid: n.to_dict() for nid, n in visited_nodes.items()},
            "edges": {eid: e.to_dict() for eid, e in visited_edges.items()},
            "total_nodes": len(visited_nodes),
            "total_edges": len(visited_edges),
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about the provenance graph.
        
        Returns:
            Dictionary with graph statistics
        """
        node_counts = {}
        for node_type in NodeType:
            count = len(self.tracker.get_nodes_by_type(node_type))
            if count > 0:
                node_counts[node_type.value] = count
        
        edge_counts = {}
        for edge in self.tracker.edges.values():
            edge_type = edge.edge_type.value
            edge_counts[edge_type] = edge_counts.get(edge_type, 0) + 1
        
        deleted_count = sum(1 for node in self.tracker.nodes.values() if node.is_deleted)
        
        return {
            "total_nodes": len(self.tracker.nodes),
            "total_edges": len(self.tracker.edges),
            "nodes_by_type": node_counts,
            "edges_by_type": edge_counts,
            "deleted_nodes": deleted_count,
        }


__all__ = ["ProvenanceQueryInterface"]
