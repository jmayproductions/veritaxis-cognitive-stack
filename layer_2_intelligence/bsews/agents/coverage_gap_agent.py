"""CoverageGapAgent — calculates CGI for all signals, surfaces under-coverage."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Tuple

from layer_2_intelligence.bsews.scoring_engine import CoverageGapEngine
from layer_2_intelligence.bsews.models import BSEWSRegistry


@dataclass
class CGIReport:
    computed: List[Tuple[str, float]]
    significant_gaps: List[str]
    extreme_gaps: List[str]
    flags: List[str] = field(default_factory=list)


class CoverageGapAgent:
    KEY = "coverage_gap"

    def __init__(self, reg: BSEWSRegistry) -> None:
        self._engine = CoverageGapEngine(reg)
        self._reg    = reg

    def run(self) -> CGIReport:
        for sid in list(self._reg.cgi_records):
            self._engine.compute_cgi(sid)
        ranked    = self._engine.rank_by_gap()
        sig_gaps  = self._engine.significant_gaps(50.0)
        extr_gaps = self._engine.extreme_gaps(80.0)
        flags: List[str] = []
        if sig_gaps:
            flags.append(f"SIGNIFICANT_COVERAGE_GAPS_DETECTED:{','.join(sig_gaps)}")
        return CGIReport(
            computed       = ranked,
            significant_gaps = sig_gaps,
            extreme_gaps   = extr_gaps,
            flags          = flags,
        )

    def describe(self) -> dict:
        return {
            "agent":   "CoverageGapAgent",
            "key":     self.KEY,
            "role":    "Quantify mismatch between signal importance and mainstream coverage (CGI)",
            "methods": ["compute_cgi", "rank_by_gap", "significant_gaps", "extreme_gaps"],
        }
