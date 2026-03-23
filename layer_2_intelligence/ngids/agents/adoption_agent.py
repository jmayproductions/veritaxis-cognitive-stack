"""AdoptionAgent — fit logistic NAC curves, classify velocity, rank reach."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Tuple

from layer_2_intelligence.ngids.scoring_engine import NACEngine
from layer_2_intelligence.ngids.models import NGIDSRegistry, NACClass


@dataclass
class AdoptionReport:
    curves_fitted: int
    viral: List[str]
    slow_burn: List[str]
    ranked_by_reach: List[Tuple[str, float]]
    flags: List[str] = field(default_factory=list)


class AdoptionAgent:
    KEY = "adoption"

    def __init__(self, reg: NGIDSRegistry) -> None:
        self._engine = NACEngine(reg)
        self._reg    = reg

    def run(self) -> AdoptionReport:
        for nid in list(self._reg.nac_curves):
            self._engine.get_curve(nid)   # recomputes velocity + reach in-place
        viral     = self._engine.viral_narratives()
        slow      = [nid for nid, c in self._reg.nac_curves.items()
                     if c.velocity_class == NACClass.SLOW_BURN]
        ranked    = self._engine.rank_by_reach()
        flags: List[str] = []
        if len(viral) >= 2:
            flags.append("MULTIPLE_VIRAL_NARRATIVES_ACTIVE")
        return AdoptionReport(
            curves_fitted   = len(self._reg.nac_curves),
            viral           = viral,
            slow_burn       = slow,
            ranked_by_reach = ranked,
            flags           = flags,
        )

    def describe(self) -> dict:
        return {
            "agent":   "AdoptionAgent",
            "key":     self.KEY,
            "role":    "Fit NAC logistic curves; classify viral/slow-burn/sustained velocity",
            "methods": ["get_curve", "classify_velocity", "rank_by_reach", "viral_narratives"],
        }
