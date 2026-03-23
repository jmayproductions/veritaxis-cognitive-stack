"""
UNPS Nation Graph
=================
Graph model for the interconnected intelligence sandbox.

Every entity — country, leader, corporation, narrative, event, region —
becomes a typed ``GraphNode``.  Every relationship becomes a typed
``GraphEdge`` carrying intelligence metadata: strength, dependency type,
conflict probability.

Design:
  • Nodes: lightweight (id, type, label, attributes dict).
  • Edges: directed, typed, carrying 0-1 relationship_strength and
    conflict_probability.
  • NationGraph: in-memory directed multigraph with O(1) node lookup,
    dual adjacency lists for fast out/in neighbour queries.
  • Serialisation: to_dict() / from_dict() for persistence and wire transfer.
  • Visualisation: to_mermaid() generates Mermaid flowchart markup.

Usage::

    from layer_2_intelligence.geo_pol.unps.graph import (
        NationGraph, NodeType, EdgeType, build_nation_graph
    )

    g = NationGraph()
    us = g.add_node("United States", NodeType.COUNTRY,
                    node_id="country_united_states")
    nato = g.add_node("NATO", NodeType.ORGANIZATION,
                      node_id="org_nato")
    g.add_edge(us.node_id, nato.node_id, EdgeType.ALLIED_WITH,
               relationship_strength=0.95, dependency_type="military")

    print(g.node_count, g.edge_count)
    print(g.to_mermaid())
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class NodeType(str, Enum):
    """Entity types that can exist as graph nodes."""
    COUNTRY      = "country"
    LEADER       = "leader"
    CORPORATION  = "corporation"
    NARRATIVE    = "narrative"
    EVENT        = "event"
    REGION       = "region"
    ORGANIZATION = "organization"   # IGOs, NGOs, alliances, parties
    IDEOLOGY     = "ideology"


class EdgeType(str, Enum):
    """Typed relationships between graph nodes."""

    # Governance / control
    GOVERNS          = "governs"           # country/leader → territory/office
    HOSTS            = "hosts"             # country → corporation / organization
    CONTROLS         = "controls"          # leader/corp → other entity

    # Narrative
    PROPAGATES       = "propagates"        # country/org → narrative
    COUNTERS         = "counters"          # entity opposes a narrative

    # Historical causality
    PARTICIPATED_IN  = "participated_in"   # country → event
    CAUSED           = "caused"            # event → event

    # Geopolitical
    ALLIED_WITH      = "allied_with"       # country ↔ country (formal alliance)
    RIVALS           = "rivals"            # country ↔ country (strategic rivalry)
    TRADES_WITH      = "trades_with"       # country ↔ country / corporation
    PROXY_OF         = "proxy_of"          # actor → principal (sponsor relationship)
    SANCTIONS        = "sanctions"         # country / org → target
    DEPENDENT_ON     = "dependent_on"      # country → resource/country (supply dependency)
    INFLUENCES       = "influences"        # actor → target (soft power / leverage)

    # Personal
    LEADS            = "leads"             # leader → country / organization
    SERVES           = "serves"            # leader → entity they serve


# ---------------------------------------------------------------------------
# Node and Edge dataclasses
# ---------------------------------------------------------------------------

@dataclass
class GraphNode:
    """A single entity in the nation intelligence graph."""

    node_id: str
    node_type: NodeType
    label: str
    attributes: Dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "node_id":    self.node_id,
            "node_type":  self.node_type.value,
            "label":      self.label,
            "attributes": self.attributes,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "GraphNode":
        return cls(
            node_id    = d["node_id"],
            node_type  = NodeType(d["node_type"]),
            label      = d["label"],
            attributes = d.get("attributes", {}),
            created_at = d.get("created_at", ""),
        )


@dataclass
class GraphEdge:
    """A typed, weighted directed relationship between two graph nodes."""

    edge_id: str
    source_id: str
    target_id: str
    edge_type: EdgeType

    relationship_strength: float = 0.5
    """0-1: intensity / depth of the relationship."""

    dependency_type: str = ""
    """Domain of dependency: 'military' / 'economic' / 'narrative' / 'energy' / etc."""

    conflict_probability: float = 0.0
    """0-1: probability this relationship degrades into overt conflict."""

    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "edge_id":               self.edge_id,
            "source_id":             self.source_id,
            "target_id":             self.target_id,
            "edge_type":             self.edge_type.value,
            "relationship_strength": self.relationship_strength,
            "dependency_type":       self.dependency_type,
            "conflict_probability":  self.conflict_probability,
            "metadata":              self.metadata,
            "timestamp":             self.timestamp,
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "GraphEdge":
        return cls(
            edge_id               = d["edge_id"],
            source_id             = d["source_id"],
            target_id             = d["target_id"],
            edge_type             = EdgeType(d["edge_type"]),
            relationship_strength = d.get("relationship_strength", 0.5),
            dependency_type       = d.get("dependency_type", ""),
            conflict_probability  = d.get("conflict_probability", 0.0),
            metadata              = d.get("metadata", {}),
            timestamp             = d.get("timestamp", ""),
        )


# ---------------------------------------------------------------------------
# NationGraph — in-memory directed multigraph
# ---------------------------------------------------------------------------

class NationGraph:
    """
    In-memory directed multigraph for geopolitical entity relationships.

    All nodes and edges are stored in flat dicts for O(1) lookup.
    Dual adjacency lists (out and in) support fast neighbour queries.

    Thread safety: NOT thread-safe.  Use external locking if shared across threads.
    """

    def __init__(self) -> None:
        self._nodes: Dict[str, GraphNode] = {}
        self._edges: Dict[str, GraphEdge] = {}
        self._adj:  Dict[str, List[str]] = {}   # source_id → [edge_id, ...]
        self._radj: Dict[str, List[str]] = {}   # target_id → [edge_id, ...]

    # ------------------------------------------------------------------
    # Mutation
    # ------------------------------------------------------------------

    def add_node(
        self,
        label: str,
        node_type: NodeType,
        node_id: Optional[str] = None,
        **attributes: Any,
    ) -> GraphNode:
        """Add a node or return existing node if node_id already registered."""
        nid = node_id or f"{node_type.value}_{uuid.uuid4().hex[:8]}"
        if nid in self._nodes:
            return self._nodes[nid]
        node = GraphNode(
            node_id    = nid,
            node_type  = node_type,
            label      = label,
            attributes = dict(attributes),
        )
        self._nodes[nid] = node
        return node

    def upsert_node(
        self,
        label: str,
        node_type: NodeType,
        node_id: Optional[str] = None,
        **attributes: Any,
    ) -> GraphNode:
        """Add node or update label/attributes if already exists."""
        nid = node_id or f"{node_type.value}_{uuid.uuid4().hex[:8]}"
        if nid in self._nodes:
            node = self._nodes[nid]
            node.label = label
            node.attributes.update(attributes)
            return node
        return self.add_node(label, node_type, node_id=nid, **attributes)

    def add_edge(
        self,
        source_id: str,
        target_id: str,
        edge_type: EdgeType,
        *,
        relationship_strength: float = 0.5,
        dependency_type: str = "",
        conflict_probability: float = 0.0,
        edge_id: Optional[str] = None,
        **metadata: Any,
    ) -> GraphEdge:
        """Add a directed edge.  Creates auto-generated edge_id if not supplied."""
        eid = edge_id or f"edge_{uuid.uuid4().hex[:8]}"
        edge = GraphEdge(
            edge_id               = eid,
            source_id             = source_id,
            target_id             = target_id,
            edge_type             = edge_type,
            relationship_strength = relationship_strength,
            dependency_type       = dependency_type,
            conflict_probability  = conflict_probability,
            metadata              = dict(metadata),
        )
        self._edges[eid] = edge
        self._adj.setdefault(source_id, []).append(eid)
        self._radj.setdefault(target_id, []).append(eid)
        return edge

    def remove_node(self, node_id: str) -> bool:
        """Remove a node and all its incident edges. Returns True if removed."""
        if node_id not in self._nodes:
            return False
        del self._nodes[node_id]
        # Remove all outgoing edges
        for eid in list(self._adj.get(node_id, [])):
            edge = self._edges.pop(eid, None)
            if edge:
                self._radj.get(edge.target_id, []).remove(eid)
        self._adj.pop(node_id, None)
        # Remove all incoming edges
        for eid in list(self._radj.get(node_id, [])):
            edge = self._edges.pop(eid, None)
            if edge:
                self._adj.get(edge.source_id, []).remove(eid)
        self._radj.pop(node_id, None)
        return True

    # ------------------------------------------------------------------
    # Query
    # ------------------------------------------------------------------

    def get_node(self, node_id: str) -> Optional[GraphNode]:
        return self._nodes.get(node_id)

    def get_edge(self, edge_id: str) -> Optional[GraphEdge]:
        return self._edges.get(edge_id)

    def get_neighbors(
        self,
        node_id: str,
        direction: str = "out",
    ) -> List[GraphNode]:
        """
        Return neighbor nodes.

        direction: 'out' (successors), 'in' (predecessors), 'both'.
        """
        seen_eids: List[str] = []
        if direction in ("out", "both"):
            seen_eids += self._adj.get(node_id, [])
        if direction in ("in", "both"):
            seen_eids += self._radj.get(node_id, [])

        neighbors: Dict[str, GraphNode] = {}
        for eid in seen_eids:
            e = self._edges.get(eid)
            if e is None:
                continue
            nid = e.target_id if eid in self._adj.get(node_id, []) else e.source_id
            if nid != node_id and nid in self._nodes:
                neighbors[nid] = self._nodes[nid]
        return list(neighbors.values())

    def edges_from(self, node_id: str) -> List[GraphEdge]:
        """All edges originating from node_id."""
        return [self._edges[eid] for eid in self._adj.get(node_id, [])
                if eid in self._edges]

    def edges_to(self, node_id: str) -> List[GraphEdge]:
        """All edges pointing to node_id."""
        return [self._edges[eid] for eid in self._radj.get(node_id, [])
                if eid in self._edges]

    def edges_of_type(self, edge_type: EdgeType) -> List[GraphEdge]:
        """All edges of a specific type."""
        return [e for e in self._edges.values() if e.edge_type == edge_type]

    def find_nodes_by_type(self, node_type: NodeType) -> List[GraphNode]:
        return [n for n in self._nodes.values() if n.node_type == node_type]

    def path_exists(self, source_id: str, target_id: str, max_depth: int = 5) -> bool:
        """BFS reachability check (directed, following outgoing edges)."""
        visited = set()
        queue = [source_id]
        for _ in range(max_depth):
            next_queue = []
            for nid in queue:
                if nid == target_id:
                    return True
                if nid in visited:
                    continue
                visited.add(nid)
                for eid in self._adj.get(nid, []):
                    e = self._edges.get(eid)
                    if e and e.target_id not in visited:
                        next_queue.append(e.target_id)
            queue = next_queue
            if not queue:
                break
        return False

    @property
    def node_count(self) -> int:
        return len(self._nodes)

    @property
    def edge_count(self) -> int:
        return len(self._edges)

    def stats(self) -> Dict[str, int]:
        type_counts: Dict[str, int] = {}
        for n in self._nodes.values():
            type_counts[n.node_type.value] = type_counts.get(n.node_type.value, 0) + 1
        edge_counts: Dict[str, int] = {}
        for e in self._edges.values():
            edge_counts[e.edge_type.value] = edge_counts.get(e.edge_type.value, 0) + 1
        return {
            "nodes_total": self.node_count,
            "edges_total": self.edge_count,
            **{f"nodes_{k}": v for k, v in type_counts.items()},
            **{f"edges_{k}": v for k, v in edge_counts.items()},
        }

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_dict(self) -> Dict[str, Any]:
        return {
            "nodes": [n.to_dict() for n in self._nodes.values()],
            "edges": [e.to_dict() for e in self._edges.values()],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "NationGraph":
        g = cls()
        for nd in data.get("nodes", []):
            node = GraphNode.from_dict(nd)
            g._nodes[node.node_id] = node
        for ed in data.get("edges", []):
            edge = GraphEdge.from_dict(ed)
            g._edges[edge.edge_id] = edge
            g._adj.setdefault(edge.source_id, []).append(edge.edge_id)
            g._radj.setdefault(edge.target_id, []).append(edge.edge_id)
        return g

    def to_mermaid(self, max_edges: int = 40) -> str:
        """
        Generate Mermaid flowchart markup for visual inspection.
        Truncates to first max_edges edges for readability.
        """
        lines = ["graph LR"]
        # Safe node labels: replace spaces and special chars
        def safe(label: str) -> str:
            return label.replace(" ", "_").replace("-", "_").replace(".", "_")

        node_labels = {
            nid: f'{safe(n.label)}["{n.label} ({n.node_type.value})"]'
            for nid, n in self._nodes.items()
        }
        for eid, edge in list(self._edges.items())[:max_edges]:
            src = node_labels.get(edge.source_id, edge.source_id)
            tgt = node_labels.get(edge.target_id, edge.target_id)
            lines.append(f"    {src} -->|{edge.edge_type.value}| {tgt}")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Auto-seeding helper
# ---------------------------------------------------------------------------

def build_nation_graph(
    nation_name: str,
    fr: Any,   # ForeignRelationsLayer — duck-typed to avoid circular import
    nation_node_id: Optional[str] = None,
) -> NationGraph:
    """
    Seed a NationGraph from a ForeignRelationsLayer.

    Creates:
      • A central COUNTRY node for ``nation_name``
      • COUNTRY ally nodes linked with ALLIED_WITH edges
      • COUNTRY adversary nodes linked with RIVALS edges
      • COUNTRY trade-partner nodes linked with TRADES_WITH edges
      • COUNTRY sanction-target nodes linked with SANCTIONS edges
    """
    g = NationGraph()
    nid = nation_node_id or f"country_{nation_name.lower().replace(' ', '_')}"
    g.add_node(nation_name, NodeType.COUNTRY, node_id=nid)

    for ally in getattr(fr, "alliances", []):
        ally_id = f"country_{ally.lower().replace(' ', '_')}"
        g.add_node(ally, NodeType.COUNTRY, node_id=ally_id)
        g.add_edge(
            nid, ally_id, EdgeType.ALLIED_WITH,
            relationship_strength=0.75,
            dependency_type="military",
        )

    for adv in getattr(fr, "adversaries", []):
        adv_id = f"country_{adv.lower().replace(' ', '_')}"
        g.add_node(adv, NodeType.COUNTRY, node_id=adv_id)
        g.add_edge(
            nid, adv_id, EdgeType.RIVALS,
            relationship_strength=0.8,
            conflict_probability=0.3,
        )

    for partner, share in getattr(fr, "bilateral_trade_dependencies", {}).items():
        pid = f"country_{partner.lower().replace(' ', '_')}"
        g.add_node(partner, NodeType.COUNTRY, node_id=pid)
        g.add_edge(
            nid, pid, EdgeType.TRADES_WITH,
            relationship_strength=float(share),
            dependency_type="economic",
        )

    for sanctioned in getattr(fr, "sanctions_imposing_on", []):
        sid = f"country_{sanctioned.lower().replace(' ', '_')}"
        g.add_node(sanctioned, NodeType.COUNTRY, node_id=sid)
        g.add_edge(
            nid, sid, EdgeType.SANCTIONS,
            relationship_strength=0.65,
            dependency_type="economic",
        )

    return g
