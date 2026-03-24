# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Metrics Dashboard
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from enum import Enum


class MetricType(str, Enum):
    """Types of metrics tracked."""
    LATENCY = "latency"
    THROUGHPUT = "throughput"
    ERROR_RATE = "error_rate"
    MEMORY = "memory"
    TOKEN_USAGE = "token_usage"
    COST = "cost"
    ACCURACY = "accuracy"


@dataclass
class MetricPoint:
    """Single metric data point."""
    timestamp: datetime
    value: float
    labels: Dict[str, str] = field(default_factory=dict)


@dataclass
class MetricSeries:
    """Time series of metric points."""
    name: str
    metric_type: MetricType
    points: List[MetricPoint] = field(default_factory=list)
    unit: str = ""


class MetricsDashboard:
    """
    Dashboard for system metrics visualization.
    
    Tracks performance, cost, and operational metrics
    across the intelligence framework.
    """
    
    def __init__(self):
        self._series: Dict[str, MetricSeries] = {}
        self._alerts: List[Dict[str, Any]] = []
        self._thresholds: Dict[str, Dict[str, float]] = {}
    
    def create_series(
        self,
        name: str,
        metric_type: MetricType,
        unit: str = "",
    ) -> None:
        """Create a new metric series."""
        self._series[name] = MetricSeries(
            name=name,
            metric_type=metric_type,
            unit=unit,
        )
    
    def record(
        self,
        series_name: str,
        value: float,
        labels: Optional[Dict[str, str]] = None,
    ) -> None:
        """Record a metric value."""
        if series_name not in self._series:
            # Auto-create series
            self._series[series_name] = MetricSeries(
                name=series_name,
                metric_type=MetricType.LATENCY,  # Default
            )
        
        point = MetricPoint(
            timestamp=datetime.now(),
            value=value,
            labels=labels or {},
        )
        self._series[series_name].points.append(point)
        
        # Check thresholds
        self._check_thresholds(series_name, value)
    
    def set_threshold(
        self,
        series_name: str,
        warning: Optional[float] = None,
        critical: Optional[float] = None,
    ) -> None:
        """Set alert thresholds for a series."""
        self._thresholds[series_name] = {
            "warning": warning,
            "critical": critical,
        }
    
    def _check_thresholds(self, series_name: str, value: float) -> None:
        """Check value against thresholds."""
        thresholds = self._thresholds.get(series_name, {})
        
        critical = thresholds.get("critical")
        warning = thresholds.get("warning")
        
        if critical is not None and value >= critical:
            self._alerts.append({
                "level": "CRITICAL",
                "series": series_name,
                "value": value,
                "threshold": critical,
                "timestamp": datetime.now(),
            })
        elif warning is not None and value >= warning:
            self._alerts.append({
                "level": "WARNING",
                "series": series_name,
                "value": value,
                "threshold": warning,
                "timestamp": datetime.now(),
            })
    
    def get_latest(self, series_name: str) -> Optional[float]:
        """Get latest value for a series."""
        series = self._series.get(series_name)
        if series and series.points:
            return series.points[-1].value
        return None
    
    def get_average(
        self,
        series_name: str,
        window: Optional[timedelta] = None,
    ) -> Optional[float]:
        """Get average value for a series."""
        series = self._series.get(series_name)
        if not series or not series.points:
            return None
        
        points = series.points
        
        if window:
            cutoff = datetime.now() - window
            points = [p for p in points if p.timestamp >= cutoff]
        
        if not points:
            return None
        
        return sum(p.value for p in points) / len(points)
    
    def get_percentile(
        self,
        series_name: str,
        percentile: float,
        window: Optional[timedelta] = None,
    ) -> Optional[float]:
        """Get percentile value for a series."""
        series = self._series.get(series_name)
        if not series or not series.points:
            return None
        
        points = series.points
        
        if window:
            cutoff = datetime.now() - window
            points = [p for p in points if p.timestamp >= cutoff]
        
        if not points:
            return None
        
        values = sorted(p.value for p in points)
        index = int(len(values) * percentile / 100)
        index = min(index, len(values) - 1)
        
        return values[index]
    
    def get_min_max(
        self,
        series_name: str,
        window: Optional[timedelta] = None,
    ) -> Optional[Dict[str, float]]:
        """Get min and max values for a series."""
        series = self._series.get(series_name)
        if not series or not series.points:
            return None
        
        points = series.points
        
        if window:
            cutoff = datetime.now() - window
            points = [p for p in points if p.timestamp >= cutoff]
        
        if not points:
            return None
        
        values = [p.value for p in points]
        
        return {
            "min": min(values),
            "max": max(values),
        }
    
    def get_rate(
        self,
        series_name: str,
        window: timedelta = timedelta(minutes=1),
    ) -> float:
        """Get rate of change per second."""
        series = self._series.get(series_name)
        if not series or len(series.points) < 2:
            return 0.0
        
        cutoff = datetime.now() - window
        points = [p for p in series.points if p.timestamp >= cutoff]
        
        if len(points) < 2:
            return 0.0
        
        # Sum of values in window
        total = sum(p.value for p in points)
        window_seconds = window.total_seconds()
        
        return total / window_seconds if window_seconds > 0 else 0.0
    
    def get_summary(self, series_name: str) -> Dict[str, Any]:
        """Get comprehensive summary for a series."""
        series = self._series.get(series_name)
        if not series:
            return {}
        
        hour_window = timedelta(hours=1)
        
        return {
            "name": series.name,
            "type": series.metric_type.value,
            "unit": series.unit,
            "latest": self.get_latest(series_name),
            "avg_1h": self.get_average(series_name, hour_window),
            "p50_1h": self.get_percentile(series_name, 50, hour_window),
            "p95_1h": self.get_percentile(series_name, 95, hour_window),
            "p99_1h": self.get_percentile(series_name, 99, hour_window),
            "min_max_1h": self.get_min_max(series_name, hour_window),
            "rate_per_sec": self.get_rate(series_name),
            "total_points": len(series.points),
        }
    
    def get_all_summaries(self) -> Dict[str, Dict[str, Any]]:
        """Get summaries for all series."""
        return {
            name: self.get_summary(name)
            for name in self._series
        }
    
    def get_alerts(self, since: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """Get alerts, optionally filtered by time."""
        if since:
            return [a for a in self._alerts if a["timestamp"] >= since]
        return self._alerts.copy()
    
    def clear_alerts(self) -> int:
        """Clear all alerts."""
        count = len(self._alerts)
        self._alerts.clear()
        return count
    
    def render_ascii(self, width: int = 70) -> str:
        """Render ASCII dashboard."""
        lines = []
        lines.append("╔" + "═" * (width - 2) + "╗")
        lines.append("║" + " METRICS DASHBOARD ".center(width - 2) + "║")
        lines.append("╠" + "═" * (width - 2) + "╣")
        
        if self._series:
            for name, series in self._series.items():
                latest = self.get_latest(name)
                avg = self.get_average(name, timedelta(hours=1))
                p99 = self.get_percentile(name, 99, timedelta(hours=1))
                
                # Series header
                header = f"  📊 {name} ({series.metric_type.value})"
                lines.append("║" + header.ljust(width - 2) + "║")
                
                if latest is not None:
                    unit = series.unit or ""
                    stats = f"     Latest: {latest:.2f}{unit}  |  Avg: {avg:.2f if avg else 'N/A'}{unit}  |  P99: {p99:.2f if p99 else 'N/A'}{unit}"
                    lines.append("║" + stats[:width-2].ljust(width - 2) + "║")
                else:
                    lines.append("║" + "     No data".ljust(width - 2) + "║")
                
                lines.append("╟" + "─" * (width - 2) + "╢")
            
            # Remove last separator
            lines[-1] = "╠" + "═" * (width - 2) + "╣"
        else:
            lines.append("║" + " No metrics recorded ".center(width - 2) + "║")
            lines.append("╠" + "═" * (width - 2) + "╣")
        
        # Alerts summary
        recent_alerts = self.get_alerts(datetime.now() - timedelta(hours=1))
        critical_count = sum(1 for a in recent_alerts if a["level"] == "CRITICAL")
        warning_count = sum(1 for a in recent_alerts if a["level"] == "WARNING")
        
        alert_line = f"  Alerts (1h): 🔴 {critical_count} Critical  |  ⚠️ {warning_count} Warning"
        lines.append("║" + alert_line.ljust(width - 2) + "║")
        
        lines.append("╚" + "═" * (width - 2) + "╝")
        
        return "\n".join(lines)
    
    def to_dict(self) -> Dict[str, Any]:
        """Export dashboard state to dictionary."""
        return {
            "series": self.get_all_summaries(),
            "alerts": self._alerts,
            "thresholds": self._thresholds,
        }
