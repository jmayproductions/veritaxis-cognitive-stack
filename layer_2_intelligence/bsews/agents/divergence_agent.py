"""DivergenceAgent — computes CPDS; measures mainstream vs non-mainstream disparity."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Tuple

from layer_2_intelligence.bsews.scoring_engine import DivergenceEngine
from layer_2_intelligence.bsews.models import BSEWSRegistry


@dataclass
class DivergenceReport:
    computed: List[Tuple[str, float]]
    high_divergence: List[str]
    mainstream_dominated: List[str]
    flags: List[str] = field(default_factory=list)


class DivergenceAgent:
    KEY = "divergence"

    def __init__(self, reg: BSEWSRegistry) -> None:
        self._engine = DivergenceEngine(reg)
        self._reg    = reg

    def run(self) -> DivergenceReport:
        for sid in list(self._reg.cpds_records):
            self._engine.compute_cpds(sid)
        ranked         = self._engine.rank_by_divergence()
        high_div       = self._engine.high_divergence(70.0)
        ms_dominated   = [sid for sid, r in self._reg.cpds_records.items()
                          if r.cpds_normalized < 40.0]
        flags: List[str] = []
        if len(high_div) >= 2:
            flags.append("HIGH_CROSS_PLATFORM_DIVERGENCE_CLUSTER")
        return DivergenceReport(
            computed             = ranked,
            high_divergence      = high_div,
            mainstream_dominated = ms_dominated,
            flags                = flags,
        )

    def describe(self) -> dict:
        return {
            "agent":   "DivergenceAgent",
            "key":     self.KEY,
            "role":    "Measure disparity between mainstream (T1-2) and non-mainstream (T3-5) discussion",
            "methods": ["compute_cpds", "rank_by_divergence", "high_divergence"],
        }
