# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Metrics
# ═══════════════════════════════════════════════════════════════════════════════
# Metrics collection and aggregation.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import statistics
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Callable, ClassVar, Dict, List, Optional


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class MetricType(Enum):
    """Types of metrics."""
    COUNTER = auto()
    GAUGE = auto()
    HISTOGRAM = auto()


@dataclass
class MetricLabels:
    """Labels for a metric."""
    labels: Dict[str, str] = field(default_factory=dict)
    
    def __hash__(self):
        return hash(tuple(sorted(self.labels.items())))
    
    def __eq__(self, other):
        if isinstance(other, MetricLabels):
            return self.labels == other.labels
        return False


@dataclass
class MetricValue:
    """A metric value with timestamp."""
    value: float
    timestamp: datetime = field(default_factory=datetime.utcnow)
    labels: MetricLabels = field(default_factory=MetricLabels)


# ═══════════════════════════════════════════════════════════════════════════════
# METRIC TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class Counter:
    """
    A counter metric that only goes up.
    
    Example:
        requests = Counter("requests_total", "Total requests")
        requests.inc()
        requests.inc(5)
    """
    
    def __init__(
        self,
        name: str,
        description: str = "",
        labels: Optional[List[str]] = None,
    ):
        self.name = name
        self.description = description
        self.label_names = labels or []
        self._values: Dict[MetricLabels, float] = {}
        self._lock = threading.Lock()
    
    def inc(self, amount: float = 1, **labels) -> None:
        """Increment the counter."""
        if amount < 0:
            raise ValueError("Counter can only increase")
        
        key = MetricLabels(labels)
        with self._lock:
            self._values[key] = self._values.get(key, 0) + amount
    
    def get(self, **labels) -> float:
        """Get current value."""
        key = MetricLabels(labels)
        with self._lock:
            return self._values.get(key, 0)
    
    def collect(self) -> List[MetricValue]:
        """Collect all values."""
        with self._lock:
            return [
                MetricValue(value=v, labels=k)
                for k, v in self._values.items()
            ]


class Gauge:
    """
    A gauge metric that can go up or down.
    
    Example:
        active_connections = Gauge("active_connections", "Active connections")
        active_connections.set(10)
        active_connections.inc()
        active_connections.dec()
    """
    
    def __init__(
        self,
        name: str,
        description: str = "",
        labels: Optional[List[str]] = None,
    ):
        self.name = name
        self.description = description
        self.label_names = labels or []
        self._values: Dict[MetricLabels, float] = {}
        self._lock = threading.Lock()
    
    def set(self, value: float, **labels) -> None:
        """Set the gauge value."""
        key = MetricLabels(labels)
        with self._lock:
            self._values[key] = value
    
    def inc(self, amount: float = 1, **labels) -> None:
        """Increment the gauge."""
        key = MetricLabels(labels)
        with self._lock:
            self._values[key] = self._values.get(key, 0) + amount
    
    def dec(self, amount: float = 1, **labels) -> None:
        """Decrement the gauge."""
        key = MetricLabels(labels)
        with self._lock:
            self._values[key] = self._values.get(key, 0) - amount
    
    def get(self, **labels) -> float:
        """Get current value."""
        key = MetricLabels(labels)
        with self._lock:
            return self._values.get(key, 0)
    
    def collect(self) -> List[MetricValue]:
        """Collect all values."""
        with self._lock:
            return [
                MetricValue(value=v, labels=k)
                for k, v in self._values.items()
            ]


class Histogram:
    """
    A histogram metric for observing distributions.
    
    Example:
        latency = Histogram("request_latency", "Request latency",
                           buckets=[0.1, 0.5, 1.0, 5.0])
        latency.observe(0.25)
    """
    
    DEFAULT_BUCKETS = [0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10]
    
    def __init__(
        self,
        name: str,
        description: str = "",
        labels: Optional[List[str]] = None,
        buckets: Optional[List[float]] = None,
    ):
        self.name = name
        self.description = description
        self.label_names = labels or []
        self.buckets = sorted(buckets or self.DEFAULT_BUCKETS)
        
        self._observations: Dict[MetricLabels, List[float]] = {}
        self._bucket_counts: Dict[MetricLabels, Dict[float, int]] = {}
        self._lock = threading.Lock()
    
    def observe(self, value: float, **labels) -> None:
        """Observe a value."""
        key = MetricLabels(labels)
        
        with self._lock:
            # Store observation
            if key not in self._observations:
                self._observations[key] = []
                self._bucket_counts[key] = {b: 0 for b in self.buckets}
            
            self._observations[key].append(value)
            
            # Update bucket counts
            for bucket in self.buckets:
                if value <= bucket:
                    self._bucket_counts[key][bucket] += 1
    
    def time(self, **labels) -> 'HistogramTimer':
        """Return a timer context manager."""
        return HistogramTimer(self, labels)
    
    def get_statistics(self, **labels) -> Dict[str, float]:
        """Get statistics for observations."""
        key = MetricLabels(labels)
        
        with self._lock:
            observations = self._observations.get(key, [])
            
            if not observations:
                return {}
            
            return {
                "count": len(observations),
                "sum": sum(observations),
                "min": min(observations),
                "max": max(observations),
                "mean": statistics.mean(observations),
                "median": statistics.median(observations),
                "p95": self._percentile(observations, 95),
                "p99": self._percentile(observations, 99),
            }
    
    def _percentile(self, data: List[float], p: float) -> float:
        """Calculate percentile."""
        if not data:
            return 0
        sorted_data = sorted(data)
        k = (len(sorted_data) - 1) * (p / 100)
        f = int(k)
        c = f + 1 if f + 1 < len(sorted_data) else f
        return sorted_data[f] + (sorted_data[c] - sorted_data[f]) * (k - f)
    
    def collect(self) -> Dict[str, Any]:
        """Collect histogram data."""
        with self._lock:
            return {
                "buckets": {
                    str(k.labels): {
                        str(bucket): count
                        for bucket, count in counts.items()
                    }
                    for k, counts in self._bucket_counts.items()
                },
                "statistics": {
                    str(k.labels): self.get_statistics(**k.labels)
                    for k in self._observations.keys()
                },
            }


class HistogramTimer:
    """Context manager for timing with histogram."""
    
    def __init__(self, histogram: Histogram, labels: Dict[str, str]):
        self._histogram = histogram
        self._labels = labels
        self._start: Optional[float] = None
    
    def __enter__(self) -> 'HistogramTimer':
        self._start = time.perf_counter()
        return self
    
    def __exit__(self, *args) -> None:
        if self._start:
            duration = time.perf_counter() - self._start
            self._histogram.observe(duration, **self._labels)


# ═══════════════════════════════════════════════════════════════════════════════
# METRICS COLLECTOR
# ═══════════════════════════════════════════════════════════════════════════════

class MetricsCollector:
    """
    Central metrics collector.
    
    Features:
    - Metric registration
    - Aggregation
    - Export formats
    
    Example:
        collector = MetricsCollector()
        
        requests = collector.counter("requests_total", "Total requests")
        latency = collector.histogram("latency", "Request latency")
        
        requests.inc()
        with latency.time():
            # Process request
            pass
        
        metrics = collector.collect()
    """
    
    _instance: ClassVar[Optional['MetricsCollector']] = None
    
    def __init__(self):
        self._counters: Dict[str, Counter] = {}
        self._gauges: Dict[str, Gauge] = {}
        self._histograms: Dict[str, Histogram] = {}
        self._lock = threading.Lock()
        
        MetricsCollector._instance = self
    
    @classmethod
    def get(cls) -> 'MetricsCollector':
        """Get the global collector instance."""
        if cls._instance is None:
            cls._instance = MetricsCollector()
        return cls._instance
    
    def counter(
        self,
        name: str,
        description: str = "",
        labels: Optional[List[str]] = None,
    ) -> Counter:
        """Create or get a counter."""
        with self._lock:
            if name not in self._counters:
                self._counters[name] = Counter(name, description, labels)
            return self._counters[name]
    
    def gauge(
        self,
        name: str,
        description: str = "",
        labels: Optional[List[str]] = None,
    ) -> Gauge:
        """Create or get a gauge."""
        with self._lock:
            if name not in self._gauges:
                self._gauges[name] = Gauge(name, description, labels)
            return self._gauges[name]
    
    def histogram(
        self,
        name: str,
        description: str = "",
        labels: Optional[List[str]] = None,
        buckets: Optional[List[float]] = None,
    ) -> Histogram:
        """Create or get a histogram."""
        with self._lock:
            if name not in self._histograms:
                self._histograms[name] = Histogram(name, description, labels, buckets)
            return self._histograms[name]
    
    def collect(self) -> Dict[str, Any]:
        """Collect all metrics."""
        return {
            "counters": {
                name: [v.__dict__ for v in counter.collect()]
                for name, counter in self._counters.items()
            },
            "gauges": {
                name: [v.__dict__ for v in gauge.collect()]
                for name, gauge in self._gauges.items()
            },
            "histograms": {
                name: histogram.collect()
                for name, histogram in self._histograms.items()
            },
            "timestamp": datetime.utcnow().isoformat(),
        }
    
    def to_prometheus(self) -> str:
        """Export in Prometheus format."""
        lines = []
        
        for name, counter in self._counters.items():
            lines.append(f"# HELP {name} {counter.description}")
            lines.append(f"# TYPE {name} counter")
            for value in counter.collect():
                labels_str = self._format_labels(value.labels)
                lines.append(f"{name}{labels_str} {value.value}")
        
        for name, gauge in self._gauges.items():
            lines.append(f"# HELP {name} {gauge.description}")
            lines.append(f"# TYPE {name} gauge")
            for value in gauge.collect():
                labels_str = self._format_labels(value.labels)
                lines.append(f"{name}{labels_str} {value.value}")
        
        # Histograms are more complex...
        
        return "\n".join(lines)
    
    def _format_labels(self, labels: MetricLabels) -> str:
        """Format labels for Prometheus."""
        if not labels.labels:
            return ""
        pairs = [f'{k}="{v}"' for k, v in labels.labels.items()]
        return "{" + ",".join(pairs) + "}"
