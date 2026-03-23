# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Failure Simulator
# ═══════════════════════════════════════════════════════════════════════════════

"""
Failure simulator.

Simulates failures in distributed systems.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import random


class FailureType(Enum):
    """Failure types."""
    NODE_CRASH = "node_crash"
    NETWORK_PARTITION = "network_partition"
    BYZANTINE = "byzantine"
    SLOWDOWN = "slowdown"
    MEMORY_EXHAUSTION = "memory_exhaustion"
    DISK_FAILURE = "disk_failure"


class FailureSeverity(Enum):
    """Failure severity."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class SimulatedFailure:
    """Simulated failure."""
    id: str
    type: FailureType
    severity: FailureSeverity
    affected_nodes: List[str]
    start_tick: int
    duration: int
    resolved: bool = False


@dataclass
class FailureScenario:
    """Failure scenario."""
    id: str
    name: str
    failures: List[SimulatedFailure]
    description: str


class FailureSimulator:
    """
    Failure simulator.
    
    Simulates system failures.
    """
    
    def __init__(self, seed: Optional[int] = None):
        if seed:
            random.seed(seed)
        
        self._failures: Dict[str, SimulatedFailure] = {}
        self._scenarios: Dict[str, FailureScenario] = {}
        self._active_failures: List[str] = []
        
        # Current tick
        self._tick = 0
        
        # Failure probabilities
        self._probabilities = {
            FailureType.NODE_CRASH: 0.01,
            FailureType.NETWORK_PARTITION: 0.005,
            FailureType.BYZANTINE: 0.001,
            FailureType.SLOWDOWN: 0.02,
            FailureType.MEMORY_EXHAUSTION: 0.005,
            FailureType.DISK_FAILURE: 0.002,
        }
        
        # Statistics
        self._stats = {
            "failures_injected": 0,
            "failures_resolved": 0,
            "scenarios_run": 0,
        }
    
    def inject_failure(
        self,
        failure_type: FailureType,
        affected_nodes: List[str],
        duration: int = 10,
        severity: FailureSeverity = FailureSeverity.MEDIUM,
    ) -> SimulatedFailure:
        """Inject failure into simulation."""
        failure = SimulatedFailure(
            id=f"fail-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            type=failure_type,
            severity=severity,
            affected_nodes=affected_nodes,
            start_tick=self._tick,
            duration=duration,
        )
        
        self._failures[failure.id] = failure
        self._active_failures.append(failure.id)
        self._stats["failures_injected"] += 1
        
        return failure
    
    def create_scenario(
        self,
        name: str,
        failures: List[Dict[str, Any]],
        description: str = "",
    ) -> FailureScenario:
        """Create failure scenario."""
        simulated_failures = []
        
        for f in failures:
            failure = SimulatedFailure(
                id=f"fail-{len(simulated_failures):03d}",
                type=FailureType(f.get("type", "node_crash")),
                severity=FailureSeverity(f.get("severity", "medium")),
                affected_nodes=f.get("nodes", []),
                start_tick=f.get("start_tick", 0),
                duration=f.get("duration", 10),
            )
            simulated_failures.append(failure)
        
        scenario = FailureScenario(
            id=f"scen-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            name=name,
            failures=simulated_failures,
            description=description,
        )
        
        self._scenarios[scenario.id] = scenario
        
        return scenario
    
    def run_scenario(
        self,
        scenario_id: str,
    ) -> Dict[str, Any]:
        """Run failure scenario."""
        scenario = self._scenarios.get(scenario_id)
        if not scenario:
            return {"run": False, "reason": "not_found"}
        
        for failure in scenario.failures:
            self._failures[failure.id] = failure
            self._active_failures.append(failure.id)
        
        self._stats["scenarios_run"] += 1
        self._stats["failures_injected"] += len(scenario.failures)
        
        return {
            "run": True,
            "failures_active": len(scenario.failures),
        }
    
    def tick(self) -> Dict[str, Any]:
        """Advance simulation tick."""
        self._tick += 1
        
        resolved = []
        still_active = []
        
        # Check for expired failures
        for failure_id in self._active_failures:
            failure = self._failures[failure_id]
            
            if self._tick >= failure.start_tick + failure.duration:
                failure.resolved = True
                resolved.append(failure_id)
                self._stats["failures_resolved"] += 1
            else:
                still_active.append(failure_id)
        
        self._active_failures = still_active
        
        return {
            "tick": self._tick,
            "resolved": resolved,
            "active": len(self._active_failures),
        }
    
    def generate_random_failure(
        self,
        nodes: List[str],
    ) -> Optional[SimulatedFailure]:
        """Generate random failure based on probabilities."""
        for failure_type, prob in self._probabilities.items():
            if random.random() < prob:
                # Select random affected nodes
                count = random.randint(1, max(1, len(nodes) // 3))
                affected = random.sample(nodes, min(count, len(nodes)))
                
                return self.inject_failure(
                    failure_type,
                    affected,
                    duration=random.randint(5, 30),
                )
        
        return None
    
    def is_node_affected(
        self,
        node_id: str,
    ) -> List[SimulatedFailure]:
        """Check if node is affected by active failures."""
        affected_by = []
        
        for failure_id in self._active_failures:
            failure = self._failures[failure_id]
            if node_id in failure.affected_nodes:
                affected_by.append(failure)
        
        return affected_by
    
    def resolve_failure(
        self,
        failure_id: str,
    ) -> bool:
        """Manually resolve failure."""
        if failure_id not in self._failures:
            return False
        
        self._failures[failure_id].resolved = True
        
        if failure_id in self._active_failures:
            self._active_failures.remove(failure_id)
            self._stats["failures_resolved"] += 1
        
        return True
    
    def set_probability(
        self,
        failure_type: FailureType,
        probability: float,
    ) -> None:
        """Set failure probability."""
        self._probabilities[failure_type] = max(0.0, min(1.0, probability))
    
    def get_active_failures(self) -> List[SimulatedFailure]:
        """Get active failures."""
        return [self._failures[f] for f in self._active_failures]
    
    def get_failure(
        self,
        failure_id: str,
    ) -> Optional[SimulatedFailure]:
        """Get failure."""
        return self._failures.get(failure_id)
    
    def get_scenario(
        self,
        scenario_id: str,
    ) -> Optional[FailureScenario]:
        """Get scenario."""
        return self._scenarios.get(scenario_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get simulator statistics."""
        return {
            "tick": self._tick,
            "active_failures": len(self._active_failures),
            "total_failures": len(self._failures),
            "scenarios": len(self._scenarios),
            **self._stats,
        }
