"""pcpps/agents/convergence_agent.py — ConvergenceAgent: computes SCI."""
from __future__ import annotations
from typing import Dict

from ..models import PCPPSRegistry
from ..scoring_engine import SCIEngine


class ConvergenceAgent:
    """Measures cross-domain signal convergence: policy, financial, narrative, strategic (PCPPS-002)."""

    KEY = "convergence"

    def __init__(self) -> None:
        self._engine = SCIEngine()

    def run(self, registry: PCPPSRegistry) -> Dict[str, float]:
        return self._engine.run_all(registry)

    def describe(self) -> str:
        return (
            "ConvergenceAgent (SCI) | Measures 4-domain signal convergence: "
            "policy, financial, narrative, strategic. "
            "Levels: Noise → Weak → Strong → Pre-Event Alignment. "
            "Formula: (PS + FS + NS + SS) / 4"
        )
