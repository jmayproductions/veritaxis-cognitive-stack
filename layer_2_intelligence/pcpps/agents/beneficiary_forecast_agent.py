"""pcpps/agents/beneficiary_forecast_agent.py — BeneficiaryForecastAgent: computes BFI."""
from __future__ import annotations
from typing import Dict, List

from ..models import PCPPSRegistry, BFILevel
from ..scoring_engine import BFIEngine


class BeneficiaryForecastAgent:
    """Forecasts which entities are positioned to benefit from an impending event (PCPPS-005).

    Integrates pre-positioning detection (PPDS) with historical BGI, network centrality,
    and capital exposure to identify predicted beneficiaries BEFORE the event occurs.
    """

    KEY = "beneficiary_forecast"

    def __init__(self) -> None:
        self._engine = BFIEngine()

    def run(self, registry: PCPPSRegistry) -> Dict[str, float]:
        return self._engine.run_all(registry)

    def high_bfi_events(self, registry: PCPPSRegistry) -> List[str]:
        """Events with BFI level == HIGH (> 80) — extreme beneficiary concentration."""
        return [
            eid for eid, r in registry.bfi_records.items()
            if r.bfi_level == BFILevel.HIGH
        ]

    def predicted_entities(self, registry: PCPPSRegistry) -> Dict[str, str]:
        """Map event_id → predicted_entity."""
        return {eid: r.predicted_entity for eid, r in registry.bfi_records.items()}

    def describe(self) -> str:
        return (
            "BeneficiaryForecastAgent (BFI) | Identifies entities predicted to benefit "
            "from an impending event before it occurs. Integrates PPDS, historical BGI, "
            "network centrality, and capital exposure. "
            "Formula: (PPDS + HBGI + NC + CE) / 4"
        )
