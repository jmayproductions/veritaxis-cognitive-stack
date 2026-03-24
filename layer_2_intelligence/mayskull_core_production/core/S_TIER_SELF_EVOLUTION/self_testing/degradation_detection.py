# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Degradation Detection
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class DegradationType(str, Enum):
    """Types of degradation."""
    PERFORMANCE = "performance"    # Performance degradation
    ACCURACY = "accuracy"          # Accuracy degradation
    RELIABILITY = "reliability"    # Reliability degradation
    LATENCY = "latency"           # Latency increase
    RESOURCE = "resource"         # Resource exhaustion
    QUALITY = "quality"           # Output quality degradation


class DegradationSeverity(str, Enum):
    """Severity of degradation."""
    MINOR = "minor"        # <10% degradation
    MODERATE = "moderate"  # 10-25% degradation
    SIGNIFICANT = "significant"  # 25-50% degradation
    SEVERE = "severe"      # >50% degradation


@dataclass
class DegradationSignal:
    """A signal indicating degradation."""
    signal_id: str
    degradation_type: DegradationType
    severity: DegradationSeverity
    metric_name: str
    baseline_value: float
    current_value: float
    degradation_rate: float
    trend: str  # "declining", "stable", "recovering"
    detected_at: datetime = field(default_factory=datetime.now)
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DegradationBaseline:
    """Baseline for degradation comparison."""
    baseline_id: str
    metric_name: str
    value: float
    established_at: datetime
    sample_count: int
    confidence: float


class DegradationDetector:
    """
    Detector for system degradation.
    
    Monitors metrics over time to detect:
    - Performance degradation
    - Quality degradation
    - Resource degradation
    """
    
    def __init__(
        self,
        degradation_threshold: float = 0.1,
    ):
        self._threshold = degradation_threshold
        self._baselines: Dict[str, DegradationBaseline] = {}
        self._history: Dict[str, List[tuple]] = {}  # (timestamp, value)
        self._signals: List[DegradationSignal] = []
        self._detection_count = 0
    
    def establish_baseline(
        self,
        metric_name: str,
        values: List[float],
    ) -> DegradationBaseline:
        """Establish a baseline for a metric."""
        if not values:
            raise ValueError("Values list cannot be empty")
        
        avg_value = sum(values) / len(values)
        
        baseline = DegradationBaseline(
            baseline_id=str(uuid.uuid4()),
            metric_name=metric_name,
            value=avg_value,
            established_at=datetime.now(),
            sample_count=len(values),
            confidence=min(len(values) / 100, 1.0),
        )
        
        self._baselines[metric_name] = baseline
        return baseline
    
    def record_value(
        self,
        metric_name: str,
        value: float,
        degradation_type: DegradationType = DegradationType.PERFORMANCE,
    ) -> Optional[DegradationSignal]:
        """Record a metric value and check for degradation."""
        timestamp = datetime.now()
        
        # Store in history
        if metric_name not in self._history:
            self._history[metric_name] = []
        
        self._history[metric_name].append((timestamp, value))
        
        # Keep only last 1000 values
        if len(self._history[metric_name]) > 1000:
            self._history[metric_name] = self._history[metric_name][-1000:]
        
        # Check for degradation if baseline exists
        if metric_name in self._baselines:
            return self._check_degradation(metric_name, value, degradation_type)
        
        # Auto-establish baseline if enough history
        if len(self._history[metric_name]) >= 50:
            values = [v for _, v in self._history[metric_name][:50]]
            self.establish_baseline(metric_name, values)
        
        return None
    
    def _check_degradation(
        self,
        metric_name: str,
        value: float,
        degradation_type: DegradationType,
    ) -> Optional[DegradationSignal]:
        """Check if current value indicates degradation."""
        baseline = self._baselines[metric_name]
        
        if baseline.value == 0:
            return None
        
        # Calculate degradation rate
        # Positive rate = improvement, Negative rate = degradation
        degradation_rate = (baseline.value - value) / baseline.value
        
        # For some metrics, lower is better (latency, error rate)
        if degradation_type in [DegradationType.LATENCY, DegradationType.RESOURCE]:
            degradation_rate = (value - baseline.value) / baseline.value
        
        # Check if degradation exceeds threshold
        if degradation_rate > self._threshold:
            # Determine severity
            if degradation_rate > 0.5:
                severity = DegradationSeverity.SEVERE
            elif degradation_rate > 0.25:
                severity = DegradationSeverity.SIGNIFICANT
            elif degradation_rate > 0.1:
                severity = DegradationSeverity.MODERATE
            else:
                severity = DegradationSeverity.MINOR
            
            # Determine trend
            trend = self._calculate_trend(metric_name)
            
            signal = DegradationSignal(
                signal_id=str(uuid.uuid4()),
                degradation_type=degradation_type,
                severity=severity,
                metric_name=metric_name,
                baseline_value=baseline.value,
                current_value=value,
                degradation_rate=degradation_rate,
                trend=trend,
                context={
                    "baseline_confidence": baseline.confidence,
                    "samples_since_baseline": len(self._history.get(metric_name, [])),
                },
            )
            
            self._signals.append(signal)
            self._detection_count += 1
            return signal
        
        return None
    
    def _calculate_trend(self, metric_name: str) -> str:
        """Calculate the trend for a metric."""
        if metric_name not in self._history:
            return "stable"
        
        history = self._history[metric_name]
        
        if len(history) < 10:
            return "stable"
        
        recent = [v for _, v in history[-10:]]
        older = [v for _, v in history[-20:-10]] if len(history) >= 20 else recent
        
        recent_avg = sum(recent) / len(recent)
        older_avg = sum(older) / len(older)
        
        if older_avg == 0:
            return "stable"
        
        change = (recent_avg - older_avg) / abs(older_avg)
        
        if change < -0.05:
            return "declining"
        elif change > 0.05:
            return "recovering"
        else:
            return "stable"
    
    def detect_all(
        self,
        metrics: Dict[str, float],
        degradation_types: Optional[Dict[str, DegradationType]] = None,
    ) -> List[DegradationSignal]:
        """Detect degradation across multiple metrics."""
        signals = []
        degradation_types = degradation_types or {}
        
        for metric_name, value in metrics.items():
            deg_type = degradation_types.get(metric_name, DegradationType.PERFORMANCE)
            signal = self.record_value(metric_name, value, deg_type)
            if signal:
                signals.append(signal)
        
        return signals
    
    def reset_baseline(
        self,
        metric_name: str,
    ) -> bool:
        """Reset baseline for a metric."""
        if metric_name in self._baselines:
            del self._baselines[metric_name]
            
            # Re-establish from recent history
            if metric_name in self._history and len(self._history[metric_name]) >= 50:
                values = [v for _, v in self._history[metric_name][-50:]]
                self.establish_baseline(metric_name, values)
            
            return True
        return False
    
    def get_active_signals(self) -> List[DegradationSignal]:
        """Get recent degradation signals."""
        # Return signals from last hour
        cutoff = datetime.now().timestamp() - 3600
        return [
            s for s in self._signals
            if s.detected_at.timestamp() > cutoff
        ]
    
    def get_signals_by_severity(
        self,
        severity: DegradationSeverity,
    ) -> List[DegradationSignal]:
        """Get signals by severity."""
        return [s for s in self._signals if s.severity == severity]
    
    def get_health_score(self) -> float:
        """Calculate overall health score based on degradation."""
        active_signals = self.get_active_signals()
        
        if not active_signals:
            return 1.0
        
        # Weight by severity
        severity_weights = {
            DegradationSeverity.MINOR: 0.05,
            DegradationSeverity.MODERATE: 0.15,
            DegradationSeverity.SIGNIFICANT: 0.3,
            DegradationSeverity.SEVERE: 0.5,
        }
        
        total_impact = sum(
            severity_weights.get(s.severity, 0.1)
            for s in active_signals
        )
        
        return max(0.0, 1.0 - total_impact)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get degradation detection statistics."""
        by_type = {}
        by_severity = {}
        
        for s in self._signals:
            by_type[s.degradation_type.value] = by_type.get(s.degradation_type.value, 0) + 1
            by_severity[s.severity.value] = by_severity.get(s.severity.value, 0) + 1
        
        return {
            "total_detections": self._detection_count,
            "active_signals": len(self.get_active_signals()),
            "baselines_established": len(self._baselines),
            "metrics_tracked": len(self._history),
            "health_score": self.get_health_score(),
            "by_type": by_type,
            "by_severity": by_severity,
        }
