# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Drift Detection
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid
import statistics


class DriftType(str, Enum):
    """Types of drift."""
    CONCEPT = "concept"        # Change in underlying patterns
    DATA = "data"              # Change in data distribution
    MODEL = "model"            # Change in model behavior
    PERFORMANCE = "performance"  # Change in performance characteristics
    BEHAVIORAL = "behavioral"  # Change in system behavior


class DriftSeverity(str, Enum):
    """Severity of drift."""
    MINIMAL = "minimal"    # <5% drift
    LOW = "low"            # 5-10% drift
    MODERATE = "moderate"  # 10-20% drift
    HIGH = "high"          # 20-40% drift
    SEVERE = "severe"      # >40% drift


@dataclass
class DriftSignal:
    """A signal indicating drift."""
    signal_id: str
    drift_type: DriftType
    severity: DriftSeverity
    metric_name: str
    reference_distribution: Dict[str, float]
    current_distribution: Dict[str, float]
    drift_score: float
    detected_at: datetime = field(default_factory=datetime.now)
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DriftMonitor:
    """A monitor for a specific drift metric."""
    monitor_id: str
    name: str
    drift_type: DriftType
    reference_window: int
    current_window: int
    enabled: bool = True


class DriftDetector:
    """
    Detector for system drift.
    
    Monitors for:
    - Concept drift
    - Data drift
    - Model drift
    - Behavioral drift
    """
    
    def __init__(
        self,
        reference_window: int = 1000,
        current_window: int = 100,
        drift_threshold: float = 0.1,
    ):
        self._reference_window = reference_window
        self._current_window = current_window
        self._threshold = drift_threshold
        self._monitors: Dict[str, DriftMonitor] = {}
        self._reference_data: Dict[str, List[float]] = {}
        self._current_data: Dict[str, List[float]] = {}
        self._signals: List[DriftSignal] = []
        self._detection_count = 0
    
    def add_monitor(
        self,
        name: str,
        drift_type: DriftType,
        reference_window: Optional[int] = None,
        current_window: Optional[int] = None,
    ) -> DriftMonitor:
        """Add a drift monitor."""
        monitor = DriftMonitor(
            monitor_id=str(uuid.uuid4()),
            name=name,
            drift_type=drift_type,
            reference_window=reference_window or self._reference_window,
            current_window=current_window or self._current_window,
        )
        
        self._monitors[monitor.monitor_id] = monitor
        return monitor
    
    def record_value(
        self,
        metric_name: str,
        value: float,
    ) -> Optional[DriftSignal]:
        """Record a value and check for drift."""
        # Initialize storage
        if metric_name not in self._reference_data:
            self._reference_data[metric_name] = []
        if metric_name not in self._current_data:
            self._current_data[metric_name] = []
        
        # Add to current window
        self._current_data[metric_name].append(value)
        
        # Keep current window size
        if len(self._current_data[metric_name]) > self._current_window:
            # Move oldest to reference
            oldest = self._current_data[metric_name].pop(0)
            self._reference_data[metric_name].append(oldest)
        
        # Keep reference window size
        if len(self._reference_data[metric_name]) > self._reference_window:
            self._reference_data[metric_name].pop(0)
        
        # Check for drift
        if (len(self._reference_data[metric_name]) >= self._reference_window // 2 and
            len(self._current_data[metric_name]) >= self._current_window):
            return self._check_drift(metric_name)
        
        return None
    
    def _check_drift(self, metric_name: str) -> Optional[DriftSignal]:
        """Check for drift between reference and current distributions."""
        reference = self._reference_data[metric_name]
        current = self._current_data[metric_name]
        
        if not reference or not current:
            return None
        
        # Calculate distributions
        ref_mean = statistics.mean(reference)
        ref_std = statistics.stdev(reference) if len(reference) > 1 else 0
        
        cur_mean = statistics.mean(current)
        cur_std = statistics.stdev(current) if len(current) > 1 else 0
        
        # Calculate drift score using normalized mean difference
        if ref_std > 0:
            drift_score = abs(cur_mean - ref_mean) / ref_std
        else:
            drift_score = abs(cur_mean - ref_mean) / max(abs(ref_mean), 1)
        
        # Check threshold
        if drift_score > self._threshold * 10:  # Scaled threshold for z-score
            # Determine severity
            if drift_score > 4:
                severity = DriftSeverity.SEVERE
            elif drift_score > 3:
                severity = DriftSeverity.HIGH
            elif drift_score > 2:
                severity = DriftSeverity.MODERATE
            elif drift_score > 1:
                severity = DriftSeverity.LOW
            else:
                severity = DriftSeverity.MINIMAL
            
            signal = DriftSignal(
                signal_id=str(uuid.uuid4()),
                drift_type=DriftType.DATA,
                severity=severity,
                metric_name=metric_name,
                reference_distribution={
                    "mean": ref_mean,
                    "std": ref_std,
                    "min": min(reference),
                    "max": max(reference),
                },
                current_distribution={
                    "mean": cur_mean,
                    "std": cur_std,
                    "min": min(current),
                    "max": max(current),
                },
                drift_score=drift_score,
                context={
                    "reference_size": len(reference),
                    "current_size": len(current),
                },
            )
            
            self._signals.append(signal)
            self._detection_count += 1
            return signal
        
        return None
    
    def detect_concept_drift(
        self,
        metric_name: str,
        predictions: List[float],
        actuals: List[float],
    ) -> Optional[DriftSignal]:
        """Detect concept drift between predictions and actuals."""
        if len(predictions) != len(actuals):
            return None
        
        if not predictions:
            return None
        
        # Calculate error distribution
        errors = [abs(p - a) for p, a in zip(predictions, actuals)]
        error_mean = statistics.mean(errors)
        
        # Compare to reference if available
        if metric_name in self._reference_data and self._reference_data[metric_name]:
            ref_mean = statistics.mean(self._reference_data[metric_name])
            
            if ref_mean > 0:
                drift_score = (error_mean - ref_mean) / ref_mean
                
                if drift_score > self._threshold:
                    severity = (
                        DriftSeverity.SEVERE if drift_score > 0.4 else
                        DriftSeverity.HIGH if drift_score > 0.2 else
                        DriftSeverity.MODERATE if drift_score > 0.1 else
                        DriftSeverity.LOW
                    )
                    
                    signal = DriftSignal(
                        signal_id=str(uuid.uuid4()),
                        drift_type=DriftType.CONCEPT,
                        severity=severity,
                        metric_name=metric_name,
                        reference_distribution={"error_mean": ref_mean},
                        current_distribution={"error_mean": error_mean},
                        drift_score=drift_score,
                    )
                    
                    self._signals.append(signal)
                    self._detection_count += 1
                    return signal
        
        return None
    
    def detect_behavioral_drift(
        self,
        behavior_name: str,
        expected_outputs: List[Any],
        actual_outputs: List[Any],
    ) -> Optional[DriftSignal]:
        """Detect drift in system behavior."""
        if len(expected_outputs) != len(actual_outputs):
            return None
        
        if not expected_outputs:
            return None
        
        # Calculate match rate
        matches = sum(1 for e, a in zip(expected_outputs, actual_outputs) if e == a)
        match_rate = matches / len(expected_outputs)
        
        drift_score = 1.0 - match_rate
        
        if drift_score > self._threshold:
            severity = (
                DriftSeverity.SEVERE if drift_score > 0.5 else
                DriftSeverity.HIGH if drift_score > 0.3 else
                DriftSeverity.MODERATE if drift_score > 0.15 else
                DriftSeverity.LOW
            )
            
            signal = DriftSignal(
                signal_id=str(uuid.uuid4()),
                drift_type=DriftType.BEHAVIORAL,
                severity=severity,
                metric_name=behavior_name,
                reference_distribution={"expected_match_rate": 1.0},
                current_distribution={"actual_match_rate": match_rate},
                drift_score=drift_score,
                context={"total_samples": len(expected_outputs)},
            )
            
            self._signals.append(signal)
            self._detection_count += 1
            return signal
        
        return None
    
    def reset_reference(self, metric_name: str) -> bool:
        """Reset reference distribution to current."""
        if metric_name in self._current_data:
            self._reference_data[metric_name] = list(self._current_data[metric_name])
            self._current_data[metric_name] = []
            return True
        return False
    
    def get_active_signals(
        self,
        hours: int = 24,
    ) -> List[DriftSignal]:
        """Get recent drift signals."""
        cutoff = datetime.now().timestamp() - (hours * 3600)
        return [s for s in self._signals if s.detected_at.timestamp() > cutoff]
    
    def get_drift_summary(self) -> Dict[str, Any]:
        """Get summary of drift status."""
        active = self.get_active_signals()
        
        if not active:
            return {"status": "stable", "drift_count": 0}
        
        max_severity = max(s.severity for s in active)
        
        return {
            "status": "drifting",
            "drift_count": len(active),
            "max_severity": max_severity.value,
            "affected_metrics": list(set(s.metric_name for s in active)),
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get drift detection statistics."""
        by_type = {}
        by_severity = {}
        
        for s in self._signals:
            by_type[s.drift_type.value] = by_type.get(s.drift_type.value, 0) + 1
            by_severity[s.severity.value] = by_severity.get(s.severity.value, 0) + 1
        
        return {
            "total_detections": self._detection_count,
            "active_monitors": len(self._monitors),
            "metrics_tracked": len(self._reference_data),
            "by_type": by_type,
            "by_severity": by_severity,
        }
