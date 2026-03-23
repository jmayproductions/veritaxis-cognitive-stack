"""pcpps/agents/stress_agent.py — StressAgent: computes SSI (System Stress Index)."""
from __future__ import annotations
from typing import Dict, List

from ..models import PCPPSRegistry, SSILevel
from ..scoring_engine import SSIEngine


class StressAgent:
    """Measures structural system stress that provides conditions for pre-event signals (PCPPS-007).

    High SSI indicates a society/state is brittle: economically strained, politically
    polarised, socially unstable, and resource-pressured — conditions that dramatically
    amplify the probability of shock events.
    """

    KEY = "stress"

    def __init__(self) -> None:
        self._engine = SSIEngine()

    def run(self, registry: PCPPSRegistry) -> Dict[str, float]:
        return self._engine.run_all(registry)

    def critical_stress_events(self, registry: PCPPSRegistry) -> List[str]:
        """Events with SSI level == CRITICAL (> 80) — near-breaking system stress."""
        return [
            eid for eid, r in registry.ssi_records.items()
            if r.ssi_level == SSILevel.CRITICAL
        ]

    def moderate_or_below(self, registry: PCPPSRegistry) -> List[str]:
        """Events with SSI level == MODERATE or LOW (≤ 50)."""
        return [
            eid for eid, r in registry.ssi_records.items()
            if r.ssi_level in (SSILevel.MODERATE, SSILevel.LOW)
        ]

    def describe(self) -> str:
        return (
            "StressAgent (SSI) | Measures 4 structural stress dimensions: "
            "economic stress, political tension, social instability, resource pressure. "
            "CRITICAL level (> 80) flags near-breaking systemic conditions. "
            "Formula: (ES + PT + SI + RP) / 4"
        )
