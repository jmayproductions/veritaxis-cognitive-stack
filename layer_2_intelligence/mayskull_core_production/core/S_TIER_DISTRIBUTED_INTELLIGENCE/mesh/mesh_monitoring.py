# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Mesh Monitoring
# ═══════════════════════════════════════════════════════════════════════════════

"""
Mesh network monitoring.

Monitors mesh network health and performance.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional


class MetricType(Enum):
    """Metric types."""
    LATENCY = "latency"
    THROUGHPUT = "throughput"
    PACKET_LOSS = "packet_loss"
    CONNECTIVITY = "connectivity"
    LOAD = "load"


class AlertSeverity(Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class Metric:
    """Network metric."""
    metric_type: MetricType
    source: str
    target: Optional[str]
    value: float
    unit: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Alert:
    """Monitoring alert."""
    id: str
    severity: AlertSeverity
    source: str
    message: str
    metric: Optional[Metric] = None
    created_at: datetime = field(default_factory=datetime.now)
    resolved_at: Optional[datetime] = None


class MeshMonitoring:
    """
    Mesh monitoring manager.
    
    Monitors mesh network operations.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._metrics: Dict[str, List[Metric]] = {}
        self._alerts: List[Alert] = []
        
        # Thresholds
        self._thresholds = {
            MetricType.LATENCY: {"warning": 100.0, "critical": 500.0},
            MetricType.PACKET_LOSS: {"warning": 0.01, "critical": 0.1},
            MetricType.LOAD: {"warning": 0.8, "critical": 0.95},
        }
        
        # Settings
        self._retention_hours = 24
        self._max_metrics_per_type = 1000
        
        # Statistics
        self._stats = {
            "metrics_recorded": 0,
            "alerts_generated": 0,
            "alerts_resolved": 0,
        }
    
    def record_metric(
        self,
        metric_type: MetricType,
        value: float,
        source: Optional[str] = None,
        target: Optional[str] = None,
        unit: str = "",
    ) -> Metric:
        """Record a metric."""
        source = source or self._node_id
        
        metric = Metric(
            metric_type=metric_type,
            source=source,
            target=target,
            value=value,
            unit=unit,
        )
        
        key = f"{metric_type.value}:{source}"
        
        if key not in self._metrics:
            self._metrics[key] = []
        
        self._metrics[key].append(metric)
        
        # Trim if needed
        if len(self._metrics[key]) > self._max_metrics_per_type:
            self._metrics[key] = self._metrics[key][-self._max_metrics_per_type:]
        
        self._stats["metrics_recorded"] += 1
        
        # Check thresholds
        self._check_thresholds(metric)
        
        return metric
    
    def _check_thresholds(self, metric: Metric) -> None:
        """Check metric against thresholds."""
        if metric.metric_type not in self._thresholds:
            return
        
        thresholds = self._thresholds[metric.metric_type]
        
        if metric.value >= thresholds.get("critical", float("inf")):
            self._create_alert(
                AlertSeverity.CRITICAL,
                metric.source,
                f"{metric.metric_type.value} critical: {metric.value}",
                metric,
            )
        elif metric.value >= thresholds.get("warning", float("inf")):
            self._create_alert(
                AlertSeverity.WARNING,
                metric.source,
                f"{metric.metric_type.value} warning: {metric.value}",
                metric,
            )
    
    def _create_alert(
        self,
        severity: AlertSeverity,
        source: str,
        message: str,
        metric: Optional[Metric] = None,
    ) -> Alert:
        """Create alert."""
        alert = Alert(
            id=f"ALERT-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            severity=severity,
            source=source,
            message=message,
            metric=metric,
        )
        
        self._alerts.append(alert)
        self._stats["alerts_generated"] += 1
        
        return alert
    
    def resolve_alert(
        self,
        alert_id: str,
    ) -> Dict[str, Any]:
        """Resolve an alert."""
        for alert in self._alerts:
            if alert.id == alert_id and not alert.resolved_at:
                alert.resolved_at = datetime.now()
                self._stats["alerts_resolved"] += 1
                return {"resolved": True, "alert_id": alert_id}
        
        return {"resolved": False, "reason": "not_found"}
    
    def get_metrics(
        self,
        metric_type: Optional[MetricType] = None,
        source: Optional[str] = None,
        since: Optional[datetime] = None,
    ) -> List[Metric]:
        """Get metrics."""
        all_metrics = []
        
        for key, metrics in self._metrics.items():
            all_metrics.extend(metrics)
        
        if metric_type:
            all_metrics = [m for m in all_metrics if m.metric_type == metric_type]
        
        if source:
            all_metrics = [m for m in all_metrics if m.source == source]
        
        if since:
            all_metrics = [m for m in all_metrics if m.timestamp >= since]
        
        return sorted(all_metrics, key=lambda m: m.timestamp)
    
    def get_average(
        self,
        metric_type: MetricType,
        source: Optional[str] = None,
        window_minutes: int = 5,
    ) -> Optional[float]:
        """Get average metric value."""
        since = datetime.now() - timedelta(minutes=window_minutes)
        metrics = self.get_metrics(metric_type, source, since)
        
        if not metrics:
            return None
        
        return sum(m.value for m in metrics) / len(metrics)
    
    def get_alerts(
        self,
        severity: Optional[AlertSeverity] = None,
        active_only: bool = False,
    ) -> List[Alert]:
        """Get alerts."""
        alerts = self._alerts
        
        if severity:
            alerts = [a for a in alerts if a.severity == severity]
        
        if active_only:
            alerts = [a for a in alerts if not a.resolved_at]
        
        return alerts
    
    def get_active_alerts(self) -> List[Alert]:
        """Get active alerts."""
        return self.get_alerts(active_only=True)
    
    def set_threshold(
        self,
        metric_type: MetricType,
        warning: Optional[float] = None,
        critical: Optional[float] = None,
    ) -> None:
        """Set threshold for metric type."""
        if metric_type not in self._thresholds:
            self._thresholds[metric_type] = {}
        
        if warning is not None:
            self._thresholds[metric_type]["warning"] = warning
        if critical is not None:
            self._thresholds[metric_type]["critical"] = critical
    
    def get_node_health(
        self,
        node_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get node health summary."""
        node_id = node_id or self._node_id
        
        latency = self.get_average(MetricType.LATENCY, node_id)
        load = self.get_average(MetricType.LOAD, node_id)
        
        alerts = [
            a for a in self.get_active_alerts()
            if a.source == node_id
        ]
        
        status = "healthy"
        if any(a.severity == AlertSeverity.CRITICAL for a in alerts):
            status = "critical"
        elif any(a.severity == AlertSeverity.WARNING for a in alerts):
            status = "degraded"
        
        return {
            "node_id": node_id,
            "status": status,
            "avg_latency_ms": latency,
            "avg_load": load,
            "active_alerts": len(alerts),
        }
    
    def cleanup(self) -> Dict[str, Any]:
        """Clean up old data."""
        cutoff = datetime.now() - timedelta(hours=self._retention_hours)
        
        metrics_removed = 0
        for key in self._metrics:
            old_len = len(self._metrics[key])
            self._metrics[key] = [
                m for m in self._metrics[key]
                if m.timestamp >= cutoff
            ]
            metrics_removed += old_len - len(self._metrics[key])
        
        return {"metrics_removed": metrics_removed}
    
    def get_stats(self) -> Dict[str, Any]:
        """Get monitoring statistics."""
        return {
            "node_id": self._node_id,
            "metric_series": len(self._metrics),
            "total_alerts": len(self._alerts),
            "active_alerts": len(self.get_active_alerts()),
            **self._stats,
        }
