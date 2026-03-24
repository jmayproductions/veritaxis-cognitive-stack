# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Compliance Monitor
# ═══════════════════════════════════════════════════════════════════════════════

"""
Real-time compliance monitoring.

Continuous monitoring and alerting for compliance status.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional


class AlertSeverity(Enum):
    """Alert severity levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class MonitorStatus(Enum):
    """Monitor status."""
    ACTIVE = "active"
    PAUSED = "paused"
    DISABLED = "disabled"


@dataclass
class MonitorAlert:
    """Compliance monitoring alert."""
    id: str
    severity: AlertSeverity
    source: str
    message: str
    details: Dict[str, Any]
    acknowledged: bool = False
    resolved: bool = False
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class MonitorRule:
    """Monitoring rule definition."""
    id: str
    name: str
    description: str
    check_interval: int  # seconds
    severity: AlertSeverity
    threshold: float
    metric: str
    condition: str  # "above", "below", "equals"
    enabled: bool = True


class ComplianceMonitor:
    """
    Real-time compliance monitor.
    
    Provides continuous monitoring and alerting.
    """
    
    def __init__(self):
        self._rules: Dict[str, MonitorRule] = {}
        self._alerts: List[MonitorAlert] = []
        self._metrics: Dict[str, List[float]] = {}
        self._status = MonitorStatus.ACTIVE
        self._alert_counter = 0
        
        # Alert handlers
        self._handlers: List[Callable] = []
        
        # Initialize default monitors
        self._init_default_monitors()
        
        # Statistics
        self._stats = {
            "total_alerts": 0,
            "active_alerts": 0,
            "by_severity": {},
            "check_cycles": 0,
        }
    
    def _init_default_monitors(self) -> None:
        """Initialize default monitoring rules."""
        self.add_rule(MonitorRule(
            id="compliance_rate",
            name="Overall Compliance Rate",
            description="Monitor overall compliance rate",
            check_interval=300,
            severity=AlertSeverity.HIGH,
            threshold=0.9,
            metric="compliance_rate",
            condition="below",
        ))
        
        self.add_rule(MonitorRule(
            id="critical_violations",
            name="Critical Violations",
            description="Monitor for critical compliance violations",
            check_interval=60,
            severity=AlertSeverity.CRITICAL,
            threshold=0,
            metric="critical_violations",
            condition="above",
        ))
        
        self.add_rule(MonitorRule(
            id="audit_completion",
            name="Audit Completion Rate",
            description="Monitor audit completion rate",
            check_interval=3600,
            severity=AlertSeverity.MEDIUM,
            threshold=0.95,
            metric="audit_completion",
            condition="below",
        ))
    
    def check(self, metrics: Dict[str, float]) -> List[MonitorAlert]:
        """
        Check metrics against monitoring rules.
        
        Returns any triggered alerts.
        """
        if self._status != MonitorStatus.ACTIVE:
            return []
        
        self._stats["check_cycles"] += 1
        triggered_alerts: List[MonitorAlert] = []
        
        # Store metrics
        for name, value in metrics.items():
            if name not in self._metrics:
                self._metrics[name] = []
            self._metrics[name].append(value)
            # Keep last 1000 values
            self._metrics[name] = self._metrics[name][-1000:]
        
        # Check each rule
        for rule in self._rules.values():
            if not rule.enabled:
                continue
            
            if rule.metric not in metrics:
                continue
            
            value = metrics[rule.metric]
            triggered = self._evaluate_condition(value, rule.threshold, rule.condition)
            
            if triggered:
                alert = self._create_alert(rule, value)
                triggered_alerts.append(alert)
                
                # Notify handlers
                for handler in self._handlers:
                    try:
                        handler(alert)
                    except Exception:
                        pass
        
        return triggered_alerts
    
    def _evaluate_condition(
        self,
        value: float,
        threshold: float,
        condition: str,
    ) -> bool:
        """Evaluate a monitoring condition."""
        if condition == "above":
            return value > threshold
        elif condition == "below":
            return value < threshold
        elif condition == "equals":
            return abs(value - threshold) < 0.001
        return False
    
    def _create_alert(self, rule: MonitorRule, value: float) -> MonitorAlert:
        """Create a monitoring alert."""
        self._alert_counter += 1
        self._stats["total_alerts"] += 1
        self._stats["active_alerts"] += 1
        
        severity_key = rule.severity.value
        self._stats["by_severity"][severity_key] = (
            self._stats["by_severity"].get(severity_key, 0) + 1
        )
        
        alert = MonitorAlert(
            id=f"ALERT-{self._alert_counter:06d}",
            severity=rule.severity,
            source=rule.id,
            message=f"{rule.name}: {rule.metric} is {rule.condition} threshold ({value:.2f} vs {rule.threshold})",
            details={
                "rule_id": rule.id,
                "metric": rule.metric,
                "value": value,
                "threshold": rule.threshold,
                "condition": rule.condition,
            },
        )
        self._alerts.append(alert)
        
        return alert
    
    def acknowledge(self, alert_id: str, by: str) -> bool:
        """Acknowledge an alert."""
        for alert in self._alerts:
            if alert.id == alert_id:
                alert.acknowledged = True
                return True
        return False
    
    def resolve(self, alert_id: str, resolution: str) -> bool:
        """Resolve an alert."""
        for alert in self._alerts:
            if alert.id == alert_id:
                alert.resolved = True
                self._stats["active_alerts"] -= 1
                return True
        return False
    
    def add_rule(self, rule: MonitorRule) -> None:
        """Add a monitoring rule."""
        self._rules[rule.id] = rule
    
    def add_handler(self, handler: Callable) -> None:
        """Add an alert handler."""
        self._handlers.append(handler)
    
    def pause(self) -> None:
        """Pause monitoring."""
        self._status = MonitorStatus.PAUSED
    
    def resume(self) -> None:
        """Resume monitoring."""
        self._status = MonitorStatus.ACTIVE
    
    def get_active_alerts(self) -> List[MonitorAlert]:
        """Get active (unresolved) alerts."""
        return [a for a in self._alerts if not a.resolved]
    
    def get_metric_trend(self, metric: str, window: int = 10) -> Dict[str, Any]:
        """Get trend for a metric."""
        if metric not in self._metrics:
            return {"trend": "unknown", "values": []}
        
        values = self._metrics[metric][-window:]
        
        if len(values) < 2:
            trend = "insufficient_data"
        elif values[-1] > values[0]:
            trend = "increasing"
        elif values[-1] < values[0]:
            trend = "decreasing"
        else:
            trend = "stable"
        
        return {
            "metric": metric,
            "trend": trend,
            "values": values,
            "current": values[-1] if values else None,
            "average": sum(values) / len(values) if values else None,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get compliance monitor statistics."""
        return {
            **self._stats,
            "status": self._status.value,
            "total_rules": len(self._rules),
            "enabled_rules": len([r for r in self._rules.values() if r.enabled]),
            "metrics_tracked": len(self._metrics),
        }
