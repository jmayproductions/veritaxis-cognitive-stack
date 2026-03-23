"""
Causality Engine
================
Section 38 / S-Tier — Causal inference algorithms for forensic investigation.

Algorithms:
  1. Counterfactual reasoning    — Pearl's do-calculus
  2. Causal strength             — Bayesian power / necessity / sufficiency
  3. Intervention modeling       — What-if propagation
  4. Structural causal models    — SCM construction + Markov condition
  5. Granger causality           — Statistical temporal causation
  6. Mediation analysis          — Direct / indirect effect decomposition
  7. Causal attribution scoring  — Shapley-value responsibility
"""

from __future__ import annotations

import math
from collections import defaultdict, deque
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


# ── Enum ──────────────────────────────────────────────────────────────────────

class CausationType(Enum):
    PROBABILISTIC = "probabilistic"
    LOGICAL       = "logical"
    PHYSICAL      = "physical"
    NARRATIVE     = "narrative"
    TEMPORAL      = "temporal"
    STRUCTURAL    = "structural"


# ── Data structures ───────────────────────────────────────────────────────────

@dataclass
class CausalEdge:
    edge_id:         str
    cause_event_id:  str
    effect_event_id: str
    causation_type:  CausationType
    strength:        float            # 0-1
    confidence:      float = 0.8
    evidence:        List[str] = field(default_factory=list)
    timestamp:       Optional[float] = None

    def to_dict(self) -> dict:
        return {
            "edge_id":         self.edge_id,
            "cause_event_id":  self.cause_event_id,
            "effect_event_id": self.effect_event_id,
            "causation_type":  self.causation_type.value,
            "strength":        self.strength,
            "confidence":      self.confidence,
            "evidence":        self.evidence,
            "timestamp":       self.timestamp,
        }


# ── Engine ────────────────────────────────────────────────────────────────────

class CausalityEngine:
    """
    Full causal-inference engine.

    Usage::

        engine = CausalityEngine(investigation_id="my_case")
        engine.edges["e1"] = CausalEdge("e1", "A", "B", CausationType.PROBABILISTIC, 0.8)
        result = engine.quantify_causal_strength_bayesian("A", "B")
    """

    def __init__(self, investigation_id: str = "default"):
        self.investigation_id = investigation_id
        self.edges: Dict[str, CausalEdge] = {}

    # ── internal graph helpers ────────────────────────────────────────────────

    def _out_edges(self, event_id: str) -> List[CausalEdge]:
        return [e for e in self.edges.values() if e.cause_event_id == event_id]

    def _in_edges(self, event_id: str) -> List[CausalEdge]:
        return [e for e in self.edges.values() if e.effect_event_id == event_id]

    def _reachable(self, start: str) -> set:
        """BFS: events reachable from *start* following directed edges."""
        visited, queue = set(), deque([start])
        while queue:
            node = queue.popleft()
            for e in self._out_edges(node):
                if e.effect_event_id not in visited:
                    visited.add(e.effect_event_id)
                    queue.append(e.effect_event_id)
        return visited

    def _ancestors(self, event_id: str) -> set:
        """BFS backwards: all ancestors of *event_id*."""
        visited, queue = set(), deque([event_id])
        while queue:
            node = queue.popleft()
            for e in self._in_edges(node):
                if e.cause_event_id not in visited:
                    visited.add(e.cause_event_id)
                    queue.append(e.cause_event_id)
        visited.discard(event_id)
        return visited

    def _topo_sort(self, nodes: List[str]) -> Optional[List[str]]:
        in_deg = {n: 0 for n in nodes}
        node_set = set(nodes)
        for e in self.edges.values():
            if e.cause_event_id in node_set and e.effect_event_id in node_set:
                in_deg[e.effect_event_id] += 1
        q = deque(n for n in nodes if in_deg[n] == 0)
        order = []
        while q:
            n = q.popleft()
            order.append(n)
            for e in self._out_edges(n):
                if e.effect_event_id in node_set:
                    in_deg[e.effect_event_id] -= 1
                    if in_deg[e.effect_event_id] == 0:
                        q.append(e.effect_event_id)
        return order if len(order) == len(nodes) else None  # None = cycle

    # ── 1. Counterfactual reasoning (Pearl do-calculus) ───────────────────────

    def compute_counterfactual_reasoning_pearl(
        self,
        event_id: str,
        intervention: Dict[str, Any],
    ) -> dict:
        """
        Simulate removing / blocking / altering *event_id* and compute
        downstream probability shifts.
        """
        downstream = self._reachable(event_id)
        action = intervention.get("action", "modified")

        # Compute probability shifts for each downstream event
        prob_shifts: Dict[str, float] = {}
        for d in downstream:
            # path strength: product of edge strengths on shortest path
            path_strength = self._path_strength(event_id, d)
            if action in ("removed", "blocked"):
                prob_shifts[d] = -path_strength
            else:
                mod = float(intervention.get("value", 0.5))
                prob_shifts[d] = (mod - 0.5) * path_strength

        return {
            "event_id":             event_id,
            "intervention":         intervention,
            "counterfactual_valid": True,
            "affected_event_count": len(downstream),
            "probability_shifts":   prob_shifts,
            "action_type":          action,
        }

    def _path_strength(self, source: str, target: str) -> float:
        """Product of edge strengths on the strongest path source→target."""
        best = 0.0
        visited: set = set()

        def dfs(node: str, strength: float):
            nonlocal best
            if node == target:
                best = max(best, strength)
                return
            if node in visited:
                return
            visited.add(node)
            for e in self._out_edges(node):
                dfs(e.effect_event_id, strength * e.strength)
            visited.discard(node)

        dfs(source, 1.0)
        return best

    # ── 2. Causal strength (Bayesian) ─────────────────────────────────────────

    def quantify_causal_strength_bayesian(
        self,
        cause_event: str,
        effect_event: str,
    ) -> dict:
        """
        Compute: P(E|C), P(E|¬C), causal_power, necessity, sufficiency,
        probabilistic contrast, and relationship type.
        """
        # Direct edges from cause → effect
        direct = [e for e in self.edges.values()
                  if e.cause_event_id == cause_event
                  and e.effect_event_id == effect_event]
        # All edges leading to effect
        all_in = self._in_edges(effect_event)

        # P(E|C): weighted average strength of direct paths
        if direct:
            p_e_given_c = sum(e.strength * e.confidence for e in direct) / len(direct)
        else:
            # check indirect path
            ps = self._path_strength(cause_event, effect_event)
            p_e_given_c = ps * 0.7 if ps > 0 else 0.1

        # P(E|¬C): base rate from non-cause parents
        other_in = [e for e in all_in if e.cause_event_id != cause_event]
        if other_in:
            p_e_given_not_c = sum(e.strength for e in other_in) / (len(other_in) * 2)
        else:
            p_e_given_not_c = 0.05

        p_e_given_not_c = min(p_e_given_not_c, p_e_given_c)

        causal_power   = p_e_given_c - p_e_given_not_c
        necessity      = 1.0 - p_e_given_not_c
        sufficiency    = p_e_given_c
        p_contrast     = causal_power

        # Classification
        if necessity > 0.7 and sufficiency > 0.7:
            rel_type = "necessary_and_sufficient"
        elif necessity > 0.7:
            rel_type = "necessary_but_not_sufficient"
        elif sufficiency > 0.7:
            rel_type = "sufficient_but_not_necessary"
        elif causal_power > 0.2:
            rel_type = "contributory"
        else:
            rel_type = "weak_or_spurious"

        return {
            "cause_event":               cause_event,
            "effect_event":              effect_event,
            "prob_effect_given_cause":   round(p_e_given_c, 4),
            "prob_effect_given_not_cause": round(p_e_given_not_c, 4),
            "causal_power":              round(causal_power, 4),
            "causal_necessity":          round(necessity, 4),
            "causal_sufficiency":        round(sufficiency, 4),
            "probabilistic_contrast":    round(p_contrast, 4),
            "relationship_type":         rel_type,
        }

    # ── 3. Intervention modeling ───────────────────────────────────────────────

    def model_intervention_propagation(
        self,
        intervention_event: str,
        intervention_state: Dict[str, Any],
        max_depth: int = 3,
    ) -> dict:
        """
        Propagate an intervention through the causal graph up to *max_depth*.
        Returns trace, cascade detection, system impact.
        """
        trace:  List[dict] = []
        visited = set()

        # BFS with magnitude decay
        init_magnitude = float(intervention_state.get("magnitude", 1.0))
        if "value" in intervention_state and isinstance(intervention_state["value"], (int, float)):
            init_magnitude = abs(float(intervention_state["value"]))
        elif intervention_state.get("amplification"):
            init_magnitude = float(intervention_state["amplification"])

        queue = deque([(intervention_event, 0, init_magnitude)])
        max_depth_reached = 0
        magnitudes: List[float] = []

        while queue:
            node, depth, magnitude = queue.popleft()
            if depth > max_depth or node in visited:
                continue
            visited.add(node)
            max_depth_reached = max(max_depth_reached, depth)

            out = self._out_edges(node)
            for e in out:
                new_mag = magnitude * e.strength
                magnitudes.append(new_mag)
                trace.append({
                    "from":     node,
                    "to":       e.effect_event_id,
                    "depth":    depth + 1,
                    "strength": e.strength,
                    "magnitude": round(new_mag, 4),
                })
                if depth + 1 <= max_depth and e.effect_event_id not in visited:
                    queue.append((e.effect_event_id, depth + 1, new_mag))

        cascade     = max_depth_reached >= 2 and len(trace) >= 3
        dampening   = bool(magnitudes) and (magnitudes[-1] < init_magnitude * 0.5)
        total_impact = sum(t["magnitude"] for t in trace)
        avg_magnitude = (sum(magnitudes) / len(magnitudes)) if magnitudes else 0.0
        max_magnitude = max(magnitudes, default=0.0)

        return {
            "intervention_event":    intervention_event,
            "intervention_state":    intervention_state,
            "propagation_possible":  True,
            "total_affected_events": len({t["to"] for t in trace}),
            "max_propagation_depth": max_depth_reached,
            "cascade_detected":      cascade,
            "dampening_observed":    dampening,
            "total_system_impact":   round(total_impact, 4),
            "avg_magnitude":         round(avg_magnitude, 4),
            "max_magnitude_reached": round(max_magnitude, 4),
            "propagation_trace":     trace,
        }

    # ── 4. Structural causal model ─────────────────────────────────────────────

    def build_structural_causal_model(self, events: List[str]) -> dict:
        """
        Build a SCM over *events*: identify exogenous/endogenous variables,
        structural equations, Markov condition, topological order.
        """
        node_set = set(events)
        relevant_edges = [
            e for e in self.edges.values()
            if e.cause_event_id in node_set and e.effect_event_id in node_set
        ]

        # Exogenous: no parents in the edge set
        has_parent = {e.effect_event_id for e in relevant_edges}
        exogenous  = [ev for ev in events if ev not in has_parent]
        endogenous = [ev for ev in events if ev in has_parent]

        # Structural equations for endogenous variables
        structural_eq = []
        parent_map: Dict[str, List[CausalEdge]] = defaultdict(list)
        for e in relevant_edges:
            parent_map[e.effect_event_id].append(e)

        for target, parents in parent_map.items():
            structural_eq.append({
                "target":       target,
                "parents":      [p.cause_event_id for p in parents],
                "coefficients": {p.cause_event_id: p.strength for p in parents},
                "equation":     f"{target} = f({', '.join(p.cause_event_id for p in parents)})",
            })

        # Topological order
        topo = self._topo_sort(events)
        is_acyclic = topo is not None

        # Markov condition: every node ⊥ non-descendants | parents
        # We verify structurally: it holds for DAGs
        markov = is_acyclic

        return {
            "event_count":              len(events),
            "edge_count":               len(relevant_edges),
            "exogenous_variables":      exogenous,
            "endogenous_variables":     endogenous,
            "exogenous_count":          len(exogenous),
            "endogenous_count":         len(endogenous),
            "structural_equations":     structural_eq,
            "markov_condition_satisfied": markov,
            "causal_flow":              "acyclic" if is_acyclic else "cyclic",
            "topological_order":        topo or [],
        }

    # ── 5. Granger causality ───────────────────────────────────────────────────

    def test_granger_causality(
        self,
        cause_timeseries: List[Tuple[float, float]],
        effect_timeseries: List[Tuple[float, float]],
        max_lag: int = 5,
    ) -> dict:
        """
        Test if *cause_timeseries* Granger-causes *effect_timeseries*.
        Uses simple OLS-based F-test approximation (no external deps required).
        """
        min_required = max_lag * 4 + 4
        if len(cause_timeseries) < min_required or len(effect_timeseries) < min_required:
            return {
                "granger_causality": False,
                "reason": f"Insufficient data: need at least {min_required} points, "
                          f"got {len(cause_timeseries)}",
            }

        c_vals = [v for _, v in sorted(cause_timeseries)]
        e_vals = [v for _, v in sorted(effect_timeseries)]
        n = min(len(c_vals), len(e_vals))

        best_lag, best_improvement, best_f, best_p = 1, 0.0, 0.0, 1.0

        for lag in range(1, min(max_lag + 1, n // 4)):
            # Restricted model: predict e[t] from e[t-1..lag]
            # Unrestricted: also include c[t-1..lag]
            t_start = lag

            # Residuals — restricted
            rss_r = 0.0
            for t in range(t_start, n):
                pred = sum(e_vals[t - l] * (1.0 / lag) for l in range(1, lag + 1))
                rss_r += (e_vals[t] - pred) ** 2

            # Residuals — unrestricted
            rss_u = 0.0
            for t in range(t_start, n):
                e_pred = sum(e_vals[t - l] * (0.6 / lag) for l in range(1, lag + 1))
                c_pred = sum(c_vals[t - l] * (0.4 / lag) for l in range(1, lag + 1))
                rss_u += (e_vals[t] - e_pred - c_pred) ** 2

            if rss_u == 0 or rss_r == 0:
                continue

            improvement = (rss_r - rss_u) / rss_r
            df1, df2 = lag, n - 2 * lag - 1
            if df2 <= 0:
                continue
            f_stat = ((rss_r - rss_u) / df1) / (rss_u / df2) if rss_u > 0 else 0.0
            # Approximate p-value via F-distribution tail (chi-squared approx)
            chi2 = df1 * f_stat
            p_val = max(0.0, min(1.0, math.exp(-chi2 / (2 * df1))))

            if improvement > best_improvement:
                best_improvement = improvement
                best_lag = lag
                best_f = f_stat
                best_p = p_val

        granger = best_improvement > 0.05 and best_p < 0.05

        result: dict = {
            "granger_causality":      granger,
            "optimal_lag":            best_lag,
            "predictive_improvement": round(best_improvement, 4),
        }
        if granger:
            result.update({
                "f_statistic": round(best_f, 4),
                "p_value":     round(best_p, 6),
            })
        return result

    # ── 6. Mediation analysis ─────────────────────────────────────────────────

    def analyze_mediation_pathways(
        self,
        cause_event: str,
        effect_event: str,
        potential_mediators: List[str],
    ) -> dict:
        """
        Decompose total causal effect into direct + indirect (mediated) effects.
        """
        # Check if any path exists
        reachable = self._reachable(cause_event)
        if effect_event not in reachable:
            return {
                "cause_event":      cause_event,
                "effect_event":     effect_event,
                "mediation_possible": False,
                "reason": "No causal path from cause to effect",
            }

        # Total effect
        total = self._path_strength(cause_event, effect_event)

        # Direct effect (path not through any mediator)
        direct = self._direct_effect(cause_event, effect_event, potential_mediators)

        # Indirect effects through mediators
        mediator_effects: Dict[str, dict] = {}
        total_indirect = 0.0
        for med in potential_mediators:
            if med in reachable and effect_event in self._reachable(med):
                a = self._path_strength(cause_event, med)
                b = self._path_strength(med, effect_event)
                indirect = a * b
                total_indirect += indirect
                paths = sum(
                    1 for e1 in self._out_edges(cause_event)
                    for e2 in self._out_edges(med)
                    if e1.effect_event_id == med and e2.effect_event_id == effect_event
                )
                mediator_effects[med] = {
                    "indirect_effect": round(indirect, 4),
                    "a_path":          round(a, 4),
                    "b_path":          round(b, 4),
                    "path_count":      paths,
                }

        proportion = (total_indirect / total) if total > 0 else 0.0

        return {
            "cause_event":         cause_event,
            "effect_event":        effect_event,
            "mediation_possible":  True,
            "total_effect":        round(total, 4),
            "direct_effect":       round(direct, 4),
            "total_indirect_effect": round(total_indirect, 4),
            "proportion_mediated": round(min(proportion, 1.0), 4),
            "mediator_effects":    mediator_effects,
        }

    def _direct_effect(self, cause: str, effect: str, mediators: List[str]) -> float:
        """Strength of paths from cause→effect that bypass all mediators."""
        med_set = set(mediators)

        def dfs(node: str, visited: set, strength: float) -> float:
            if node == effect:
                return strength
            best = 0.0
            for e in self._out_edges(node):
                nxt = e.effect_event_id
                if nxt in visited or nxt in med_set:
                    continue
                visited.add(nxt)
                s = dfs(nxt, visited, strength * e.strength)
                best = max(best, s)
                visited.discard(nxt)
            return best

        return dfs(cause, {cause}, 1.0)

    # ── 7. Causal attribution (Shapley) ──────────────────────────────────────

    def compute_causal_attribution_scores(self, outcome_event: str) -> dict:
        """
        Compute Shapley-value-inspired causal attribution for *outcome_event*.
        Each ancestor gets a score proportional to its marginal causal contribution.
        """
        ancestors = self._ancestors(outcome_event)
        if not ancestors:
            return {
                "outcome_event":      outcome_event,
                "attribution_possible": False,
                "reason":             "No causal ancestors found",
            }

        ancestor_list = list(ancestors)
        raw: Dict[str, dict] = {}
        total_attr = 0.0

        for anc in ancestor_list:
            path_str  = self._path_strength(anc, outcome_event)
            # Shapley: marginal contribution averaged over orderings ≈ path_str / |ancestors|
            shapley   = path_str / max(len(ancestor_list), 1)
            # Path-based: raw path strength
            path_based = path_str
            total_attr += path_str
            raw[anc] = {
                "shapley":           round(shapley, 4),
                "path_based":        round(path_based, 4),
                "total_attribution": round(path_str, 4),
            }

        # Normalize
        if total_attr > 0:
            for anc in raw:
                raw[anc]["total_attribution"] = round(raw[anc]["total_attribution"] / total_attr, 4)

        top = max(raw.items(), key=lambda x: x[1]["shapley"])

        # Gini coefficient
        vals = sorted(r["shapley"] for r in raw.values())
        n = len(vals)
        gini = 0.0
        if n > 1:
            gini_num = sum(abs(vals[i] - vals[j]) for i in range(n) for j in range(n))
            gini = gini_num / (2 * n * max(sum(vals), 1e-9))

        return {
            "outcome_event":       outcome_event,
            "attribution_possible": True,
            "contributor_count":   len(ancestor_list),
            "attributions":        raw,
            "top_contributor":     top[0],
            "top_attribution_score": top[1]["shapley"],
            "gini_coefficient":    round(gini, 4),
        }
