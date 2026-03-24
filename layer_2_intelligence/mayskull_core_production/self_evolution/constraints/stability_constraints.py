# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Stability Constraints
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class StabilityMetric(str, Enum):
    """Stability metrics."""
    UPTIME = "uptime"
    ERROR_RATE = "error_rate"
    LATENCY_VARIANCE = "latency_variance"
    THROUGHPUT = "throughput"
    CONSISTENCY = "consistency"


class ConstraintSeverity(str, Enum):
    """Constraint severity."""
    CRITICAL = "critical"
    MAJOR = "major"
    MINOR = "minor"
    WARNING = "warning"


@dataclass
class StabilityLimit:
    """A stability limit."""
    limit_id: str
    metric: StabilityMetric
    min_value: Optional[float]
    max_value: Optional[float]
    severity: ConstraintSeverity


@dataclass
class StabilityConstraint:
    """A stability constraint."""
    constraint_id: str
    name: str
    limits: List[StabilityLimit]
    description: str
    active: bool = True


@dataclass
class StabilityGuard:
    """A stability guard event."""
    guard_id: str
    constraint: StabilityConstraint
    limit_violated: StabilityLimit
    current_value: float
    action_taken: str
    timestamp: datetime = field(default_factory=datetime.now)


class StabilityConstraintEngine:
    """
    Engine for stability constraints.
    
    Ensures:
    - System uptime
    - Error rate bounds
    - Latency consistency
    - Throughput stability
    """
    
    def __init__(self):
        self._constraints: List[StabilityConstraint] = []
        self._guards: List[StabilityGuard] = []
        self._current_metrics: Dict[StabilityMetric, float] = {}
        self._metric_history: Dict[StabilityMetric, List[float]] = {}
    
    def add_constraint(
        self,
        name: str,
        limits: List[StabilityLimit],
        description: str = "",
    ) -> StabilityConstraint:
        """Add a stability constraint."""
        constraint = StabilityConstraint(
            constraint_id=str(uuid.uuid4()),
            name=name,
            limits=limits,
            description=description,
        )
        self._constraints.append(constraint)
        return constraint
    
    def create_limit(
        self,
        metric: StabilityMetric,
        min_value: Optional[float] = None,
        max_value: Optional[float] = None,
        severity: ConstraintSeverity = ConstraintSeverity.MAJOR,
    ) -> StabilityLimit:
        """Create a stability limit."""
        return StabilityLimit(
            limit_id=str(uuid.uuid4()),
            metric=metric,
            min_value=min_value,
            max_value=max_value,
            severity=severity,
        )
    
    def update_metric(self, metric: StabilityMetric, value: float) -> None:
        """Update a stability metric."""
        self._current_metrics[metric] = value
        
        if metric not in self._metric_history:
            self._metric_history[metric] = []
        self._metric_history[metric].append(value)
        
        # Keep only last 100 values
        if len(self._metric_history[metric]) > 100:
            self._metric_history[metric] = self._metric_history[metric][-100:]
    
    def check(self) -> List[StabilityGuard]:
        """Check all stability constraints."""
        guards = []
        
        for constraint in self._constraints:
            if not constraint.active:
                continue
            
            for limit in constraint.limits:
                current = self._current_metrics.get(limit.metric)
                if current is None:
                    continue
                
                violated = False
                
                if limit.min_value is not None and current < limit.min_value:
                    violated = True
                if limit.max_value is not None and current > limit.max_value:
                    violated = True
                
                if violated:
                    action = self._determine_action(limit.severity)
                    
                    guard = StabilityGuard(
                        guard_id=str(uuid.uuid4()),
                        constraint=constraint,
                        limit_violated=limit,
                        current_value=current,
                        action_taken=action,
                    )
                    guards.append(guard)
                    self._guards.append(guard)
        
        return guards
    
    def _determine_action(self, severity: ConstraintSeverity) -> str:
        """Determine action based on severity."""
        actions = {
            ConstraintSeverity.CRITICAL: "halt_evolution",
            ConstraintSeverity.MAJOR: "pause_and_review",
            ConstraintSeverity.MINOR: "log_warning",
            ConstraintSeverity.WARNING: "monitor",
        }
        return actions.get(severity, "monitor")
    
    def get_stability_score(self) -> float:
        """Calculate overall stability score."""
        if not self._current_metrics:
            return 1.0
        
        scores = []
        
        for constraint in self._constraints:
            if not constraint.active:
                continue
            
            constraint_score = 1.0
            
            for limit in constraint.limits:
                current = self._current_metrics.get(limit.metric)
                if current is None:
                    continue
                
                # Calculate how close we are to limits
                if limit.min_value is not None and limit.max_value is not None:
                    range_val = limit.max_value - limit.min_value
                    if range_val > 0:
                        normalized = (current - limit.min_value) / range_val
                        # Best score at 0.5 (middle of range)
                        limit_score = 1 - abs(normalized - 0.5) * 2
                        constraint_score = min(constraint_score, max(0, limit_score))
                elif limit.min_value is not None:
                    if current < limit.min_value:
                        constraint_score = 0.0
                elif limit.max_value is not None:
                    if current > limit.max_value:
                        constraint_score = 0.0
            
            scores.append(constraint_score)
        
        return sum(scores) / len(scores) if scores else 1.0
    
    def get_metric_trend(self, metric: StabilityMetric) -> str:
        """Get trend for a metric."""
        history = self._metric_history.get(metric, [])
        
        if len(history) < 2:
            return "stable"
        
        recent = history[-10:]
        if len(recent) < 2:
            return "stable"
        
        first_half = sum(recent[:len(recent)//2]) / (len(recent)//2)
        second_half = sum(recent[len(recent)//2:]) / (len(recent) - len(recent)//2)
        
        diff = second_half - first_half
        threshold = abs(first_half) * 0.1 if first_half != 0 else 0.01
        
        if diff > threshold:
            return "increasing"
        elif diff < -threshold:
            return "decreasing"
        return "stable"
    
    def get_stats(self) -> Dict[str, Any]:
        """Get stability constraint statistics."""
        by_severity = {}
        for g in self._guards:
            sev = g.limit_violated.severity.value
            by_severity[sev] = by_severity.get(sev, 0) + 1
        
        return {
            "total_constraints": len(self._constraints),
            "active_constraints": sum(1 for c in self._constraints if c.active),
            "total_guards": len(self._guards),
            "current_metrics": {m.value: v for m, v in self._current_metrics.items()},
            "stability_score": self.get_stability_score(),
            "by_severity": by_severity,
        }
