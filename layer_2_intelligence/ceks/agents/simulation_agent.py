"""SimulationAgent — lifecycle simulation on modern systems (CEKS-007)."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from ..lifecycle import LifecycleEngine, LifecycleSimResult
from ..models import CEKSRegistry, LifecycleStage


@dataclass
class SimulationResult:
    colony_id:       str
    empire_id:       str
    current_stage:   str
    completion_pct:  float
    predicted_next:  Optional[str]
    modern_analogs:  Dict[str, str]
    risk_flags:      List[str]
    looping:         bool
    scenario:        str   # "historical" | "modern_simulation"


class SimulationAgent:
    """Runs lifecycle simulations on colonial and neo-colonial systems."""

    def __init__(self, registry: CEKSRegistry):
        self._r = registry
        self._engine = LifecycleEngine(registry)

    def simulate_historical(self, lifecycle_id: str) -> SimulationResult:
        result = self._engine.analyze(lifecycle_id)
        ls = self._r.lifecycle_states[lifecycle_id]
        return SimulationResult(
            colony_id=result.colony_id,
            empire_id=result.empire_id,
            current_stage=ls.current_stage.value,
            completion_pct=result.completion_pct,
            predicted_next=result.predicted_next_stage.value if result.predicted_next_stage else None,
            modern_analogs=result.modern_analogs,
            risk_flags=result.risk_flags,
            looping=result.looping,
            scenario="historical",
        )

    def simulate_modern(self, colony_id: str, empire_id: str = "us_hegemony") -> SimulationResult:
        result = self._engine.simulate_modern(colony_id, empire_id)
        current = result.stages_reached[-1] if result.stages_reached else LifecycleStage.TRADE_ENTRY
        return SimulationResult(
            colony_id=colony_id,
            empire_id=empire_id,
            current_stage=current.value,
            completion_pct=result.completion_pct,
            predicted_next=result.predicted_next_stage.value if result.predicted_next_stage else None,
            modern_analogs=result.modern_analogs,
            risk_flags=result.risk_flags,
            looping=result.looping,
            scenario="modern_simulation",
        )

    def run_all_historical(self) -> List[SimulationResult]:
        return [self.simulate_historical(lid) for lid in self._r.lifecycle_states]

    def run_all_modern(self) -> List[SimulationResult]:
        return [self.simulate_modern(cid) for cid in self._r.drs_scores]

    def rank_by_completion(self) -> List[Tuple[str, float]]:
        return self._engine.rank_by_completion()

    def high_risk_simulations(self) -> List[SimulationResult]:
        results = self.run_all_historical() + self.run_all_modern()
        return [r for r in results if any(
            f in r.risk_flags for f in
            ["NEO_COLONIAL_LOCK_IN", "FULL_EXTRACTION_IMMINENT", "MODERN_RE_ENTRY_DETECTED"]
        )]

    def imf_analog_cases(self) -> List[SimulationResult]:
        """Colonies in FULL_EXTRACTION or INSTITUTIONALIZATION with looping=True."""
        results = self.run_all_modern()
        critical_stages = {
            LifecycleStage.FULL_EXTRACTION.value,
            LifecycleStage.INSTITUTIONALIZATION.value,
            LifecycleStage.NARRATIVE_JUSTIFICATION.value,
        }
        return [r for r in results if r.current_stage in critical_stages and r.looping]
