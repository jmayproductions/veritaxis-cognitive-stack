"""mpcoes/agents/meta_score_agent.py — MetaScoreAgent: computes final Meta Power Score."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from ..models import MPCOESRegistry, MPSLevel, MetaPowerArchetype
from ..scoring_engine import MPSEngine, ArchetypeEngine


@dataclass
class MPSReport:
    event_id: str
    mps_score: float
    mps_level: MPSLevel
    component_scores: Dict[str, float]
    archetype: MetaPowerArchetype
    systemic_transform: bool
    interpretation: str
    power_flow: str


class MetaScoreAgent:
    KEY = "meta_score"
    DESCRIPTION = (
        "Computes the final Meta Power Score (MPS) composite from PCI, ICS, NLIS, "
        "and OWD_weighted inputs. Classifies the MetaPowerArchetype and generates "
        "long-term power shift intelligence reports. This is the terminal layer of "
        "the Veritaxis geopolitical-financial-media-power stack. Probabilistic only."
    )

    _POWER_FLOWS = {
        MPSLevel.TEMPORARY: "Shock → Dissipation (no durable structural shift)",
        MPSLevel.MODERATE_SHIFT: "Shock → Partial Capture → Partial Lock (limited permanence)",
        MPSLevel.STRONG_CONSOLIDATION: "Shock → Capital Capture → Policy Lock → Structural Advantage",
        MPSLevel.SYSTEMIC_TRANSFORM: "Shock → Capital Capture → Policy Lock → Institutionalization → Permanent Dominance",
    }

    def __init__(self, registry: MPCOESRegistry) -> None:
        self._mps_engine = MPSEngine(registry)
        self._archetype_engine = ArchetypeEngine(registry)
        self._reg = registry
        self._reports: Dict[str, MPSReport] = {}

    def describe(self) -> dict:
        return {
            "agent": self.KEY,
            "function": self.DESCRIPTION,
            "formula": "MPS = (PCI + ICS + NLIS + OWD_weighted) / 4",
            "mps_levels": {
                "0–20": MPSLevel.TEMPORARY.value,
                "21–50": MPSLevel.MODERATE_SHIFT.value,
                "51–80": MPSLevel.STRONG_CONSOLIDATION.value,
                "81–100": MPSLevel.SYSTEMIC_TRANSFORM.value,
            },
            "output": "MPSReport per event — Meta Power Score intelligence report",
        }

    def run(self) -> Dict[str, MPSReport]:
        for event_id in self._reg.mps_records:
            r = self._mps_engine.compute_mps(event_id)
            archetype = self._archetype_engine.classify(event_id)
            self._reports[event_id] = MPSReport(
                event_id=event_id,
                mps_score=r.mps_score,
                mps_level=r.mps_level,
                component_scores={
                    "pci": r.pci_input,
                    "ics": r.ics_input,
                    "nlis": r.nlis_input,
                    "owd": r.owd_input,
                },
                archetype=archetype,
                systemic_transform=r.mps_level == MPSLevel.SYSTEMIC_TRANSFORM,
                interpretation=self._mps_engine.interpret(event_id),
                power_flow=self._POWER_FLOWS[r.mps_level],
            )
        return self._reports

    def get_report(self, event_id: str) -> MPSReport:
        return self._reports[event_id]

    def rank(self) -> List[Tuple[str, float]]:
        return self._mps_engine.rank_by_mps()

    def systemic_transforms(self) -> List[str]:
        return [eid for eid, r in self._reports.items() if r.systemic_transform]

    def strong_consolidations(self) -> List[str]:
        return [eid for eid, r in self._reports.items()
                if r.mps_level == MPSLevel.STRONG_CONSOLIDATION]

    def power_shift_timeline(self, event_id: str) -> Dict:
        """Power shift narrative from shock → present."""
        ev = self._reg.events[event_id]
        ps = self._reg.power_shift_records[event_id]
        r = self._reports[event_id]
        return {
            "event_id": event_id,
            "shock_year": ev.year_of_shock,
            "analysis_year": ev.year_of_analysis,
            "duration_years": ev.year_of_analysis - ev.year_of_shock,
            "regions": ev.region,
            "stage_reached": ev.stage_reached.value,
            "entity": ps.entity_name,
            "archetype": r.archetype.value,
            "mps_score": r.mps_score,
            "mps_level": r.mps_level.value,
            "power_flow": r.power_flow,
            "domains_controlled": ev.domains_controlled,
            "consolidation_note": ps.consolidation_note,
        }
