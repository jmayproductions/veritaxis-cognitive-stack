"""SCISScoringAgent — MSC-008: Soft Colonial Influence Score aggregation."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
from ..models import MSCRegistry, SCISScore, SCISSeverity
from ..scoring_engine import SCISEngine, SCISReport


@dataclass
class SCISSummaryReport:
    ranked_cases:        List[Tuple[str, float]]   # (case_id, scis)
    entrenched_cases:    List[str]
    mean_scis:           float
    dominant_axis:       str
    axis_distribution:   Dict[str, int]
    cross_module_flags:  Dict[str, List[str]]
    total_cases:         int

    def summary(self) -> Dict:
        return {
            "total_cases":     self.total_cases,
            "mean_scis":       self.mean_scis,
            "entrenched":      self.entrenched_cases,
            "dominant_axis":   self.dominant_axis,
            "axis_dist":       self.axis_distribution,
        }


class SCISScoringAgent:
    """Aggregates SCIS scores, produces rankings, and cross-module flags."""

    def __init__(self, registry: MSCRegistry):
        self.registry = registry
        self.engine   = SCISEngine(registry)

    # ── Single case ───────────────────────────────────────────────────────────

    def score(self, case_id: str) -> Optional[SCISScore]:
        return self.engine.compute_scis(case_id)

    def full_report(self, case_id: str) -> Optional[SCISReport]:
        return self.engine.full_report(case_id)

    # ── Portfolio analysis ────────────────────────────────────────────────────

    def summary_report(self) -> SCISSummaryReport:
        ranked = self.engine.rank_by_scis()
        entrenched = [sid for sid, s in self.registry.scis_scores.items()
                      if s.severity == SCISSeverity.ENTRENCHED]
        mean_scis = 0.0
        if self.registry.scis_scores:
            mean_scis = round(
                sum(s.raw_scis for s in self.registry.scis_scores.values())
                / len(self.registry.scis_scores),
                2,
            )
        axis_dist = self.engine.dominant_axis_distribution()
        dominant  = max(axis_dist, key=lambda k: axis_dist[k]) if axis_dist else "N/A"
        cross     = self.engine.cross_module_flags()

        return SCISSummaryReport(
            ranked_cases=ranked,
            entrenched_cases=entrenched,
            mean_scis=mean_scis,
            dominant_axis=dominant,
            axis_distribution=axis_dist,
            cross_module_flags=cross,
            total_cases=len(self.registry.scis_scores),
        )

    def rank_by_scis(self) -> List[Tuple[str, float]]:
        return self.engine.rank_by_scis()

    def entrenched_cases(self) -> List[str]:
        return [sid for sid, s in self.registry.scis_scores.items()
                if s.severity == SCISSeverity.ENTRENCHED]

    def influence_map(self):
        return self.engine.compute_influence_map()

    def cross_module_flags(self) -> Dict[str, List[str]]:
        return self.engine.cross_module_flags()

    # ── Threshold queries ─────────────────────────────────────────────────────

    def cases_above(self, threshold: float) -> List[Tuple[str, float]]:
        return [(cid, s) for cid, s in self.engine.rank_by_scis()
                if s >= threshold]

    def highest_scis(self) -> Optional[Tuple[str, float]]:
        ranked = self.engine.rank_by_scis()
        return ranked[0] if ranked else None

    def lowest_scis(self) -> Optional[Tuple[str, float]]:
        ranked = self.engine.rank_by_scis()
        return ranked[-1] if ranked else None
