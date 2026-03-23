"""pcpps/agents/signal_agent.py — SignalAgent: computes PESS for all pre-event scenarios."""
from __future__ import annotations
from typing import Dict

from ..models import PCPPSRegistry
from ..scoring_engine import PESSEngine


class SignalAgent:
    """Runs PESSEngine, populates pre-event weak signal scores (PCPPS-001)."""

    KEY = "signal"

    def __init__(self) -> None:
        self._engine = PESSEngine()

    def run(self, registry: PCPPSRegistry) -> Dict[str, float]:
        return self._engine.run_all(registry)

    def describe(self) -> str:
        return (
            "SignalAgent (PESS) | Monitors 6 weak-signal categories: policy shifts, "
            "unusual capital movements, narrative seeding, supply chain disruptions, "
            "military/strategic movement, regulatory changes. "
            "Formula: (PS + UCM + NS + SCD + MSM + RC) / 6"
        )
