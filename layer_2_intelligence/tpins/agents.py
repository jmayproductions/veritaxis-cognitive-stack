"""
TPINS v1.0 — Agent Swarm
==========================
Seven specialised agents that build, score, detect, and fuse the global power network.

Pipeline order:
  1. EntityIngestAgent   → build nodes from raw records
  2. RelationshipAgent   → extract typed edges
  3. FlowAgent           → track capital / narrative / policy movements
  4. CentralityAgent     → compute GIS, update entity.influence_score
  5. AlignmentAgent      → detect hidden coordination (HAS)
  6. DependencyAgent     → flag single-point-of-failure nodes (DRI)
  7. GraphFusionAgent    → merge multiple graphs + optional UNPS integration
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from .algorithms import (
    AlgorithmResults,
    compute_dri,
    compute_gis,
    compute_has,
    run_all_algorithms,
)
from .graph import TPINSGraph
from .models import (
    EdgeDirection,
    EdgeType,
    Entity,
    Flow,
    FlowType,
    NodeType,
    Relationship,
)


def _make_id(prefix: str, name: str) -> str:
    """Stable, collision-resistant entity id."""
    slug = name.lower().replace(" ", "_").replace("-", "_")
    slug = "".join(c for c in slug if c.isalnum() or c == "_")[:40]
    return f"{prefix}_{slug}"


def _resolve_id(graph: TPINSGraph, name_or_id: str) -> Optional[str]:
    """Try direct id lookup first, then case-insensitive name search."""
    if name_or_id in graph._entities:
        return name_or_id
    lower = name_or_id.lower()
    for eid, e in graph._entities.items():
        if e.name.lower() == lower:
            return eid
    return None


# ---------------------------------------------------------------------------
# 1. EntityIngestAgent
# ---------------------------------------------------------------------------

class EntityIngestAgent:
    """
    Builds Entity nodes from raw data records and upserts them into a TPINSGraph.

    Input record format:
    {
        "name":            str (required),
        "type":            str NodeType value (required),
        "id":              str (optional — auto-generated from type+name if absent),
        "country":         str (optional),
        "attributes":      dict (optional),
        "influence_score": float (optional),
        "metadata":        dict (optional),
    }
    """

    REQUIRED = {"name", "type"}

    def __init__(self, graph: Optional[TPINSGraph] = None) -> None:
        self.graph = graph or TPINSGraph()
        self.ingested: int = 0
        self.errors:   List[str] = []

    def ingest(self, records: List[Dict[str, Any]]) -> int:
        """Ingest entity records. Returns count successfully added."""
        added = 0
        for rec in records:
            missing = self.REQUIRED - rec.keys()
            if missing:
                self.errors.append(f"Missing {missing} in record for '{rec.get('name', '?')}'")
                continue
            try:
                node_type = NodeType(rec["type"])
            except ValueError:
                self.errors.append(f"Unknown NodeType '{rec['type']}' for '{rec['name']}'")
                continue

            entity_id = rec.get("id") or _make_id(node_type.value[:3], rec["name"])
            entity = Entity(
                id=entity_id,
                name=rec["name"],
                type=node_type,
                country=rec.get("country", ""),
                attributes=rec.get("attributes", {}),
                influence_score=float(rec.get("influence_score", 0.0)),
                metadata=rec.get("metadata", {}),
            )
            try:
                self.graph.upsert_entity(entity)
                added += 1
            except Exception as exc:
                self.errors.append(f"Failed to add '{entity.name}': {exc}")

        self.ingested += added
        return added


# ---------------------------------------------------------------------------
# 2. RelationshipAgent
# ---------------------------------------------------------------------------

class RelationshipAgent:
    """
    Extracts Relationship edges from structured data (SEC filings, news, datasets).

    Input record format:
    {
        "source":         str (entity name or id),
        "target":         str (entity name or id),
        "type":           str EdgeType value,
        "strength":       float 0-100 (optional, default 50),
        "evidence_score": float 0-1  (optional, default 0.5),
        "direction":      str EdgeDirection value (optional, default "A_to_B"),
        "metadata":       dict (optional),
    }
    """

    def __init__(self, graph: TPINSGraph) -> None:
        self.graph = graph
        self.extracted: int = 0
        self.errors:    List[str] = []

    def extract(self, records: List[Dict[str, Any]]) -> int:
        """Process relationship records. Returns count added."""
        added = 0
        for rec in records:
            src_id = _resolve_id(self.graph, rec.get("source", ""))
            tgt_id = _resolve_id(self.graph, rec.get("target", ""))
            if not src_id:
                self.errors.append(f"Source not found: '{rec.get('source')}'")
                continue
            if not tgt_id:
                self.errors.append(f"Target not found: '{rec.get('target')}'")
                continue
            try:
                edge_type = EdgeType(rec["type"])
            except (KeyError, ValueError):
                self.errors.append(f"Unknown EdgeType '{rec.get('type')}'")
                continue

            try:
                direction = EdgeDirection(rec.get("direction", "A_to_B"))
            except ValueError:
                direction = EdgeDirection.UNIDIRECTIONAL

            rel = Relationship(
                source_id=src_id,
                target_id=tgt_id,
                type=edge_type,
                strength=float(rec.get("strength", 50.0)),
                direction=direction,
                evidence_score=float(rec.get("evidence_score", 0.5)),
                metadata=rec.get("metadata", {}),
            )
            try:
                self.graph.add_relationship(rel)
                added += 1
            except Exception as exc:
                self.errors.append(str(exc))

        self.extracted += added
        return added


# ---------------------------------------------------------------------------
# 3. FlowAgent
# ---------------------------------------------------------------------------

class FlowAgent:
    """
    Tracks capital, narrative, policy, supply-chain, and intelligence flows.

    Input record format:
    {
        "source":    str (entity name or id),
        "target":    str (entity name or id),
        "flow_type": str FlowType value,
        "magnitude": float,
        "velocity":  float,
        "metadata":  dict (optional),
    }
    """

    def __init__(self, graph: TPINSGraph) -> None:
        self.graph = graph
        self.tracked: int = 0
        self.errors:  List[str] = []

    def track(self, records: List[Dict[str, Any]]) -> int:
        """Process flow records. Returns count added."""
        added = 0
        for rec in records:
            src_id = _resolve_id(self.graph, rec.get("source", ""))
            tgt_id = _resolve_id(self.graph, rec.get("target", ""))
            if not src_id or not tgt_id:
                self.errors.append(
                    f"Entity not found: '{rec.get('source')}' → '{rec.get('target')}'"
                )
                continue
            try:
                flow_type = FlowType(rec["flow_type"])
            except (KeyError, ValueError):
                self.errors.append(f"Unknown FlowType '{rec.get('flow_type')}'")
                continue

            flow = Flow(
                source_id=src_id,
                target_id=tgt_id,
                flow_type=flow_type,
                magnitude=float(rec.get("magnitude", 0.0)),
                velocity=float(rec.get("velocity", 0.0)),
                metadata=rec.get("metadata", {}),
            )
            try:
                self.graph.add_flow(flow)
                added += 1
            except Exception as exc:
                self.errors.append(str(exc))

        self.tracked += added
        return added


# ---------------------------------------------------------------------------
# 4. CentralityAgent
# ---------------------------------------------------------------------------

class CentralityAgent:
    """
    Computes GIS (Global Influence Score) via weighted PageRank.
    Updates entity.influence_score in the graph when update_entities=True.
    """

    def __init__(self, graph: TPINSGraph) -> None:
        self.graph = graph
        self.last_scores: Dict[str, float] = {}

    def run(
        self,
        iterations: int = 50,
        damping: float = 0.85,
        update_entities: bool = True,
    ) -> Dict[str, float]:
        """Compute and optionally persist GIS scores. Returns Dict[entity_id, score]."""
        self.last_scores = compute_gis(
            self.graph, iterations=iterations, damping=damping
        )
        if update_entities:
            for eid, score in self.last_scores.items():
                entity = self.graph._entities.get(eid)
                if entity is not None:
                    entity.influence_score = score
        return self.last_scores

    def top_n(self, n: int = 10) -> List[Tuple[str, float]]:
        """Return top-N entities by GIS. Runs centrality if not yet computed."""
        if not self.last_scores:
            self.run()
        return sorted(self.last_scores.items(), key=lambda x: x[1], reverse=True)[:n]


# ---------------------------------------------------------------------------
# 5. AlignmentAgent
# ---------------------------------------------------------------------------

class AlignmentAgent:
    """
    Detects hidden coordination between entity pairs via HAS
    (Hidden Alignment Score).
    """

    def __init__(self, graph: TPINSGraph) -> None:
        self.graph = graph
        self.last_results: Dict[Tuple[str, str], float] = {}

    def run(
        self,
        threshold: float = 40.0,
        max_pairs: int = 1000,
    ) -> Dict[Tuple[str, str], float]:
        """
        Compute HAS for all entity pairs with shared neighbors.
        Returns only pairs scoring >= threshold.
        """
        all_has = compute_has(self.graph, max_pairs=max_pairs)
        self.last_results = {
            pair: score for pair, score in all_has.items() if score >= threshold
        }
        return self.last_results

    def top_aligned_pairs(self, n: int = 10) -> List[Tuple[Tuple[str, str], float]]:
        """Return top-N covertly aligned pairs."""
        if not self.last_results:
            self.run()
        return sorted(self.last_results.items(), key=lambda x: x[1], reverse=True)[:n]

    def format_report(self) -> str:
        pairs = self.top_aligned_pairs(20)
        if not pairs:
            return "No hidden alignment detected above threshold."
        lines = ["Hidden Alignment Report", "=" * 44]
        for (a, b), score in pairs:
            na = (self.graph.get_entity(a) or type("", (), {"name": a})()).name
            nb = (self.graph.get_entity(b) or type("", (), {"name": b})()).name
            lines.append(f"  [{score:5.1f}]  {na}  <-->  {nb}")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# 6. DependencyAgent
# ---------------------------------------------------------------------------

class DependencyAgent:
    """
    Computes DRI (Dependency Risk Index) per entity.
    Highlights single-point-of-failure nodes that others critically depend upon.
    """

    def __init__(self, graph: TPINSGraph) -> None:
        self.graph = graph
        self.last_dri: Dict[str, float] = {}

    def run(self) -> Dict[str, float]:
        """Compute DRI for all entities."""
        self.last_dri = compute_dri(self.graph)
        return self.last_dri

    def high_risk_entities(self, threshold: float = 50.0) -> List[Tuple[str, float]]:
        """Return entities with DRI >= threshold, sorted descending."""
        if not self.last_dri:
            self.run()
        return sorted(
            [(eid, s) for eid, s in self.last_dri.items() if s >= threshold],
            key=lambda x: x[1], reverse=True,
        )

    def format_report(self) -> str:
        high_risk = self.high_risk_entities()
        if not high_risk:
            return "No high-risk dependency nodes detected."
        lines = ["Dependency Risk Report", "=" * 44]
        for eid, score in high_risk[:20]:
            entity = self.graph.get_entity(eid)
            name = entity.name if entity else eid
            lines.append(f"  [DRI {score:5.1f}]  {name}")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# 7. GraphFusionAgent
# ---------------------------------------------------------------------------

class GraphFusionAgent:
    """
    Merges multiple TPINSGraph instances into one unified global power network.
    Optionally integrates UNPS NationProfile objects as SOVEREIGN nodes.
    """

    def __init__(self) -> None:
        self.fused_graph:       TPINSGraph               = TPINSGraph()
        self.graphs_merged:     int                      = 0
        self.algorithm_results: Optional[AlgorithmResults] = None

    def merge(self, *graphs: TPINSGraph, overwrite_entities: bool = False) -> TPINSGraph:
        """Merge all provided graphs into the internal fused graph."""
        for g in graphs:
            self.fused_graph.merge(g, overwrite_entities=overwrite_entities)
            self.graphs_merged += 1
        return self.fused_graph

    def integrate_unps(self, profiles: list) -> int:
        """
        Ingest a list of UNPS NationProfile objects as SOVEREIGN nodes.

        Reads: profile.nation_name, profile.master_metrics, profile.identity.iso_alpha2
        Returns count of sovereign nodes added/updated.
        """
        added = 0
        for profile in profiles:
            nation_name = getattr(profile, "nation_name", "")
            if not nation_name:
                continue

            entity_id = _make_id("sov", nation_name)
            mm         = getattr(profile, "master_metrics", None)
            identity   = getattr(profile, "identity", None)

            attributes = {
                "stability_score":  getattr(mm, "stability_score",  0.0) if mm else 0.0,
                "power_score":      getattr(mm, "power_score",      0.0) if mm else 0.0,
                "influence_score":  getattr(mm, "influence_score",  0.0) if mm else 0.0,
                "risk_score":       getattr(mm, "risk_score",       0.0) if mm else 0.0,
                "fracture_score":   getattr(mm, "fracture_score",   0.0) if mm else 0.0,
                "trajectory_score": getattr(mm, "trajectory_score", 0.0) if mm else 0.0,
                "composite":        getattr(mm, "composite",        0.0) if mm else 0.0,
            }

            entity = Entity(
                id=entity_id,
                name=nation_name.title(),
                type=NodeType.SOVEREIGN,
                country=nation_name,
                attributes=attributes,
                influence_score=attributes["influence_score"],
                metadata={
                    "iso2":   getattr(identity, "iso_alpha2", "") if identity else "",
                    "source": "unps",
                },
            )
            self.fused_graph.upsert_entity(entity)
            added += 1

        return added

    def run_algorithms(
        self,
        has_max_pairs: int = 500,
        update_entity_scores: bool = True,
    ) -> AlgorithmResults:
        """Run all 5 TPINS algorithms on the fused graph."""
        self.algorithm_results = run_all_algorithms(
            self.fused_graph,
            update_entity_scores=update_entity_scores,
            has_max_pairs=has_max_pairs,
        )
        return self.algorithm_results

    def summary(self) -> str:
        s = self.fused_graph.stats()
        ar = self.algorithm_results

        lines = [
            "",
            "=" * 62,
            "  TPINS v1.0 — Fused Global Power & Influence Network",
            "=" * 62,
            f"  Entities:          {s['entities']}",
            f"  Relationships:     {s['relationships']}",
            f"  Flows:             {s['flows']}",
            f"  Components:        {s['connected_components']}",
            f"  Largest cluster:   {s['largest_component_size']}",
            f"  Graphs merged:     {self.graphs_merged}",
            "",
            "  ENTITY TYPE BREAKDOWN",
        ]
        for t, count in sorted(s.get("entity_type_breakdown", {}).items()):
            lines.append(f"    {t:<30} {count}")
        lines.append("")
        lines.append("  RELATIONSHIP TYPE BREAKDOWN")
        for t, count in sorted(s.get("relationship_type_breakdown", {}).items()):
            lines.append(f"    {t:<30} {count}")

        if ar:
            lines += ["", "  TOP 5 ENTITIES BY GLOBAL INFLUENCE (GIS)"]
            for eid, score in ar.top_influence(5):
                entity = self.fused_graph.get_entity(eid)
                name = entity.name if entity else eid
                lines.append(f"    [{score:5.1f}]  {name}")

            lines += ["", "  TOP 5 DEPENDENCY RISK NODES (DRI)"]
            for eid, score in ar.top_dependency_risk(5):
                entity = self.fused_graph.get_entity(eid)
                name = entity.name if entity else eid
                lines.append(f"    [{score:5.1f}]  {name}")

            if ar.has:
                lines += ["", "  TOP 5 HIDDEN ALIGNMENT PAIRS (HAS)"]
                for (a, b), score in ar.top_aligned_pairs(5):
                    ea = self.fused_graph.get_entity(a)
                    eb = self.fused_graph.get_entity(b)
                    na = ea.name if ea else a
                    nb = eb.name if eb else b
                    lines.append(f"    [{score:5.1f}]  {na}  <-->  {nb}")

        lines.append("=" * 62)
        return "\n".join(lines)
