"""
MPSS — Media Platform Spectrum System
Top-level facade exposing the full MPSS pipeline.

Usage:
    m = MPSSSystem()
    m.load()
    print(m.summary())
    entry = m.to_veritaxis_registry_entry()
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from layer_2_intelligence.mpss.models import (
    MPSSRegistry,
    MediaOutlet,
    NarrativePositionVector,
    ClusterRecord,
    CSISScore,
    DriftRecord,
)
from layer_2_intelligence.mpss.data_loader import populate_mpss_registry
from layer_2_intelligence.mpss.scoring_engine import MPSSEngine
from layer_2_intelligence.mpss.agents import (
    SpectrumInitializerAgent,
    DriftDetectionAgent,
    ClusterAgent,
    InteractionAgent,
    ValidationAgent,
)


class MPSSSystem:
    """Media Platform Spectrum System — primary access point."""

    def __init__(self) -> None:
        self.registry: Optional[MPSSRegistry] = None
        self.engine:   Optional[MPSSEngine]   = None
        self._agents:  Dict[str, object]      = {}

    def load(self, verbose: bool = True) -> "MPSSSystem":
        """Seed registry, run 5-agent pipeline, build engine."""
        self.registry = populate_mpss_registry()

        self._agents = {
            "spectrum_initializer": SpectrumInitializerAgent(self.registry),
            "drift_detection":      DriftDetectionAgent(self.registry),
            "cluster":              ClusterAgent(self.registry),
            "interaction":          InteractionAgent(self.registry),
            "validation":           ValidationAgent(self.registry),
        }

        # Pipeline order per MPSS-007
        self._agents["spectrum_initializer"].run()
        self._agents["drift_detection"].run()
        self._agents["cluster"].run()
        self._agents["interaction"].run()
        self._agents["validation"].run()

        self.engine = MPSSEngine(self.registry)

        if verbose:
            s = self.registry.summary()
            print(
                f"[MPSS] Loaded: {s['outlets']} outlets | {s['clusters']} clusters"
                f" | {s['csis_pairs']} CSIS pairs"
            )
        return self

    @property
    def agents(self) -> Dict[str, object]:
        return self._agents

    # ── NPV / outlet queries ──────────────────────────────────────────────────

    def npv(self, outlet_id: str) -> NarrativePositionVector:
        return self.registry.outlets[outlet_id].npv  # type: ignore[union-attr]

    def outlet(self, outlet_id: str) -> MediaOutlet:
        return self.registry.outlets[outlet_id]  # type: ignore[union-attr]

    def rank_by_magnitude(self) -> List[Tuple[str, float]]:
        """Rank all outlets by NPV magnitude (most extreme first)."""
        return self.engine.rank_by_magnitude()  # type: ignore[union-attr]

    # ── Cluster queries ───────────────────────────────────────────────────────

    def clusters(self) -> List[ClusterRecord]:
        return list(self.registry.clusters.values())  # type: ignore[union-attr]

    def cluster_for(self, outlet_id: str) -> Optional[ClusterRecord]:
        return self.registry.get_cluster_for_outlet(outlet_id)  # type: ignore[union-attr]

    def outlet_cluster_map(self) -> Dict[str, str]:
        return self._agents["cluster"].outlet_cluster_map()  # type: ignore[attr-defined]

    # ── CSIS queries ──────────────────────────────────────────────────────────

    def csis(self, outlet_a: str, outlet_b: str) -> Optional[CSISScore]:
        pair_id = f"{outlet_a}::{outlet_b}"
        return self.registry.csis_scores.get(pair_id)  # type: ignore[union-attr]

    def rank_by_csis(self) -> List[Tuple[str, float]]:
        return self.engine.csis.rank_by_csis()  # type: ignore[union-attr]

    def echo_chambers(self, threshold: float = 20.0) -> List[str]:
        return self.engine.csis.echo_chamber_pairs(threshold)  # type: ignore[union-attr]

    def active_discourse(self, threshold: float = 50.0) -> List[str]:
        return self.engine.csis.active_discourse_pairs(threshold)  # type: ignore[union-attr]

    def mean_csis(self) -> float:
        return self.engine.mean_csis()  # type: ignore[union-attr]

    # ── Drift queries ─────────────────────────────────────────────────────────

    def drift_records(self) -> List[DriftRecord]:
        return list(self.registry.drift_records.values())  # type: ignore[union-attr]

    def most_drifted(self, top_n: int = 3) -> List[Tuple[str, float]]:
        return self._agents["drift_detection"].most_drifted(top_n)  # type: ignore[attr-defined]

    # ── Validation ────────────────────────────────────────────────────────────

    def validation(self):
        return self._agents["validation"].run()  # type: ignore[attr-defined]

    # ── Summary + integration ─────────────────────────────────────────────────

    def summary(self) -> dict:
        eng = self.engine.summary()  # type: ignore[union-attr]
        val = self._agents["validation"].describe()  # type: ignore[attr-defined]
        return {**eng, "validation": val}

    def to_veritaxis_registry_entry(self) -> dict:
        s   = self.registry.summary()  # type: ignore[union-attr]
        mag = self.rank_by_magnitude()
        return {
            "module_id":   "mpss",
            "version":     "1.0.0",
            "description": (
                "Media Platform Spectrum System — baseline NPV positioning for "
                "legacy, digital, independent, and influencer media outlets."
            ),
            "agents": {name: ag.describe() for name, ag in self._agents.items()},  # type: ignore[attr-defined]
            "algorithms": {
                "NPV":           "6D vector (-100 to +100): Economic, Governance, Cultural, Global, InstitutionalTrust, NarrativeStyle",
                "NDE":           "NPV_t = NPV_base*(1-alpha) + NPV_content*alpha  (alpha 0.1–0.3)",
                "ClusterMapper": "K-means on NPV space (k=4 default); cohesion = 100 - avg_intra_distance/4",
                "CSIS":          "(CrossCitations + Debates + SharedTopics - PolarizationDistance) / 2  → 0–100",
            },
            "stats": {
                **s,
                "most_extreme_outlet": mag[0][0] if mag else None,
                "mean_csis":           self.mean_csis(),
            },
            "integration_targets": ["msis", "ceks", "geofin", "wfls", "msc", "fallax_core"],
        }
