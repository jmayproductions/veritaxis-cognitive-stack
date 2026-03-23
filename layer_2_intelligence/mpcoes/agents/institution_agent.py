"""mpcoes/agents/institution_agent.py — InstitutionAgent: tracks Institutional Capture Score."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from ..models import MPCOESRegistry, ICSLevel
from ..scoring_engine import ICSEngine


@dataclass
class ICSReport:
    event_id: str
    ics_score: float
    ics_level: ICSLevel
    component_breakdown: Dict[str, float]
    dominant_capture: bool
    interpretation: str


class InstitutionAgent:
    KEY = "institution"
    DESCRIPTION = (
        "Tracks Institutional Capture Score (ICS) measuring how regulatory bodies, "
        "leadership structures, and funding flows shifted post-event. "
        "Formula: (RegulatoryShift + LeadershipChange + FundingShift + PolicyAlignment) / 4. "
        "Tracks systemic takeover, not just market capture."
    )

    _INTERPRETATIONS = {
        ICSLevel.LOW: "Minimal institutional change — existing structures largely preserved.",
        ICSLevel.MODERATE: "Partial institutional shift — some regulatory and leadership changes occurred.",
        ICSLevel.HIGH: "High institutional capture — significant regulatory and funding realignment persisted.",
        ICSLevel.DOMINANT: "Dominant capture — institutions were fundamentally restructured to serve consolidating interests.",
    }

    def __init__(self, registry: MPCOESRegistry) -> None:
        self._engine = ICSEngine(registry)
        self._reg = registry
        self._reports: Dict[str, ICSReport] = {}

    def describe(self) -> dict:
        return {
            "agent": self.KEY,
            "function": self.DESCRIPTION,
            "formula": "ICS = (RS + LC + FS + PA) / 4",
            "output": "ICSReport per event — Institutional Capture Score data unit",
        }

    def run(self) -> Dict[str, ICSReport]:
        for event_id in self._reg.ics_records:
            r = self._engine.compute_ics(event_id)
            self._reports[event_id] = ICSReport(
                event_id=event_id,
                ics_score=r.ics_score,
                ics_level=r.ics_level,
                component_breakdown={
                    "regulatory_shift": r.regulatory_shift,
                    "leadership_change": r.leadership_change,
                    "funding_shift": r.funding_shift,
                    "policy_alignment": r.policy_alignment,
                },
                dominant_capture=r.ics_level == ICSLevel.DOMINANT,
                interpretation=self._INTERPRETATIONS[r.ics_level],
            )
        return self._reports

    def get_report(self, event_id: str) -> ICSReport:
        return self._reports[event_id]

    def rank(self) -> List[Tuple[str, float]]:
        return self._engine.rank_by_ics()

    def dominant_captures(self) -> List[str]:
        return [eid for eid, r in self._reports.items() if r.dominant_capture]
