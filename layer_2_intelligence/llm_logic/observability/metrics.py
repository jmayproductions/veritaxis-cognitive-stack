"""
Metrics Collector - Collect and aggregate system metrics.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Set
from datetime import datetime, timedelta
from collections import defaultdict
import logging


class MetricAggregation(Enum):
    """Metric aggregation methods."""
    SUM = "sum"
    AVG = "avg"
    MIN = "min"
    MAX = "max"
    COUNT = "count"
    RATE = "rate"
    PERCENTILE = "percentile"


class MetricDimension(Enum):
    """Metric dimensions for grouping."""
    MODEL = "model"
    ENDPOINT = "endpoint"
    USER = "user"
    STATUS = "status"
    SPAN_TYPE = "span_type"
    ERROR_TYPE = "error_type"


@dataclass
class MetricSnapshot:
    """Point-in-time metric snapshot."""
    name: str
    value: float
    timestamp: datetime
    dimensions: Dict[str, str] = field(default_factory=dict)
    unit: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'value': self.value,
            'timestamp': self.timestamp.isoformat(),
            'dimensions': self.dimensions,
            'unit': self.unit
        }


@dataclass
class AggregatedMetric:
    """Aggregated metric over time window."""
    name: str
    aggregation: MetricAggregation
    value: float
    window_start: datetime
    window_end: datetime
    sample_count: int
    dimensions: Dict[str, str] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'aggregation': self.aggregation.value,
            'value': self.value,
            'window_start': self.window_start.isoformat(),
            'window_end': self.window_end.isoformat(),
            'sample_count': self.sample_count,
            'dimensions': self.dimensions
        }


class MetricsCollector:
    """
    Metrics collection and aggregation engine.
    
    Features:
    - Counter metrics (monotonic increasing)
    - Gauge metrics (point-in-time values)
    - Histogram metrics (distribution)
    - Timer metrics (latency tracking)
    - Multi-dimensional metrics
    - Time-window aggregation
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Metric storage
        self.counters: Dict[str, float] = defaultdict(float)
        self.gauges: Dict[str, float] = {}
        self.histograms: Dict[str, List[float]] = defaultdict(list)
        self.timers: Dict[str, List[float]] = defaultdict(list)
        
        # Time-series storage
        self.snapshots: List[MetricSnapshot] = []
        self.max_snapshots = self.config.get('max_snapshots', 10000)
        
        # Statistics
        self.stats = {
            'total_metrics_recorded': 0,
            'unique_metric_names': set()
        }
        
        self.logger = logging.getLogger(__name__)
    
    def increment_counter(
        self,
        name: str,
        value: float = 1.0,
        dimensions: Optional[Dict[str, str]] = None
    ):
        """Increment a counter metric."""
        key = self._make_key(name, dimensions)
        self.counters[key] += value
        
        self._record_snapshot(name, self.counters[key], dimensions, 'count')
    
    def set_gauge(
        self,
        name: str,
        value: float,
        dimensions: Optional[Dict[str, str]] = None
    ):
        """Set a gauge metric."""
        key = self._make_key(name, dimensions)
        self.gauges[key] = value
        
        self._record_snapshot(name, value, dimensions, 'value')
    
    def record_histogram(
        self,
        name: str,
        value: float,
        dimensions: Optional[Dict[str, str]] = None
    ):
        """Record a histogram value."""
        key = self._make_key(name, dimensions)
        self.histograms[key].append(value)
        
        self._record_snapshot(name, value, dimensions, 'value')
    
    def record_timer(
        self,
        name: str,
        duration_ms: float,
        dimensions: Optional[Dict[str, str]] = None
    ):
        """Record a timer value."""
        key = self._make_key(name, dimensions)
        self.timers[key].append(duration_ms)
        
        self._record_snapshot(name, duration_ms, dimensions, 'ms')
    
    def get_counter(self, name: str, dimensions: Optional[Dict[str, str]] = None) -> float:
        """Get counter value."""
        key = self._make_key(name, dimensions)
        return self.counters.get(key, 0.0)
    
    def get_gauge(self, name: str, dimensions: Optional[Dict[str, str]] = None) -> Optional[float]:
        """Get gauge value."""
        key = self._make_key(name, dimensions)
        return self.gauges.get(key)
    
    def get_histogram_stats(
        self,
        name: str,
        dimensions: Optional[Dict[str, str]] = None
    ) -> Dict[str, float]:
        """Get histogram statistics."""
        key = self._make_key(name, dimensions)
        values = self.histograms.get(key, [])
        
        if not values:
            return {}
        
        sorted_values = sorted(values)
        count = len(sorted_values)
        
        return {
            'count': count,
            'sum': sum(sorted_values),
            'avg': sum(sorted_values) / count,
            'min': sorted_values[0],
            'max': sorted_values[-1],
            'p50': sorted_values[int(count * 0.5)],
            'p95': sorted_values[int(count * 0.95)],
            'p99': sorted_values[int(count * 0.99)]
        }
    
    def get_timer_stats(
        self,
        name: str,
        dimensions: Optional[Dict[str, str]] = None
    ) -> Dict[str, float]:
        """Get timer statistics."""
        key = self._make_key(name, dimensions)
        durations = self.timers.get(key, [])
        
        if not durations:
            return {}
        
        sorted_durations = sorted(durations)
        count = len(sorted_durations)
        
        return {
            'count': count,
            'total_ms': sum(sorted_durations),
            'avg_ms': sum(sorted_durations) / count,
            'min_ms': sorted_durations[0],
            'max_ms': sorted_durations[-1],
            'p50_ms': sorted_durations[int(count * 0.5)],
            'p95_ms': sorted_durations[int(count * 0.95)],
            'p99_ms': sorted_durations[int(count * 0.99)]
        }
    
    def aggregate_metrics(
        self,
        name: str,
        aggregation: MetricAggregation,
        window_start: datetime,
        window_end: datetime,
        dimensions: Optional[Dict[str, str]] = None
    ) -> Optional[AggregatedMetric]:
        """Aggregate metrics over time window."""
        # Filter snapshots by time window and dimensions
        filtered = [
            s for s in self.snapshots
            if s.name == name
            and window_start <= s.timestamp <= window_end
            and (not dimensions or s.dimensions == dimensions)
        ]
        
        if not filtered:
            return None
        
        values = [s.value for s in filtered]
        
        # Apply aggregation
        if aggregation == MetricAggregation.SUM:
            agg_value = sum(values)
        elif aggregation == MetricAggregation.AVG:
            agg_value = sum(values) / len(values)
        elif aggregation == MetricAggregation.MIN:
            agg_value = min(values)
        elif aggregation == MetricAggregation.MAX:
            agg_value = max(values)
        elif aggregation == MetricAggregation.COUNT:
            agg_value = len(values)
        elif aggregation == MetricAggregation.RATE:
            window_seconds = (window_end - window_start).total_seconds()
            agg_value = sum(values) / window_seconds if window_seconds > 0 else 0
        elif aggregation == MetricAggregation.PERCENTILE:
            sorted_values = sorted(values)
            agg_value = sorted_values[int(len(sorted_values) * 0.95)]
        else:
            agg_value = 0.0
        
        return AggregatedMetric(
            name=name,
            aggregation=aggregation,
            value=agg_value,
            window_start=window_start,
            window_end=window_end,
            sample_count=len(values),
            dimensions=dimensions or {}
        )
    
    def query_metrics(
        self,
        name: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        dimensions: Optional[Dict[str, str]] = None,
        limit: int = 100
    ) -> List[MetricSnapshot]:
        """Query metric snapshots."""
        filtered = self.snapshots
        
        if name:
            filtered = [s for s in filtered if s.name == name]
        
        if start_time:
            filtered = [s for s in filtered if s.timestamp >= start_time]
        
        if end_time:
            filtered = [s for s in filtered if s.timestamp <= end_time]
        
        if dimensions:
            filtered = [s for s in filtered if s.dimensions == dimensions]
        
        return filtered[:limit]
    
    def _make_key(self, name: str, dimensions: Optional[Dict[str, str]]) -> str:
        """Create storage key from name and dimensions."""
        if not dimensions:
            return name
        
        dim_str = ",".join(f"{k}={v}" for k, v in sorted(dimensions.items()))
        return f"{name}[{dim_str}]"
    
    def _record_snapshot(
        self,
        name: str,
        value: float,
        dimensions: Optional[Dict[str, str]],
        unit: str
    ):
        """Record metric snapshot."""
        snapshot = MetricSnapshot(
            name=name,
            value=value,
            timestamp=datetime.now(),
            dimensions=dimensions or {},
            unit=unit
        )
        
        self.snapshots.append(snapshot)
        
        # Maintain max size
        if len(self.snapshots) > self.max_snapshots:
            self.snapshots = self.snapshots[-self.max_snapshots:]
        
        # Update stats
        self.stats['total_metrics_recorded'] += 1
        self.stats['unique_metric_names'].add(name)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get collector statistics."""
        return {
            'total_metrics_recorded': self.stats['total_metrics_recorded'],
            'unique_metric_names': len(self.stats['unique_metric_names']),
            'counter_count': len(self.counters),
            'gauge_count': len(self.gauges),
            'histogram_count': len(self.histograms),
            'timer_count': len(self.timers),
            'snapshot_count': len(self.snapshots)
        }
