# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Anomaly Detection
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid
import statistics


class AnomalyType(str, Enum):
    """Types of anomalies."""
    POINT = "point"              # Single point outlier
    CONTEXTUAL = "contextual"    # Anomaly in context
    COLLECTIVE = "collective"    # Group anomaly
    SEASONAL = "seasonal"        # Unexpected seasonal pattern
    TREND = "trend"              # Unexpected trend change


class AnomalySeverity(str, Enum):
    """Severity of anomalies."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Anomaly:
    """A detected anomaly."""
    anomaly_id: str
    anomaly_type: AnomalyType
    severity: AnomalySeverity
    metric_name: str
    value: float
    expected_range: tuple
    deviation: float
    context: Dict[str, Any]
    detected_at: datetime = field(default_factory=datetime.now)
    resolved: bool = False


@dataclass
class AnomalyRule:
    """A rule for anomaly detection."""
    rule_id: str
    name: str
    metric_name: str
    threshold_type: str  # "static", "dynamic", "percentile"
    threshold_value: float
    window_size: int
    enabled: bool = True


class AnomalyDetector:
    """
    Detector for system anomalies.
    
    Uses statistical methods to detect:
    - Point anomalies (outliers)
    - Trend anomalies
    - Pattern anomalies
    """
    
    def __init__(
        self,
        default_window_size: int = 100,
        default_threshold: float = 3.0,
    ):
        self._window_size = default_window_size
        self._threshold = default_threshold
        self._history: Dict[str, List[float]] = {}
        self._anomalies: List[Anomaly] = []
        self._rules: Dict[str, AnomalyRule] = {}
        self._detection_count = 0
    
    def record_value(
        self,
        metric_name: str,
        value: float,
    ) -> Optional[Anomaly]:
        """Record a metric value and check for anomalies."""
        if metric_name not in self._history:
            self._history[metric_name] = []
        
        history = self._history[metric_name]
        
        # Check for anomaly if we have enough history
        anomaly = None
        if len(history) >= 10:
            anomaly = self._detect_point_anomaly(metric_name, value, history)
        
        # Update history
        history.append(value)
        if len(history) > self._window_size:
            history.pop(0)
        
        if anomaly:
            self._anomalies.append(anomaly)
            self._detection_count += 1
        
        return anomaly
    
    def _detect_point_anomaly(
        self,
        metric_name: str,
        value: float,
        history: List[float],
    ) -> Optional[Anomaly]:
        """Detect a point anomaly using z-score."""
        if len(history) < 10:
            return None
        
        mean = statistics.mean(history)
        stdev = statistics.stdev(history) if len(history) > 1 else 0
        
        if stdev == 0:
            return None
        
        z_score = abs(value - mean) / stdev
        
        if z_score > self._threshold:
            # Determine severity
            if z_score > 5:
                severity = AnomalySeverity.CRITICAL
            elif z_score > 4:
                severity = AnomalySeverity.HIGH
            elif z_score > 3.5:
                severity = AnomalySeverity.MEDIUM
            else:
                severity = AnomalySeverity.LOW
            
            return Anomaly(
                anomaly_id=str(uuid.uuid4()),
                anomaly_type=AnomalyType.POINT,
                severity=severity,
                metric_name=metric_name,
                value=value,
                expected_range=(mean - self._threshold * stdev, mean + self._threshold * stdev),
                deviation=z_score,
                context={
                    "mean": mean,
                    "stdev": stdev,
                    "z_score": z_score,
                    "history_size": len(history),
                },
            )
        
        return None
    
    def detect_trend_anomaly(
        self,
        metric_name: str,
        window: int = 20,
    ) -> Optional[Anomaly]:
        """Detect trend anomalies in recent data."""
        if metric_name not in self._history:
            return None
        
        history = self._history[metric_name]
        if len(history) < window:
            return None
        
        recent = history[-window:]
        older = history[-window*2:-window] if len(history) >= window*2 else history[:-window]
        
        if not older:
            return None
        
        recent_mean = statistics.mean(recent)
        older_mean = statistics.mean(older)
        
        # Detect significant trend change
        if older_mean != 0:
            change_rate = (recent_mean - older_mean) / abs(older_mean)
            
            if abs(change_rate) > 0.5:  # 50% change
                severity = AnomalySeverity.HIGH if abs(change_rate) > 1.0 else AnomalySeverity.MEDIUM
                
                anomaly = Anomaly(
                    anomaly_id=str(uuid.uuid4()),
                    anomaly_type=AnomalyType.TREND,
                    severity=severity,
                    metric_name=metric_name,
                    value=recent_mean,
                    expected_range=(older_mean * 0.5, older_mean * 1.5),
                    deviation=change_rate,
                    context={
                        "recent_mean": recent_mean,
                        "older_mean": older_mean,
                        "change_rate": change_rate,
                    },
                )
                
                self._anomalies.append(anomaly)
                self._detection_count += 1
                return anomaly
        
        return None
    
    def add_rule(
        self,
        name: str,
        metric_name: str,
        threshold_type: str,
        threshold_value: float,
        window_size: int = 100,
    ) -> AnomalyRule:
        """Add an anomaly detection rule."""
        rule = AnomalyRule(
            rule_id=str(uuid.uuid4()),
            name=name,
            metric_name=metric_name,
            threshold_type=threshold_type,
            threshold_value=threshold_value,
            window_size=window_size,
        )
        
        self._rules[rule.rule_id] = rule
        return rule
    
    def check_rules(
        self,
        metric_name: str,
        value: float,
    ) -> List[Anomaly]:
        """Check value against all applicable rules."""
        anomalies = []
        
        for rule in self._rules.values():
            if not rule.enabled or rule.metric_name != metric_name:
                continue
            
            is_anomaly = False
            
            if rule.threshold_type == "static":
                is_anomaly = value > rule.threshold_value
            elif rule.threshold_type == "dynamic" and metric_name in self._history:
                history = self._history[metric_name]
                if history:
                    mean = statistics.mean(history)
                    is_anomaly = abs(value - mean) > rule.threshold_value
            elif rule.threshold_type == "percentile" and metric_name in self._history:
                history = self._history[metric_name]
                if len(history) >= 10:
                    sorted_history = sorted(history)
                    percentile_idx = int(len(sorted_history) * (rule.threshold_value / 100))
                    threshold = sorted_history[min(percentile_idx, len(sorted_history) - 1)]
                    is_anomaly = value > threshold
            
            if is_anomaly:
                anomaly = Anomaly(
                    anomaly_id=str(uuid.uuid4()),
                    anomaly_type=AnomalyType.POINT,
                    severity=AnomalySeverity.MEDIUM,
                    metric_name=metric_name,
                    value=value,
                    expected_range=(0, rule.threshold_value),
                    deviation=value / rule.threshold_value if rule.threshold_value > 0 else 0,
                    context={"rule": rule.name},
                )
                anomalies.append(anomaly)
                self._anomalies.append(anomaly)
                self._detection_count += 1
        
        return anomalies
    
    def resolve_anomaly(self, anomaly_id: str) -> bool:
        """Mark an anomaly as resolved."""
        for anomaly in self._anomalies:
            if anomaly.anomaly_id == anomaly_id:
                anomaly.resolved = True
                return True
        return False
    
    def get_active_anomalies(self) -> List[Anomaly]:
        """Get unresolved anomalies."""
        return [a for a in self._anomalies if not a.resolved]
    
    def get_anomalies_by_severity(
        self,
        severity: AnomalySeverity,
    ) -> List[Anomaly]:
        """Get anomalies by severity."""
        return [a for a in self._anomalies if a.severity == severity]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get anomaly detection statistics."""
        by_type = {}
        by_severity = {}
        
        for a in self._anomalies:
            by_type[a.anomaly_type.value] = by_type.get(a.anomaly_type.value, 0) + 1
            by_severity[a.severity.value] = by_severity.get(a.severity.value, 0) + 1
        
        return {
            "total_detections": self._detection_count,
            "active_anomalies": len(self.get_active_anomalies()),
            "resolved_anomalies": len([a for a in self._anomalies if a.resolved]),
            "metrics_tracked": len(self._history),
            "rules_count": len(self._rules),
            "by_type": by_type,
            "by_severity": by_severity,
        }
