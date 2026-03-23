"""
InteractionAgent (MPSS-007, MPSS-006)
Maintains Cross-Spectrum Interaction Scores and flags echo chambers.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from layer_2_intelligence.mpss.models import MPSSRegistry, CSISScore
from layer_2_intelligence.mpss.scoring_engine import CSISEngine


@dataclass
class InteractionReport:
    pairs_computed:   List[str] = field(default_factory=list)
    echo_chambers:    List[str] = field(default_factory=list)
    active_discourse: List[str] = field(default_factory=list)
    flags:            List[str] = field(default_factory=list)

    def describe(self) -> dict:
        return {
            "agent":            "InteractionAgent",
            "pairs_computed":   len(self.pairs_computed),
            "echo_chambers":    len(self.echo_chambers),
            "active_discourse": len(self.active_discourse),
            "flags":            self.flags,
        }


class InteractionAgent:
    """Recomputes CSIS from live NPVs and classifies cross-spectrum behaviour."""

    ECHO_THRESHOLD      = 20.0
    DISCOURSE_THRESHOLD = 50.0

    def __init__(self, registry: MPSSRegistry) -> None:
        self.registry = registry
        self.engine   = CSISEngine(registry)
        self._result: Optional[InteractionReport] = None

    def run(self) -> InteractionReport:
        """Recompute all seeded pairs using current NPVs (post-drift)."""
        pairs_computed: List[str] = []
        flags:          List[str] = []

        for pair_id, score in list(self.registry.csis_scores.items()):
            updated = self.engine.compute_csis(
                outlet_a        = score.outlet_a,
                outlet_b        = score.outlet_b,
                cross_citations = score.cross_citations,
                debates         = score.debates,
                shared_topics   = score.shared_topics,
            )
            pairs_computed.append(pair_id)
            for flag in updated.flags:
                flags.append(f"{flag}:{pair_id}")

        echo_chambers    = self.engine.echo_chamber_pairs(self.ECHO_THRESHOLD)
        active_discourse = self.engine.active_discourse_pairs(self.DISCOURSE_THRESHOLD)

        if pairs_computed and len(echo_chambers) > len(pairs_computed) * 0.5:
            flags.append("HIGH_ECHO_CHAMBER_PREVALENCE")

        self._result = InteractionReport(pairs_computed, echo_chambers, active_discourse, flags)
        return self._result

    def rank_pairs(self) -> List[Tuple[str, float]]:
        return self.engine.rank_by_csis()

    def describe(self) -> dict:
        if self._result:
            return self._result.describe()
        return {"agent": "InteractionAgent", "status": "not_run"}
