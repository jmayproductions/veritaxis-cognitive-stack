"""mpcoes/agents/window_agent.py — WindowAgent: tracks Opportunity Window Duration."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from ..models import MPCOESRegistry, OWDClassification
from ..scoring_engine import OWDEngine


@dataclass
class OWDReport:
    event_id: str
    owd_days: int
    owd_classification: OWDClassification
    owd_weighted: float
    owd_weight: float
    exploitation_potential: str


class WindowAgent:
    KEY = "window"
    DESCRIPTION = (
        "Tracks Opportunity Window Duration (OWD) — how long a system remained "
        "exploitable after disruption. Longer windows yield greater consolidation potential. "
        "Classification: Flash (≤7d), Short (8–90d), Medium (91–365d), Long (>365d). "
        "Weight multipliers: 0.25 / 0.50 / 0.75 / 1.00."
    )

    _EXPLOITATION = {
        OWDClassification.FLASH: "Minimal exploitation window — rapid stabilization limited power capture.",
        OWDClassification.SHORT: "Short window — partial exploitation before systemic stabilization.",
        OWDClassification.MEDIUM: "Medium window — significant restructuring opportunity before normalization.",
        OWDClassification.LONG: "Extended window — maximum exploitation potential; deep structural capture possible.",
    }

    def __init__(self, registry: MPCOESRegistry) -> None:
        self._engine = OWDEngine(registry)
        self._reg = registry
        self._reports: Dict[str, OWDReport] = {}

    def describe(self) -> dict:
        return {
            "agent": self.KEY,
            "function": self.DESCRIPTION,
            "classification": {c.value: w for c, w in [
                (OWDClassification.FLASH, "≤7 days / weight 0.25"),
                (OWDClassification.SHORT, "8–90 days / weight 0.50"),
                (OWDClassification.MEDIUM, "91–365 days / weight 0.75"),
                (OWDClassification.LONG, ">365 days / weight 1.00"),
            ]},
            "output": "OWDReport per event — Opportunity Window Duration data unit",
        }

    def run(self) -> Dict[str, OWDReport]:
        for event_id in self._reg.owd_records:
            r = self._engine.compute_owd(event_id)
            self._reports[event_id] = OWDReport(
                event_id=event_id,
                owd_days=r.owd_days,
                owd_classification=r.owd_classification,
                owd_weighted=r.owd_weighted,
                owd_weight=r.owd_weight,
                exploitation_potential=self._EXPLOITATION[r.owd_classification],
            )
        return self._reports

    def get_report(self, event_id: str) -> OWDReport:
        return self._reports[event_id]

    def rank_by_days(self) -> List[Tuple[str, int]]:
        return self._engine.rank_by_owd_days()

    def long_windows(self) -> List[str]:
        return self._engine.long_windows()
