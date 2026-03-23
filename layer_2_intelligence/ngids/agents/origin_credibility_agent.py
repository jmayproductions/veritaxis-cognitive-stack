"""OriginCredibilityAgent — compute NOCr, surface low-credibility origins."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Tuple

from layer_2_intelligence.ngids.scoring_engine import NOCrEngine
from layer_2_intelligence.ngids.models import NGIDSRegistry


@dataclass
class CredibilityReport:
    scored: List[Tuple[str, float]]
    low_credibility: List[str]
    high_credibility: List[str]
    flags: List[str] = field(default_factory=list)


class OriginCredibilityAgent:
    KEY = "origin_credibility"

    def __init__(self, reg: NGIDSRegistry) -> None:
        self._engine = NOCrEngine(reg)
        self._reg    = reg

    def run(self) -> CredibilityReport:
        for nid in list(self._reg.nocr_scores):
            self._engine.compute_nocr(nid)
        ranked   = self._engine.rank_by_credibility()
        low_cred = self._engine.low_credibility_origins(40.0)
        high_cred = [nid for nid, score in ranked if score >= 70.0]
        flags: List[str] = []
        if len(low_cred) >= 3:
            flags.append("SYSTEMIC_LOW_CREDIBILITY_DETECTION")
        return CredibilityReport(
            scored           = ranked,
            low_credibility  = low_cred,
            high_credibility = high_cred,
            flags            = flags,
        )

    def describe(self) -> dict:
        return {
            "agent":   "OriginCredibilityAgent",
            "key":     self.KEY,
            "role":    "Score narrative origin credibility (NOCr); flag low-credibility sources",
            "methods": ["compute_nocr", "rank_by_credibility", "low_credibility_origins"],
        }
