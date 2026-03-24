"""
Evidence Trail Exporter
========================

Export provenance data in multiple formats for:
    - Regulatory compliance
    - Audit trails
    - Debugging & forensics
    - Interoperability
"""

from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from .data_provenance import (
    NodeType,
    EdgeType,
    ProvenanceNode,
    ProvenanceEdge,
    EvidenceTrail,
)
from .lineage_tracker import LineageTracker


class EvidenceExporter:
    """
    Export evidence trails in multiple formats.
    
    Supports:
        - JSON (full detail)
        - CSV (tabular)
        - GraphML (visualization)
        - Markdown (human-readable reports)
    """
    
    def __init__(self, tracker: LineageTracker):
        """
        Initialize the exporter.
        
        Args:
            tracker: The lineage tracker
        """
        self.tracker = tracker
    
    # ========================================================================
    # JSON Export
    # ========================================================================
    
    def export_json(
        self,
        trail: EvidenceTrail,
        filepath: str,
        pretty: bool = True,
    ):
        """
        Export evidence trail as JSON.
        
        Args:
            trail: Evidence trail to export
            filepath: Output file path
            pretty: Pretty-print JSON
        """
        trail.to_json_file(filepath)
    
    def export_node_json(
        self,
        node_id: str,
        filepath: str,
        include_lineage: bool = True,
    ):
        """
        Export a single node and optionally its lineage as JSON.
        
        Args:
            node_id: Node to export
            filepath: Output file path
            include_lineage: Include full lineage
        """
        node = self.tracker.get_node(node_id)
        if not node:
            raise ValueError(f"Node {node_id} not found")
        
        if include_lineage:
            trail = self.tracker.get_full_lineage(node_id)
            trail.to_json_file(filepath)
        else:
            with open(filepath, "w") as f:
                json.dump(node.to_dict(), f, indent=2, default=str)
    
    # ========================================================================
    # CSV Export
    # ========================================================================
    
    def export_nodes_csv(
        self,
        nodes: List[ProvenanceNode],
        filepath: str,
    ):
        """
        Export nodes as CSV.
        
        Args:
            nodes: Nodes to export
            filepath: Output file path
        """
        if not nodes:
            return
        
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            
            # Header
            writer.writerow([
                "node_id",
                "node_type",
                "name",
                "description",
                "content_hash",
                "storage_uri",
                "created_at",
                "updated_at",
                "deleted_at",
                "is_deleted",
                "confidence_score",
                "quality_score",
                "classification",
                "data_source",
            ])
            
            # Data
            for node in nodes:
                writer.writerow([
                    node.node_id,
                    node.node_type.value,
                    node.name or "",
                    node.description or "",
                    node.content_hash or "",
                    node.storage_uri or "",
                    node.created_at,
                    node.updated_at,
                    node.deleted_at or "",
                    node.is_deleted,
                    node.metadata.confidence_score or "",
                    node.metadata.quality_score or "",
                    node.metadata.classification or "",
                    node.metadata.data_source or "",
                ])
    
    def export_edges_csv(
        self,
        edges: List[ProvenanceEdge],
        filepath: str,
    ):
        """
        Export edges as CSV.
        
        Args:
            edges: Edges to export
            filepath: Output file path
        """
        if not edges:
            return
        
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            
            # Header
            writer.writerow([
                "edge_id",
                "edge_type",
                "source_id",
                "target_id",
                "weight",
                "created_at",
                "confidence_score",
            ])
            
            # Data
            for edge in edges:
                writer.writerow([
                    edge.edge_id,
                    edge.edge_type.value,
                    edge.source_id,
                    edge.target_id,
                    edge.weight,
                    edge.created_at,
                    edge.metadata.confidence_score or "",
                ])
    
    def export_trail_csv(
        self,
        trail: EvidenceTrail,
        output_dir: str,
    ):
        """
        Export evidence trail as CSV files.
        
        Creates two files: nodes.csv and edges.csv
        
        Args:
            trail: Evidence trail to export
            output_dir: Output directory
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        nodes = list(trail.all_nodes.values())
        edges = list(trail.all_edges.values())
        
        self.export_nodes_csv(nodes, str(output_path / "nodes.csv"))
        self.export_edges_csv(edges, str(output_path / "edges.csv"))
    
    # ========================================================================
    # GraphML Export (for visualization tools)
    # ========================================================================
    
    def export_graphml(
        self,
        trail: EvidenceTrail,
        filepath: str,
    ):
        """
        Export evidence trail as GraphML.
        
        GraphML is supported by many visualization tools like Gephi, yEd, etc.
        
        Args:
            trail: Evidence trail to export
            filepath: Output file path
        """
        lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<graphml xmlns="http://graphml.graphdrawing.org/xmlns"',
            '         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"',
            '         xsi:schemaLocation="http://graphml.graphdrawing.org/xmlns',
            '         http://graphml.graphdrawing.org/xmlns/1.0/graphml.xsd">',
            '',
            '  <!-- Node attributes -->',
            '  <key id="d0" for="node" attr.name="node_type" attr.type="string"/>',
            '  <key id="d1" for="node" attr.name="name" attr.type="string"/>',
            '  <key id="d2" for="node" attr.name="content_hash" attr.type="string"/>',
            '  <key id="d3" for="node" attr.name="created_at" attr.type="string"/>',
            '',
            '  <!-- Edge attributes -->',
            '  <key id="e0" for="edge" attr.name="edge_type" attr.type="string"/>',
            '  <key id="e1" for="edge" attr.name="weight" attr.type="double"/>',
            '',
            '  <graph id="G" edgedefault="directed">',
        ]
        
        # Add nodes
        for node in trail.all_nodes.values():
            lines.append(f'    <node id="{node.node_id}">')
            lines.append(f'      <data key="d0">{node.node_type.value}</data>')
            if node.name:
                lines.append(f'      <data key="d1">{self._escape_xml(node.name)}</data>')
            if node.content_hash:
                lines.append(f'      <data key="d2">{node.content_hash[:8]}</data>')
            lines.append(f'      <data key="d3">{node.created_at}</data>')
            lines.append('    </node>')
        
        # Add edges
        for edge in trail.all_edges.values():
            lines.append(
                f'    <edge id="{edge.edge_id}" '
                f'source="{edge.source_id}" '
                f'target="{edge.target_id}">'
            )
            lines.append(f'      <data key="e0">{edge.edge_type.value}</data>')
            lines.append(f'      <data key="e1">{edge.weight}</data>')
            lines.append('    </edge>')
        
        lines.append('  </graph>')
        lines.append('</graphml>')
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
    
    @staticmethod
    def _escape_xml(text: str) -> str:
        """Escape XML special characters."""
        return (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&apos;")
        )
    
    # ========================================================================
    # Markdown Report Export
    # ========================================================================
    
    def export_markdown_report(
        self,
        trail: EvidenceTrail,
        filepath: str,
    ):
        """
        Export evidence trail as a human-readable Markdown report.
        
        Args:
            trail: Evidence trail to export
            filepath: Output file path
        """
        lines = [
            f"# Evidence Trail Report",
            "",
            f"**Trail ID:** `{trail.trail_id}`",
            f"**Created:** {trail.created_at}",
            f"**Description:** {trail.query_description}",
            "",
        ]
        
        if trail.exported_by:
            lines.append(f"**Exported By:** {trail.exported_by}")
        if trail.export_reason:
            lines.append(f"**Export Reason:** {trail.export_reason}")
        lines.append("")
        
        # Summary
        lines.extend([
            "## Summary",
            "",
            f"- **Total Nodes:** {trail.total_nodes}",
            f"- **Total Edges:** {trail.total_edges}",
            f"- **Root Nodes:** {len(trail.root_node_ids)}",
            "",
        ])
        
        # Node type breakdown
        lines.extend([
            "### Nodes by Type",
            "",
        ])
        for node_type, count in sorted(trail.node_type_counts.items()):
            lines.append(f"- **{node_type}:** {count}")
        lines.append("")
        
        # Root nodes detail
        lines.extend([
            "## Root Nodes",
            "",
        ])
        for root_id in trail.root_node_ids:
            if root_id in trail.all_nodes:
                node = trail.all_nodes[root_id]
                lines.extend([
                    f"### {node.name or node.node_id}",
                    "",
                    f"- **ID:** `{node.node_id}`",
                    f"- **Type:** {node.node_type.value}",
                    f"- **Created:** {node.created_at}",
                ])
                if node.content_hash:
                    lines.append(f"- **Content Hash:** `{node.content_hash[:16]}...`")
                if node.description:
                    lines.append(f"- **Description:** {node.description}")
                lines.append("")
        
        # Lineage paths
        lines.extend([
            "## Lineage Paths",
            "",
            f"Total paths traced: {len(trail.paths)}",
            "",
        ])
        
        for i, path in enumerate(trail.paths[:10], 1):  # Limit to first 10
            lines.extend([
                f"### Path {i}",
                "",
                f"**Hops:** {path.total_hops}",
                "",
                "**Nodes:**",
                "",
            ])
            
            for j, node in enumerate(path.nodes, 1):
                lines.append(
                    f"{j}. `{node.node_id}` ({node.node_type.value}) - {node.name or 'unnamed'}"
                )
            
            lines.append("")
        
        if len(trail.paths) > 10:
            lines.append(f"*...and {len(trail.paths) - 10} more paths*")
            lines.append("")
        
        # Write file
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
    
    # ========================================================================
    # Comprehensive Export
    # ========================================================================
    
    def export_all_formats(
        self,
        trail: EvidenceTrail,
        output_dir: str,
        base_name: Optional[str] = None,
    ):
        """
        Export evidence trail in all formats.
        
        Args:
            trail: Evidence trail to export
            output_dir: Output directory
            base_name: Base name for files (defaults to trail_id)
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        name = base_name or trail.trail_id
        
        # JSON
        self.export_json(trail, str(output_path / f"{name}.json"))
        
        # CSV
        csv_dir = output_path / f"{name}_csv"
        self.export_trail_csv(trail, str(csv_dir))
        
        # GraphML
        self.export_graphml(trail, str(output_path / f"{name}.graphml"))
        
        # Markdown
        self.export_markdown_report(trail, str(output_path / f"{name}.md"))
    
    # ========================================================================
    # Compliance-Specific Exports
    # ========================================================================
    
    def export_gdpr_deletion_report(
        self,
        node_id: str,
        output_dir: str,
    ):
        """
        Export GDPR-compliant deletion impact report.
        
        Args:
            node_id: Node to analyze for deletion
            output_dir: Output directory
        """
        from .provenance_query import ProvenanceQueryInterface
        
        query_interface = ProvenanceQueryInterface(self.tracker)
        impact = query_interface.get_deletion_preview(node_id)
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        report = {
            "report_type": "GDPR Deletion Impact Analysis",
            "timestamp": datetime.utcnow().isoformat(),
            "target_node": impact.target_node_id,
            "impact": impact.to_dict(),
            "can_safely_delete": not impact.blocks_deletion,
        }
        
        with open(output_path / f"gdpr_deletion_{node_id}.json", "w") as f:
            json.dump(report, f, indent=2, default=str)
    
    def export_audit_trail(
        self,
        node_ids: List[str],
        auditor: str,
        reason: str,
        output_dir: str,
    ):
        """
        Export audit trail for compliance.
        
        Args:
            node_ids: Nodes to audit
            auditor: Person conducting audit
            reason: Reason for audit
            output_dir: Output directory
        """
        trail = self.tracker.export_evidence_trail(
            node_ids=node_ids,
            description=f"Audit trail: {reason}",
            exported_by=auditor,
            export_reason=reason,
        )
        
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        self.export_all_formats(
            trail,
            output_dir,
            base_name=f"audit_{timestamp}",
        )


__all__ = ["EvidenceExporter"]
