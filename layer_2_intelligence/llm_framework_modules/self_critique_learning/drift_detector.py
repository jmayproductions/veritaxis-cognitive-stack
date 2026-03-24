"""
Self-Critique & Learning Loop (SCLL)
Drift Detector

Detects performance drift and triggers rollback if needed.

Guards against: performance decay, confidence inflation, silent drift.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Callable, Tuple
from datetime import datetime, timedelta
from collections import deque
import statistics


class DriftSignal(Enum):
    """Types of drift signals."""
    PERFORMANCE_DECAY = "performance_decay"  # Success rate declining
    CONFIDENCE_INFLATION = "confidence_inflation"  # Confidence rising but accuracy not
    ERROR_CLASS_IMBALANCE = "error_class_imbalance"  # Errors shifting to new classes
    USER_TRUST_DECLINE = "user_trust_decline"  # User corrections increasing
    LATENCY_INCREASE = "latency_increase"  # System getting slower
    CONSISTENCY_DECREASE = "consistency_decrease"  # Outputs less consistent


class DriftSeverity(Enum):
    """Severity of detected drift."""
    NONE = "none"
    MINOR = "minor"  # Noticeable but acceptable
    MODERATE = "moderate"  # Concerning
    SEVERE = "severe"  # Requires action
    CRITICAL = "critical"  # Immediate rollback


class DriftAction(Enum):
    """Actions to take on drift detection."""
    MONITOR = "monitor"  # Just monitor
    ALERT = "alert"  # Alert operators
    FREEZE = "freeze"  # Freeze further learning
    ROLLBACK = "rollback"  # Rollback to previous state


@dataclass
class DriftThreshold:
    """Threshold for drift detection."""
    signal_type: DriftSignal
    metric_name: str
    
    # Thresholds by severity
    minor_threshold: float
    moderate_threshold: float
    severe_threshold: float
    critical_threshold: float
    
    # Window
    time_window_hours: int = 24
    min_samples: int = 10
    
    # Direction (lower is worse or higher is worse)
    worse_direction: str = "lower"  # "lower" or "higher"


@dataclass
class MetricSnapshot:
    """Snapshot of metrics at a point in time."""
    timestamp: datetime
    metrics: Dict[str, float]
    deployment_version: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "timestamp": self.timestamp.isoformat(),
            "metrics": self.metrics,
            "deployment_version": self.deployment_version,
        }


@dataclass
class DriftDetection:
    """A detected drift event."""
    detection_id: str
    signal_type: DriftSignal
    severity: DriftSeverity
    
    # Metrics
    metric_name: str
    baseline_value: float
    current_value: float
    change_magnitude: float
    change_percentage: float
    
    # Evidence
    evidence: List[str]
    time_window: str
    sample_size: int
    
    # Response
    recommended_action: DriftAction
    action_taken: Optional[DriftAction] = None
    
    # Metadata
    detected_at: datetime = field(default_factory=datetime.now)
    resolved: bool = False
    resolved_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "detection_id": self.detection_id,
            "signal_type": self.signal_type.value,
            "severity": self.severity.value,
            "metric_name": self.metric_name,
            "baseline_value": self.baseline_value,
            "current_value": self.current_value,
            "change_magnitude": self.change_magnitude,
            "change_percentage": self.change_percentage,
            "evidence": self.evidence,
            "time_window": self.time_window,
            "sample_size": self.sample_size,
            "recommended_action": self.recommended_action.value,
            "action_taken": self.action_taken.value if self.action_taken else None,
            "detected_at": self.detected_at.isoformat(),
            "resolved": self.resolved,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
        }


class DriftDetector:
    """
    Detects performance drift and triggers appropriate responses.
    
    Monitors metrics over time and detects when performance degrades.
    """
    
    def __init__(self, baseline_window_hours: int = 168):  # 1 week default
        self._thresholds: Dict[DriftSignal, List[DriftThreshold]] = {}
        self._metric_history: deque = deque(maxlen=10000)  # Last 10k snapshots
        self._detections: List[DriftDetection] = []
        self._baseline_window_hours = baseline_window_hours
        self._counter = 0
        self._frozen = False  # Learning freeze state
        
        # Register default thresholds
        self._register_default_thresholds()
    
    def _register_default_thresholds(self) -> None:
        """Register default drift detection thresholds."""
        # Performance decay
        self.register_threshold(DriftThreshold(
            signal_type=DriftSignal.PERFORMANCE_DECAY,
            metric_name="success_rate",
            minor_threshold=0.05,  # 5% drop
            moderate_threshold=0.10,  # 10% drop
            severe_threshold=0.15,  # 15% drop
            critical_threshold=0.20,  # 20% drop
            time_window_hours=24,
            min_samples=50,
            worse_direction="lower",
        ))
        
        # Confidence inflation
        self.register_threshold(DriftThreshold(
            signal_type=DriftSignal.CONFIDENCE_INFLATION,
            metric_name="confidence_calibration_error",
            minor_threshold=0.05,
            moderate_threshold=0.10,
            severe_threshold=0.15,
            critical_threshold=0.20,
            time_window_hours=24,
            min_samples=50,
            worse_direction="higher",
        ))
        
        # Error class imbalance
        self.register_threshold(DriftThreshold(
            signal_type=DriftSignal.ERROR_CLASS_IMBALANCE,
            metric_name="error_distribution_shift",
            minor_threshold=0.15,
            moderate_threshold=0.25,
            severe_threshold=0.35,
            critical_threshold=0.45,
            time_window_hours=48,
            min_samples=30,
            worse_direction="higher",
        ))
        
        # User trust decline
        self.register_threshold(DriftThreshold(
            signal_type=DriftSignal.USER_TRUST_DECLINE,
            metric_name="user_correction_rate",
            minor_threshold=0.10,  # 10% correction rate
            moderate_threshold=0.20,  # 20%
            severe_threshold=0.30,  # 30%
            critical_threshold=0.40,  # 40%
            time_window_hours=24,
            min_samples=20,
            worse_direction="higher",
        ))
        
        # Latency increase
        self.register_threshold(DriftThreshold(
            signal_type=DriftSignal.LATENCY_INCREASE,
            metric_name="p95_latency_ms",
            minor_threshold=0.20,  # 20% increase
            moderate_threshold=0.40,  # 40%
            severe_threshold=0.60,  # 60%
            critical_threshold=1.00,  # 100% (doubled)
            time_window_hours=6,
            min_samples=100,
            worse_direction="higher",
        ))
        
        # Consistency decrease
        self.register_threshold(DriftThreshold(
            signal_type=DriftSignal.CONSISTENCY_DECREASE,
            metric_name="output_consistency",
            minor_threshold=0.10,
            moderate_threshold=0.15,
            severe_threshold=0.20,
            critical_threshold=0.30,
            time_window_hours=24,
            min_samples=30,
            worse_direction="lower",
        ))
    
    def register_threshold(self, threshold: DriftThreshold) -> None:
        """Register a drift detection threshold."""
        if threshold.signal_type not in self._thresholds:
            self._thresholds[threshold.signal_type] = []
        self._thresholds[threshold.signal_type].append(threshold)
    
    def record_metrics(
        self,
        metrics: Dict[str, float],
        deployment_version: Optional[str] = None
    ) -> None:
        """Record current metrics snapshot."""
        snapshot = MetricSnapshot(
            timestamp=datetime.now(),
            metrics=metrics,
            deployment_version=deployment_version,
        )
        self._metric_history.append(snapshot)
    
    def check_for_drift(self) -> List[DriftDetection]:
        """
        Check all metrics for drift.
        
        Returns:
            List of detected drift events
        """
        detections = []
        
        for signal_type, thresholds in self._thresholds.items():
            for threshold in thresholds:
                detection = self._check_threshold(threshold)
                if detection:
                    detections.append(detection)
                    self._detections.append(detection)
                    
                    # Take automatic action if needed
                    self._take_action(detection)
        
        return detections
    
    def _check_threshold(self, threshold: DriftThreshold) -> Optional[DriftDetection]:
        """Check a specific threshold for drift."""
        metric_name = threshold.metric_name
        
        # Get baseline metrics (older data)
        baseline_start = datetime.now() - timedelta(hours=self._baseline_window_hours)
        baseline_end = datetime.now() - timedelta(hours=threshold.time_window_hours)
        
        baseline_values = [
            snapshot.metrics.get(metric_name)
            for snapshot in self._metric_history
            if baseline_start <= snapshot.timestamp <= baseline_end
            and metric_name in snapshot.metrics
        ]
        
        # Get recent metrics
        recent_start = datetime.now() - timedelta(hours=threshold.time_window_hours)
        
        recent_values = [
            snapshot.metrics.get(metric_name)
            for snapshot in self._metric_history
            if snapshot.timestamp >= recent_start
            and metric_name in snapshot.metrics
        ]
        
        # Check if enough samples
        if len(baseline_values) < threshold.min_samples or len(recent_values) < threshold.min_samples:
            return None
        
        # Calculate baseline and current values
        baseline_value = statistics.mean(baseline_values)
        current_value = statistics.mean(recent_values)
        
        # Calculate change
        change_magnitude = current_value - baseline_value
        
        if baseline_value != 0:
            change_percentage = (change_magnitude / baseline_value) * 100
        else:
            change_percentage = 0.0
        
        # Determine if drift occurred (based on direction)
        if threshold.worse_direction == "lower":
            # Lower is worse (e.g., success rate)
            drift_magnitude = -change_magnitude if change_magnitude < 0 else 0
        else:
            # Higher is worse (e.g., error rate)
            drift_magnitude = change_magnitude if change_magnitude > 0 else 0
        
        # Assess severity
        severity = DriftSeverity.NONE
        if drift_magnitude >= threshold.critical_threshold:
            severity = DriftSeverity.CRITICAL
        elif drift_magnitude >= threshold.severe_threshold:
            severity = DriftSeverity.SEVERE
        elif drift_magnitude >= threshold.moderate_threshold:
            severity = DriftSeverity.MODERATE
        elif drift_magnitude >= threshold.minor_threshold:
            severity = DriftSeverity.MINOR
        
        if severity == DriftSeverity.NONE:
            return None
        
        # Determine recommended action
        action_map = {
            DriftSeverity.MINOR: DriftAction.MONITOR,
            DriftSeverity.MODERATE: DriftAction.ALERT,
            DriftSeverity.SEVERE: DriftAction.FREEZE,
            DriftSeverity.CRITICAL: DriftAction.ROLLBACK,
        }
        recommended_action = action_map[severity]
        
        # Create detection
        self._counter += 1
        return DriftDetection(
            detection_id=f"DRIFT_{self._counter:08d}",
            signal_type=threshold.signal_type,
            severity=severity,
            metric_name=metric_name,
            baseline_value=baseline_value,
            current_value=current_value,
            change_magnitude=change_magnitude,
            change_percentage=change_percentage,
            evidence=[
                f"Baseline: {baseline_value:.4f} ({len(baseline_values)} samples)",
                f"Current: {current_value:.4f} ({len(recent_values)} samples)",
                f"Change: {change_magnitude:+.4f} ({change_percentage:+.1f}%)",
            ],
            time_window=f"{threshold.time_window_hours}h",
            sample_size=len(recent_values),
            recommended_action=recommended_action,
        )
    
    def _take_action(self, detection: DriftDetection) -> None:
        """Take automatic action on drift detection."""
        action = detection.recommended_action
        
        if action == DriftAction.MONITOR:
            # Just log it
            print(f"[DRIFT MONITOR] {detection.signal_type.value}: {detection.severity.value}")
        
        elif action == DriftAction.ALERT:
            # Alert operators
            print(f"[DRIFT ALERT] {detection.signal_type.value}: {detection.severity.value}")
            print(f"  Metric: {detection.metric_name}")
            print(f"  Baseline: {detection.baseline_value:.4f} → Current: {detection.current_value:.4f}")
        
        elif action == DriftAction.FREEZE:
            # Freeze further learning
            self.freeze_learning("Drift detected", detection.detection_id)
            print(f"[DRIFT FREEZE] Learning frozen due to {detection.signal_type.value}")
        
        elif action == DriftAction.ROLLBACK:
            # Trigger rollback
            print(f"[DRIFT ROLLBACK] CRITICAL drift detected: {detection.signal_type.value}")
            print(f"  Recommended: Immediate rollback to previous version")
            # Actual rollback would be handled by deployment system
        
        detection.action_taken = action
    
    def freeze_learning(self, reason: str, detection_id: Optional[str] = None) -> None:
        """Freeze all learning updates."""
        self._frozen = True
        print(f"LEARNING FROZEN: {reason}")
        if detection_id:
            print(f"  Detection ID: {detection_id}")
    
    def unfreeze_learning(self, reason: str) -> None:
        """Unfreeze learning updates."""
        self._frozen = False
        print(f"LEARNING UNFROZEN: {reason}")
    
    def is_frozen(self) -> bool:
        """Check if learning is frozen."""
        return self._frozen
    
    def get_detections(
        self,
        signal_type: Optional[DriftSignal] = None,
        severity: Optional[DriftSeverity] = None,
        unresolved_only: bool = False
    ) -> List[DriftDetection]:
        """Get drift detections with optional filters."""
        detections = self._detections
        
        if signal_type:
            detections = [d for d in detections if d.signal_type == signal_type]
        
        if severity:
            detections = [d for d in detections if d.severity == severity]
        
        if unresolved_only:
            detections = [d for d in detections if not d.resolved]
        
        return detections
    
    def resolve_detection(self, detection_id: str, resolution_note: str) -> None:
        """Mark a drift detection as resolved."""
        for detection in self._detections:
            if detection.detection_id == detection_id:
                detection.resolved = True
                detection.resolved_at = datetime.now()
                break
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get drift detection statistics."""
        if not self._detections:
            return {
                "total_detections": 0,
                "learning_frozen": self._frozen,
            }
        
        total = len(self._detections)
        resolved = sum(1 for d in self._detections if d.resolved)
        
        # Count by severity
        by_severity = {}
        for severity in DriftSeverity:
            if severity == DriftSeverity.NONE:
                continue
            count = sum(1 for d in self._detections if d.severity == severity)
            if count > 0:
                by_severity[severity.value] = count
        
        # Count by signal type
        by_signal = {}
        for signal_type in DriftSignal:
            count = sum(1 for d in self._detections if d.signal_type == signal_type)
            if count > 0:
                by_signal[signal_type.value] = count
        
        # Recent drift rate (last 24h)
        recent_start = datetime.now() - timedelta(hours=24)
        recent_detections = [
            d for d in self._detections
            if d.detected_at >= recent_start
        ]
        
        return {
            "total_detections": total,
            "resolved_detections": resolved,
            "unresolved_detections": total - resolved,
            "learning_frozen": self._frozen,
            "by_severity": by_severity,
            "by_signal": by_signal,
            "recent_24h": len(recent_detections),
            "metric_snapshots": len(self._metric_history),
        }
    
    def generate_report(self) -> str:
        """Generate drift detection report."""
        stats = self.get_statistics()
        
        lines = [
            "DRIFT DETECTION REPORT",
            "=" * 80,
            f"Total Detections: {stats['total_detections']}",
            f"Resolved: {stats['resolved_detections']}",
            f"Unresolved: {stats['unresolved_detections']}",
            f"Recent (24h): {stats['recent_24h']}",
            f"Learning Status: {'FROZEN' if stats['learning_frozen'] else 'ACTIVE'}",
            "",
            "By Severity:",
        ]
        
        for severity, count in sorted(
            stats.get("by_severity", {}).items(),
            key=lambda x: ["minor", "moderate", "severe", "critical"].index(x[0])
        ):
            lines.append(f"  {severity.upper()}: {count}")
        
        lines.extend([
            "",
            "By Signal Type:",
        ])
        
        for signal, count in sorted(
            stats.get("by_signal", {}).items(),
            key=lambda x: x[1],
            reverse=True
        ):
            lines.append(f"  {signal}: {count}")
        
        # Recent detections
        if self._detections:
            lines.extend([
                "",
                "Recent Detections:",
                "-" * 80,
            ])
            
            for detection in self._detections[-5:]:
                status = "RESOLVED" if detection.resolved else "UNRESOLVED"
                lines.extend([
                    f"[{detection.severity.value.upper()}] {detection.detection_id} - {status}",
                    f"  Signal: {detection.signal_type.value}",
                    f"  Metric: {detection.metric_name}",
                    f"  Baseline: {detection.baseline_value:.4f} → Current: {detection.current_value:.4f}",
                    f"  Change: {detection.change_magnitude:+.4f} ({detection.change_percentage:+.1f}%)",
                    f"  Action: {detection.action_taken.value if detection.action_taken else 'None'}",
                    f"  Detected: {detection.detected_at.isoformat()}",
                    "",
                ])
        
        return "\n".join(lines)
    
    def generate_drift_alert(self, detection: DriftDetection) -> str:
        """Generate formatted drift alert."""
        lines = [
            "⚠️  DRIFT DETECTION ALERT",
            "=" * 80,
            f"Detection ID: {detection.detection_id}",
            f"Severity: {detection.severity.value.upper()}",
            f"Signal: {detection.signal_type.value}",
            "",
            f"Metric: {detection.metric_name}",
            f"  Baseline Value: {detection.baseline_value:.4f}",
            f"  Current Value: {detection.current_value:.4f}",
            f"  Change: {detection.change_magnitude:+.4f} ({detection.change_percentage:+.1f}%)",
            "",
            "Evidence:",
        ]
        
        for evidence in detection.evidence:
            lines.append(f"  - {evidence}")
        
        lines.extend([
            "",
            f"Time Window: {detection.time_window}",
            f"Sample Size: {detection.sample_size}",
            f"Detected At: {detection.detected_at.isoformat()}",
            "",
            f"Recommended Action: {detection.recommended_action.value.upper()}",
        ])
        
        if detection.recommended_action == DriftAction.ROLLBACK:
            lines.extend([
                "",
                "🚨 CRITICAL: Immediate rollback recommended",
                "   Contact system administrator",
            ])
        elif detection.recommended_action == DriftAction.FREEZE:
            lines.extend([
                "",
                "⚠️  Learning has been frozen",
                "   Further updates paused until drift resolved",
            ])
        
        return "\n".join(lines)


if __name__ == "__main__":
    # Example usage
    detector = DriftDetector(baseline_window_hours=168)
    
    # Simulate baseline metrics (good performance)
    print("Recording baseline metrics...")
    for i in range(100):
        detector.record_metrics({
            "success_rate": 0.95,
            "confidence_calibration_error": 0.08,
            "user_correction_rate": 0.05,
            "p95_latency_ms": 50.0,
        })
    
    # Simulate drift (degrading performance)
    print("Simulating performance drift...")
    for i in range(50):
        detector.record_metrics({
            "success_rate": 0.75,  # 20% drop - CRITICAL
            "confidence_calibration_error": 0.15,  # Increased
            "user_correction_rate": 0.25,  # 5x increase
            "p95_latency_ms": 80.0,  # 60% increase
        })
    
    # Check for drift
    print("\nChecking for drift...")
    detections = detector.check_for_drift()
    
    print(f"\nDetected {len(detections)} drift events:")
    for detection in detections:
        print(f"\n{detector.generate_drift_alert(detection)}")
    
    # Generate report
    print("\n" + detector.generate_report())
    
    # Check learning status
    print(f"\nLearning Frozen: {detector.is_frozen()}")
