"""SuppressionModelAgent — estimates SLM with uncertainty; flags elevated signals."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Tuple

from layer_2_intelligence.bsews.scoring_engine import SuppressionEngine
from layer_2_intelligence.bsews.models import BSEWSRegistry, SLMLevel


@dataclass
class SLMReport:
    computed: List[Tuple[str, float]]
    elevated_likelihood: List[str]
    unlikely: List[str]
    flags: List[str] = field(default_factory=list)


class SuppressionModelAgent:
    KEY = "suppression_model"

    def __init__(self, reg: BSEWSRegistry) -> None:
        self._engine = SuppressionEngine(reg)
        self._reg    = reg

    def run(self) -> SLMReport:
        for sid in list(self._reg.slm_records):
            self._engine.compute_slm(sid)
        ranked   = self._engine.rank_by_slm()
        elevated = self._engine.elevated_suppression(50.0)
        unlikely = [sid for sid, r in self._reg.slm_records.items()
                    if r.slm_level == SLMLevel.UNLIKELY]
        flags: List[str] = []
        if len(elevated) >= 3:
            flags.append("SYSTEMIC_SUPPRESSION_PATTERN_DETECTED")
        return SLMReport(
            computed             = ranked,
            elevated_likelihood  = elevated,
            unlikely             = unlikely,
            flags                = flags,
        )

    def describe(self) -> dict:
        return {
            "agent":   "SuppressionModelAgent",
            "key":     self.KEY,
            "role":    "Estimate SLM from CGI + CPDS + topic_sensitivity + affiliation_exposure",
            "methods": ["compute_slm", "rank_by_slm", "elevated_suppression"],
            "note":    "Correlational only — requires corroboration and audit before attribution",
        }
