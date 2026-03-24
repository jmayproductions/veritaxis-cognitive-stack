# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Stress Tests
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class StressType(str, Enum):
    """Types of stress tests."""
    HIGH_LOAD = "high_load"
    CONCURRENT_ACCESS = "concurrent_access"
    RAPID_EVENTS = "rapid_events"
    RESOURCE_EXHAUSTION = "resource_exhaustion"
    CASCADE_FAILURES = "cascade_failures"


class StressLevel(str, Enum):
    """Levels of stress."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    EXTREME = "extreme"


@dataclass
class StressTest:
    """A stress test configuration."""
    test_id: str
    name: str
    stress_type: StressType
    stress_level: StressLevel
    duration_seconds: int
    parameters: Dict[str, Any]
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class StressResult:
    """Result of a stress test."""
    result_id: str
    test_id: str
    passed: bool
    peak_load: float
    failures: int
    recovery_time_ms: Optional[float]
    metrics: Dict[str, float]
    errors: List[str]
    started_at: datetime
    completed_at: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


class StressTester:
    """
    Stress testing engine.
    
    Provides:
    - Stress test definition
    - Load generation
    - Result analysis
    """
    
    def __init__(self):
        self._tests: Dict[str, StressTest] = {}
        self._results: Dict[str, StressResult] = {}
        self._stress_multipliers = {
            StressLevel.LOW: 1.0,
            StressLevel.MEDIUM: 2.0,
            StressLevel.HIGH: 5.0,
            StressLevel.EXTREME: 10.0,
        }
        self._handlers: Dict[StressType, Callable] = {}
    
    def register_handler(
        self,
        stress_type: StressType,
        handler: Callable[[StressTest], StressResult],
    ) -> None:
        """Register a stress test handler."""
        self._handlers[stress_type] = handler
    
    def create_test(
        self,
        name: str,
        stress_type: StressType,
        stress_level: StressLevel,
        duration_seconds: int = 60,
        parameters: Optional[Dict[str, Any]] = None,
    ) -> StressTest:
        """Create a stress test."""
        test = StressTest(
            test_id=str(uuid.uuid4()),
            name=name,
            stress_type=stress_type,
            stress_level=stress_level,
            duration_seconds=duration_seconds,
            parameters=parameters or {},
        )
        
        self._tests[test.test_id] = test
        return test
    
    def run_test(self, test_id: str) -> Optional[StressResult]:
        """Run a stress test."""
        if test_id not in self._tests:
            return None
        
        test = self._tests[test_id]
        started_at = datetime.now()
        
        # Use custom handler if available
        if test.stress_type in self._handlers:
            result = self._handlers[test.stress_type](test)
            self._results[result.result_id] = result
            return result
        
        # Default stress simulation
        result = self._simulate_stress(test, started_at)
        self._results[result.result_id] = result
        return result
    
    def _simulate_stress(
        self,
        test: StressTest,
        started_at: datetime,
    ) -> StressResult:
        """Simulate stress test."""
        import random
        
        multiplier = self._stress_multipliers[test.stress_level]
        base_load = test.parameters.get("base_load", 100)
        
        # Simulate load
        peak_load = base_load * multiplier
        
        # Simulate failures based on stress level
        failure_probability = {
            StressLevel.LOW: 0.01,
            StressLevel.MEDIUM: 0.05,
            StressLevel.HIGH: 0.15,
            StressLevel.EXTREME: 0.30,
        }
        
        failures = 0
        errors = []
        
        iterations = test.duration_seconds * 10  # 10 iterations per second
        for i in range(iterations):
            if random.random() < failure_probability[test.stress_level]:
                failures += 1
                errors.append(f"Failure at iteration {i}")
        
        # Calculate pass/fail
        failure_threshold = test.parameters.get("failure_threshold", 0.1)
        failure_rate = failures / iterations if iterations > 0 else 0
        passed = failure_rate <= failure_threshold
        
        # Calculate recovery time
        recovery_time = None
        if failures > 0:
            recovery_time = random.uniform(100, 1000) * multiplier
        
        completed_at = datetime.now()
        
        return StressResult(
            result_id=str(uuid.uuid4()),
            test_id=test.test_id,
            passed=passed,
            peak_load=peak_load,
            failures=failures,
            recovery_time_ms=recovery_time,
            metrics={
                "iterations": iterations,
                "failure_rate": failure_rate,
                "load_multiplier": multiplier,
            },
            errors=errors[:10],  # First 10 errors
            started_at=started_at,
            completed_at=completed_at,
        )
    
    def run_suite(
        self,
        test_ids: Optional[List[str]] = None,
    ) -> List[StressResult]:
        """Run a suite of stress tests."""
        ids = test_ids or list(self._tests.keys())
        results = []
        
        for test_id in ids:
            result = self.run_test(test_id)
            if result:
                results.append(result)
        
        return results
    
    def get_result(self, result_id: str) -> Optional[StressResult]:
        """Get a stress test result."""
        return self._results.get(result_id)
    
    def get_test_results(self, test_id: str) -> List[StressResult]:
        """Get all results for a test."""
        return [r for r in self._results.values() if r.test_id == test_id]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get stress tester statistics."""
        by_type = {}
        by_level = {}
        
        for test in self._tests.values():
            by_type[test.stress_type.value] = by_type.get(test.stress_type.value, 0) + 1
            by_level[test.stress_level.value] = by_level.get(test.stress_level.value, 0) + 1
        
        passed = sum(1 for r in self._results.values() if r.passed)
        
        return {
            "total_tests": len(self._tests),
            "total_results": len(self._results),
            "passed": passed,
            "failed": len(self._results) - passed,
            "by_type": by_type,
            "by_level": by_level,
        }
