"""dcds/agents/positioning_agent.py — PositioningAgent: computes PEPS (pre-event positioning)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from ..models import DCDSRegistry, PEPSLevel
from ..scoring_engine import PEPSEngine


@dataclass
class PEPSReport:
    event_id: str
    entity_id: str
    peps_score: float
    peps_level: PEPSLevel
    highest_position_factor: str
    positioning_note: str


class PositioningAgent:
    KEY = "positioning"
    DESCRIPTION = "Computes Pre-Event Positioning Score (PEPS). Indicates positioning — not causation."

    def __init__(self, registry: DCDSRegistry) -> None:
        self._engine = PEPSEngine(registry)
        self._reg = registry
        self._reports: Dict[str, PEPSReport] = {}

    def describe(self) -> dict:
        return {
            "agent": self.KEY,
            "function": self.DESCRIPTION,
            "formula": "PEPS = (AssetPositioning + FinancialExposure + InformationAdvantage + StrategicAlignment) / 4",
            "caveat": "High PEPS indicates structural advantage, not intent.",
            "output": "PEPSReport per event",
        }

    def run(self) -> Dict[str, PEPSReport]:
        for event_id in self._reg.peps_records:
            r = self._engine.compute_peps(event_id)
            factors = {
                "asset_positioning": r.asset_positioning,
                "financial_exposure": r.financial_exposure,
                "information_advantage": r.information_advantage,
                "strategic_alignment": r.strategic_alignment,
            }
            top_factor = max(factors, key=lambda k: factors[k])
            self._reports[event_id] = PEPSReport(
                event_id=event_id,
                entity_id=r.entity_id,
                peps_score=r.peps_score,
                peps_level=r.peps_level,
                highest_position_factor=top_factor,
                positioning_note=(
                    f"Entity '{r.entity_id}' strongest position factor: "
                    f"{top_factor.replace('_', ' ')} ({factors[top_factor]:.1f})"
                ),
            )
        return self._reports
