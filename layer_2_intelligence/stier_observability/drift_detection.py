"""
Drift Detection & Model Health Monitoring - ReTrainNet Extension.

This module provides comprehensive model drift detection, confidence collapse tracking,
and model health scoring for production AI systems.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Tuple, Any
import statistics
from collections import defaultdict, deque


class DriftSeverity(Enum):
    """Drift severity levels."""
    NONE = "none"
    WARNING = "warning"
    CRITICAL = "critical"
    CATASTROPHIC = "catastrophic"


class DriftMetricType(Enum):
    """Types of drift metrics to track."""
    CONFIDENCE_COLLAPSE = "confidence_collapse"
    REJECTION_SPIKE = "rejection_spike"
    LABEL_CONFUSION = "label_confusion"
    LATENCY_CREEP = "latency_creep"
    ACCURACY_DROP = "accuracy_drop"
    OVERRIDE_RATE = "override_rate"


class TriggerType(Enum):
    """Retraining trigger types."""
    SOFT = "soft"  # Requires human confirmation
    HARD = "hard"  # Automatic launch


@dataclass
class ConfidenceSnapshot:
    """Snapshot of confidence scores over time."""
    timestamp: datetime
    median_confidence: float
    mean_confidence: float
    p25_confidence: float
    p75_confidence: float
    sample_count: int
    model_version: str


@dataclass
class DriftSignal:
    """Individual drift signal detection."""
    metric_type: DriftMetricType
    severity: DriftSeverity
    current_value: float
    baseline_value: float
    delta_percent: float
    window_hours: int
    timestamp: datetime
    affected_classes: List[str] = field(default_factory=list)
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ModelHealthScore:
    """Comprehensive model health assessment."""
    timestamp: datetime
    health_score: float  # 0.0-1.0
    accuracy_delta: float
    confidence_drift: float
    override_rate: float
    latency_delta: float
    rejection_rate: float
    
    # Weights for health calculation
    w_accuracy: float = 0.35
    w_confidence: float = 0.30
    w_override: float = 0.20
    w_latency: float = 0.10
    w_rejection: float = 0.05
    
    drift_signals: List[DriftSignal] = field(default_factory=list)
    
    def __post_init__(self):
        """Calculate health score on initialization."""
        self.health_score = (
            self.w_accuracy * (1.0 - abs(self.accuracy_delta)) +
            self.w_confidence * (1.0 - abs(self.confidence_drift)) +
            self.w_override * (1.0 - self.override_rate) +
            self.w_latency * (1.0 - abs(self.latency_delta)) +
            self.w_rejection * (1.0 - self.rejection_rate)
        )
        self.health_score = max(0.0, min(1.0, self.health_score))


@dataclass
class RetrainTrigger:
    """Retraining trigger event."""
    trigger_id: str
    trigger_type: TriggerType
    timestamp: datetime
    health_score: float
    drift_signals: List[DriftSignal]
    dataset_snapshot_path: Optional[str] = None
    model_version: str = ""
    requires_confirmation: bool = True
    confirmed: bool = False
    confirmed_by: Optional[str] = None
    confirmed_at: Optional[datetime] = None
    
    def confirm(self, confirmed_by: str) -> None:
        """Confirm a soft trigger."""
        if self.trigger_type == TriggerType.SOFT:
            self.confirmed = True
            self.confirmed_by = confirmed_by
            self.confirmed_at = datetime.now()


class DriftDetector:
    """
    Detects model drift using multiple metrics and baselines.
    
    Implements the ReTrainNet drift detection logic from aidev.md:
    - Confidence collapse (median drop > 10% over 3 days)
    - Rejection spike (>15% increase in 48h)
    - Label confusion in specific classes
    - Model latency creep > 20%
    """
    
    def __init__(
        self,
        model_id: str,
        confidence_window_hours: int = 72,  # 3 days
        rejection_window_hours: int = 48,
        max_history_size: int = 10000
    ):
        self.model_id = model_id
        self.confidence_window_hours = confidence_window_hours
        self.rejection_window_hours = rejection_window_hours
        self.max_history_size = max_history_size
        
        # Time-series storage
        self.confidence_history: deque = deque(maxlen=max_history_size)
        self.rejection_history: deque = deque(maxlen=max_history_size)
        self.latency_history: deque = deque(maxlen=max_history_size)
        self.class_confusion_matrix: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        
        # Baselines
        self.baseline_median_confidence: Optional[float] = None
        self.baseline_rejection_rate: Optional[float] = None
        self.baseline_latency_ms: Optional[float] = None
        
        # Thresholds (from aidev.md)
        self.confidence_collapse_threshold = 0.10  # 10% drop
        self.rejection_spike_threshold = 0.15      # 15% increase
        self.latency_creep_threshold = 0.20        # 20% increase
        self.warning_health_threshold = 0.68
        self.critical_health_threshold = 0.50
    
    def set_baseline(
        self,
        median_confidence: float,
        rejection_rate: float,
        latency_ms: float
    ) -> None:
        """Set baseline metrics for drift comparison."""
        self.baseline_median_confidence = median_confidence
        self.baseline_rejection_rate = rejection_rate
        self.baseline_latency_ms = latency_ms
    
    def log_inference(
        self,
        timestamp: datetime,
        confidence: float,
        latency_ms: float,
        predicted_class: str,
        actual_class: Optional[str] = None,
        rejected: bool = False
    ) -> None:
        """Log a single inference for drift tracking."""
        self.confidence_history.append((timestamp, confidence))
        self.latency_history.append((timestamp, latency_ms))
        
        if rejected:
            self.rejection_history.append((timestamp, 1))
        else:
            self.rejection_history.append((timestamp, 0))
        
        if actual_class and actual_class != predicted_class:
            self.class_confusion_matrix[actual_class][predicted_class] += 1
    
    def detect_confidence_collapse(self) -> Optional[DriftSignal]:
        """
        Detect confidence collapse: median drop > 10% over 3 days.
        
        Returns DriftSignal if drift detected, None otherwise.
        """
        if not self.baseline_median_confidence:
            return None
        
        # Get confidence scores within window
        cutoff_time = datetime.now() - timedelta(hours=self.confidence_window_hours)
        recent_confidences = [
            conf for ts, conf in self.confidence_history
            if ts >= cutoff_time
        ]
        
        if len(recent_confidences) < 10:
            return None
        
        current_median = statistics.median(recent_confidences)
        delta_percent = (self.baseline_median_confidence - current_median) / self.baseline_median_confidence
        
        if delta_percent > self.confidence_collapse_threshold:
            severity = DriftSeverity.CRITICAL if delta_percent > 0.20 else DriftSeverity.WARNING
            
            return DriftSignal(
                metric_type=DriftMetricType.CONFIDENCE_COLLAPSE,
                severity=severity,
                current_value=current_median,
                baseline_value=self.baseline_median_confidence,
                delta_percent=delta_percent * 100,
                window_hours=self.confidence_window_hours,
                timestamp=datetime.now(),
                details={
                    "sample_count": len(recent_confidences),
                    "mean": statistics.mean(recent_confidences),
                    "stdev": statistics.stdev(recent_confidences) if len(recent_confidences) > 1 else 0
                }
            )
        
        return None
    
    def detect_rejection_spike(self) -> Optional[DriftSignal]:
        """
        Detect rejection spike: >15% increase in 48h.
        
        Returns DriftSignal if spike detected, None otherwise.
        """
        if not self.baseline_rejection_rate:
            return None
        
        cutoff_time = datetime.now() - timedelta(hours=self.rejection_window_hours)
        recent_rejections = [
            rej for ts, rej in self.rejection_history
            if ts >= cutoff_time
        ]
        
        if len(recent_rejections) < 10:
            return None
        
        current_rejection_rate = sum(recent_rejections) / len(recent_rejections)
        delta_percent = (current_rejection_rate - self.baseline_rejection_rate) / (self.baseline_rejection_rate + 1e-6)
        
        if delta_percent > self.rejection_spike_threshold:
            severity = DriftSeverity.CRITICAL if delta_percent > 0.30 else DriftSeverity.WARNING
            
            return DriftSignal(
                metric_type=DriftMetricType.REJECTION_SPIKE,
                severity=severity,
                current_value=current_rejection_rate,
                baseline_value=self.baseline_rejection_rate,
                delta_percent=delta_percent * 100,
                window_hours=self.rejection_window_hours,
                timestamp=datetime.now(),
                details={
                    "sample_count": len(recent_rejections),
                    "total_rejections": sum(recent_rejections)
                }
            )
        
        return None
    
    def detect_latency_creep(self) -> Optional[DriftSignal]:
        """
        Detect latency creep: > 20% increase in latency.
        
        Returns DriftSignal if creep detected, None otherwise.
        """
        if not self.baseline_latency_ms:
            return None
        
        cutoff_time = datetime.now() - timedelta(hours=24)
        recent_latencies = [
            lat for ts, lat in self.latency_history
            if ts >= cutoff_time
        ]
        
        if len(recent_latencies) < 10:
            return None
        
        current_median_latency = statistics.median(recent_latencies)
        delta_percent = (current_median_latency - self.baseline_latency_ms) / self.baseline_latency_ms
        
        if delta_percent > self.latency_creep_threshold:
            severity = DriftSeverity.WARNING
            
            return DriftSignal(
                metric_type=DriftMetricType.LATENCY_CREEP,
                severity=severity,
                current_value=current_median_latency,
                baseline_value=self.baseline_latency_ms,
                delta_percent=delta_percent * 100,
                window_hours=24,
                timestamp=datetime.now(),
                details={
                    "sample_count": len(recent_latencies),
                    "p95_latency": sorted(recent_latencies)[int(len(recent_latencies) * 0.95)]
                }
            )
        
        return None
    
    def detect_label_confusion(self, min_confusion_count: int = 5) -> List[DriftSignal]:
        """
        Detect label confusion in specific defect classes.
        
        Returns list of DriftSignals for confused classes.
        """
        signals = []
        
        for true_class, predictions in self.class_confusion_matrix.items():
            total_predictions = sum(predictions.values())
            
            for predicted_class, count in predictions.items():
                if count >= min_confusion_count:
                    confusion_rate = count / total_predictions if total_predictions > 0 else 0
                    
                    if confusion_rate > 0.15:  # > 15% confusion rate
                        severity = DriftSeverity.CRITICAL if confusion_rate > 0.30 else DriftSeverity.WARNING
                        
                        signals.append(DriftSignal(
                            metric_type=DriftMetricType.LABEL_CONFUSION,
                            severity=severity,
                            current_value=confusion_rate,
                            baseline_value=0.0,
                            delta_percent=confusion_rate * 100,
                            window_hours=0,  # Cumulative
                            timestamp=datetime.now(),
                            affected_classes=[true_class, predicted_class],
                            details={
                                "true_class": true_class,
                                "predicted_class": predicted_class,
                                "confusion_count": count,
                                "total_predictions": total_predictions
                            }
                        ))
        
        return signals
    
    def detect_all_drift(self) -> List[DriftSignal]:
        """
        Run all drift detectors and return all signals.
        
        Returns list of all detected drift signals.
        """
        signals = []
        
        # Check confidence collapse
        conf_signal = self.detect_confidence_collapse()
        if conf_signal:
            signals.append(conf_signal)
        
        # Check rejection spike
        rej_signal = self.detect_rejection_spike()
        if rej_signal:
            signals.append(rej_signal)
        
        # Check latency creep
        lat_signal = self.detect_latency_creep()
        if lat_signal:
            signals.append(lat_signal)
        
        # Check label confusion
        confusion_signals = self.detect_label_confusion()
        signals.extend(confusion_signals)
        
        return signals
    
    def get_confidence_snapshot(self, model_version: str) -> ConfidenceSnapshot:
        """Get current confidence statistics snapshot."""
        if not self.confidence_history:
            return ConfidenceSnapshot(
                timestamp=datetime.now(),
                median_confidence=0.0,
                mean_confidence=0.0,
                p25_confidence=0.0,
                p75_confidence=0.0,
                sample_count=0,
                model_version=model_version
            )
        
        recent_confidences = [conf for _, conf in self.confidence_history]
        sorted_conf = sorted(recent_confidences)
        
        return ConfidenceSnapshot(
            timestamp=datetime.now(),
            median_confidence=statistics.median(recent_confidences),
            mean_confidence=statistics.mean(recent_confidences),
            p25_confidence=sorted_conf[len(sorted_conf) // 4],
            p75_confidence=sorted_conf[3 * len(sorted_conf) // 4],
            sample_count=len(recent_confidences),
            model_version=model_version
        )


class ModelHealthMonitor:
    """
    Comprehensive model health scoring and monitoring.
    
    Implements the ReTrainNet health scoring formula:
    health = w1 * accuracy_delta + w2 * confidence_drift + w3 * override_rate
    
    Triggers:
    - Soft trigger: health < 0.68 (warning level)
    - Hard trigger: health < 0.50 (critical)
    """
    
    def __init__(
        self,
        model_id: str,
        drift_detector: DriftDetector,
        soft_trigger_threshold: float = 0.68,
        hard_trigger_threshold: float = 0.50,
        catastrophic_failure_rate: float = 0.25
    ):
        self.model_id = model_id
        self.drift_detector = drift_detector
        self.soft_trigger_threshold = soft_trigger_threshold
        self.hard_trigger_threshold = hard_trigger_threshold
        self.catastrophic_failure_rate = catastrophic_failure_rate
        
        # Historical tracking
        self.health_history: List[ModelHealthScore] = []
        self.trigger_history: List[RetrainTrigger] = []
        
        # Baselines
        self.baseline_accuracy: float = 1.0
        self.baseline_override_rate: float = 0.0
    
    def set_baselines(
        self,
        accuracy: float,
        override_rate: float
    ) -> None:
        """Set baseline metrics for health calculation."""
        self.baseline_accuracy = accuracy
        self.baseline_override_rate = override_rate
    
    def calculate_health(
        self,
        current_accuracy: float,
        current_override_rate: float,
        current_rejection_rate: float,
        current_latency_delta: float = 0.0
    ) -> ModelHealthScore:
        """
        Calculate comprehensive model health score.
        
        Args:
            current_accuracy: Current model accuracy (0.0-1.0)
            current_override_rate: Rate of human overrides (0.0-1.0)
            current_rejection_rate: Rate of rejected predictions (0.0-1.0)
            current_latency_delta: Latency change from baseline (-1.0 to 1.0)
        
        Returns:
            ModelHealthScore with comprehensive metrics
        """
        # Detect drift signals
        drift_signals = self.drift_detector.detect_all_drift()
        
        # Calculate confidence drift
        if self.drift_detector.baseline_median_confidence:
            snapshot = self.drift_detector.get_confidence_snapshot(self.model_id)
            confidence_drift = abs(
                (self.drift_detector.baseline_median_confidence - snapshot.median_confidence) /
                self.drift_detector.baseline_median_confidence
            )
        else:
            confidence_drift = 0.0
        
        # Calculate accuracy delta
        accuracy_delta = abs(self.baseline_accuracy - current_accuracy) / self.baseline_accuracy
        
        # Create health score
        health = ModelHealthScore(
            timestamp=datetime.now(),
            health_score=0.0,  # Calculated in __post_init__
            accuracy_delta=accuracy_delta,
            confidence_drift=confidence_drift,
            override_rate=current_override_rate,
            latency_delta=current_latency_delta,
            rejection_rate=current_rejection_rate,
            drift_signals=drift_signals
        )
        
        self.health_history.append(health)
        return health
    
    def check_trigger_conditions(
        self,
        health_score: ModelHealthScore,
        model_version: str,
        dataset_snapshot_path: Optional[str] = None
    ) -> Optional[RetrainTrigger]:
        """
        Check if retraining should be triggered based on health score.
        
        Returns RetrainTrigger if conditions are met, None otherwise.
        """
        # Check catastrophic failure rate
        catastrophic_failure = any(
            signal.severity == DriftSeverity.CATASTROPHIC
            for signal in health_score.drift_signals
        )
        
        # Hard trigger conditions
        if health_score.health_score < self.hard_trigger_threshold or catastrophic_failure:
            trigger = RetrainTrigger(
                trigger_id=f"HARD_{self.model_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                trigger_type=TriggerType.HARD,
                timestamp=datetime.now(),
                health_score=health_score.health_score,
                drift_signals=health_score.drift_signals,
                dataset_snapshot_path=dataset_snapshot_path,
                model_version=model_version,
                requires_confirmation=False,
                confirmed=True  # Auto-confirmed for hard triggers
            )
            self.trigger_history.append(trigger)
            return trigger
        
        # Soft trigger conditions
        if health_score.health_score < self.soft_trigger_threshold:
            trigger = RetrainTrigger(
                trigger_id=f"SOFT_{self.model_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                trigger_type=TriggerType.SOFT,
                timestamp=datetime.now(),
                health_score=health_score.health_score,
                drift_signals=health_score.drift_signals,
                dataset_snapshot_path=dataset_snapshot_path,
                model_version=model_version,
                requires_confirmation=True,
                confirmed=False
            )
            self.trigger_history.append(trigger)
            return trigger
        
        return None
    
    def get_health_trend(self, window_hours: int = 24) -> Dict[str, Any]:
        """
        Analyze health score trend over time window.
        
        Returns trend analysis with slope and direction.
        """
        cutoff_time = datetime.now() - timedelta(hours=window_hours)
        recent_health = [
            h for h in self.health_history
            if h.timestamp >= cutoff_time
        ]
        
        if len(recent_health) < 2:
            return {
                "trend": "insufficient_data",
                "slope": 0.0,
                "current_health": recent_health[-1].health_score if recent_health else 0.0,
                "sample_count": len(recent_health)
            }
        
        # Simple linear trend
        health_values = [h.health_score for h in recent_health]
        avg_delta = (health_values[-1] - health_values[0]) / len(health_values)
        
        if avg_delta < -0.05:
            trend = "degrading"
        elif avg_delta > 0.05:
            trend = "improving"
        else:
            trend = "stable"
        
        return {
            "trend": trend,
            "slope": avg_delta,
            "current_health": health_values[-1],
            "min_health": min(health_values),
            "max_health": max(health_values),
            "sample_count": len(recent_health)
        }
