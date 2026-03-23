"""dcds/agents/black_swan_fusion_agent.py — BlackSwanFusionAgent: integrates BSEWS BSL/SLM inputs."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from ..models import DCDSRegistry


@dataclass
class BSFusionReport:
    event_id: str
    bsl_input: float
    slm_input: float
    fusion_score: float
    fusion_note: str


class BlackSwanFusionAgent:
    KEY = "black_swan_fusion"
    DESCRIPTION = (
        "Integrates BSEWS Black Swan Likelihood (BSL) and Suppression Likelihood (SLM) "
        "outputs into DCDS DCL computation."
    )

    def __init__(self, registry: DCDSRegistry) -> None:
        self._reg = registry
        self._reports: Dict[str, BSFusionReport] = {}

    def describe(self) -> dict:
        return {
            "agent": self.KEY,
            "function": self.DESCRIPTION,
            "inputs": ["BSL from BSEWS BlackSwanEngine", "SLM from BSEWS SuppressionEngine"],
            "output": "BSFusionReport per event — feeds DCLScoringAgent",
        }

    def run(self) -> Dict[str, BSFusionReport]:
        for event_id, dcl_r in self._reg.dcl_records.items():
            bsl = dcl_r.bsl_input
            slm = dcl_r.slm_input
            fusion = round((bsl + slm) / 2, 2)
            self._reports[event_id] = BSFusionReport(
                event_id=event_id,
                bsl_input=bsl,
                slm_input=slm,
                fusion_score=fusion,
                fusion_note=(
                    f"BSL={bsl:.1f}, SLM={slm:.1f} → fused BSEWS contribution={fusion:.1f}"
                ),
            )
        return self._reports
