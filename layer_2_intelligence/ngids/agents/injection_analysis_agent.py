"""InjectionAnalysisAgent — compute NIS for all narratives, flag anomalies."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Tuple

from layer_2_intelligence.ngids.scoring_engine import NISEngine
from layer_2_intelligence.ngids.models import NGIDSRegistry


@dataclass
class NISReport:
    computed: List[Tuple[str, float]]
    likely_injected: List[str]
    likely_organic: List[str]
    mean_nis: float
    flags: List[str] = field(default_factory=list)


class InjectionAnalysisAgent:
    KEY = "injection_analysis"

    def __init__(self, reg: NGIDSRegistry) -> None:
        self._engine = NISEngine(reg)
        self._reg    = reg

    def run(self) -> NISReport:
        for nid in list(self._reg.nis_scores):
            self._engine.compute_nis(nid)
        ranked   = self._engine.rank_by_nis()
        injected = self._engine.likely_injected(50.0)
        organic  = self._engine.likely_organic(20.0)
        flags: List[str] = []
        if len(injected) > 3:
            flags.append("HIGH_INJECTION_PREVALENCE")
        return NISReport(
            computed        = ranked,
            likely_injected = injected,
            likely_organic  = organic,
            mean_nis        = self._engine.mean_nis(),
            flags           = flags,
        )

    def describe(self) -> dict:
        return {
            "agent":   "InjectionAnalysisAgent",
            "key":     self.KEY,
            "role":    "Compute NIS scores; identify coordinated injection patterns",
            "methods": ["compute_nis", "rank_by_nis", "likely_injected", "likely_organic"],
        }
