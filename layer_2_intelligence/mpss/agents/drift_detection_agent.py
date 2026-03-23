"""
DriftDetectionAgent (MPSS-007, MPSS-004)
Tracks narrative position changes over time using the Narrative Drift Engine.
In production, content_npv comes from real content embeddings.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from layer_2_intelligence.mpss.models import MPSSRegistry, NarrativePositionVector, DriftRecord
from layer_2_intelligence.mpss.scoring_engine import NarrativeDriftEngine


@dataclass
class DriftReport:
    records:       List[DriftRecord] = field(default_factory=list)
    total_drifted: int               = 0
    flags:         List[str]         = field(default_factory=list)

    def describe(self) -> dict:
        return {
            "agent":         "DriftDetectionAgent",
            "records":       len(self.records),
            "total_drifted": self.total_drifted,
            "flags":         self.flags,
        }


class DriftDetectionAgent:
    """Applies NDE drift updates and summarises narrative movement."""

    DEFAULT_ALPHA = 0.20

    def __init__(self, registry: MPSSRegistry) -> None:
        self.registry = registry
        self.engine   = NarrativeDriftEngine(registry)
        self._result: Optional[DriftReport] = None

    def run(self) -> DriftReport:
        """
        Simulate drift by applying a slight perturbation to each outlet's
        existing position (±3 per axis, wrapping at bounds).  In production,
        content_npv is derived from real content embeddings.
        """
        records: List[DriftRecord] = []
        flags:   List[str]         = []

        for oid, outlet in self.registry.outlets.items():
            base = outlet.npv.as_list()
            # Deterministic perturbation: each axis shifts by a fixed small delta
            perturb = [min(100.0, max(-100.0, v + (idx % 3 - 1) * 3.0)) for idx, v in enumerate(base)]
            content_npv = NarrativePositionVector.from_list(perturb, confidence=0.75)
            rec = self.engine.apply_drift(oid, content_npv, alpha=self.DEFAULT_ALPHA)
            records.append(rec)
            if rec.drifted:
                flags.append(f"DRIFT_DETECTED:{oid}:delta={rec.delta_magnitude}")

        total_drifted = sum(1 for r in records if r.drifted)
        self._result  = DriftReport(records, total_drifted, flags)
        return self._result

    def apply_real_drift(
        self,
        outlet_id: str,
        content_npv: NarrativePositionVector,
        alpha: float = DEFAULT_ALPHA,
    ) -> DriftRecord:
        """Public API for production use with real content embeddings."""
        return self.engine.apply_drift(outlet_id, content_npv, alpha)

    def most_drifted(self, top_n: int = 3) -> List[Tuple[str, float]]:
        """Return top-n outlets by drift magnitude."""
        return sorted(
            [(k, v.delta_magnitude) for k, v in self.registry.drift_records.items()],
            key=lambda x: x[1], reverse=True,
        )[:top_n]

    def describe(self) -> dict:
        if self._result:
            return self._result.describe()
        return {"agent": "DriftDetectionAgent", "status": "not_run"}
