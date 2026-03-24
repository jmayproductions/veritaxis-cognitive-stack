# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Adaptation Simulator
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid
import random


class AdaptationType(str, Enum):
    """Types of adaptations."""
    REACTIVE = "reactive"        # React to change
    PROACTIVE = "proactive"      # Anticipate change
    CORRECTIVE = "corrective"    # Fix issues
    PREVENTIVE = "preventive"    # Prevent issues
    EVOLUTIONARY = "evolutionary"  # Long-term evolution


class EnvironmentChange(str, Enum):
    """Types of environment changes."""
    LOAD_INCREASE = "load_increase"
    RESOURCE_CONSTRAINT = "resource_constraint"
    REQUIREMENT_SHIFT = "requirement_shift"
    FAILURE_INJECTION = "failure_injection"
    DRIFT_INJECTION = "drift_injection"


@dataclass
class AdaptationScenario:
    """An adaptation scenario."""
    scenario_id: str
    adaptation_type: AdaptationType
    environment_change: EnvironmentChange
    change_magnitude: float
    target: str


@dataclass
class AdaptationOutcome:
    """Outcome of an adaptation simulation."""
    outcome_id: str
    scenario: AdaptationScenario
    adapted: bool
    adaptation_time: float  # Time to adapt
    fitness_before: float
    fitness_after: float
    residual_issues: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


class AdaptationSimulator:
    """
    Simulator for adaptation scenarios.
    
    Tests:
    - Adaptation capability
    - Response time
    - Fitness recovery
    - Residual issues
    """
    
    def __init__(self):
        self._scenarios: List[AdaptationScenario] = []
        self._outcomes: List[AdaptationOutcome] = []
        self._fitness_state: float = 1.0
        self._adaptation_speeds: Dict[AdaptationType, float] = {
            AdaptationType.REACTIVE: 1.0,
            AdaptationType.PROACTIVE: 0.5,
            AdaptationType.CORRECTIVE: 1.5,
            AdaptationType.PREVENTIVE: 0.3,
            AdaptationType.EVOLUTIONARY: 5.0,
        }
    
    def create_scenario(
        self,
        adaptation_type: AdaptationType,
        environment_change: EnvironmentChange,
        change_magnitude: float = 0.2,
        target: str = "system",
    ) -> AdaptationScenario:
        """Create an adaptation scenario."""
        scenario = AdaptationScenario(
            scenario_id=str(uuid.uuid4()),
            adaptation_type=adaptation_type,
            environment_change=environment_change,
            change_magnitude=change_magnitude,
            target=target,
        )
        self._scenarios.append(scenario)
        return scenario
    
    def simulate(
        self,
        scenario: AdaptationScenario,
        iterations: int = 100,
    ) -> AdaptationOutcome:
        """Simulate an adaptation scenario."""
        adaptation_successes = 0
        times = []
        fitness_changes = []
        all_issues = set()
        
        for _ in range(iterations):
            adapted, time, before, after, issues = self._simulate_one(scenario)
            
            if adapted:
                adaptation_successes += 1
            
            times.append(time)
            fitness_changes.append((before, after))
            all_issues.update(issues)
        
        avg_time = sum(times) / len(times)
        avg_before = sum(f[0] for f in fitness_changes) / len(fitness_changes)
        avg_after = sum(f[1] for f in fitness_changes) / len(fitness_changes)
        
        outcome = AdaptationOutcome(
            outcome_id=str(uuid.uuid4()),
            scenario=scenario,
            adapted=adaptation_successes / iterations > 0.7,
            adaptation_time=avg_time,
            fitness_before=avg_before,
            fitness_after=avg_after,
            residual_issues=list(all_issues),
        )
        
        self._outcomes.append(outcome)
        return outcome
    
    def _simulate_one(
        self,
        scenario: AdaptationScenario,
    ) -> tuple:
        """Simulate one adaptation iteration."""
        # Initial fitness impact from environment change
        impact_factors = {
            EnvironmentChange.LOAD_INCREASE: 0.2,
            EnvironmentChange.RESOURCE_CONSTRAINT: 0.3,
            EnvironmentChange.REQUIREMENT_SHIFT: 0.25,
            EnvironmentChange.FAILURE_INJECTION: 0.4,
            EnvironmentChange.DRIFT_INJECTION: 0.15,
        }
        
        impact = impact_factors.get(scenario.environment_change, 0.2)
        fitness_before = 1.0 - impact * scenario.change_magnitude
        
        # Adaptation attempt
        base_speed = self._adaptation_speeds.get(scenario.adaptation_type, 1.0)
        adaptation_time = base_speed * (1 + scenario.change_magnitude)
        
        # Success probability
        success_prob = 0.9 - scenario.change_magnitude * 0.5
        adapted = random.random() < success_prob
        
        # Fitness after adaptation
        if adapted:
            recovery = random.uniform(0.7, 1.0)
            fitness_after = min(1.0, fitness_before + (1 - fitness_before) * recovery)
        else:
            fitness_after = fitness_before - random.uniform(0, 0.1)
        
        # Residual issues
        issues = []
        if not adapted or fitness_after < 0.9:
            issue_map = {
                EnvironmentChange.LOAD_INCREASE: "performance_degradation",
                EnvironmentChange.RESOURCE_CONSTRAINT: "resource_inefficiency",
                EnvironmentChange.REQUIREMENT_SHIFT: "capability_gap",
                EnvironmentChange.FAILURE_INJECTION: "reliability_concern",
                EnvironmentChange.DRIFT_INJECTION: "alignment_drift",
            }
            issues.append(issue_map.get(scenario.environment_change, "unknown_issue"))
        
        return adapted, adaptation_time, fitness_before, fitness_after, issues
    
    def simulate_stress_test(
        self,
        target: str,
        max_magnitude: float = 0.5,
        steps: int = 5,
    ) -> List[AdaptationOutcome]:
        """Simulate increasing stress levels."""
        outcomes = []
        
        for i in range(1, steps + 1):
            magnitude = (i / steps) * max_magnitude
            
            for change_type in EnvironmentChange:
                scenario = self.create_scenario(
                    AdaptationType.REACTIVE,
                    change_type,
                    magnitude,
                    target,
                )
                outcome = self.simulate(scenario, iterations=20)
                outcomes.append(outcome)
        
        return outcomes
    
    def find_breaking_point(
        self,
        target: str,
        adaptation_type: AdaptationType = AdaptationType.REACTIVE,
    ) -> Dict[str, Any]:
        """Find the breaking point for adaptation."""
        for magnitude in [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]:
            scenario = self.create_scenario(
                adaptation_type,
                EnvironmentChange.LOAD_INCREASE,
                magnitude,
                target,
            )
            outcome = self.simulate(scenario, iterations=50)
            
            if not outcome.adapted:
                return {
                    "breaking_point": magnitude,
                    "adaptation_type": adaptation_type.value,
                    "target": target,
                    "final_fitness": outcome.fitness_after,
                }
        
        return {
            "breaking_point": None,
            "adaptation_type": adaptation_type.value,
            "target": target,
            "note": "System remained adaptable at all tested magnitudes",
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get simulator statistics."""
        by_type = {}
        by_change = {}
        
        for o in self._outcomes:
            atype = o.scenario.adaptation_type.value
            change = o.scenario.environment_change.value
            
            by_type[atype] = by_type.get(atype, 0) + 1
            by_change[change] = by_change.get(change, 0) + 1
        
        avg_fitness_recovery = 0.0
        if self._outcomes:
            recoveries = [o.fitness_after - o.fitness_before for o in self._outcomes]
            avg_fitness_recovery = sum(recoveries) / len(recoveries)
        
        return {
            "total_scenarios": len(self._scenarios),
            "total_outcomes": len(self._outcomes),
            "adaptation_rate": sum(1 for o in self._outcomes if o.adapted) / len(self._outcomes) if self._outcomes else 0,
            "avg_fitness_recovery": avg_fitness_recovery,
            "by_type": by_type,
            "by_change": by_change,
        }
