"""
SLPPS v1.0 — Leverage Engine
==============================
LeverageEngine orchestrates the full SLPPS discovery loop:

  1. Score every entity on 4 attribute dimensions (centrality, dependency,
     fragility, cross-domain reach) using TPINS + GECSP data.
  2. Select top-N candidates.
  3. Generate neutral perturbation scenarios per candidate.
  4. Run each scenario through the GECSP PropagationEngine.
  5. Aggregate outcomes into the 6 SLPPS scores:
       LS   — Leverage Score
       ES   — Efficiency Score
       CAF  — Cascade Amplification Factor
       CDIS — Cross-Domain Influence Score
       LSI  — Leverage Stability Index
       CLI  — Composite Leverage Index  (final ranking metric)
  6. Return LeverageResult list sorted by CLI.
"""

from __future__ import annotations

import uuid
from collections import deque
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, TYPE_CHECKING

from .models import (
    LeverageTarget,
    LeverageScenario,
    LeverageResult,
    PerturbationType,
)

if TYPE_CHECKING:
    from layer_2_intelligence.tpins.graph import TPINSGraph
    from layer_2_intelligence.gecsp.engine import PropagationEngine
    from layer_2_intelligence.gecsp.models import CascadeResult


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Map perturbation type → GECSP EventType value
_PERTURB_TO_EVENT_TYPE: Dict[str, str] = {
    "price_shock":     "financial",
    "outage":          "supply_chain",
    "narrative_shift": "narrative",
    "policy_change":   "political",
    "supply_delay":    "supply_chain",
}

_MAX_NODE_TYPES = 7   # TPINS NodeType enum size
_MAX_CAF_RAW   = 10.0 # Cap CAF at 10× amplification before normalisation


def _clamp(v: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, v))


# ---------------------------------------------------------------------------
# LeverageEngine
# ---------------------------------------------------------------------------

class LeverageEngine:
    """
    Core SLPPS computation engine.

    Depends on:
      graph       — a built TPINSGraph (navigation + entity lookup)
      prop_engine — a GECSP PropagationEngine (cascade simulations)

    Load optional score maps before discovery:
      load_gis_scores(dict) — TPINS GIS (centrality)
      load_dri_scores(dict) — TPINS DRI (dependency)
      These improve attribute scoring; defaults are used when absent.
    """

    def __init__(
        self,
        graph:       "TPINSGraph",
        prop_engine: "PropagationEngine",
    ) -> None:
        self._graph      = graph
        self._prop       = prop_engine
        self._gis:       Dict[str, float] = {}
        self._dri:       Dict[str, float] = {}

    # ------------------------------------------------------------------
    # Score loaders
    # ------------------------------------------------------------------

    def load_gis_scores(self, gis: Dict[str, float]) -> None:
        """Load TPINS Global Influence Scores → drives centrality attribute."""
        self._gis = dict(gis)

    def load_dri_scores(self, dri: Dict[str, float]) -> None:
        """Load TPINS Dependency Risk Indices → drives dependency_load attribute."""
        self._dri = dict(dri)

    # ------------------------------------------------------------------
    # Attribute scoring
    # ------------------------------------------------------------------

    def get_centrality(self, entity_id: str) -> float:
        """0–100. Falls back to entity.influence_score if GIS not loaded."""
        if entity_id in self._gis:
            return _clamp(self._gis[entity_id])
        ent = self._graph._entities.get(entity_id)
        return _clamp(ent.influence_score if ent else 30.0)

    def get_dependency_load(self, entity_id: str) -> float:
        """0–100. Falls back to DRI default 30 if not loaded."""
        if entity_id in self._dri:
            return _clamp(self._dri[entity_id])
        return 30.0

    def get_fragility(self, entity_id: str) -> float:
        """0–100. Delegates to GECSP PropagationEngine SFS computation."""
        return _clamp(self._prop.compute_sfs(entity_id))

    def get_cross_domain_reach(self, entity_id: str) -> float:
        """
        0–100. BFS from entity through cascade topology;
        score = (unique TPINS NodeType values reachable) / 7 × 100.
        """
        entity = self._graph._entities.get(entity_id)
        node_types: set = set()
        if entity:
            node_types.add(entity.type.value if hasattr(entity.type, "value") else str(entity.type))

        visited = {entity_id}
        queue   = deque([entity_id])
        while queue:
            current = queue.popleft()
            for edge in self._prop._cascade_edges.get(current, []):
                if edge.target_id not in visited:
                    visited.add(edge.target_id)
                    queue.append(edge.target_id)
                    ent = self._graph._entities.get(edge.target_id)
                    if ent:
                        nt = ent.type.value if hasattr(ent.type, "value") else str(ent.type)
                        node_types.add(nt)

        return _clamp(len(node_types) / _MAX_NODE_TYPES * 100.0)

    def build_leverage_target(self, entity_id: str) -> LeverageTarget:
        """Construct a fully scored LeverageTarget for an entity."""
        entity = self._graph._entities.get(entity_id)
        if entity is None:
            raise ValueError(f"Entity {entity_id!r} not in graph")

        domain = entity.type.value if hasattr(entity.type, "value") else str(entity.type)
        return LeverageTarget(
            id=entity_id,
            type="node",
            domain=domain,
            centrality=self.get_centrality(entity_id),
            dependency_load=self.get_dependency_load(entity_id),
            fragility=self.get_fragility(entity_id),
            cross_domain_reach=self.get_cross_domain_reach(entity_id),
            base_state=entity.to_dict(),
        )

    # ------------------------------------------------------------------
    # Candidate selection
    # ------------------------------------------------------------------

    def select_candidates(self, top_n: int = 20) -> List[LeverageTarget]:
        """
        Build and pre-score all entities; return top-N by arithmetic mean
        of the four attribute scores (quick proxy for CLI without simulation).
        """
        scored: List[Tuple[float, LeverageTarget]] = []
        for eid in self._graph._entities:
            try:
                target = self.build_leverage_target(eid)
                pre = (
                    target.centrality +
                    target.dependency_load +
                    target.fragility +
                    target.cross_domain_reach
                ) / 4.0
                scored.append((pre, target))
            except Exception:
                continue

        scored.sort(key=lambda x: x[0], reverse=True)
        return [t for _, t in scored[:top_n]]

    # ------------------------------------------------------------------
    # Simulation bridge
    # ------------------------------------------------------------------

    def create_event(self, scenario: LeverageScenario) -> Any:
        """Map a LeverageScenario → GECSP Event for propagation."""
        from layer_2_intelligence.gecsp.models import Event, EventType, DomainType

        raw_type   = _PERTURB_TO_EVENT_TYPE.get(scenario.perturbation_type, "financial")
        event_type = EventType(raw_type)
        entity     = self._graph._entities.get(scenario.target_id)
        country    = entity.country if entity else ""
        name       = entity.name    if entity else scenario.target_id

        return Event(
            id=scenario.scenario_id,
            name=f"{scenario.perturbation_type.replace('_', ' ').title()} — {name}",
            type=event_type,
            origin_entity=scenario.target_id,
            origin_country=country,
            timestamp=datetime.utcnow(),
            magnitude=scenario.magnitude,
            scope=60.0,
            duration=scenario.duration,
            affected_domains=[],
        )

    def run_simulation(
        self, scenario: LeverageScenario, time_steps: int = 8
    ) -> "CascadeResult":
        """Run GECSP propagation for a LeverageScenario. Returns CascadeResult."""
        event = self.create_event(scenario)
        return self._prop.propagate_event(
            event,
            time_steps=int(max(scenario.duration, time_steps)),
            impact_threshold=1.0,
        )

    def evaluate_outcome(
        self, result: "CascadeResult", scenario: LeverageScenario
    ) -> dict:
        """Extract aggregate cascade metrics from a CascadeResult."""
        total_shock = sum(
            s.shock_received
            for s in result.final_states.values()
            if s.shock_received > 0
        )
        avg_shock = total_shock / max(result.total_affected, 1)

        affected_domains: set = set()
        for eid, state in result.final_states.items():
            if state.shock_received >= 1.0:
                ent = self._graph._entities.get(eid)
                if ent:
                    dt = ent.type.value if hasattr(ent.type, "value") else str(ent.type)
                    affected_domains.add(dt)

        affected_countries = len(set(
            c for c in result.entity_countries.values() if c
        ))

        return {
            "scenario_id":          scenario.scenario_id,
            "magnitude":            scenario.magnitude,
            "total_affected":       result.total_affected,
            "cascade_depth":        result.cascade_depth,
            "propagation_velocity": round(result.propagation_velocity, 4),
            "total_shock":          round(total_shock, 3),
            "avg_shock":            round(avg_shock, 3),
            "affected_domains":     list(affected_domains),
            "affected_countries":   affected_countries,
            "system_fragility":     round(result.system_fragility, 3),
        }

    # ------------------------------------------------------------------
    # Six SLPPS algorithms
    # ------------------------------------------------------------------

    def compute_ls(self, target: LeverageTarget) -> float:
        """
        Leverage Score — geometric mean of four attribute scores.
        LS = (C × D × F × CDR)^0.25   all inputs 0–100 → output 0–100
        """
        c = (target.centrality        + 1e-6) / 100.0
        d = (target.dependency_load   + 1e-6) / 100.0
        f = (target.fragility         + 1e-6) / 100.0
        r = (target.cross_domain_reach + 1e-6) / 100.0
        return _clamp((c * d * f * r) ** 0.25 * 100.0)

    def compute_es(self, outcomes: List[dict]) -> float:
        """
        Efficiency Score — average systemic impact per unit of input.
        ES = mean( (affected_fraction × avg_shock_norm) / magnitude_norm )
        Output: 0–100.
        """
        if not outcomes:
            return 0.0
        max_entities = max(len(self._graph._entities), 1)
        scores = []
        for o in outcomes:
            mag_norm      = max(o["magnitude"] / 100.0, 0.01)
            aff_fraction  = o["total_affected"] / max_entities
            shock_norm    = min(o.get("avg_shock", 0) / 100.0, 1.0)
            systemic      = aff_fraction * shock_norm
            scores.append(min(1.0, systemic / mag_norm))
        return _clamp(sum(scores) / len(scores) * 100.0)

    def compute_caf(self, outcomes: List[dict]) -> float:
        """
        Cascade Amplification Factor — how much the total system shock
        exceeds the input magnitude.
        CAF_raw = total_shock / magnitude;  capped at _MAX_CAF_RAW.
        Normalised to 0–100.
        """
        if not outcomes:
            return 0.0
        factors = []
        for o in outcomes:
            mag = max(o["magnitude"], 1.0)
            factors.append(min(_MAX_CAF_RAW, o.get("total_shock", 0) / mag))
        return _clamp(sum(factors) / len(factors) / _MAX_CAF_RAW * 100.0)

    def compute_cdis(self, outcomes: List[dict]) -> float:
        """
        Cross-Domain Influence Score.
        CDIS = mean( domain_fraction × avg_shock_norm ) × 100
        domain_fraction = n_affected_domains / MAX_NODE_TYPES
        Output: 0–100.
        """
        if not outcomes:
            return 0.0
        scores = []
        for o in outcomes:
            d_frac     = len(o.get("affected_domains", [])) / _MAX_NODE_TYPES
            shock_norm = min(o.get("avg_shock", 0) / 100.0, 1.0)
            scores.append(d_frac * shock_norm)
        return _clamp(sum(scores) / len(scores) * 100.0)

    def compute_lsi(self, outcomes: List[dict]) -> float:
        """
        Leverage Stability Index — consistency of total_affected across scenarios.
        LSI = (1 − coefficient_of_variation) × 100
        High LSI → reliable leverage; low LSI → noisy / one-off effects.
        Output: 0–100.
        """
        if len(outcomes) < 2:
            return 50.0  # neutral: single data point gives no variance info
        vals = [float(o["total_affected"]) for o in outcomes]
        mean = sum(vals) / len(vals)
        if mean <= 0:
            return 100.0  # consistently zero: perfectly stable (but low value)
        variance = sum((v - mean) ** 2 for v in vals) / len(vals)
        cv = (variance ** 0.5) / mean
        return _clamp((1.0 - cv) * 100.0)

    def compute_cli(
        self, ls: float, es: float, caf: float, cdis: float, lsi: float
    ) -> float:
        """
        Composite Leverage Index — equal-weight average of all five scores.
        CLI = (LS + ES + CAF + CDIS + LSI) / 5
        Output: 0–100.
        """
        return _clamp((ls + es + caf + cdis + lsi) / 5.0)

    # ------------------------------------------------------------------
    # Discovery loop
    # ------------------------------------------------------------------

    def discover_leverage(
        self,
        top_candidates:     int         = 10,
        perturbation_types: List[str]   = None,
        magnitudes:         List[float] = None,
        time_steps:         int         = 8,
    ) -> List[LeverageResult]:
        """
        Full SLPPS discovery loop.

        Selects top-N candidates → generates perturbations → runs GECSP
        simulations → scores with 6 algorithms → ranks by CLI.

        Returns LeverageResult list sorted by CLI descending.
        """
        if perturbation_types is None:
            perturbation_types = ["price_shock", "policy_change"]
        if magnitudes is None:
            magnitudes = [30.0, 60.0, 90.0]

        candidates = self.select_candidates(top_candidates)
        results:   List[LeverageResult] = []

        for target in candidates:
            outcomes: List[dict] = []

            for ptype in perturbation_types:
                for mag in magnitudes:
                    sc = LeverageScenario(
                        scenario_id=f"{target.id}_{ptype}_{int(mag)}",
                        target_id=target.id,
                        perturbation_type=ptype,
                        magnitude=float(mag),
                        duration=float(time_steps),
                    )
                    try:
                        result = self.run_simulation(sc, time_steps=time_steps)
                        outcome = self.evaluate_outcome(result, sc)
                        sc.cascade_metrics = {
                            k: v for k, v in outcome.items()
                            if k != "scenario_id"
                        }
                        outcomes.append(outcome)
                    except Exception:
                        continue

            if not outcomes:
                continue

            ls   = self.compute_ls(target)
            es   = self.compute_es(outcomes)
            caf  = self.compute_caf(outcomes)
            cdis = self.compute_cdis(outcomes)
            lsi  = self.compute_lsi(outcomes)
            cli  = self.compute_cli(ls, es, caf, cdis, lsi)

            n_sc     = len(perturbation_types) * len(magnitudes)
            conf     = len(outcomes) / max(n_sc, 1)
            avg_aff  = sum(o["total_affected"]  for o in outcomes) / len(outcomes)
            avg_ctry = sum(o["affected_countries"] for o in outcomes) / len(outcomes)

            entity = self._graph._entities.get(target.id)
            results.append(LeverageResult(
                target_id=target.id,
                target_name=entity.name if entity else target.id,
                domain=target.domain,
                leverage_score=round(ls, 3),
                efficiency_score=round(es, 3),
                cascade_amplification=round(caf, 3),
                cross_domain_influence=round(cdis, 3),
                leverage_stability=round(lsi, 3),
                composite_leverage_index=round(cli, 3),
                affected_entities=int(avg_aff),
                affected_countries=int(avg_ctry),
                confidence=round(conf, 3),
                scenarios_run=len(outcomes),
            ))

        results.sort(key=lambda r: r.composite_leverage_index, reverse=True)
        return results
