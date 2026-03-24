# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Stability Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class StabilityLevel(str, Enum):
    """Levels of system stability."""
    STABLE = "stable"
    SLIGHTLY_UNSTABLE = "slightly_unstable"
    UNSTABLE = "unstable"
    CRITICAL = "critical"
    RECOVERING = "recovering"


class StabilityMetric(str, Enum):
    """Metrics for measuring stability."""
    VARIANCE = "variance"
    DRIFT = "drift"
    OSCILLATION = "oscillation"
    CONVERGENCE = "convergence"
    ENTROPY = "entropy"


@dataclass
class StabilityMeasurement:
    """A stability measurement."""
    measurement_id: str
    metric: StabilityMetric
    value: float
    threshold: float
    is_stable: bool
    timestamp: datetime = field(default_factory=datetime.now)
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class StabilityReport:
    """A stability assessment report."""
    report_id: str
    level: StabilityLevel
    measurements: List[StabilityMeasurement]
    overall_score: float
    issues: List[str]
    recommendations: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class StabilityConstraint:
    """A constraint for stability."""
    constraint_id: str
    name: str
    metric: StabilityMetric
    max_value: float
    action_on_violation: str
    enabled: bool = True


class StabilityEngine:
    """
    Engine for maintaining system stability.
    
    Prevents runaway evolution by:
    - Monitoring stability metrics
    - Enforcing stability constraints
    - Triggering stabilization actions
    - Blocking destabilizing changes
    """
    
    def __init__(self):
        self._measurements: Dict[str, List[StabilityMeasurement]] = {}
        self._reports: List[StabilityReport] = []
        self._constraints: Dict[str, StabilityConstraint] = {}
        self._current_level: StabilityLevel = StabilityLevel.STABLE
        self._stability_handlers: Dict[StabilityLevel, Callable] = {}
        self._thresholds: Dict[StabilityMetric, float] = {
            StabilityMetric.VARIANCE: 0.2,
            StabilityMetric.DRIFT: 0.15,
            StabilityMetric.OSCILLATION: 0.25,
            StabilityMetric.CONVERGENCE: 0.8,  # Higher is better
            StabilityMetric.ENTROPY: 0.3,
        }
    
    def measure(
        self,
        metric: StabilityMetric,
        value: float,
        context: Optional[Dict[str, Any]] = None,
    ) -> StabilityMeasurement:
        """Take a stability measurement."""
        threshold = self._thresholds.get(metric, 0.5)
        
        # For convergence, higher is better
        if metric == StabilityMetric.CONVERGENCE:
            is_stable = value >= threshold
        else:
            is_stable = value <= threshold
        
        measurement = StabilityMeasurement(
            measurement_id=str(uuid.uuid4()),
            metric=metric,
            value=value,
            threshold=threshold,
            is_stable=is_stable,
            context=context or {},
        )
        
        # Store measurement
        if metric.value not in self._measurements:
            self._measurements[metric.value] = []
        self._measurements[metric.value].append(measurement)
        
        # Check constraints
        self._check_constraints(measurement)
        
        return measurement
    
    def _check_constraints(self, measurement: StabilityMeasurement) -> None:
        """Check if measurement violates any constraints."""
        for constraint in self._constraints.values():
            if not constraint.enabled:
                continue
            
            if constraint.metric == measurement.metric:
                if measurement.value > constraint.max_value:
                    self._handle_violation(constraint, measurement)
    
    def _handle_violation(
        self,
        constraint: StabilityConstraint,
        measurement: StabilityMeasurement,
    ) -> None:
        """Handle a constraint violation."""
        action = constraint.action_on_violation
        
        if action == "warn":
            pass  # Log warning
        elif action == "block":
            self._current_level = StabilityLevel.UNSTABLE
        elif action == "recover":
            self._current_level = StabilityLevel.RECOVERING
        elif action == "critical":
            self._current_level = StabilityLevel.CRITICAL
    
    def assess_stability(self) -> StabilityReport:
        """Perform a full stability assessment."""
        measurements = []
        issues = []
        recommendations = []
        
        # Collect latest measurements for each metric
        for metric in StabilityMetric:
            if metric.value in self._measurements and self._measurements[metric.value]:
                latest = self._measurements[metric.value][-1]
                measurements.append(latest)
                
                if not latest.is_stable:
                    issues.append(f"{metric.value}_exceeds_threshold")
                    recommendations.append(f"reduce_{metric.value}")
        
        # Calculate overall score
        if measurements:
            stable_count = sum(1 for m in measurements if m.is_stable)
            overall_score = stable_count / len(measurements)
        else:
            overall_score = 1.0
        
        # Determine level
        if overall_score >= 0.9:
            level = StabilityLevel.STABLE
        elif overall_score >= 0.7:
            level = StabilityLevel.SLIGHTLY_UNSTABLE
        elif overall_score >= 0.5:
            level = StabilityLevel.UNSTABLE
        else:
            level = StabilityLevel.CRITICAL
        
        self._current_level = level
        
        report = StabilityReport(
            report_id=str(uuid.uuid4()),
            level=level,
            measurements=measurements,
            overall_score=overall_score,
            issues=issues,
            recommendations=recommendations,
        )
        
        self._reports.append(report)
        
        # Trigger handler if registered
        if level in self._stability_handlers:
            self._stability_handlers[level](report)
        
        return report
    
    def add_constraint(
        self,
        name: str,
        metric: StabilityMetric,
        max_value: float,
        action_on_violation: str = "warn",
    ) -> StabilityConstraint:
        """Add a stability constraint."""
        constraint = StabilityConstraint(
            constraint_id=str(uuid.uuid4()),
            name=name,
            metric=metric,
            max_value=max_value,
            action_on_violation=action_on_violation,
        )
        
        self._constraints[constraint.constraint_id] = constraint
        return constraint
    
    def remove_constraint(self, constraint_id: str) -> bool:
        """Remove a constraint."""
        if constraint_id in self._constraints:
            del self._constraints[constraint_id]
            return True
        return False
    
    def is_stable(self) -> bool:
        """Check if system is currently stable."""
        return self._current_level == StabilityLevel.STABLE
    
    def allows_change(self) -> bool:
        """Check if system stability allows changes."""
        return self._current_level in [
            StabilityLevel.STABLE,
            StabilityLevel.SLIGHTLY_UNSTABLE,
        ]
    
    def register_handler(
        self,
        level: StabilityLevel,
        handler: Callable[[StabilityReport], None],
    ) -> None:
        """Register a handler for a stability level."""
        self._stability_handlers[level] = handler
    
    def set_threshold(
        self,
        metric: StabilityMetric,
        threshold: float,
    ) -> None:
        """Set threshold for a metric."""
        self._thresholds[metric] = threshold
    
    def get_current_level(self) -> StabilityLevel:
        """Get current stability level."""
        return self._current_level
    
    def get_metric_history(
        self,
        metric: StabilityMetric,
        limit: int = 100,
    ) -> List[StabilityMeasurement]:
        """Get history of a metric."""
        if metric.value not in self._measurements:
            return []
        return self._measurements[metric.value][-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get stability statistics."""
        total_measurements = sum(len(m) for m in self._measurements.values())
        
        return {
            "current_level": self._current_level.value,
            "total_measurements": total_measurements,
            "total_reports": len(self._reports),
            "total_constraints": len(self._constraints),
            "active_constraints": sum(1 for c in self._constraints.values() if c.enabled),
            "allows_change": self.allows_change(),
            "is_stable": self.is_stable(),
        }
