"""pcpps/agents/positioning_agent.py — PositioningAgent: computes PPDS."""
from __future__ import annotations
from typing import Dict

from ..models import PCPPSRegistry
from ..scoring_engine import PPDSEngine


class PositioningAgent:
    """Detects entity pre-positioning: unusual trades, capital reallocation,
    strategic announcements, network realignment (PCPPS-003)."""

    KEY = "positioning"

    def __init__(self) -> None:
        self._engine = PPDSEngine()

    def run(self, registry: PCPPSRegistry) -> Dict[str, float]:
        return self._engine.run_all(registry)

    def describe(self) -> str:
        return (
            "PositioningAgent (PPDS) | Detects pre-event entity positioning across "
            "4 behavioral dimensions: unusual trades, capital reallocation, "
            "strategic announcements, network movements. "
            "Formula: (UT + CR + SA + NM) / 4"
        )
