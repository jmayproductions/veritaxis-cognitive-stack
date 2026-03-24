# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Scale Simulations
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class ScaleDimension(str, Enum):
    """Dimensions of scaling."""
    AGENT_COUNT = "agent_count"
    TASK_THROUGHPUT = "task_throughput"
    MESSAGE_VOLUME = "message_volume"
    CONCURRENT_OPERATIONS = "concurrent_operations"
    DATA_VOLUME = "data_volume"


class ScalePattern(str, Enum):
    """Patterns of scaling."""
    LINEAR = "linear"
    EXPONENTIAL = "exponential"
    STEP = "step"
    SPIKE = "spike"
    GRADUAL = "gradual"


@dataclass
class ScaleTest:
    """A scale test configuration."""
    test_id: str
    name: str
    dimension: ScaleDimension
    pattern: ScalePattern
    start_value: float
    end_value: float
    steps: int
    step_duration_seconds: int
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ScaleResult:
    """Result of scale test."""
    result_id: str
    test_id: str
    dimension: ScaleDimension
    achieved_scale: float
    breaking_point: Optional[float]
    latency_curve: List[Dict[str, float]]
    throughput_curve: List[Dict[str, float]]
    error_rate_curve: List[Dict[str, float]]
    passed: bool
    started_at: datetime
    completed_at: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


class ScaleSimulator:
    """
    Scale simulation engine.
    
    Provides:
    - Scale testing
    - Breaking point detection
    - Performance curve analysis
    """
    
    def __init__(self):
        self._tests: Dict[str, ScaleTest] = {}
        self._results: Dict[str, ScaleResult] = {}
        self._scale_handlers: Dict[ScaleDimension, Callable] = {}
    
    def register_handler(
        self,
        dimension: ScaleDimension,
        handler: Callable[[float], Dict[str, float]],
    ) -> None:
        """Register a scale handler."""
        self._scale_handlers[dimension] = handler
    
    def create_test(
        self,
        name: str,
        dimension: ScaleDimension,
        start_value: float,
        end_value: float,
        steps: int = 10,
        pattern: ScalePattern = ScalePattern.LINEAR,
        step_duration_seconds: int = 10,
    ) -> ScaleTest:
        """Create a scale test."""
        test = ScaleTest(
            test_id=str(uuid.uuid4()),
            name=name,
            dimension=dimension,
            pattern=pattern,
            start_value=start_value,
            end_value=end_value,
            steps=steps,
            step_duration_seconds=step_duration_seconds,
        )
        
        self._tests[test.test_id] = test
        return test
    
    def run_test(self, test_id: str) -> Optional[ScaleResult]:
        """Run a scale test."""
        if test_id not in self._tests:
            return None
        
        test = self._tests[test_id]
        started_at = datetime.now()
        
        # Generate scale values
        scale_values = self._generate_scale_values(test)
        
        latency_curve = []
        throughput_curve = []
        error_rate_curve = []
        breaking_point = None
        achieved_scale = test.start_value
        
        for scale in scale_values:
            metrics = self._measure_at_scale(test.dimension, scale)
            
            latency_curve.append({"scale": scale, "value": metrics["latency"]})
            throughput_curve.append({"scale": scale, "value": metrics["throughput"]})
            error_rate_curve.append({"scale": scale, "value": metrics["error_rate"]})
            
            achieved_scale = scale
            
            # Check for breaking point
            if metrics["error_rate"] > 0.5 or metrics["latency"] > 10000:
                breaking_point = scale
                break
        
        completed_at = datetime.now()
        
        # Determine pass/fail
        passed = breaking_point is None or breaking_point >= test.end_value * 0.8
        
        result = ScaleResult(
            result_id=str(uuid.uuid4()),
            test_id=test_id,
            dimension=test.dimension,
            achieved_scale=achieved_scale,
            breaking_point=breaking_point,
            latency_curve=latency_curve,
            throughput_curve=throughput_curve,
            error_rate_curve=error_rate_curve,
            passed=passed,
            started_at=started_at,
            completed_at=completed_at,
        )
        
        self._results[result.result_id] = result
        return result
    
    def _generate_scale_values(self, test: ScaleTest) -> List[float]:
        """Generate scale values for test."""
        import math
        
        values = []
        
        if test.pattern == ScalePattern.LINEAR:
            step_size = (test.end_value - test.start_value) / test.steps
            for i in range(test.steps + 1):
                values.append(test.start_value + step_size * i)
        
        elif test.pattern == ScalePattern.EXPONENTIAL:
            ratio = (test.end_value / test.start_value) ** (1 / test.steps)
            for i in range(test.steps + 1):
                values.append(test.start_value * (ratio ** i))
        
        elif test.pattern == ScalePattern.STEP:
            step_size = (test.end_value - test.start_value) / test.steps
            for i in range(test.steps + 1):
                values.append(test.start_value + step_size * i)
        
        elif test.pattern == ScalePattern.SPIKE:
            mid = test.steps // 2
            for i in range(test.steps + 1):
                if i < mid:
                    values.append(test.start_value)
                elif i == mid:
                    values.append(test.end_value)
                else:
                    values.append(test.start_value)
        
        else:
            step_size = (test.end_value - test.start_value) / test.steps
            for i in range(test.steps + 1):
                values.append(test.start_value + step_size * i)
        
        return values
    
    def _measure_at_scale(
        self,
        dimension: ScaleDimension,
        scale: float,
    ) -> Dict[str, float]:
        """Measure metrics at a scale point."""
        if dimension in self._scale_handlers:
            return self._scale_handlers[dimension](scale)
        
        # Default simulation
        import random
        import math
        
        # Simulate latency increasing with scale
        base_latency = 10
        latency = base_latency * (1 + math.log(1 + scale / 100))
        latency *= random.uniform(0.9, 1.1)
        
        # Simulate throughput approaching a limit
        max_throughput = 10000
        throughput = max_throughput * (1 - math.exp(-scale / 500))
        throughput *= random.uniform(0.95, 1.05)
        
        # Simulate error rate increasing at high scale
        error_rate = 0.01 * (1 + (scale / 1000) ** 2)
        error_rate = min(error_rate, 1.0)
        error_rate *= random.uniform(0.8, 1.2)
        
        return {
            "latency": latency,
            "throughput": throughput,
            "error_rate": error_rate,
        }
    
    def analyze_results(self, result_id: str) -> Dict[str, Any]:
        """Analyze scale test results."""
        if result_id not in self._results:
            return {}
        
        result = self._results[result_id]
        
        # Calculate averages
        avg_latency = sum(p["value"] for p in result.latency_curve) / len(result.latency_curve) if result.latency_curve else 0
        max_throughput = max(p["value"] for p in result.throughput_curve) if result.throughput_curve else 0
        max_error_rate = max(p["value"] for p in result.error_rate_curve) if result.error_rate_curve else 0
        
        return {
            "achieved_scale": result.achieved_scale,
            "breaking_point": result.breaking_point,
            "avg_latency": avg_latency,
            "max_throughput": max_throughput,
            "max_error_rate": max_error_rate,
            "passed": result.passed,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get scale simulator statistics."""
        by_dimension = {}
        by_pattern = {}
        
        for t in self._tests.values():
            by_dimension[t.dimension.value] = by_dimension.get(t.dimension.value, 0) + 1
            by_pattern[t.pattern.value] = by_pattern.get(t.pattern.value, 0) + 1
        
        return {
            "total_tests": len(self._tests),
            "total_results": len(self._results),
            "passed": sum(1 for r in self._results.values() if r.passed),
            "by_dimension": by_dimension,
            "by_pattern": by_pattern,
        }
