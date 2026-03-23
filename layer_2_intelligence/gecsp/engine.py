"""
GECSP v1.0 — Propagation Engine
=================================
PropagationEngine: derives CascadeEdge topology from a TPINSGraph,
initialises ImpactState for every entity, and runs step-based shock
propagation following the six GECSP algorithms:

  SIS  — Shock Intensity Score
  PP   — Propagation Probability
  CD   — Cascade Depth
  PV   — Propagation Velocity
  SFS  — Systemic Fragility Score
  REC  — Recovery per step

Usage:
    engine = PropagationEngine(tpins_graph)
    engine.load_gis(gis_scores)          # optional — improves resilience estimates
    engine.load_dri(dri_scores)          # optional — improves dependency estimates
    engine.load_unps(entity_unps_map)    # optional — sovereign ground-truth
    result = engine.propagate_event(event, time_steps=15)
"""

from __future__ import annotations

import copy
from collections import deque
from typing import Any, Dict, List, Optional, Tuple, TYPE_CHECKING

from .models import (
    CascadeEdge,
    CascadeResult,
    DomainType,
    Event,
    EventType,
    ImpactState,
    NodeStatus,
    classify_status,
)

if TYPE_CHECKING:
    from layer_2_intelligence.tpins.graph import TPINSGraph


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Seconds→steps delay per TPINS edge type (lower = faster shock transmission)
_EDGE_DELAYS: Dict[str, float] = {
    "owns":           0.0,
    "controls":       0.0,
    "funds":          0.5,
    "dependent_on":   0.5,
    "influences":     1.0,
    "partners_with":  1.5,
    "aligned_with":   2.0,
    "conflict_with":  0.0,
}

# Domain affinity: how strongly each event type affects each TPINS node type
# EventType.value → {NodeType.value → float 0-1}
_DOMAIN_AFFINITY: Dict[str, Dict[str, float]] = {
    "financial": {
        "financial":            1.0,
        "sovereign":            0.7,
        "corporate":            0.6,
        "institutional":        0.3,
        "media":                0.2,
        "intelligence_military":0.15,
        "religious_cultural":   0.05,
    },
    "military": {
        "intelligence_military":1.0,
        "sovereign":            0.8,
        "media":                0.35,
        "financial":            0.30,
        "corporate":            0.25,
        "institutional":        0.20,
        "religious_cultural":   0.10,
    },
    "political": {
        "sovereign":            1.0,
        "institutional":        0.8,
        "media":                0.6,
        "intelligence_military":0.50,
        "religious_cultural":   0.35,
        "corporate":            0.25,
        "financial":            0.30,
    },
    "narrative": {
        "media":                1.0,
        "institutional":        0.8,
        "religious_cultural":   0.7,
        "sovereign":            0.5,
        "corporate":            0.4,
        "financial":            0.2,
        "intelligence_military":0.3,
    },
    "supply_chain": {
        "corporate":            1.0,
        "financial":            0.6,
        "sovereign":            0.5,
        "institutional":        0.3,
        "intelligence_military":0.2,
        "media":                0.1,
        "religious_cultural":   0.05,
    },
}

_DEFAULT_DOMAIN_AFFINITY = 0.1
_BIDIRECTIONAL_REVERSE_FACTOR = 0.7   # reverse edges are weaker


def _clamp(v: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, v))


# ---------------------------------------------------------------------------
# PropagationEngine
# ---------------------------------------------------------------------------

class PropagationEngine:
    """
    Core simulation engine for GECSP.

    Lifecycle:
    1. __init__(graph)          — build cascade topology + base states
    2. load_gis/dri/unps()     — inject external scores (optional)
    3. propagate_event(event)   — run cascade, return CascadeResult
    """

    def __init__(
        self,
        graph: "TPINSGraph",
        default_decay: float = 0.15,
        pp_threshold: float = 0.04,
        impact_threshold: float = 2.0,
    ) -> None:
        self._graph          = graph
        self._default_decay  = default_decay
        self._pp_threshold   = pp_threshold
        self._impact_threshold = impact_threshold

        # Externally loaded score caches
        self._gis_scores: Dict[str, float] = {}
        self._dri_scores: Dict[str, float] = {}
        self._unps_data:  Dict[str, Dict[str, float]] = {}  # entity_id → {resilience, dependency}

        # Derived from graph
        self._cascade_edges: Dict[str, List[CascadeEdge]] = {}  # source_id → edges
        self._base_states:   Dict[str, ImpactState] = {}

        self._build_cascade_edges()
        self._initialize_base_states()

    # ------------------------------------------------------------------
    # Score loaders (call after load, before propagate)
    # ------------------------------------------------------------------

    def load_gis(self, gis_scores: Dict[str, float]) -> None:
        """Load TPINS Global Influence Scores (0-100) for all entities."""
        self._gis_scores = dict(gis_scores)
        self._initialize_base_states()

    def load_dri(self, dri_scores: Dict[str, float]) -> None:
        """Load TPINS Dependency Risk Indices (0-100) for all entities."""
        self._dri_scores = dict(dri_scores)
        self._initialize_base_states()

    def load_unps(self, unps_map: Dict[str, Dict[str, float]]) -> None:
        """
        Load UNPS-derived ground truth for sovereign entities.

        unps_map: {entity_id: {"resilience": float 0-1, "dependency": float 0-1}}
        """
        self._unps_data.update(unps_map)
        self._initialize_base_states()

    def load_unps_profiles(self, profiles: Any) -> None:
        """
        Convenience: accept NationProfile objects from UNPS.

        Resolves SOVEREIGN entities in the graph by matching country name.
        `profiles` is a dict {country_name_lower → NationProfile}.
        """
        from layer_2_intelligence.tpins.models import NodeType

        for entity in self._graph.find_entities_by_type(NodeType.SOVEREIGN):
            key = entity.country.lower()
            if key not in profiles:
                key = entity.name.lower()
            profile = profiles.get(key)
            if profile is None:
                continue
            mm = getattr(profile, "master_metrics", None)
            ip = getattr(profile, "instability_pressure", None)
            resilience  = mm.stability_score / 100.0 if mm else 0.5
            dependency  = ip.economic_stress_index    if ip else 0.5
            self._unps_data[entity.id] = {
                "resilience": _clamp(resilience, 0.0, 1.0),
                "dependency": _clamp(dependency, 0.0, 1.0),
            }
        self._initialize_base_states()

    # ------------------------------------------------------------------
    # Core build methods
    # ------------------------------------------------------------------

    def _build_cascade_edges(self) -> None:
        """Derive CascadeEdge topology from TPINS relationships."""
        from layer_2_intelligence.tpins.models import EdgeDirection

        self._cascade_edges.clear()

        for rel in self._graph._relationships.values():
            edge_type_str = rel.type.value if hasattr(rel.type, "value") else str(rel.type)
            delay    = _EDGE_DELAYS.get(edge_type_str, 1.0)
            strength = _clamp(rel.strength / 100.0 * rel.evidence_score, 0.0, 1.0)

            fwd = CascadeEdge(
                source_id=rel.source_id,
                target_id=rel.target_id,
                transmission_strength=strength,
                delay=delay,
                decay_factor=self._default_decay,
            )
            self._cascade_edges.setdefault(rel.source_id, []).append(fwd)

            if rel.direction == EdgeDirection.BIDIRECTIONAL:
                rev = CascadeEdge(
                    source_id=rel.target_id,
                    target_id=rel.source_id,
                    transmission_strength=strength * _BIDIRECTIONAL_REVERSE_FACTOR,
                    delay=delay + 0.5,
                    decay_factor=self._default_decay,
                )
                self._cascade_edges.setdefault(rel.target_id, []).append(rev)

    def _initialize_base_states(self) -> None:
        """Create a fresh ImpactState for every entity in the graph."""
        self._base_states.clear()

        for entity_id in list(self._graph._entities.keys()):
            dep = self._get_dependency(entity_id)
            res = self._get_resilience(entity_id)
            rec = max(0.05, res * 0.35)  # resilient entities recover faster

            self._base_states[entity_id] = ImpactState(
                entity_id=entity_id,
                exposure=0.0,
                dependency=dep,
                resilience=res,
                shock_received=0.0,
                recovery_rate=rec,
                status=NodeStatus.STABLE,
            )

    # ------------------------------------------------------------------
    # Exposure pre-computation (BFS)
    # ------------------------------------------------------------------

    def compute_exposures(self, event: Event) -> Dict[str, float]:
        """
        BFS from origin entity; exposure decays with hop distance.

        Returns {entity_id → exposure 0-1}.
        """
        exposures: Dict[str, float] = {event.origin_entity: 1.0}
        queue: deque = deque([(event.origin_entity, 1.0)])
        visited = {event.origin_entity}

        while queue:
            current_id, current_exp = queue.popleft()
            for edge in self._cascade_edges.get(current_id, []):
                new_exp = current_exp * edge.transmission_strength
                if new_exp < 0.01:
                    continue
                if new_exp > exposures.get(edge.target_id, -1):
                    exposures[edge.target_id] = new_exp
                    if edge.target_id not in visited:
                        visited.add(edge.target_id)
                        queue.append((edge.target_id, new_exp))

        return exposures

    # ------------------------------------------------------------------
    # Propagation loop
    # ------------------------------------------------------------------

    def propagate_event(
        self,
        event:            Event,
        time_steps:       int   = 10,
        impact_threshold: Optional[float] = None,
        pp_threshold:     Optional[float] = None,
    ) -> CascadeResult:
        """
        Run step-based cascade simulation.

        Returns a CascadeResult with full timeline, final ImpactStates,
        and aggregate metrics (CD, PV, SFS, fragility).
        """
        if impact_threshold is None:
            impact_threshold = self._impact_threshold
        if pp_threshold is None:
            pp_threshold = self._pp_threshold

        # Pre-compute exposures via BFS
        exposures = self.compute_exposures(event)

        # Clone base states for this simulation run
        states: Dict[str, ImpactState] = {}
        for eid, base in self._base_states.items():
            s = copy.copy(base)
            s.exposure       = exposures.get(eid, 0.0)
            s.shock_received = 0.0
            s.status         = NodeStatus.STABLE
            states[eid] = s

        # Seed origin
        if event.origin_entity in states:
            states[event.origin_entity].shock_received = event.magnitude
            states[event.origin_entity].exposure       = 1.0
            states[event.origin_entity].status         = classify_status(event.magnitude)
        else:
            # Origin not in graph — create transient state
            states[event.origin_entity] = ImpactState(
                entity_id=event.origin_entity,
                exposure=1.0,
                dependency=0.5,
                resilience=0.3,
                shock_received=event.magnitude,
                recovery_rate=0.1,
                status=classify_status(event.magnitude),
            )

        timeline: List[Dict[str, Any]] = []
        frontier = {event.origin_entity}
        cascade_depth    = 0
        peak_impact_step = 0
        peak_affected    = 0

        for t in range(1, time_steps + 1):
            new_frontier: set = set()
            step_new_ids: List[str] = []

            for entity_id in frontier:
                src = states[entity_id]
                if src.shock_received < impact_threshold:
                    continue

                for edge in self._cascade_edges.get(entity_id, []):
                    if t < edge.delay:
                        continue

                    tgt = states.get(edge.target_id)
                    if tgt is None:
                        continue

                    # PP = EdgeStrength × NodeExposure × DomainOverlap
                    domain_ov = self._domain_overlap(edge.target_id, event)
                    eff_exp   = max(tgt.exposure, 0.05)
                    pp = edge.transmission_strength * eff_exp * domain_ov
                    if pp < pp_threshold:
                        continue

                    # Decay over effective time since delay expired
                    eff_t  = max(0, t - int(edge.delay))
                    decay  = (1.0 - edge.decay_factor) ** eff_t

                    # Raw transmitted shock
                    raw = src.shock_received * edge.transmission_strength * decay

                    # Modulate: dependency amplifies, resilience cushions
                    final_shock = raw * tgt.dependency * (1.0 - tgt.resilience * 0.5)

                    if final_shock < impact_threshold:
                        continue

                    was_below = tgt.shock_received < impact_threshold
                    tgt.shock_received = _clamp(tgt.shock_received + final_shock)
                    tgt.status         = classify_status(tgt.shock_received)

                    if was_below:
                        step_new_ids.append(edge.target_id)
                    new_frontier.add(edge.target_id)

            # Step recovery for all currently-impacted entities
            for state in states.values():
                if state.shock_received > 0:
                    state.apply_recovery()

            # Count current total affected after recovery
            currently_affected = sum(
                1 for s in states.values() if s.shock_received >= impact_threshold
            )

            if currently_affected > peak_affected:
                peak_affected    = currently_affected
                peak_impact_step = t

            if new_frontier:
                cascade_depth = t

            timeline.append({
                "step":                   t,
                "newly_affected":         list(step_new_ids),
                "newly_affected_count":   len(step_new_ids),
                "total_affected":         currently_affected,
                "frontier_size":          len(new_frontier),
            })

            frontier = new_frontier
            if not frontier:
                break

        # Final aggregate metrics
        total_affected = sum(
            1 for s in states.values() if s.shock_received >= impact_threshold
        )
        pv = (
            sum(d["newly_affected_count"] for d in timeline) /
            max(len(timeline), 1)
        )
        all_sfs = [self._compute_sfs_state(eid, states.get(eid)) for eid in states]
        avg_sfs = sum(all_sfs) / max(len(all_sfs), 1) if all_sfs else 0.0

        # Build name/country lookups
        entity_names:     Dict[str, str] = {}
        entity_countries: Dict[str, str] = {}
        for eid in states:
            ent = self._graph._entities.get(eid)
            if ent:
                entity_names[eid]     = ent.name
                entity_countries[eid] = ent.country
            else:
                entity_names[eid]     = eid
                entity_countries[eid] = event.origin_country

        return CascadeResult(
            event=event,
            timeline=timeline,
            final_states=states,
            entity_names=entity_names,
            entity_countries=entity_countries,
            cascade_depth=cascade_depth,
            peak_impact_step=peak_impact_step,
            propagation_velocity=pv,
            total_affected=total_affected,
            system_fragility=avg_sfs,
        )

    # ------------------------------------------------------------------
    # SFS helpers
    # ------------------------------------------------------------------

    def compute_sfs(self, entity_id: str) -> float:
        """
        Systemic Fragility Score for entity_id.
        SFS = (Dependency + LowResilience + HighConnectivity) / 3 × 100
        Output: 0-100.
        """
        return self._compute_sfs_state(entity_id, self._base_states.get(entity_id))

    def _compute_sfs_state(
        self, entity_id: str, state: Optional[ImpactState]
    ) -> float:
        if state is None:
            return 0.0

        # Connectivity: total edge degree normalised against mean
        out_edges = self._cascade_edges.get(entity_id, [])
        degree = len(out_edges)
        # also count inbound (from all sources)
        in_degree = sum(
            1 for edges in self._cascade_edges.values()
            for e in edges if e.target_id == entity_id
        )
        degree += in_degree

        max_deg = max(
            (len(edges) * 2 for edges in self._cascade_edges.values()),
            default=1,
        )
        connectivity = min(1.0, degree / max(max_deg / max(len(self._graph._entities), 1), 1))

        low_resilience = 1.0 - state.resilience
        sfs = (state.dependency + low_resilience + connectivity) / 3.0
        return _clamp(sfs * 100.0)

    def get_fragile_entities(self, threshold: float = 50.0) -> List[Tuple[str, float]]:
        """Return [(entity_id, sfs_score)] above threshold, sorted descending."""
        results = [
            (eid, self.compute_sfs(eid))
            for eid in self._base_states
        ]
        return sorted(
            [(eid, s) for eid, s in results if s >= threshold],
            key=lambda x: x[1],
            reverse=True,
        )

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _get_dependency(self, entity_id: str) -> float:
        """0-1 dependency score for this entity."""
        if entity_id in self._unps_data and "dependency" in self._unps_data[entity_id]:
            return _clamp(self._unps_data[entity_id]["dependency"], 0.0, 1.0)
        dri = self._dri_scores.get(entity_id, 30.0)
        return _clamp(dri / 100.0, 0.0, 1.0)

    def _get_resilience(self, entity_id: str) -> float:
        """0-1 resilience score for this entity."""
        if entity_id in self._unps_data and "resilience" in self._unps_data[entity_id]:
            return _clamp(self._unps_data[entity_id]["resilience"], 0.0, 1.0)
        gis = self._gis_scores.get(entity_id, 30.0)
        # Higher GIS → more influence → somewhat more resilient (not perfectly correlated)
        return _clamp(0.15 + gis / 100.0 * 0.7, 0.1, 0.9)

    def _domain_overlap(self, entity_id: str, event: Event) -> float:
        """Affinity between event type and target entity node type."""
        entity = self._graph._entities.get(entity_id)
        if entity is None:
            return _DEFAULT_DOMAIN_AFFINITY

        node_type_str  = entity.type.value if hasattr(entity.type, "value") else str(entity.type)
        event_type_str = event.type.value  if hasattr(event.type,  "value") else str(event.type)

        affinity_map = _DOMAIN_AFFINITY.get(event_type_str, {})
        base = affinity_map.get(node_type_str, _DEFAULT_DOMAIN_AFFINITY)

        # Same-country bonus
        if entity.country and event.origin_country:
            if entity.country.lower() == event.origin_country.lower():
                base = min(1.0, base * 1.25)

        return base
