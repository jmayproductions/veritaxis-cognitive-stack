"""
CEKS Lifecycle — Colonial Expansion Lifecycle Model (CEKS-005).
8-stage repeatable lifecycle with simulation and modern-analog mapping.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .models import LifecycleStage, ColonialEra, CEKSRegistry

STAGE_ORDER: List[LifecycleStage] = [
    LifecycleStage.EXPLORATION,
    LifecycleStage.TRADE_ENTRY,
    LifecycleStage.ECONOMIC_FOOTHOLD,
    LifecycleStage.POLITICAL_INFLUENCE,
    LifecycleStage.MILITARY_ENFORCEMENT,
    LifecycleStage.FULL_EXTRACTION,
    LifecycleStage.INSTITUTIONALIZATION,
    LifecycleStage.NARRATIVE_JUSTIFICATION,
]

MODERN_ANALOGS: Dict[LifecycleStage, str] = {
    LifecycleStage.EXPLORATION:             "Geopolitical intelligence / think-tank positioning",
    LifecycleStage.TRADE_ENTRY:             "Free trade agreements / WTO accession conditions",
    LifecycleStage.ECONOMIC_FOOTHOLD:       "FDI requirements / privatization mandates",
    LifecycleStage.POLITICAL_INFLUENCE:     "Regime-compatible governments / NGO networks",
    LifecycleStage.MILITARY_ENFORCEMENT:    "Military bases / covert destabilization",
    LifecycleStage.FULL_EXTRACTION:         "IMF structural adjustment / resource contract terms",
    LifecycleStage.INSTITUTIONALIZATION:    "Legal frameworks locking in debt / IP regimes",
    LifecycleStage.NARRATIVE_JUSTIFICATION: "Development discourse / democracy promotion framing",
}


@dataclass
class StageTransition:
    from_stage: LifecycleStage
    to_stage:   LifecycleStage
    year:       int
    trigger:    str


@dataclass
class LifecycleSimResult:
    lifecycle_id:         str
    colony_id:            str
    empire_id:            str
    stages_reached:       List[LifecycleStage]
    transitions:          List[StageTransition]
    completion_pct:       float
    looping:              bool
    predicted_next_stage: Optional[LifecycleStage]
    modern_analogs:       Dict[str, str]
    risk_flags:           List[str]

    def summary(self) -> Dict:
        return {
            "lifecycle_id":   self.lifecycle_id,
            "colony_id":      self.colony_id,
            "empire_id":      self.empire_id,
            "completion_pct": self.completion_pct,
            "stages_reached": [s.value for s in self.stages_reached],
            "predicted_next": self.predicted_next_stage.value if self.predicted_next_stage else None,
            "looping":        self.looping,
            "risk_flags":     self.risk_flags,
        }


class LifecycleEngine:
    """CEKS-005: Colonial lifecycle analysis and simulation."""

    def __init__(self, registry: CEKSRegistry):
        self._r = registry

    def analyze(self, lifecycle_id: str) -> LifecycleSimResult:
        ls = self._r.lifecycle_states[lifecycle_id]
        stages_reached = list(dict.fromkeys(
            [s for s, _ in ls.stage_history] + [ls.current_stage]
        ))
        current_idx = STAGE_ORDER.index(ls.current_stage)
        predicted_next = (
            STAGE_ORDER[current_idx + 1]
            if current_idx < len(STAGE_ORDER) - 1
            else None
        )
        transitions: List[StageTransition] = []
        for i in range(1, len(ls.stage_history)):
            from_s, year = ls.stage_history[i - 1]
            to_s, _      = ls.stage_history[i]
            transitions.append(StageTransition(from_s, to_s, year, "historical"))
        if ls.stage_history and ls.stage_history[-1][0] != ls.current_stage:
            transitions.append(StageTransition(
                ls.stage_history[-1][0], ls.current_stage, 0, "current"
            ))
        risk_flags: List[str] = []
        if ls.completion_pct >= 75.0:
            risk_flags.append("FULL_EXTRACTION_IMMINENT")
        if ls.looping:
            risk_flags.append("MODERN_RE_ENTRY_DETECTED")
        if ls.current_stage == LifecycleStage.NARRATIVE_JUSTIFICATION:
            risk_flags.append("INSTITUTIONALIZED_CONTROL")
        return LifecycleSimResult(
            lifecycle_id=lifecycle_id,
            colony_id=ls.colony_id,
            empire_id=ls.empire_id,
            stages_reached=stages_reached,
            transitions=transitions,
            completion_pct=ls.completion_pct,
            looping=ls.looping,
            predicted_next_stage=predicted_next,
            modern_analogs={s.value: MODERN_ANALOGS[s] for s in stages_reached},
            risk_flags=risk_flags,
        )

    def simulate_modern(self, colony_id: str, empire_id: str) -> LifecycleSimResult:
        """Infer current neo-colonial lifecycle stage from DRS + CEI scores."""
        drs = self._r.drs_scores.get(colony_id)
        cei = self._r.cei_scores.get(colony_id)
        drs_val = drs.drs if drs else 0.0
        cei_val = cei.cei if cei else 0.0

        if drs_val > 60 and cei_val > 60:
            stage, completion = LifecycleStage.FULL_EXTRACTION, 75.0
        elif drs_val > 40 or cei_val > 40:
            stage, completion = LifecycleStage.INSTITUTIONALIZATION, 87.5
        elif drs_val > 20:
            stage, completion = LifecycleStage.POLITICAL_INFLUENCE, 50.0
        else:
            stage, completion = LifecycleStage.TRADE_ENTRY, 25.0

        stages_reached = STAGE_ORDER[: STAGE_ORDER.index(stage) + 1]
        risk_flags: List[str] = []
        if drs_val > 60:
            risk_flags.append("HIGH_DEPENDENCY_RATIO")
        if cei_val > 60:
            risk_flags.append("ACTIVE_EXTRACTION_REGIME")
        if drs_val > 60 and cei_val > 60:
            risk_flags.append("NEO_COLONIAL_LOCK_IN")

        return LifecycleSimResult(
            lifecycle_id=f"sim_{colony_id}_{empire_id}",
            colony_id=colony_id,
            empire_id=empire_id,
            stages_reached=stages_reached,
            transitions=[],
            completion_pct=completion,
            looping=True,
            predicted_next_stage=None,
            modern_analogs={s.value: MODERN_ANALOGS[s] for s in stages_reached},
            risk_flags=risk_flags,
        )

    def rank_by_completion(self) -> List[Tuple[str, float]]:
        return sorted(
            [(lid, ls.completion_pct) for lid, ls in self._r.lifecycle_states.items()],
            key=lambda x: x[1], reverse=True,
        )

    def all_analyses(self) -> List[LifecycleSimResult]:
        return [self.analyze(lid) for lid in self._r.lifecycle_states]
