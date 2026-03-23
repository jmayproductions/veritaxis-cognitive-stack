"""dcds/agents/dcl_scoring_agent.py — DCLScoringAgent: computes final DCL composite score."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from ..models import DCDSRegistry, DCLLevel, DisasterCapitalismArchetype
from ..scoring_engine import DCLEngine, ArchetypeEngine


@dataclass
class DCLReport:
    event_id: str
    dcl_score: float
    dcl_level: DCLLevel
    component_scores: Dict[str, float]
    archetype: DisasterCapitalismArchetype
    interpretation: str


class DCLScoringAgent:
    KEY = "dcl_scoring"
    DESCRIPTION = (
        "Computes the final Disaster Capitalism Likelihood (DCL) composite score "
        "from EISS, BGI, PEPS, BSL, and SLM inputs. Generates event-level financial "
        "intelligence reports. Probabilistic — not causal."
    )

    _INTERPRETATIONS = {
        DCLLevel.LOW: "Low alignment of gain signals and disruption — no systemic pattern detected.",
        DCLLevel.MODERATE: "Moderate alignment — opportunistic patterns possible; further investigation warranted.",
        DCLLevel.ELEVATED: "Strong alignment of gain, positioning, and disruption — elevated pattern probability.",
        DCLLevel.SYSTEMIC: "Maximum signal alignment — systemic exploitation pattern strongly indicated (probabilistic, not causal).",
    }

    def __init__(self, registry: DCDSRegistry) -> None:
        self._engine = DCLEngine(registry)
        self._archetype_engine = ArchetypeEngine(registry)
        self._reg = registry
        self._reports: Dict[str, DCLReport] = {}

    def describe(self) -> dict:
        return {
            "agent": self.KEY,
            "function": self.DESCRIPTION,
            "formula": "DCL = (EISS + BGI + PEPS + BSL + SLM) / 5",
            "output": "DCLReport per event (Disaster Intelligence Report data unit)",
        }

    def run(self) -> Dict[str, DCLReport]:
        for event_id in self._reg.dcl_records:
            r = self._engine.compute_dcl(event_id)
            arch_r = self._archetype_engine.classify(event_id)
            components = {
                "eiss": r.eiss_input,
                "bgi": r.bgi_input,
                "peps": r.peps_input,
                "bsl": r.bsl_input,
                "slm": r.slm_input,
            }
            self._reports[event_id] = DCLReport(
                event_id=event_id,
                dcl_score=r.dcl_score,
                dcl_level=r.dcl_level,
                component_scores=components,
                archetype=arch_r.archetype,
                interpretation=self._INTERPRETATIONS[r.dcl_level],
            )
        return self._reports
