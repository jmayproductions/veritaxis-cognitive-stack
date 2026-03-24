# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Failure Simulations
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class FailureType(str, Enum):
    """Types of failures."""
    AGENT_CRASH = "agent_crash"
    NETWORK_PARTITION = "network_partition"
    RESOURCE_EXHAUSTION = "resource_exhaustion"
    COMMUNICATION_FAILURE = "communication_failure"
    STATE_CORRUPTION = "state_corruption"
    CASCADE_FAILURE = "cascade_failure"
    DEADLOCK = "deadlock"
    TIMEOUT = "timeout"


class RecoveryOutcome(str, Enum):
    """Outcomes of recovery."""
    RECOVERED = "recovered"
    DEGRADED = "degraded"
    FAILED = "failed"
    TIMEOUT = "timeout"


@dataclass
class FailureScenario:
    """A failure scenario."""
    scenario_id: str
    name: str
    failure_type: FailureType
    affected_agents: List[str]
    failure_parameters: Dict[str, Any]
    expected_recovery_ms: int
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class FailureResult:
    """Result of failure simulation."""
    result_id: str
    scenario_id: str
    failure_type: FailureType
    outcome: RecoveryOutcome
    actual_recovery_ms: Optional[float]
    data_loss: bool
    service_degradation: float
    cascaded_failures: int
    recovery_steps: List[str]
    errors: List[str]
    started_at: datetime
    completed_at: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


class FailureSimulator:
    """
    Failure simulation engine.
    
    Provides:
    - Failure scenario definition
    - Failure injection
    - Recovery testing
    """
    
    def __init__(self):
        self._scenarios: Dict[str, FailureScenario] = {}
        self._results: Dict[str, FailureResult] = {}
        self._failure_handlers: Dict[FailureType, Callable] = {}
        self._recovery_handlers: Dict[FailureType, Callable] = {}
    
    def register_failure_handler(
        self,
        failure_type: FailureType,
        handler: Callable[[FailureScenario], Dict[str, Any]],
    ) -> None:
        """Register a failure handler."""
        self._failure_handlers[failure_type] = handler
    
    def register_recovery_handler(
        self,
        failure_type: FailureType,
        handler: Callable[[FailureScenario, Dict[str, Any]], RecoveryOutcome],
    ) -> None:
        """Register a recovery handler."""
        self._recovery_handlers[failure_type] = handler
    
    def create_scenario(
        self,
        name: str,
        failure_type: FailureType,
        affected_agents: List[str],
        expected_recovery_ms: int = 5000,
        parameters: Optional[Dict[str, Any]] = None,
    ) -> FailureScenario:
        """Create a failure scenario."""
        scenario = FailureScenario(
            scenario_id=str(uuid.uuid4()),
            name=name,
            failure_type=failure_type,
            affected_agents=affected_agents,
            failure_parameters=parameters or {},
            expected_recovery_ms=expected_recovery_ms,
        )
        
        self._scenarios[scenario.scenario_id] = scenario
        return scenario
    
    def simulate(self, scenario_id: str) -> Optional[FailureResult]:
        """Simulate a failure scenario."""
        if scenario_id not in self._scenarios:
            return None
        
        scenario = self._scenarios[scenario_id]
        started_at = datetime.now()
        
        # Inject failure
        failure_state = self._inject_failure(scenario)
        
        # Attempt recovery
        recovery_result = self._attempt_recovery(scenario, failure_state)
        
        completed_at = datetime.now()
        actual_recovery_ms = (completed_at - started_at).total_seconds() * 1000
        
        result = FailureResult(
            result_id=str(uuid.uuid4()),
            scenario_id=scenario_id,
            failure_type=scenario.failure_type,
            outcome=recovery_result["outcome"],
            actual_recovery_ms=actual_recovery_ms,
            data_loss=recovery_result.get("data_loss", False),
            service_degradation=recovery_result.get("degradation", 0.0),
            cascaded_failures=recovery_result.get("cascades", 0),
            recovery_steps=recovery_result.get("steps", []),
            errors=recovery_result.get("errors", []),
            started_at=started_at,
            completed_at=completed_at,
        )
        
        self._results[result.result_id] = result
        return result
    
    def _inject_failure(self, scenario: FailureScenario) -> Dict[str, Any]:
        """Inject a failure."""
        if scenario.failure_type in self._failure_handlers:
            return self._failure_handlers[scenario.failure_type](scenario)
        
        # Default failure injection
        import random
        
        state = {
            "affected": scenario.affected_agents,
            "severity": random.uniform(0.3, 1.0),
            "cascades": 0,
        }
        
        # Simulate cascade for cascade failures
        if scenario.failure_type == FailureType.CASCADE_FAILURE:
            state["cascades"] = random.randint(1, len(scenario.affected_agents))
        
        return state
    
    def _attempt_recovery(
        self,
        scenario: FailureScenario,
        failure_state: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Attempt recovery from failure."""
        if scenario.failure_type in self._recovery_handlers:
            outcome = self._recovery_handlers[scenario.failure_type](scenario, failure_state)
            return {"outcome": outcome}
        
        # Default recovery simulation
        import random
        
        severity = failure_state.get("severity", 0.5)
        recovery_probability = 1.0 - (severity * 0.5)
        
        steps = [
            "Detected failure",
            "Isolated affected components",
            "Initiated recovery protocol",
        ]
        
        if random.random() < recovery_probability:
            if severity < 0.3:
                outcome = RecoveryOutcome.RECOVERED
                steps.append("Full recovery completed")
            else:
                outcome = RecoveryOutcome.DEGRADED
                steps.append("Recovered with degradation")
        else:
            outcome = RecoveryOutcome.FAILED
            steps.append("Recovery failed")
        
        return {
            "outcome": outcome,
            "data_loss": severity > 0.7,
            "degradation": severity * 0.3 if outcome == RecoveryOutcome.DEGRADED else 0,
            "cascades": failure_state.get("cascades", 0),
            "steps": steps,
            "errors": [] if outcome != RecoveryOutcome.FAILED else ["Recovery timeout exceeded"],
        }
    
    def run_all_scenarios(self) -> List[FailureResult]:
        """Run all failure scenarios."""
        results = []
        for scenario_id in self._scenarios:
            result = self.simulate(scenario_id)
            if result:
                results.append(result)
        return results
    
    def get_scenario(self, scenario_id: str) -> Optional[FailureScenario]:
        """Get a scenario."""
        return self._scenarios.get(scenario_id)
    
    def get_result(self, result_id: str) -> Optional[FailureResult]:
        """Get a result."""
        return self._results.get(result_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get failure simulator statistics."""
        by_type = {}
        by_outcome = {}
        
        for r in self._results.values():
            by_type[r.failure_type.value] = by_type.get(r.failure_type.value, 0) + 1
            by_outcome[r.outcome.value] = by_outcome.get(r.outcome.value, 0) + 1
        
        return {
            "total_scenarios": len(self._scenarios),
            "total_simulations": len(self._results),
            "by_type": by_type,
            "by_outcome": by_outcome,
            "recovered": by_outcome.get("recovered", 0),
            "failed": by_outcome.get("failed", 0),
        }
