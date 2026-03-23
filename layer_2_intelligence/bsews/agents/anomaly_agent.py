"""AnomalyAgent — runs ADE for all signals, surfaces high-anomaly outliers."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Tuple

from layer_2_intelligence.bsews.scoring_engine import AnomalyEngine
from layer_2_intelligence.bsews.models import BSEWSRegistry


@dataclass
class AnomalyReport:
    computed: List[Tuple[str, float]]
    high_anomaly: List[str]
    flags: List[str] = field(default_factory=list)


class AnomalyAgent:
    KEY = "anomaly"

    def __init__(self, reg: BSEWSRegistry) -> None:
        self._engine = AnomalyEngine(reg)
        self._reg    = reg

    def run(self) -> AnomalyReport:
        for sid in list(self._reg.anomaly_records):
            self._engine.compute_anomaly(sid)
        ranked      = self._engine.rank_by_anomaly()
        high_anom   = [sid for sid, score in ranked if score > 80]
        flags: List[str] = []
        if len(high_anom) >= 2:
            flags.append("MULTIPLE_HIGH_ANOMALY_SIGNALS")
        return AnomalyReport(computed=ranked, high_anomaly=high_anom, flags=flags)

    def describe(self) -> dict:
        return {
            "agent":   "AnomalyAgent",
            "key":     self.KEY,
            "role":    "Compute ADE metrics (content, engagement, source rarity) for all signals",
            "methods": ["compute_anomaly", "rank_by_anomaly"],
        }
