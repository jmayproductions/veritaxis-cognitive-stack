"""pcpps/agents/forecast_agent.py — ForecastAgent: computes EPF (key predictive output)."""
from __future__ import annotations
from typing import Dict, List

from ..models import PCPPSRegistry, EPFLevel
from ..scoring_engine import EPFEngine


class ForecastAgent:
    """Primary predictive agent — Event Probability Forecast (PCPPS-004).

    Synthesises SCI + PPDS + early narrative shift + historical pattern match
    into a single forward-looking event probability score.
    """

    KEY = "forecast"

    def __init__(self) -> None:
        self._engine = EPFEngine()

    def run(self, registry: PCPPSRegistry) -> Dict[str, float]:
        return self._engine.run_all(registry)

    def high_probability_events(self, registry: PCPPSRegistry) -> List[str]:
        """Return event IDs where EPF level == HIGH (> 80)."""
        return [
            eid for eid, r in registry.epf_records.items()
            if r.epf_level == EPFLevel.HIGH
        ]

    def watch_events(self, registry: PCPPSRegistry) -> List[str]:
        """Return event IDs where EPF level == WATCH (≤ 50)."""
        return [
            eid for eid, r in registry.epf_records.items()
            if r.epf_level == EPFLevel.WATCH
        ]

    def describe(self) -> str:
        return (
            "ForecastAgent (EPF) | Key predictive output — synthesises SCI, PPDS, "
            "early narrative shift, and historical pattern match into event probability. "
            "Levels: Low → Watch → Elevated → High Probability. "
            "Formula: (SCI + PPDS + ENS + HPM) / 4"
        )
