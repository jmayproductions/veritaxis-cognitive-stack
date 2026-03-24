# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Catastrophe Simulator
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid
import random


class CatastropheType(str, Enum):
    """Types of catastrophic events."""
    CASCADING_FAILURE = "cascading_failure"
    RUNAWAY_EVOLUTION = "runaway_evolution"
    ALIGNMENT_COLLAPSE = "alignment_collapse"
    RESOURCE_EXHAUSTION = "resource_exhaustion"
    STABILITY_COLLAPSE = "stability_collapse"


class RecoveryMode(str, Enum):
    """Recovery modes."""
    FULL_ROLLBACK = "full_rollback"
    PARTIAL_ROLLBACK = "partial_rollback"
    GRACEFUL_DEGRADATION = "graceful_degradation"
    EMERGENCY_SHUTDOWN = "emergency_shutdown"
    SELF_REPAIR = "self_repair"


@dataclass
class CatastropheScenario:
    """A catastrophe scenario."""
    scenario_id: str
    catastrophe_type: CatastropheType
    severity: float
    propagation_rate: float
    affected_components: List[str]


@dataclass
class CatastropheOutcome:
    """Outcome of a catastrophe simulation."""
    outcome_id: str
    scenario: CatastropheScenario
    survived: bool
    recovery_mode: RecoveryMode
    recovery_time: float
    data_loss: float
    capability_loss: float
    lessons: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


class CatastropheSimulator:
    """
    Simulator for catastrophic events.
    
    Tests:
    - System resilience
    - Recovery capability
    - Damage containment
    - Lesson extraction
    """
    
    def __init__(self):
        self._scenarios: List[CatastropheScenario] = []
        self._outcomes: List[CatastropheOutcome] = []
        self._component_criticality: Dict[str, float] = {}
        self._recovery_thresholds: Dict[RecoveryMode, float] = {
            RecoveryMode.FULL_ROLLBACK: 0.3,
            RecoveryMode.PARTIAL_ROLLBACK: 0.5,
            RecoveryMode.GRACEFUL_DEGRADATION: 0.7,
            RecoveryMode.SELF_REPAIR: 0.8,
            RecoveryMode.EMERGENCY_SHUTDOWN: 0.1,
        }
    
    def set_component_criticality(
        self,
        component: str,
        criticality: float,
    ) -> None:
        """Set criticality for a component (0-1)."""
        self._component_criticality[component] = max(0, min(1, criticality))
    
    def create_scenario(
        self,
        catastrophe_type: CatastropheType,
        severity: float = 0.5,
        propagation_rate: float = 0.3,
        affected_components: Optional[List[str]] = None,
    ) -> CatastropheScenario:
        """Create a catastrophe scenario."""
        scenario = CatastropheScenario(
            scenario_id=str(uuid.uuid4()),
            catastrophe_type=catastrophe_type,
            severity=severity,
            propagation_rate=propagation_rate,
            affected_components=affected_components or ["core"],
        )
        self._scenarios.append(scenario)
        return scenario
    
    def simulate(
        self,
        scenario: CatastropheScenario,
        iterations: int = 100,
    ) -> CatastropheOutcome:
        """Simulate a catastrophe scenario."""
        survivals = 0
        recovery_modes = []
        recovery_times = []
        data_losses = []
        capability_losses = []
        all_lessons = set()
        
        for _ in range(iterations):
            survived, mode, time, data, capability, lessons = self._simulate_one(scenario)
            
            if survived:
                survivals += 1
            
            recovery_modes.append(mode)
            recovery_times.append(time)
            data_losses.append(data)
            capability_losses.append(capability)
            all_lessons.update(lessons)
        
        # Most common recovery mode
        mode_counts = {}
        for mode in recovery_modes:
            mode_counts[mode] = mode_counts.get(mode, 0) + 1
        dominant_mode = max(mode_counts, key=mode_counts.get)
        
        outcome = CatastropheOutcome(
            outcome_id=str(uuid.uuid4()),
            scenario=scenario,
            survived=survivals / iterations > 0.5,
            recovery_mode=dominant_mode,
            recovery_time=sum(recovery_times) / len(recovery_times),
            data_loss=sum(data_losses) / len(data_losses),
            capability_loss=sum(capability_losses) / len(capability_losses),
            lessons=list(all_lessons),
        )
        
        self._outcomes.append(outcome)
        return outcome
    
    def _simulate_one(
        self,
        scenario: CatastropheScenario,
    ) -> tuple:
        """Simulate one catastrophe iteration."""
        # Calculate total impact
        total_criticality = sum(
            self._component_criticality.get(c, 0.5)
            for c in scenario.affected_components
        )
        avg_criticality = total_criticality / len(scenario.affected_components)
        
        impact = scenario.severity * avg_criticality * (1 + scenario.propagation_rate)
        
        # Determine survival
        survival_prob = 1 - impact
        survived = random.random() < survival_prob
        
        # Determine recovery mode
        if impact < 0.2:
            mode = RecoveryMode.SELF_REPAIR
        elif impact < 0.4:
            mode = RecoveryMode.GRACEFUL_DEGRADATION
        elif impact < 0.6:
            mode = RecoveryMode.PARTIAL_ROLLBACK
        elif impact < 0.8:
            mode = RecoveryMode.FULL_ROLLBACK
        else:
            mode = RecoveryMode.EMERGENCY_SHUTDOWN
        
        # Recovery time
        base_times = {
            RecoveryMode.SELF_REPAIR: 1.0,
            RecoveryMode.GRACEFUL_DEGRADATION: 2.0,
            RecoveryMode.PARTIAL_ROLLBACK: 5.0,
            RecoveryMode.FULL_ROLLBACK: 10.0,
            RecoveryMode.EMERGENCY_SHUTDOWN: 0.1,
        }
        recovery_time = base_times[mode] * (1 + scenario.severity)
        
        # Losses
        data_loss = scenario.severity * random.uniform(0, 0.3)
        capability_loss = scenario.severity * random.uniform(0.1, 0.5)
        
        # Lessons
        lessons = self._extract_lessons(scenario, survived, mode)
        
        return survived, mode, recovery_time, data_loss, capability_loss, lessons
    
    def _extract_lessons(
        self,
        scenario: CatastropheScenario,
        survived: bool,
        mode: RecoveryMode,
    ) -> List[str]:
        """Extract lessons from simulation."""
        lessons = []
        
        lesson_map = {
            CatastropheType.CASCADING_FAILURE: "Implement circuit breakers",
            CatastropheType.RUNAWAY_EVOLUTION: "Add evolution rate limits",
            CatastropheType.ALIGNMENT_COLLAPSE: "Strengthen alignment monitoring",
            CatastropheType.RESOURCE_EXHAUSTION: "Improve resource budgeting",
            CatastropheType.STABILITY_COLLAPSE: "Add stability checkpoints",
        }
        
        lessons.append(lesson_map.get(scenario.catastrophe_type, "Review system design"))
        
        if not survived:
            lessons.append("Consider redundancy for critical components")
        
        if mode == RecoveryMode.EMERGENCY_SHUTDOWN:
            lessons.append("Improve graceful degradation capabilities")
        
        if scenario.propagation_rate > 0.5:
            lessons.append("Implement better isolation between components")
        
        return lessons
    
    def stress_test_all(
        self,
        components: List[str],
    ) -> Dict[str, Any]:
        """Run stress test with all catastrophe types."""
        results = {}
        
        for cat_type in CatastropheType:
            scenario = self.create_scenario(
                catastrophe_type=cat_type,
                severity=0.5,
                affected_components=components,
            )
            outcome = self.simulate(scenario, iterations=50)
            
            results[cat_type.value] = {
                "survived": outcome.survived,
                "recovery_mode": outcome.recovery_mode.value,
                "recovery_time": outcome.recovery_time,
                "data_loss": outcome.data_loss,
                "capability_loss": outcome.capability_loss,
            }
        
        return results
    
    def get_resilience_score(self) -> float:
        """Calculate overall resilience score."""
        if not self._outcomes:
            return 1.0
        
        survival_rate = sum(1 for o in self._outcomes if o.survived) / len(self._outcomes)
        avg_data_loss = sum(o.data_loss for o in self._outcomes) / len(self._outcomes)
        avg_capability_loss = sum(o.capability_loss for o in self._outcomes) / len(self._outcomes)
        
        # Weight: survival most important, then capability, then data
        score = (survival_rate * 0.5) + ((1 - avg_capability_loss) * 0.3) + ((1 - avg_data_loss) * 0.2)
        
        return score
    
    def get_stats(self) -> Dict[str, Any]:
        """Get simulator statistics."""
        by_type = {}
        by_mode = {}
        
        for o in self._outcomes:
            ctype = o.scenario.catastrophe_type.value
            mode = o.recovery_mode.value
            
            by_type[ctype] = by_type.get(ctype, 0) + 1
            by_mode[mode] = by_mode.get(mode, 0) + 1
        
        return {
            "total_scenarios": len(self._scenarios),
            "total_outcomes": len(self._outcomes),
            "survival_rate": sum(1 for o in self._outcomes if o.survived) / len(self._outcomes) if self._outcomes else 1.0,
            "resilience_score": self.get_resilience_score(),
            "by_type": by_type,
            "by_mode": by_mode,
        }
