"""
TPINS v1.0 — Core Algorithms
==============================
Five scoring algorithms that quantify power distribution across the graph:

  GIS — Global Influence Score       (PageRank-style centrality, 0-100)
  PDS — Power Density Score          (cluster concentration, 0-100)
  DRI — Dependency Risk Index        (single-point-of-failure exposure, 0-100)
  HAS — Hidden Alignment Score       (covert coordination detection, 0-100)
  IFV — Influence Flow Velocity      (how fast influence moves, 0-100)

All functions are pure (no side-effects on the graph) unless
update_entity_scores=True is passed to run_all_algorithms().
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Set, Tuple

from .models import EdgeDirection, EdgeType
from .graph import TPINSGraph


def _clamp(v: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, float(v)))


# ---------------------------------------------------------------------------
# GIS — Global Influence Score
# ---------------------------------------------------------------------------

def compute_gis(
    graph: TPINSGraph,
    iterations: int = 50,
    damping: float = 0.85,
    weight_by_strength: bool = True,
) -> Dict[str, float]:
    """
    PageRank-style Global Influence Score.

    GIS = (Direct Connections + Indirect Reach + Flow Magnitude + Network Centrality) / 4

    Implementation:
      - Iterative power-method PageRank with damping d=0.85
      - Edge weight = strength * evidence_score  (when weight_by_strength=True)
      - After convergence, scores are normalised to [0, 100]

    Returns:
        Dict[entity_id, GIS score 0-100]
    """
    entity_ids = list(graph._entities.keys())
    n = len(entity_ids)
    if n == 0:
        return {}

    scores: Dict[str, float] = {eid: 1.0 / n for eid in entity_ids}

    # Pre-compute weighted out-degree per entity
    out_weight: Dict[str, float] = {}
    for eid in entity_ids:
        rels = graph.get_relationships(eid, direction="out")
        if weight_by_strength:
            total = sum(r.strength * r.evidence_score for r in rels) or 1e-9
        else:
            total = float(len(rels)) or 1e-9
        out_weight[eid] = total

    for _ in range(iterations):
        new_scores: Dict[str, float] = {eid: (1.0 - damping) / n for eid in entity_ids}
        for eid in entity_ids:
            rels = graph.get_relationships(eid, direction="in")
            for rel in rels:
                src = rel.source_id
                # Resolve direction for bidirectional edges
                if rel.direction == EdgeDirection.BIDIRECTIONAL and rel.target_id == eid:
                    src = rel.source_id
                elif rel.direction == EdgeDirection.BIDIRECTIONAL and rel.source_id == eid:
                    src = rel.target_id

                if weight_by_strength:
                    edge_w = (rel.strength * rel.evidence_score) / out_weight.get(src, 1.0)
                else:
                    edge_w = 1.0 / out_weight.get(src, 1.0)

                new_scores[eid] += damping * scores.get(src, 0.0) * edge_w
        scores = new_scores

    # Incorporate flow magnitude as a direct influence boost
    #   Each entity's GIS is bumped proportionally to total outgoing flow magnitude
    max_magnitude = max(
        (abs(f.magnitude) for f in graph._flows.values()), default=1.0
    ) or 1.0
    for eid in entity_ids:
        flows = graph.get_flows(eid, direction="out")
        if flows:
            flow_boost = sum(abs(f.magnitude) for f in flows) / max_magnitude
            scores[eid] += flow_boost * (1.0 - damping) / n

    # Normalise to 0-100
    max_score = max(scores.values()) or 1e-9
    return {eid: _clamp(v / max_score * 100.0) for eid, v in scores.items()}


# ---------------------------------------------------------------------------
# PDS — Power Density Score
# ---------------------------------------------------------------------------

def compute_pds(
    graph: TPINSGraph,
    gis_scores: Optional[Dict[str, float]] = None,
) -> Dict[int, dict]:
    """
    Power Density Score per weakly-connected component.

    PDS = sum(NodeInfluence in cluster) / ClusterSize

    Returns:
        Dict[component_index, {
            "entities":          List[entity_id],
            "pds":               float (0-100),
            "total_influence":   float,
            "size":              int,
            "dominant_entity_id": str,
        }]
    """
    if gis_scores is None:
        gis_scores = compute_gis(graph)

    components = graph.connected_components()
    result: Dict[int, dict] = {}

    for idx, component in enumerate(components):
        entity_ids = list(component)
        influences = [gis_scores.get(eid, 0.0) for eid in entity_ids]
        total = sum(influences)
        size = max(len(entity_ids), 1)
        pds_raw = total / size
        dominant = (
            entity_ids[influences.index(max(influences))]
            if influences else ""
        )
        result[idx] = {
            "entities":           entity_ids,
            "pds":                _clamp(pds_raw),
            "total_influence":    round(total, 4),
            "size":               size,
            "dominant_entity_id": dominant,
        }

    return result


# ---------------------------------------------------------------------------
# DRI — Dependency Risk Index
# ---------------------------------------------------------------------------

def compute_dri(graph: TPINSGraph) -> Dict[str, float]:
    """
    Dependency Risk Index per entity.

    DRI = (CriticalDependencies * LackOfAlternatives) / Diversification

      CriticalDependencies  — sum of incoming DEPENDENT_ON edge strengths, normalised
      LackOfAlternatives    — inverse of unique dependent sources
      Diversification       — variety of outgoing relationship types (0-1)

    High DRI marks entities that many others depend on AND that have few alternatives —
    i.e. single points of failure in the global network.

    Returns:
        Dict[entity_id, DRI score 0-100]
    """
    result: Dict[str, float] = {}

    for eid in graph._entities:
        dep_rels = graph.get_relationships(eid, direction="in", rel_types=[EdgeType.DEPENDENT_ON])
        out_rels  = graph.get_relationships(eid, direction="out")

        critical_dependency_score = sum(r.strength for r in dep_rels) / 100.0
        n_dependents = max(len(dep_rels), 1)

        # Diversification: unique outgoing edge types vs max possible (8 types)
        out_types = {
            r.type.value if hasattr(r.type, "value") else str(r.type)
            for r in out_rels
        }
        diversification = len(out_types) / 8.0   # 8 EdgeType values

        lack_of_alt = 1.0 - min(1.0, n_dependents / max(n_dependents, 5))
        dri_raw = critical_dependency_score * (1.0 - diversification) * (1.0 + lack_of_alt)
        result[eid] = _clamp(dri_raw * 100.0)

    return result


# ---------------------------------------------------------------------------
# HAS — Hidden Alignment Score
# ---------------------------------------------------------------------------

def compute_has(
    graph: TPINSGraph,
    gis_scores: Optional[Dict[str, float]] = None,
    max_pairs: int = 1000,
    min_shared_neighbors: int = 1,
) -> Dict[Tuple[str, str], float]:
    """
    Hidden Alignment Score for entity pairs.

    HAS = (BehaviorCorrelation + TimingSync + SharedTargets) / 3

      BehaviorCorrelation — Jaccard index of shared outgoing neighbors
      TimingSync          — proportion of relationship months that overlap
      SharedTargets       — shared targets normalised by max neighbor set size

    Only pairs with ≥ min_shared_neighbors shared neighbors are evaluated.
    Scores normalised to 0-100. Only computes up to max_pairs pairs (performance guard).

    Returns:
        Dict[(entity_id_a, entity_id_b), HAS score 0-100]
    """
    # Build outgoing neighbor sets
    neighbor_map: Dict[str, Set[str]] = {}
    for eid in graph._entities:
        rels = graph.get_relationships(eid, direction="out")
        neighbor_map[eid] = {r.target_id for r in rels}

    # Build timing buckets: entity_id → set of "YYYY-MM" strings
    timing_map: Dict[str, Set[str]] = defaultdict(set)
    for eid, edge_ids in graph._out_rels.items():
        for rid in edge_ids:
            rel = graph._relationships.get(rid)
            if rel:
                timing_map[eid].add(rel.timestamp.strftime("%Y-%m"))

    entity_ids = list(graph._entities.keys())
    result: Dict[Tuple[str, str], float] = {}
    count = 0

    for i, a in enumerate(entity_ids):
        nb_a = neighbor_map.get(a, set())
        if not nb_a:
            continue

        for b in entity_ids[i + 1:]:
            if count >= max_pairs:
                break

            nb_b = neighbor_map.get(b, set())
            if not nb_b:
                continue

            shared = nb_a & nb_b
            if len(shared) < min_shared_neighbors:
                continue

            # Behavior correlation — Jaccard
            union = nb_a | nb_b
            jaccard = len(shared) / max(len(union), 1)

            # Timing sync — proportion of shared relationship-months
            months_a = timing_map.get(a, set())
            months_b = timing_map.get(b, set())
            month_union = months_a | months_b
            timing_sync = (
                len(months_a & months_b) / max(len(month_union), 1)
                if month_union else 0.0
            )

            # Shared targets — normalised coverage
            shared_target_score = len(shared) / max(len(nb_a), len(nb_b), 1)

            has_raw = (jaccard + timing_sync + shared_target_score) / 3.0
            result[(a, b)] = _clamp(has_raw * 100.0)
            count += 1

    return result


# ---------------------------------------------------------------------------
# IFV — Influence Flow Velocity
# ---------------------------------------------------------------------------

def compute_ifv(graph: TPINSGraph) -> Dict[str, float]:
    """
    Influence Flow Velocity — how fast influence moves through each entity.

    IFV = sum(flow.velocity * magnitude_weight) over outgoing flows

    magnitude_weight = flow.magnitude / max_magnitude_in_graph

    Returns:
        Dict[entity_id, IFV score 0-100]
    """
    if not graph._flows:
        return {eid: 0.0 for eid in graph._entities}

    max_magnitude = max(
        (abs(f.magnitude) for f in graph._flows.values()), default=1.0
    ) or 1.0

    raw: Dict[str, float] = {}
    for eid in graph._entities:
        flows = graph.get_flows(eid, direction="out")
        if not flows:
            raw[eid] = 0.0
            continue
        total_vel = sum(
            f.velocity * (abs(f.magnitude) / max_magnitude)
            for f in flows
        )
        raw[eid] = total_vel / max(len(flows), 1)

    # Normalise to 0-100
    max_val = max(raw.values(), default=1.0) or 1.0
    if max_val > 100.0:
        return {eid: _clamp(v / max_val * 100.0) for eid, v in raw.items()}
    return {eid: _clamp(v) for eid, v in raw.items()}


# ---------------------------------------------------------------------------
# Aggregated run
# ---------------------------------------------------------------------------

@dataclass
class AlgorithmResults:
    """Bundle of all five TPINS algorithm outputs."""
    gis:          Dict[str, float]                    = field(default_factory=dict)
    pds:          Dict[int, dict]                     = field(default_factory=dict)
    dri:          Dict[str, float]                    = field(default_factory=dict)
    has:          Dict[Tuple[str, str], float]        = field(default_factory=dict)
    ifv:          Dict[str, float]                    = field(default_factory=dict)
    computed_at:  str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def to_dict(self) -> dict:
        return {
            "gis":         self.gis,
            "pds":         {str(k): v for k, v in self.pds.items()},
            "dri":         self.dri,
            "has":         {f"{a}|{b}": v for (a, b), v in self.has.items()},
            "ifv":         self.ifv,
            "computed_at": self.computed_at,
        }

    def top_influence(self, n: int = 10) -> List[Tuple[str, float]]:
        return sorted(self.gis.items(), key=lambda x: x[1], reverse=True)[:n]

    def top_dependency_risk(self, n: int = 10) -> List[Tuple[str, float]]:
        return sorted(self.dri.items(), key=lambda x: x[1], reverse=True)[:n]

    def top_aligned_pairs(self, n: int = 10) -> List[Tuple[Tuple[str, str], float]]:
        return sorted(self.has.items(), key=lambda x: x[1], reverse=True)[:n]


def run_all_algorithms(
    graph: TPINSGraph,
    update_entity_scores: bool = True,
    has_max_pairs: int = 500,
    gis_iterations: int = 50,
) -> AlgorithmResults:
    """
    Run GIS → PDS → DRI → HAS → IFV in sequence.

    If update_entity_scores=True, entity.influence_score is mutated with GIS result.
    Returns an AlgorithmResults bundle.
    """
    gis = compute_gis(graph, iterations=gis_iterations)
    pds = compute_pds(graph, gis_scores=gis)
    dri = compute_dri(graph)
    has = compute_has(graph, gis_scores=gis, max_pairs=has_max_pairs)
    ifv = compute_ifv(graph)

    if update_entity_scores:
        for eid, score in gis.items():
            entity = graph._entities.get(eid)
            if entity is not None:
                entity.influence_score = score

    return AlgorithmResults(gis=gis, pds=pds, dri=dri, has=has, ifv=ifv)
