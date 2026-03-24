"""
DecisionOS Graph Builder
========================

Builds graph visualizations from audit artifacts.

DESIGN PRINCIPLES:
    1. READ-ONLY: Consumes audit data, produces visualizations
    2. DETERMINISTIC: Same input → same graph
    3. TRACEABLE: Every node/edge links to source
    4. NO MUTATION: Cannot modify source data

SUPPORTED GRAPHS:
    - Conflict graphs (nodes: entities, edges: relationships)
    - Policy version graphs (nodes: versions, edges: lineage)
    - Deadlock cycle graphs (nodes: participants, edges: waits)

Author: DecisionOS Debugger Team
"""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Iterator, List, Optional, Set, Tuple

from .debugger_models import (
    ConflictGraphView,
    ConstraintBlock,
    DeadlockCycle,
    DeadlockProofView,
    EdgeType,
    GraphEdge,
    GraphNode,
    NodeType,
    PolicyVersion,
    PolicyVersionEdge,
    PolicyVersionGraphView,
    RenderFormat,
    ViewType,
    VisualizationMetadata,
    compute_visualization_hash,
    create_metadata,
)


# =============================================================================
# GRAPH BUILDER CONFIGURATION
# =============================================================================

@dataclass(frozen=True)
class GraphBuilderConfig:
    """Configuration for graph building."""
    
    max_nodes: int = 1000
    """Maximum nodes to include (for large graphs)."""
    
    max_edges: int = 5000
    """Maximum edges to include."""
    
    include_resolved: bool = True
    """Whether to include resolved conflicts."""
    
    include_redacted: bool = True
    """Whether to include redacted nodes."""
    
    highlight_unresolved: bool = True
    """Whether to highlight unresolved conflicts."""
    
    highlight_cycles: bool = True
    """Whether to highlight cycles."""
    
    min_edge_strength: float = 0.0
    """Minimum edge strength to include."""


DEFAULT_GRAPH_CONFIG = GraphBuilderConfig()


# =============================================================================
# ABSTRACT AUDIT SOURCE
# =============================================================================

class AuditSource:
    """
    Abstract interface for reading audit data.
    
    This is a read-only interface - no write methods exist.
    """
    
    def get_conflicts(
        self,
        decision_id: Optional[str] = None,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
    ) -> Iterator[Dict[str, Any]]:
        """Get conflict records."""
        raise NotImplementedError(
            "AuditSource.get_conflicts() is abstract. Subclasses MUST read conflict audit records. "
            "Should iterate over stored conflicts, optionally filtered by decision_id or time range. "
            "Return Iterator[Dict] with conflict data including entities, rules, and resolution."
        )
    
    def get_resolutions(
        self,
        decision_id: Optional[str] = None,
    ) -> Iterator[Dict[str, Any]]:
        """Get resolution records."""
        raise NotImplementedError(
            "AuditSource.get_resolutions() is abstract. Subclasses MUST read resolution audit records. "
            "Should iterate over stored resolutions, optionally filtered by decision_id. "
            "Return Iterator[Dict] with resolution strategy, winning entity, and confidence scores."
        )
    
    def get_deadlocks(
        self,
        decision_id: Optional[str] = None,
    ) -> Iterator[Dict[str, Any]]:
        """Get deadlock records."""
        raise NotImplementedError(
            "AuditSource.get_deadlocks() is abstract. Subclasses MUST read deadlock audit records. "
            "Should iterate over stored deadlocks, optionally filtered by decision_id. "
            "Return Iterator[Dict] with participant entities, waiting dependencies, and cycle detection."
        )
    
    def get_escalations(
        self,
        decision_id: Optional[str] = None,
    ) -> Iterator[Dict[str, Any]]:
        """Get escalation records."""
        raise NotImplementedError(
            "AuditSource.get_escalations() is abstract. Subclasses MUST read escalation audit records. "
            "Should iterate over stored escalations, optionally filtered by decision_id. "
            "Return Iterator[Dict] with escalation level, reason, and human approval status."
        )
    
    def get_policy_versions(
        self,
        policy_id: Optional[str] = None,
    ) -> Iterator[Dict[str, Any]]:
        """Get policy version records."""
        raise NotImplementedError(
            "AuditSource.get_policy_versions() is abstract. Subclasses MUST read policy version audit records. "
            "Should iterate over stored policy versions, optionally filtered by policy_id. "
            "Return Iterator[Dict] with version number, content hash, and commit metadata."
        )
    
    def get_entities(
        self,
        decision_id: Optional[str] = None,
    ) -> Iterator[Dict[str, Any]]:
        """Get entity records."""
        raise NotImplementedError(
            "AuditSource.get_entities() is abstract. Subclasses MUST read entity audit records. "
            "Should iterate over stored entities (policies, agents, rules, signals), optionally filtered by decision_id. "
            "Return Iterator[Dict] with entity type, name, version, and fingerprint."
        )
    
    def get_weights(
        self,
        decision_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get weight data for entities."""
        raise NotImplementedError(
            "AuditSource.get_weights() is abstract. Subclasses MUST fetch weight/priority data for entities. "
            "Should return mapping of entity IDs to weight values (0.0-1.0 range). "
            "Used for visualization sizing and graph node importance."
        )
    
    def get_suggestions(
        self,
        decision_id: Optional[str] = None,
    ) -> Iterator[Dict[str, Any]]:
        """Get learning suggestions."""
        raise NotImplementedError(
            "AuditSource.get_suggestions() is abstract. Subclasses MUST read learning suggestion records. "
            "Should iterate over stored suggestions for improving decisions/policies, optionally filtered by decision_id. "
            "Return Iterator[Dict] with suggestion type, target entity, and confidence."
        )
    
    def get_policies(
        self,
        policy_id: Optional[str] = None,
    ) -> Iterator[Dict[str, Any]]:
        """Get policy records."""
        raise NotImplementedError(
            "AuditSource.get_policies() is abstract. Subclasses MUST read policy audit records. "
            "Should iterate over stored governance policies, optionally filtered by policy_id. "
            "Return Iterator[Dict] with policy name, version, rules, and enforcement status."
        )


# =============================================================================
# CONFLICT GRAPH BUILDER
# =============================================================================

class ConflictGraphBuilder:
    """
    Builds conflict graph visualizations from audit data.
    
    This is a pure function: audit data in → visualization out.
    No side effects, no mutations.
    """
    
    def __init__(
        self,
        audit_source: AuditSource,
        config: GraphBuilderConfig = DEFAULT_GRAPH_CONFIG,
    ):
        self._audit_source = audit_source
        self._config = config
    
    def build(
        self,
        decision_id: Optional[str] = None,
        time_range: Optional[Tuple[str, str]] = None,
    ) -> ConflictGraphView:
        """
        Build a conflict graph visualization.
        
        Args:
            decision_id: Specific decision to visualize (or all)
            time_range: Time range to include
            
        Returns:
            ConflictGraphView with all nodes and edges
        """
        nodes: List[GraphNode] = []
        edges: List[GraphEdge] = []
        source_audit_ids: Set[str] = set()
        node_ids: Set[str] = set()
        redacted_count = 0
        
        # Build nodes from entities
        for entity in self._audit_source.get_entities(decision_id):
            if len(nodes) >= self._config.max_nodes:
                break
            
            node = self._entity_to_node(entity)
            if node.node_id not in node_ids:
                nodes.append(node)
                node_ids.add(node.node_id)
                if entity.get("audit_id"):
                    source_audit_ids.add(entity["audit_id"])
                if node.state == "REDACTED":
                    redacted_count += 1
        
        # Build edges from conflicts
        start_time = time_range[0] if time_range else None
        end_time = time_range[1] if time_range else None
        
        for conflict in self._audit_source.get_conflicts(decision_id, start_time, end_time):
            if len(edges) >= self._config.max_edges:
                break
            
            edge = self._conflict_to_edge(conflict)
            
            if edge.strength < self._config.min_edge_strength:
                continue
            
            if edge.resolved and not self._config.include_resolved:
                continue
            
            edges.append(edge)
            if conflict.get("audit_id"):
                source_audit_ids.add(conflict["audit_id"])
        
        # Detect cycles
        is_cyclic, cycle_nodes = self._detect_cycles(nodes, edges)
        
        # Highlight cycle nodes if configured
        if self._config.highlight_cycles and cycle_nodes:
            nodes = [
                GraphNode(
                    node_id=n.node_id,
                    node_type=n.node_type,
                    label=n.label,
                    source_audit_id=n.source_audit_id,
                    state=n.state,
                    weight=n.weight,
                    highlight=n.node_id in cycle_nodes,
                    properties=n.properties,
                )
                for n in nodes
            ]
        
        # Count conflicts
        total_conflicts = sum(1 for e in edges if e.edge_type == EdgeType.CONFLICTS_WITH)
        resolved_conflicts = sum(1 for e in edges if e.edge_type == EdgeType.CONFLICTS_WITH and e.resolved)
        unresolved_conflicts = total_conflicts - resolved_conflicts
        
        # Compute connected components
        connected_components = self._count_connected_components(nodes, edges)
        
        # Create metadata
        metadata = create_metadata(
            view_type=ViewType.CONFLICT_GRAPH,
            source_audit_ids=tuple(sorted(source_audit_ids)),
            decision_id=decision_id,
            time_range=time_range,
            is_partial=len(nodes) >= self._config.max_nodes or len(edges) >= self._config.max_edges,
            redacted_count=redacted_count,
        )
        
        # Build view
        view = ConflictGraphView(
            metadata=metadata,
            nodes=tuple(nodes),
            edges=tuple(edges),
            is_cyclic=is_cyclic,
            connected_components=connected_components,
            max_depth=self._compute_max_depth(nodes, edges),
            total_conflicts=total_conflicts,
            resolved_conflicts=resolved_conflicts,
            unresolved_conflicts=unresolved_conflicts,
        )
        
        # Compute final hash
        view_dict = view.to_dict()
        view_hash = compute_visualization_hash(view_dict)
        
        # Update metadata with hash
        final_metadata = VisualizationMetadata(
            schema_version=metadata.schema_version,
            view_type=metadata.view_type,
            generated_at=metadata.generated_at,
            source_audit_ids=metadata.source_audit_ids,
            time_range_start=metadata.time_range_start,
            time_range_end=metadata.time_range_end,
            decision_id=metadata.decision_id,
            is_partial=metadata.is_partial,
            redacted_count=metadata.redacted_count,
            deterministic_hash=view_hash,
        )
        
        return ConflictGraphView(
            metadata=final_metadata,
            nodes=view.nodes,
            edges=view.edges,
            is_cyclic=view.is_cyclic,
            connected_components=view.connected_components,
            max_depth=view.max_depth,
            total_conflicts=view.total_conflicts,
            resolved_conflicts=view.resolved_conflicts,
            unresolved_conflicts=view.unresolved_conflicts,
        )
    
    def _entity_to_node(self, entity: Dict[str, Any]) -> GraphNode:
        """Convert an entity record to a graph node."""
        entity_type = entity.get("type", "unknown").upper()
        node_type = NodeType.UNKNOWN
        
        if entity_type == "SIGNAL":
            node_type = NodeType.SIGNAL
        elif entity_type == "RULE":
            node_type = NodeType.RULE
        elif entity_type == "AGENT":
            node_type = NodeType.AGENT
        elif entity_type == "CONSTRAINT":
            node_type = NodeType.CONSTRAINT
        elif entity_type == "POLICY":
            node_type = NodeType.POLICY
        
        state = entity.get("state", "ACTIVE")
        if entity.get("redacted", False):
            state = "REDACTED"
        
        return GraphNode(
            node_id=entity.get("id", f"unknown-{hash(str(entity))}"),
            node_type=node_type,
            label=entity.get("label", entity.get("id", "Unknown")),
            source_audit_id=entity.get("audit_id"),
            state=state,
            weight=entity.get("weight", 1.0),
            highlight=False,
            properties={k: v for k, v in entity.items() if k not in ("id", "type", "label", "audit_id", "state", "weight")},
        )
    
    def _conflict_to_edge(self, conflict: Dict[str, Any]) -> GraphEdge:
        """Convert a conflict record to a graph edge."""
        edge_type_str = conflict.get("relationship_type", "CONFLICTS_WITH").upper()
        edge_type = EdgeType.CONFLICTS_WITH
        
        if edge_type_str == "OVERRIDES":
            edge_type = EdgeType.OVERRIDES
        elif edge_type_str == "DEPENDS_ON":
            edge_type = EdgeType.DEPENDS_ON
        elif edge_type_str == "BLOCKS":
            edge_type = EdgeType.BLOCKS
        elif edge_type_str == "TRIGGERS":
            edge_type = EdgeType.TRIGGERS
        elif edge_type_str == "ESCALATES_TO":
            edge_type = EdgeType.ESCALATES_TO
        
        return GraphEdge(
            edge_id=conflict.get("id", f"edge-{hash(str(conflict))}"),
            source_node_id=conflict.get("source_id", "unknown"),
            target_node_id=conflict.get("target_id", "unknown"),
            edge_type=edge_type,
            source_audit_id=conflict.get("audit_id"),
            label=conflict.get("label", ""),
            strength=conflict.get("strength", 1.0),
            resolved=conflict.get("resolved", False),
            properties={k: v for k, v in conflict.items() if k not in ("id", "source_id", "target_id", "relationship_type", "audit_id", "label", "strength", "resolved")},
        )
    
    def _detect_cycles(
        self,
        nodes: List[GraphNode],
        edges: List[GraphEdge],
    ) -> Tuple[bool, Set[str]]:
        """Detect cycles in the graph using DFS."""
        adj: Dict[str, List[str]] = defaultdict(list)
        for edge in edges:
            adj[edge.source_node_id].append(edge.target_node_id)
        
        visited: Set[str] = set()
        rec_stack: Set[str] = set()
        cycle_nodes: Set[str] = set()
        
        def dfs(node: str) -> bool:
            visited.add(node)
            rec_stack.add(node)
            
            for neighbor in adj[node]:
                if neighbor not in visited:
                    if dfs(neighbor):
                        cycle_nodes.add(node)
                        return True
                elif neighbor in rec_stack:
                    cycle_nodes.add(node)
                    cycle_nodes.add(neighbor)
                    return True
            
            rec_stack.remove(node)
            return False
        
        has_cycle = False
        for node in nodes:
            if node.node_id not in visited:
                if dfs(node.node_id):
                    has_cycle = True
        
        return has_cycle, cycle_nodes
    
    def _count_connected_components(
        self,
        nodes: List[GraphNode],
        edges: List[GraphEdge],
    ) -> int:
        """Count connected components using union-find."""
        if not nodes:
            return 0
        
        parent: Dict[str, str] = {n.node_id: n.node_id for n in nodes}
        
        def find(x: str) -> str:
            if parent[x] != x:
                parent[x] = find(parent[x])
            return parent[x]
        
        def union(x: str, y: str) -> None:
            px, py = find(x), find(y)
            if px != py:
                parent[px] = py
        
        for edge in edges:
            if edge.source_node_id in parent and edge.target_node_id in parent:
                union(edge.source_node_id, edge.target_node_id)
        
        roots = set(find(n.node_id) for n in nodes)
        return len(roots)
    
    def _compute_max_depth(
        self,
        nodes: List[GraphNode],
        edges: List[GraphEdge],
    ) -> int:
        """Compute maximum depth from any root."""
        if not nodes:
            return 0
        
        adj: Dict[str, List[str]] = defaultdict(list)
        has_incoming: Set[str] = set()
        
        for edge in edges:
            adj[edge.source_node_id].append(edge.target_node_id)
            has_incoming.add(edge.target_node_id)
        
        roots = [n.node_id for n in nodes if n.node_id not in has_incoming]
        if not roots:
            roots = [nodes[0].node_id]
        
        max_depth = 0
        visited: Set[str] = set()
        
        def dfs(node: str, depth: int) -> None:
            nonlocal max_depth
            if node in visited:
                return
            visited.add(node)
            max_depth = max(max_depth, depth)
            for neighbor in adj[node]:
                dfs(neighbor, depth + 1)
        
        for root in roots:
            dfs(root, 0)
        
        return max_depth


# =============================================================================
# POLICY VERSION GRAPH BUILDER
# =============================================================================

class PolicyVersionGraphBuilder:
    """
    Builds policy version lineage graphs.
    
    Shows version history, rollbacks, and current active version.
    """
    
    def __init__(self, audit_source: AuditSource):
        self._audit_source = audit_source
    
    def build(self, policy_id: str) -> PolicyVersionGraphView:
        """Build policy version graph for a specific policy."""
        versions: List[PolicyVersion] = []
        edges: List[PolicyVersionEdge] = []
        source_audit_ids: Set[str] = set()
        
        active_version_id: Optional[str] = None
        rollback_count = 0
        
        version_records = list(self._audit_source.get_policy_versions(policy_id))
        version_records.sort(key=lambda v: v.get("version_number", 0))
        
        for i, record in enumerate(version_records):
            version = PolicyVersion(
                version_id=record.get("version_id", f"v-{i}"),
                policy_id=policy_id,
                version_number=record.get("version_number", i + 1),
                created_at=record.get("created_at", ""),
                effective_from=record.get("effective_from", ""),
                effective_until=record.get("effective_until"),
                is_active=record.get("is_active", False),
                is_rollback=record.get("is_rollback", False),
                rolled_back_from=record.get("rolled_back_from"),
                content_hash=record.get("content_hash", ""),
                change_reason=record.get("change_reason", ""),
                changed_by=record.get("changed_by", ""),
            )
            
            versions.append(version)
            
            if version.is_active:
                active_version_id = version.version_id
            
            if version.is_rollback:
                rollback_count += 1
            
            if record.get("audit_id"):
                source_audit_ids.add(record["audit_id"])
            
            if i > 0:
                prev_version = version_records[i - 1]
                if version.is_rollback and version.rolled_back_from:
                    edges.append(PolicyVersionEdge(
                        from_version_id=version.rolled_back_from,
                        to_version_id=version.version_id,
                        edge_type="ROLLBACK_TO",
                    ))
                else:
                    edges.append(PolicyVersionEdge(
                        from_version_id=prev_version.get("version_id", f"v-{i-1}"),
                        to_version_id=version.version_id,
                        edge_type="SUPERSEDES",
                    ))
        
        policy_name = version_records[0].get("policy_name", policy_id) if version_records else policy_id
        
        metadata = create_metadata(
            view_type=ViewType.POLICY_VERSION_GRAPH,
            source_audit_ids=tuple(sorted(source_audit_ids)),
        )
        
        active_proof_data = {
            "policy_id": policy_id,
            "active_version_id": active_version_id,
            "timestamp": metadata.generated_at,
        }
        active_proof_hash = hashlib.sha256(
            json.dumps(active_proof_data, sort_keys=True).encode()
        ).hexdigest()
        
        return PolicyVersionGraphView(
            metadata=metadata,
            policy_id=policy_id,
            policy_name=policy_name,
            versions=tuple(versions),
            edges=tuple(edges),
            active_version_id=active_version_id,
            total_versions=len(versions),
            rollback_count=rollback_count,
            active_version_proof_hash=active_proof_hash,
        )


# =============================================================================
# DEADLOCK GRAPH BUILDER
# =============================================================================

class DeadlockGraphBuilder:
    """
    Builds deadlock proof visualizations.
    
    Shows cycles, constraint blocks, and fixed-point detection.
    """
    
    def __init__(self, audit_source: AuditSource):
        self._audit_source = audit_source
    
    def build(self, decision_id: str) -> DeadlockProofView:
        """Build deadlock proof visualization for a decision."""
        cycles: List[DeadlockCycle] = []
        constraint_blocks: List[ConstraintBlock] = []
        source_audit_ids: Set[str] = set()
        
        fixed_point_detected = False
        fixed_point_hash = ""
        iterations = 0
        
        for record in self._audit_source.get_deadlocks(decision_id):
            if record.get("audit_id"):
                source_audit_ids.add(record["audit_id"])
            
            if "cycle" in record:
                cycle_data = record["cycle"]
                cycle = DeadlockCycle(
                    cycle_id=cycle_data.get("cycle_id", f"cycle-{len(cycles)}"),
                    nodes=tuple(cycle_data.get("nodes", [])),
                    edges=tuple(cycle_data.get("edges", [])),
                    cycle_type=cycle_data.get("cycle_type", "CIRCULAR_WAIT"),
                    detected_at=cycle_data.get("detected_at", ""),
                    resolved=cycle_data.get("resolved", False),
                    resolution_method=cycle_data.get("resolution_method", ""),
                )
                cycles.append(cycle)
            
            if "constraint_block" in record:
                block_data = record["constraint_block"]
                block = ConstraintBlock(
                    constraint_id=block_data.get("constraint_id", f"block-{len(constraint_blocks)}"),
                    constraint_type=block_data.get("constraint_type", "UNKNOWN"),
                    description=block_data.get("description", ""),
                    blocking_entities=tuple(block_data.get("blocking_entities", [])),
                    blocked_by=tuple(block_data.get("blocked_by", [])),
                    is_resolvable=block_data.get("is_resolvable", True),
                )
                constraint_blocks.append(block)
            
            if record.get("fixed_point_detected"):
                fixed_point_detected = True
                fixed_point_hash = record.get("fixed_point_hash", "")
                iterations = record.get("iterations", 0)
        
        metadata = create_metadata(
            view_type=ViewType.DEADLOCK_PROOF,
            source_audit_ids=tuple(sorted(source_audit_ids)),
            decision_id=decision_id,
        )
        
        proof_data = {
            "decision_id": decision_id,
            "cycles": [c.cycle_id for c in cycles],
            "fixed_point_hash": fixed_point_hash,
            "timestamp": metadata.generated_at,
        }
        proof_hash = hashlib.sha256(
            json.dumps(proof_data, sort_keys=True).encode()
        ).hexdigest()
        
        return DeadlockProofView(
            metadata=metadata,
            decision_id=decision_id,
            cycles=tuple(cycles),
            constraint_blocks=tuple(constraint_blocks),
            fixed_point_detected=fixed_point_detected,
            fixed_point_hash=fixed_point_hash,
            iterations_to_fixed_point=iterations,
            proof_hash=proof_hash,
            proof_valid=True,
        )


# =============================================================================
# GRAPH RENDERERS
# =============================================================================

class GraphRenderer:
    """
    Renders graphs to various output formats.
    
    All renderers are pure functions: graph in → string out.
    """
    
    @staticmethod
    def to_dot(graph: ConflictGraphView) -> str:
        """Render conflict graph to GraphViz DOT format."""
        lines = ["digraph ConflictGraph {"]
        lines.append("  rankdir=LR;")
        lines.append("  node [shape=box];")
        lines.append("")
        
        for node in graph.nodes:
            style = ""
            if node.highlight:
                style = ', style=filled, fillcolor=yellow'
            elif node.state == "REDACTED":
                style = ', style=filled, fillcolor=gray'
            elif node.state == "RESOLVED":
                style = ', style=filled, fillcolor=green'
            
            lines.append(f'  "{node.node_id}" [label="{node.label}"{style}];')
        
        lines.append("")
        
        for edge in graph.edges:
            style = ""
            if edge.resolved:
                style = ' [style=dashed, color=green]'
            elif edge.edge_type == EdgeType.CONFLICTS_WITH:
                style = ' [color=red]'
            elif edge.edge_type == EdgeType.OVERRIDES:
                style = ' [color=blue, style=bold]'
            
            lines.append(f'  "{edge.source_node_id}" -> "{edge.target_node_id}"{style};')
        
        lines.append("}")
        return "\n".join(lines)
    
    @staticmethod
    def to_mermaid(graph: ConflictGraphView) -> str:
        """Render conflict graph to Mermaid diagram syntax."""
        lines = ["graph LR"]
        
        for node in graph.nodes:
            shape_start, shape_end = "[", "]"
            if node.node_type == NodeType.SIGNAL:
                shape_start, shape_end = "(", ")"
            elif node.node_type == NodeType.RULE:
                shape_start, shape_end = "[[", "]]"
            elif node.node_type == NodeType.AGENT:
                shape_start, shape_end = "((", "))"
            
            lines.append(f"    {node.node_id}{shape_start}{node.label}{shape_end}")
        
        for edge in graph.edges:
            arrow = "-->"
            if edge.edge_type == EdgeType.CONFLICTS_WITH:
                arrow = "-.->|conflicts|"
            elif edge.edge_type == EdgeType.OVERRIDES:
                arrow = "==>|overrides|"
            elif edge.edge_type == EdgeType.DEPENDS_ON:
                arrow = "-->|depends|"
            
            lines.append(f"    {edge.source_node_id} {arrow} {edge.target_node_id}")
        
        return "\n".join(lines)
    
    @staticmethod
    def to_ascii(graph: ConflictGraphView) -> str:
        """Render conflict graph to ASCII art."""
        lines = []
        lines.append("=" * 60)
        lines.append("CONFLICT GRAPH")
        lines.append("=" * 60)
        lines.append("")
        
        lines.append(f"Nodes: {len(graph.nodes)}")
        lines.append(f"Edges: {len(graph.edges)}")
        lines.append(f"Cyclic: {graph.is_cyclic}")
        lines.append(f"Components: {graph.connected_components}")
        lines.append("")
        
        lines.append("-" * 40)
        lines.append("NODES:")
        lines.append("-" * 40)
        for node in graph.nodes:
            marker = "●" if node.highlight else "○"
            state_marker = ""
            if node.state == "RESOLVED":
                state_marker = " ✓"
            elif node.state == "BLOCKED":
                state_marker = " ✗"
            elif node.state == "REDACTED":
                state_marker = " [REDACTED]"
            lines.append(f"  {marker} [{node.node_type.name}] {node.label}{state_marker}")
        
        lines.append("")
        lines.append("-" * 40)
        lines.append("EDGES:")
        lines.append("-" * 40)
        for edge in graph.edges:
            resolved_marker = " (resolved)" if edge.resolved else ""
            lines.append(f"  {edge.source_node_id} --[{edge.edge_type.name}]--> {edge.target_node_id}{resolved_marker}")
        
        lines.append("")
        lines.append("=" * 60)
        return "\n".join(lines)
    
    @staticmethod
    def render(
        graph: ConflictGraphView,
        format: RenderFormat,
    ) -> str:
        """Render graph to specified format."""
        if format == RenderFormat.DOT:
            return GraphRenderer.to_dot(graph)
        elif format == RenderFormat.MERMAID:
            return GraphRenderer.to_mermaid(graph)
        elif format == RenderFormat.ASCII:
            return GraphRenderer.to_ascii(graph)
        elif format == RenderFormat.JSON:
            return graph.to_json()
        elif format == RenderFormat.MARKDOWN:
            return GraphRenderer._to_markdown(graph)
        else:
            return graph.to_json()
    
    @staticmethod
    def _to_markdown(graph: ConflictGraphView) -> str:
        """Render graph to Markdown."""
        lines = []
        lines.append("# Conflict Graph")
        lines.append("")
        lines.append("## Summary")
        lines.append("")
        lines.append(f"- **Nodes**: {len(graph.nodes)}")
        lines.append(f"- **Edges**: {len(graph.edges)}")
        lines.append(f"- **Cyclic**: {graph.is_cyclic}")
        lines.append(f"- **Total Conflicts**: {graph.total_conflicts}")
        lines.append(f"- **Resolved**: {graph.resolved_conflicts}")
        lines.append(f"- **Unresolved**: {graph.unresolved_conflicts}")
        lines.append("")
        lines.append("## Nodes")
        lines.append("")
        lines.append("| ID | Type | Label | State |")
        lines.append("|-----|------|-------|-------|")
        for node in graph.nodes:
            lines.append(f"| {node.node_id} | {node.node_type.name} | {node.label} | {node.state} |")
        lines.append("")
        lines.append("## Edges")
        lines.append("")
        lines.append("| Source | Target | Type | Resolved |")
        lines.append("|--------|--------|------|----------|")
        for edge in graph.edges:
            lines.append(f"| {edge.source_node_id} | {edge.target_node_id} | {edge.edge_type.name} | {edge.resolved} |")
        
        return "\n".join(lines)


# =============================================================================
# MOCK AUDIT SOURCE (For Testing)
# =============================================================================

class MockAuditSource(AuditSource):
    """Mock audit source for testing."""
    
    def __init__(self):
        self._entities: List[Dict[str, Any]] = []
        self._conflicts: List[Dict[str, Any]] = []
        self._deadlocks: List[Dict[str, Any]] = []
        self._policy_versions: List[Dict[str, Any]] = []
        self._resolutions: List[Dict[str, Any]] = []
        self._escalations: List[Dict[str, Any]] = []
        self._suggestions: List[Dict[str, Any]] = []
        self._weights: Dict[str, Dict[str, Any]] = {}
    
    def add_entity(self, entity: Dict[str, Any]) -> None:
        self._entities.append(entity)
    
    def add_conflict(self, decision_id: str, conflict: Dict[str, Any]) -> None:
        """Add a conflict for a decision."""
        conflict["decision_id"] = decision_id
        self._conflicts.append(conflict)
    
    def add_deadlock(self, decision_id: str, deadlock: Dict[str, Any]) -> None:
        """Add a deadlock for a decision."""
        deadlock["decision_id"] = decision_id
        self._deadlocks.append(deadlock)
    
    def add_policy_version(self, policy_id: str, version: Dict[str, Any]) -> None:
        """Add a policy version."""
        version["policy_id"] = policy_id
        self._policy_versions.append(version)
    
    def add_resolution(self, decision_id: str, resolution: Dict[str, Any]) -> None:
        """Add a resolution for a decision."""
        resolution["decision_id"] = decision_id
        self._resolutions.append(resolution)
    
    def add_escalation(self, decision_id: str, escalation: Dict[str, Any]) -> None:
        """Add an escalation for a decision."""
        escalation["decision_id"] = decision_id
        self._escalations.append(escalation)
    
    def add_suggestion(self, decision_id: str, suggestion: Dict[str, Any]) -> None:
        """Add a learning suggestion for a decision."""
        suggestion["decision_id"] = decision_id
        self._suggestions.append(suggestion)
    
    def add_weight(self, decision_id: str, entity_id: str, weight_data: Any) -> None:
        """Add weight data for an entity."""
        if decision_id not in self._weights:
            self._weights[decision_id] = {}
        self._weights[decision_id][entity_id] = weight_data
    
    def get_conflicts(
        self,
        decision_id: Optional[str] = None,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
    ) -> Iterator[Dict[str, Any]]:
        for c in self._conflicts:
            if decision_id and c.get("decision_id") != decision_id:
                continue
            yield c
    
    def get_resolutions(
        self,
        decision_id: Optional[str] = None,
    ) -> Iterator[Dict[str, Any]]:
        for r in self._resolutions:
            if decision_id and r.get("decision_id") != decision_id:
                continue
            yield r
    
    def get_deadlocks(
        self,
        decision_id: Optional[str] = None,
    ) -> Iterator[Dict[str, Any]]:
        for d in self._deadlocks:
            if decision_id and d.get("decision_id") != decision_id:
                continue
            yield d
    
    def get_escalations(
        self,
        decision_id: Optional[str] = None,
    ) -> Iterator[Dict[str, Any]]:
        for e in self._escalations:
            if decision_id and e.get("decision_id") != decision_id:
                continue
            yield e
    
    def get_policy_versions(
        self,
        policy_id: Optional[str] = None,
    ) -> Iterator[Dict[str, Any]]:
        for v in self._policy_versions:
            if policy_id and v.get("policy_id") != policy_id:
                continue
            yield v
    
    def get_entities(
        self,
        decision_id: Optional[str] = None,
    ) -> Iterator[Dict[str, Any]]:
        for e in self._entities:
            if decision_id and e.get("decision_id") != decision_id:
                continue
            yield e
    
    def get_weights(
        self,
        decision_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get weights for a decision."""
        if decision_id:
            return self._weights.get(decision_id, {})
        # Return all weights flattened
        all_weights: Dict[str, Any] = {}
        for dec_weights in self._weights.values():
            all_weights.update(dec_weights)
        return all_weights
    
    def get_suggestions(
        self,
        decision_id: Optional[str] = None,
    ) -> Iterator[Dict[str, Any]]:
        """Get learning suggestions for a decision."""
        for s in self._suggestions:
            if decision_id and s.get("decision_id") != decision_id:
                continue
            yield s
    
    def get_policies(
        self,
        policy_id: Optional[str] = None,
    ) -> Iterator[Dict[str, Any]]:
        """Alias for get_policy_versions for API compatibility."""
        return self.get_policy_versions(policy_id)
