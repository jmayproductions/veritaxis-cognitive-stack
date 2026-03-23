"""mpcoes/agents/consolidation_agent.py — ConsolidationAgent: computes Power Consolidation Index."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from ..models import MPCOESRegistry, PCILevel
from ..scoring_engine import PCIEngine


@dataclass
class PCIReport:
    event_id: str
    pci_score: float
    pci_level: PCILevel
    component_breakdown: Dict[str, float]
    dominant: bool
    interpretation: str


class ConsolidationAgent:
    KEY = "consolidation"
    DESCRIPTION = (
        "Computes Power Consolidation Index (PCI) measuring how much structural "
        "market and policy power an entity accumulated post-event. "
        "Formula: (MarketShareGain + PolicyControl + CapitalConcentration "
        "+ NetworkExpansion + NarrativeDominance) / 5. Probabilistic only."
    )

    _INTERPRETATIONS = {
        PCILevel.LOW: "Minimal long-term power consolidation — event impact was largely transient.",
        PCILevel.MODERATE: "Moderate consolidation — partial structural advantage gained.",
        PCILevel.HIGH: "High consolidation — durable structural advantages locked in across multiple domains.",
        PCILevel.DOMINANT: "Dominant consolidation — near-monopoly structural influence persisted for decades.",
    }

    def __init__(self, registry: MPCOESRegistry) -> None:
        self._engine = PCIEngine(registry)
        self._reg = registry
        self._reports: Dict[str, PCIReport] = {}

    def describe(self) -> dict:
        return {
            "agent": self.KEY,
            "function": self.DESCRIPTION,
            "formula": "PCI = (MSG + PC + CC + NE + ND) / 5",
            "output": "PCIReport per event — Power Consolidation Index data unit",
        }

    def run(self) -> Dict[str, PCIReport]:
        for event_id in self._reg.pci_records:
            r = self._engine.compute_pci(event_id)
            self._reports[event_id] = PCIReport(
                event_id=event_id,
                pci_score=r.pci_score,
                pci_level=r.pci_level,
                component_breakdown={
                    "market_share_gain": r.market_share_gain,
                    "policy_control": r.policy_control,
                    "capital_concentration": r.capital_concentration,
                    "network_expansion": r.network_expansion,
                    "narrative_dominance": r.narrative_dominance,
                },
                dominant=r.pci_level == PCILevel.DOMINANT,
                interpretation=self._INTERPRETATIONS[r.pci_level],
            )
        return self._reports

    def get_report(self, event_id: str) -> PCIReport:
        return self._reports[event_id]

    def rank(self) -> List[Tuple[str, float]]:
        return self._engine.rank_by_pci()

    def dominant_actors(self) -> List[str]:
        return [eid for eid, r in self._reports.items() if r.dominant]
