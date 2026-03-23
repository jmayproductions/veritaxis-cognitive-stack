"""
Alerting System
===============

Production-grade alerting with threshold rules, anomaly detection, and notification routing.

Features
--------
- **Threshold Alerts**: Static threshold violations (value > threshold)
- **Rate Alerts**: Change rate violations (rate > threshold)
- **Anomaly Detection**: Statistical anomaly detection (Z-score, IQR)
- **Alert Aggregation**: Deduplication and grouping
- **Alert Routing**: Multi-channel notification (log, callback, external)
- **Alert Suppression**: Flapping detection and cooldown periods

Alert Severity Levels
--------------------
- CRITICAL: Immediate action required, service down
- ERROR: Significant issue, degraded service
- WARNING: Potential issue, needs attention
- INFO: Informational, no action required

Integration
-----------
Integrates with:
- Phase 3 HITL: Can trigger escalation to human operators
- Phase 3 Audit: All alerts logged to audit trail
- Phase 4 Metrics: Monitors metric streams for violations

Example
-------
```python
from S_TIER_LLM_CORE.observability import AlertManager, AlertSeverity, ThresholdRule

# Create alert manager
alerts = AlertManager()

# Define threshold rule
rule = ThresholdRule(
    name="high_error_rate",
    metric_name="errors",
    threshold=10.0,
    severity=AlertSeverity.CRITICAL,
    condition="greater_than",
)

# Register rule
alerts.register_rule(rule)

# Check metrics
alerts.evaluate_metrics({"errors": 15.0})
# Fires alert: "high_error_rate violated: 15.0 > 10.0"

# Subscribe to alerts
def on_alert(alert):
    print(f"ALERT: {alert.message}")

alerts.subscribe(on_alert)
```
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Callable, Dict, List, Optional, Any, Set
from enum import Enum
import logging
import threading
import statistics
from collections import deque

logger = logging.getLogger(__name__)


# ============================================================================
# ENUMS
# ============================================================================

class AlertSeverity(Enum):
    """Alert severity levels."""
    CRITICAL = "critical"
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class AlertState(Enum):
    """Alert lifecycle states."""
    FIRING = "firing"
    RESOLVED = "resolved"
    SUPPRESSED = "suppressed"


class RuleType(Enum):
    """Types of alert rules."""
    THRESHOLD = "threshold"
    RATE = "rate"
    ANOMALY = "anomaly"
    COMPOSITE = "composite"


class AnomalyMethod(Enum):
    """Anomaly detection methods."""
    ZSCORE = "zscore"  # Z-score (standard deviations from mean)
    IQR = "iqr"  # Interquartile range
    MAD = "mad"  # Median absolute deviation


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class Alert:
    """
    Alert instance.
    
    Represents a fired alert with context and metadata.
    """
    
    id: str
    rule_name: str
    severity: AlertSeverity
    message: str
    timestamp: datetime = field(default_factory=datetime.now)
    state: AlertState = AlertState.FIRING
    labels: Dict[str, str] = field(default_factory=dict)
    annotations: Dict[str, str] = field(default_factory=dict)
    value: Optional[float] = None
    threshold: Optional[float] = None
    resolved_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "rule_name": self.rule_name,
            "severity": self.severity.value,
            "message": self.message,
            "timestamp": self.timestamp.isoformat(),
            "state": self.state.value,
            "labels": self.labels,
            "annotations": self.annotations,
            "value": self.value,
            "threshold": self.threshold,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
        }
    
    def is_firing(self) -> bool:
        """Check if alert is currently firing."""
        return self.state == AlertState.FIRING
    
    def duration(self) -> timedelta:
        """Get alert duration."""
        end_time = self.resolved_at or datetime.now()
        return end_time - self.timestamp


@dataclass
class AlertRule:
    """
    Base alert rule.
    
    Subclassed by specific rule types (threshold, rate, anomaly).
    """
    
    name: str
    rule_type: RuleType = RuleType.THRESHOLD  # Default, overridden in subclasses
    severity: AlertSeverity = AlertSeverity.WARNING
    enabled: bool = True
    cooldown_seconds: float = 300.0  # 5 minutes
    labels: Dict[str, str] = field(default_factory=dict)
    annotations: Dict[str, str] = field(default_factory=dict)
    
    # Runtime state
    last_fired: Optional[datetime] = None
    fire_count: int = 0
    
    def should_fire(self) -> bool:
        """Check if rule should fire (respects cooldown)."""
        if not self.enabled:
            return False
        
        if self.last_fired is None:
            return True
        
        elapsed = (datetime.now() - self.last_fired).total_seconds()
        return elapsed >= self.cooldown_seconds
    
    def evaluate(self, context: Dict[str, Any]) -> Optional[Alert]:
        """Evaluate rule and return alert if triggered."""
        raise NotImplementedError("Subclasses must implement evaluate()")


@dataclass
class ThresholdRule(AlertRule):
    """
    Threshold-based alert rule.
    
    Fires when metric value crosses threshold.
    """
    
    metric_name: str = ""
    threshold: float = 0.0
    condition: str = "greater_than"  # greater_than, less_than, equal, not_equal
    
    def __post_init__(self):
        """Initialize after dataclass creation."""
        self.rule_type = RuleType.THRESHOLD
    
    def evaluate(self, context: Dict[str, Any]) -> Optional[Alert]:
        """Evaluate threshold rule."""
        if not self.should_fire():
            return None
        
        value = context.get(self.metric_name)
        if value is None:
            return None
        
        violated = False
        
        if self.condition == "greater_than" and value > self.threshold:
            violated = True
        elif self.condition == "less_than" and value < self.threshold:
            violated = True
        elif self.condition == "equal" and value == self.threshold:
            violated = True
        elif self.condition == "not_equal" and value != self.threshold:
            violated = True
        
        if not violated:
            return None
        
        # Fire alert
        self.last_fired = datetime.now()
        self.fire_count += 1
        
        alert_id = f"{self.name}_{self.fire_count}_{int(self.last_fired.timestamp())}"
        
        return Alert(
            id=alert_id,
            rule_name=self.name,
            severity=self.severity,
            message=f"{self.name} violated: {value} {self.condition.replace('_', ' ')} {self.threshold}",
            labels=self.labels,
            annotations=self.annotations,
            value=value,
            threshold=self.threshold,
        )


@dataclass
class RateRule(AlertRule):
    """
    Rate-based alert rule.
    
    Fires when metric change rate exceeds threshold.
    """
    
    metric_name: str = ""
    rate_threshold: float = 0.0
    window_seconds: float = 60.0
    condition: str = "greater_than"
    
    # Runtime state
    _history: deque = field(default_factory=deque)
    
    def __post_init__(self):
        """Initialize after dataclass creation."""
        self.rule_type = RuleType.RATE
    
    def evaluate(self, context: Dict[str, Any]) -> Optional[Alert]:
        """Evaluate rate rule."""
        if not self.should_fire():
            return None
        
        value = context.get(self.metric_name)
        if value is None:
            return None
        
        # Add to history
        now = datetime.now()
        self._history.append((now, value))
        
        # Trim old entries
        cutoff = now - timedelta(seconds=self.window_seconds)
        while self._history and self._history[0][0] < cutoff:
            self._history.popleft()
        
        # Need at least 2 points
        if len(self._history) < 2:
            return None
        
        # Calculate rate
        first_time, first_value = self._history[0]
        last_time, last_value = self._history[-1]
        
        time_delta = (last_time - first_time).total_seconds()
        if time_delta == 0:
            return None
        
        rate = (last_value - first_value) / time_delta
        
        # Check threshold
        violated = False
        
        if self.condition == "greater_than" and rate > self.rate_threshold:
            violated = True
        elif self.condition == "less_than" and rate < self.rate_threshold:
            violated = True
        
        if not violated:
            return None
        
        # Fire alert
        self.last_fired = now
        self.fire_count += 1
        
        alert_id = f"{self.name}_{self.fire_count}_{int(self.last_fired.timestamp())}"
        
        return Alert(
            id=alert_id,
            rule_name=self.name,
            severity=self.severity,
            message=f"{self.name} violated: rate {rate:.2f}/s {self.condition.replace('_', ' ')} {self.rate_threshold}/s",
            labels=self.labels,
            annotations={
                **self.annotations,
                "rate": f"{rate:.2f}",
                "window": f"{self.window_seconds}s",
            },
            value=rate,
            threshold=self.rate_threshold,
        )


@dataclass
class AnomalyRule(AlertRule):
    """
    Anomaly detection alert rule.
    
    Fires when metric value is anomalous (statistical outlier).
    """
    
    metric_name: str = ""
    method: AnomalyMethod = AnomalyMethod.ZSCORE
    sensitivity: float = 3.0  # Z-score threshold or IQR multiplier
    window_size: int = 100
    min_samples: int = 30
    
    # Runtime state
    _history: deque = field(default_factory=deque)
    
    def __post_init__(self):
        """Initialize after dataclass creation."""
        self.rule_type = RuleType.ANOMALY
    
    def evaluate(self, context: Dict[str, Any]) -> Optional[Alert]:
        """Evaluate anomaly rule."""
        if not self.should_fire():
            return None
        
        value = context.get(self.metric_name)
        if value is None:
            return None
        
        # Add to history
        self._history.append(value)
        if len(self._history) > self.window_size:
            self._history.popleft()
        
        # Need minimum samples
        if len(self._history) < self.min_samples:
            return None
        
        # Detect anomaly
        is_anomaly = False
        score = 0.0
        
        if self.method == AnomalyMethod.ZSCORE:
            is_anomaly, score = self._zscore_anomaly(value)
        elif self.method == AnomalyMethod.IQR:
            is_anomaly, score = self._iqr_anomaly(value)
        elif self.method == AnomalyMethod.MAD:
            is_anomaly, score = self._mad_anomaly(value)
        
        if not is_anomaly:
            return None
        
        # Fire alert
        now = datetime.now()
        self.last_fired = now
        self.fire_count += 1
        
        alert_id = f"{self.name}_{self.fire_count}_{int(now.timestamp())}"
        
        return Alert(
            id=alert_id,
            rule_name=self.name,
            severity=self.severity,
            message=f"{self.name} violated: anomalous value {value:.2f} (score={score:.2f})",
            labels=self.labels,
            annotations={
                **self.annotations,
                "method": self.method.value,
                "score": f"{score:.2f}",
            },
            value=value,
            threshold=self.sensitivity,
        )
    
    def _zscore_anomaly(self, value: float) -> tuple[bool, float]:
        """Detect anomaly using Z-score."""
        values = list(self._history)
        mean = statistics.mean(values)
        stdev = statistics.stdev(values)
        
        if stdev == 0:
            return False, 0.0
        
        zscore = abs((value - mean) / stdev)
        return zscore > self.sensitivity, zscore
    
    def _iqr_anomaly(self, value: float) -> tuple[bool, float]:
        """Detect anomaly using IQR method."""
        values = sorted(self._history)
        q1_idx = len(values) // 4
        q3_idx = 3 * len(values) // 4
        
        q1 = values[q1_idx]
        q3 = values[q3_idx]
        iqr = q3 - q1
        
        lower_bound = q1 - self.sensitivity * iqr
        upper_bound = q3 + self.sensitivity * iqr
        
        is_anomaly = value < lower_bound or value > upper_bound
        
        # Score is distance from nearest bound
        if value < lower_bound:
            score = (lower_bound - value) / iqr if iqr > 0 else 0
        elif value > upper_bound:
            score = (value - upper_bound) / iqr if iqr > 0 else 0
        else:
            score = 0.0
        
        return is_anomaly, score
    
    def _mad_anomaly(self, value: float) -> tuple[bool, float]:
        """Detect anomaly using MAD (Median Absolute Deviation)."""
        values = list(self._history)
        median = statistics.median(values)
        
        deviations = [abs(v - median) for v in values]
        mad = statistics.median(deviations)
        
        if mad == 0:
            return False, 0.0
        
        # Modified Z-score
        score = 0.6745 * abs(value - median) / mad
        return score > self.sensitivity, score


# ============================================================================
# ALERT MANAGER
# ============================================================================

class AlertManager:
    """
    Production-grade alert management system.
    
    Features:
        - Multiple rule types (threshold, rate, anomaly)
        - Alert deduplication and aggregation
        - Multi-channel notification
        - Alert history and statistics
        - Suppression and flapping detection
    
    Thread Safety:
        Thread-safe for concurrent alert evaluation.
    """
    
    def __init__(
        self,
        max_active_alerts: int = 1000,
        history_size: int = 10000,
    ):
        """
        Initialize alert manager.
        
        Args:
            max_active_alerts: Maximum number of active alerts
            history_size: Maximum alert history size
        """
        self.max_active_alerts = max_active_alerts
        self.history_size = history_size
        
        # Rules and alerts
        self.rules: Dict[str, AlertRule] = {}
        self.active_alerts: Dict[str, Alert] = {}
        self.alert_history: deque = deque(maxlen=history_size)
        
        # Subscribers (callbacks)
        self.subscribers: List[Callable[[Alert], None]] = []
        
        # Suppression
        self.suppressed_rules: Set[str] = set()
        
        # Threading
        self._lock = threading.RLock()
        
        # Statistics
        self.stats = {
            "total_alerts": 0,
            "critical_alerts": 0,
            "error_alerts": 0,
            "warning_alerts": 0,
            "info_alerts": 0,
            "suppressed_alerts": 0,
        }
        
        logger.info(f"🚨 AlertManager initialized")
    
    # ========================================================================
    # RULE MANAGEMENT
    # ========================================================================
    
    def register_rule(self, rule: AlertRule):
        """Register an alert rule."""
        with self._lock:
            self.rules[rule.name] = rule
        logger.info(f"Registered alert rule: {rule.name} ({rule.rule_type.value}, {rule.severity.value})")
    
    def unregister_rule(self, name: str) -> bool:
        """Unregister an alert rule."""
        with self._lock:
            if name in self.rules:
                del self.rules[name]
                logger.info(f"Unregistered alert rule: {name}")
                return True
        return False
    
    def get_rule(self, name: str) -> Optional[AlertRule]:
        """Get alert rule by name."""
        with self._lock:
            return self.rules.get(name)
    
    def enable_rule(self, name: str):
        """Enable an alert rule."""
        with self._lock:
            rule = self.rules.get(name)
            if rule:
                rule.enabled = True
                logger.info(f"Enabled alert rule: {name}")
    
    def disable_rule(self, name: str):
        """Disable an alert rule."""
        with self._lock:
            rule = self.rules.get(name)
            if rule:
                rule.enabled = False
                logger.info(f"Disabled alert rule: {name}")
    
    # ========================================================================
    # ALERT EVALUATION
    # ========================================================================
    
    def evaluate_metrics(self, metrics: Dict[str, Any]) -> List[Alert]:
        """
        Evaluate all rules against metrics.
        
        Args:
            metrics: Metric values to evaluate
        
        Returns:
            List of fired alerts
        """
        fired_alerts = []
        
        with self._lock:
            for rule in self.rules.values():
                # Skip suppressed rules
                if rule.name in self.suppressed_rules:
                    self.stats["suppressed_alerts"] += 1
                    continue
                
                # Evaluate rule
                try:
                    alert = rule.evaluate(metrics)
                    if alert:
                        self._fire_alert(alert)
                        fired_alerts.append(alert)
                except Exception as e:
                    logger.error(f"Error evaluating rule {rule.name}: {e}")
        
        return fired_alerts
    
    def _fire_alert(self, alert: Alert):
        """Fire an alert."""
        # Add to active alerts
        self.active_alerts[alert.id] = alert
        
        # Trim if too many
        if len(self.active_alerts) > self.max_active_alerts:
            oldest = min(self.active_alerts.values(), key=lambda a: a.timestamp)
            del self.active_alerts[oldest.id]
        
        # Add to history
        self.alert_history.append(alert)
        
        # Update stats
        self.stats["total_alerts"] += 1
        
        if alert.severity == AlertSeverity.CRITICAL:
            self.stats["critical_alerts"] += 1
        elif alert.severity == AlertSeverity.ERROR:
            self.stats["error_alerts"] += 1
        elif alert.severity == AlertSeverity.WARNING:
            self.stats["warning_alerts"] += 1
        elif alert.severity == AlertSeverity.INFO:
            self.stats["info_alerts"] += 1
        
        # Notify subscribers
        for subscriber in self.subscribers:
            try:
                subscriber(alert)
            except Exception as e:
                logger.error(f"Error in alert subscriber: {e}")
        
        logger.warning(f"🚨 ALERT [{alert.severity.value.upper()}]: {alert.message}")
    
    def resolve_alert(self, alert_id: str):
        """Resolve an active alert."""
        with self._lock:
            alert = self.active_alerts.get(alert_id)
            if alert:
                alert.state = AlertState.RESOLVED
                alert.resolved_at = datetime.now()
                del self.active_alerts[alert_id]
                logger.info(f"Resolved alert: {alert_id}")
    
    # ========================================================================
    # SUBSCRIPTIONS
    # ========================================================================
    
    def subscribe(self, callback: Callable[[Alert], None]):
        """
        Subscribe to alerts.
        
        Args:
            callback: Function to call when alert fires
        """
        with self._lock:
            self.subscribers.append(callback)
        logger.info(f"Added alert subscriber (total: {len(self.subscribers)})")
    
    def unsubscribe(self, callback: Callable[[Alert], None]):
        """Unsubscribe from alerts."""
        with self._lock:
            if callback in self.subscribers:
                self.subscribers.remove(callback)
                logger.info(f"Removed alert subscriber (remaining: {len(self.subscribers)})")
    
    # ========================================================================
    # SUPPRESSION
    # ========================================================================
    
    def suppress_rule(self, rule_name: str):
        """Temporarily suppress a rule."""
        with self._lock:
            self.suppressed_rules.add(rule_name)
        logger.info(f"Suppressed alert rule: {rule_name}")
    
    def unsuppress_rule(self, rule_name: str):
        """Remove suppression from a rule."""
        with self._lock:
            self.suppressed_rules.discard(rule_name)
        logger.info(f"Unsuppressed alert rule: {rule_name}")
    
    # ========================================================================
    # QUERIES
    # ========================================================================
    
    def get_active_alerts(
        self,
        severity: Optional[AlertSeverity] = None,
    ) -> List[Alert]:
        """Get active alerts, optionally filtered by severity."""
        with self._lock:
            alerts = list(self.active_alerts.values())
        
        if severity:
            alerts = [a for a in alerts if a.severity == severity]
        
        return sorted(alerts, key=lambda a: a.timestamp, reverse=True)
    
    def get_alert_history(
        self,
        limit: int = 100,
        severity: Optional[AlertSeverity] = None,
    ) -> List[Alert]:
        """Get alert history."""
        with self._lock:
            history = list(self.alert_history)
        
        if severity:
            history = [a for a in history if a.severity == severity]
        
        return sorted(history, key=lambda a: a.timestamp, reverse=True)[:limit]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get alert statistics."""
        with self._lock:
            return {
                **self.stats,
                "active_alerts": len(self.active_alerts),
                "registered_rules": len(self.rules),
                "enabled_rules": sum(1 for r in self.rules.values() if r.enabled),
                "suppressed_rules": len(self.suppressed_rules),
                "subscribers": len(self.subscribers),
            }


__all__ = [
    "AlertManager",
    "Alert",
    "AlertRule",
    "AlertSeverity",
    "AlertState",
    "RuleType",
    "ThresholdRule",
    "RateRule",
    "AnomalyRule",
    "AnomalyMethod",
]
