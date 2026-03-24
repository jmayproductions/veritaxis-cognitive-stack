# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Stability Simulator
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid
import random
import math


class StabilityMetric(str, Enum):
    """Stability metrics."""
    VARIANCE = "variance"
    OSCILLATION = "oscillation"
    CONVERGENCE = "convergence"
    DRIFT = "drift"
    ENTROPY = "entropy"


class PerturbationType(str, Enum):
    """Types of perturbations."""
    IMPULSE = "impulse"          # Single shock
    STEP = "step"                # Permanent change
    SINUSOIDAL = "sinusoidal"    # Oscillating
    RANDOM = "random"            # Random noise
    RAMP = "ramp"                # Gradual increase


@dataclass
class StabilityTest:
    """A stability test."""
    test_id: str
    perturbation_type: PerturbationType
    magnitude: float
    duration: int
    target_metric: StabilityMetric


@dataclass
class StabilityResult:
    """Result of a stability test."""
    result_id: str
    test: StabilityTest
    stable: bool
    recovery_time: Optional[int]
    max_deviation: float
    final_deviation: float
    trajectory: List[float]
    timestamp: datetime = field(default_factory=datetime.now)


class StabilitySimulator:
    """
    Simulator for stability analysis.
    
    Tests:
    - Response to perturbations
    - Recovery capability
    - Oscillation damping
    - Steady-state behavior
    """
    
    def __init__(self):
        self._tests: List[StabilityTest] = []
        self._results: List[StabilityResult] = []
        self._baseline: float = 1.0
        self._stability_threshold = 0.1
        self._recovery_threshold = 0.05
    
    def set_baseline(self, baseline: float) -> None:
        """Set baseline value."""
        self._baseline = baseline
    
    def set_thresholds(
        self,
        stability: float = 0.1,
        recovery: float = 0.05,
    ) -> None:
        """Set stability thresholds."""
        self._stability_threshold = stability
        self._recovery_threshold = recovery
    
    def create_test(
        self,
        perturbation_type: PerturbationType,
        magnitude: float = 0.2,
        duration: int = 50,
        target_metric: StabilityMetric = StabilityMetric.VARIANCE,
    ) -> StabilityTest:
        """Create a stability test."""
        test = StabilityTest(
            test_id=str(uuid.uuid4()),
            perturbation_type=perturbation_type,
            magnitude=magnitude,
            duration=duration,
            target_metric=target_metric,
        )
        self._tests.append(test)
        return test
    
    def run_test(self, test: StabilityTest) -> StabilityResult:
        """Run a stability test."""
        trajectory = []
        current = self._baseline
        
        for t in range(test.duration):
            # Apply perturbation
            perturbation = self._generate_perturbation(test, t)
            
            # System response (simple damped oscillator model)
            damping = 0.1
            spring = 0.05
            
            # Force towards baseline with damping
            force = -spring * (current - self._baseline) - damping * perturbation
            current = current + perturbation + force
            
            trajectory.append(current)
        
        # Analyze trajectory
        deviations = [abs(v - self._baseline) for v in trajectory]
        max_deviation = max(deviations)
        final_deviation = deviations[-1]
        
        # Determine if stable
        stable = max_deviation < self._stability_threshold or final_deviation < self._recovery_threshold
        
        # Find recovery time
        recovery_time = None
        for i, dev in enumerate(deviations):
            if dev < self._recovery_threshold:
                recovery_time = i
                break
        
        result = StabilityResult(
            result_id=str(uuid.uuid4()),
            test=test,
            stable=stable,
            recovery_time=recovery_time,
            max_deviation=max_deviation,
            final_deviation=final_deviation,
            trajectory=trajectory,
        )
        
        self._results.append(result)
        return result
    
    def _generate_perturbation(
        self,
        test: StabilityTest,
        t: int,
    ) -> float:
        """Generate perturbation for time step."""
        if test.perturbation_type == PerturbationType.IMPULSE:
            return test.magnitude if t == 0 else 0.0
        
        elif test.perturbation_type == PerturbationType.STEP:
            return test.magnitude
        
        elif test.perturbation_type == PerturbationType.SINUSOIDAL:
            return test.magnitude * math.sin(t * 0.5)
        
        elif test.perturbation_type == PerturbationType.RANDOM:
            return random.gauss(0, test.magnitude)
        
        elif test.perturbation_type == PerturbationType.RAMP:
            return test.magnitude * (t / test.duration)
        
        return 0.0
    
    def run_comprehensive_test(
        self,
        magnitude: float = 0.2,
        duration: int = 50,
    ) -> Dict[str, StabilityResult]:
        """Run comprehensive stability tests."""
        results = {}
        
        for perturb_type in PerturbationType:
            test = self.create_test(perturb_type, magnitude, duration)
            result = self.run_test(test)
            results[perturb_type.value] = result
        
        return results
    
    def find_stability_margin(
        self,
        perturbation_type: PerturbationType = PerturbationType.STEP,
    ) -> Dict[str, Any]:
        """Find the stability margin (max perturbation before instability)."""
        for magnitude in [0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0]:
            test = self.create_test(perturbation_type, magnitude, duration=100)
            result = self.run_test(test)
            
            if not result.stable:
                return {
                    "stability_margin": magnitude - 0.05,
                    "first_unstable": magnitude,
                    "perturbation_type": perturbation_type.value,
                    "final_deviation": result.final_deviation,
                }
        
        return {
            "stability_margin": 1.0,
            "perturbation_type": perturbation_type.value,
            "note": "System remained stable at all tested magnitudes",
        }
    
    def analyze_trajectory(
        self,
        trajectory: List[float],
    ) -> Dict[str, Any]:
        """Analyze a trajectory for stability metrics."""
        if len(trajectory) < 2:
            return {"error": "Trajectory too short"}
        
        # Variance
        mean = sum(trajectory) / len(trajectory)
        variance = sum((v - mean) ** 2 for v in trajectory) / len(trajectory)
        
        # Oscillation (count zero crossings around baseline)
        crossings = 0
        for i in range(1, len(trajectory)):
            if (trajectory[i-1] - self._baseline) * (trajectory[i] - self._baseline) < 0:
                crossings += 1
        
        # Drift (difference between start and end)
        drift = trajectory[-1] - trajectory[0]
        
        # Convergence (is final value close to baseline?)
        convergence = abs(trajectory[-1] - self._baseline) < self._recovery_threshold
        
        return {
            "variance": variance,
            "std_dev": math.sqrt(variance),
            "oscillations": crossings,
            "drift": drift,
            "converged": convergence,
            "min_value": min(trajectory),
            "max_value": max(trajectory),
            "final_value": trajectory[-1],
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get simulator statistics."""
        by_type = {}
        stability_rates = {}
        
        for r in self._results:
            ptype = r.test.perturbation_type.value
            by_type[ptype] = by_type.get(ptype, {"total": 0, "stable": 0})
            by_type[ptype]["total"] += 1
            if r.stable:
                by_type[ptype]["stable"] += 1
        
        for ptype, counts in by_type.items():
            stability_rates[ptype] = counts["stable"] / counts["total"] if counts["total"] > 0 else 0
        
        return {
            "total_tests": len(self._tests),
            "total_results": len(self._results),
            "baseline": self._baseline,
            "stability_threshold": self._stability_threshold,
            "overall_stability_rate": sum(1 for r in self._results if r.stable) / len(self._results) if self._results else 1.0,
            "stability_rates": stability_rates,
        }
