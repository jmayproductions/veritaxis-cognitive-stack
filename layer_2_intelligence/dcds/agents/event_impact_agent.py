"""dcds/agents/event_impact_agent.py — EventImpactAgent: computes EISS for all events."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from ..models import DCDSRegistry, EISSLevel
from ..scoring_engine import EISSEngine


@dataclass
class EISSReport:
    event_id: str
    eiss_score: float
    eiss_level: EISSLevel
    top_components: Dict[str, float]
    impact_note: str


class EventImpactAgent:
    KEY = "event_impact"
    DESCRIPTION = "Computes Event Impact & Shock Score (EISS) across all registered events."

    def __init__(self, registry: DCDSRegistry) -> None:
        self._engine = EISSEngine(registry)
        self._reg = registry
        self._reports: Dict[str, EISSReport] = {}

    def describe(self) -> dict:
        return {
            "agent": self.KEY,
            "function": self.DESCRIPTION,
            "formula": "EISS = (HumanImpact + EconomicImpact + PoliticalImpact + SystemDisruption) / 4",
            "output": "EISSReport per event",
        }

    def run(self) -> Dict[str, EISSReport]:
        for event_id in self._reg.eiss_records:
            r = self._engine.compute_eiss(event_id)
            components = {
                "human_impact": r.human_impact,
                "economic_impact": r.economic_impact,
                "political_impact": r.political_impact,
                "system_disruption": r.system_disruption,
            }
            top_key = max(components, key=lambda k: components[k])
            self._reports[event_id] = EISSReport(
                event_id=event_id,
                eiss_score=r.eiss_score,
                eiss_level=r.eiss_level,
                top_components={top_key: components[top_key]},
                impact_note=f"Highest driver: {top_key.replace('_', ' ')} ({components[top_key]:.1f})",
            )
        return self._reports
