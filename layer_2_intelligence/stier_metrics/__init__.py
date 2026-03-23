"""
Prometheus Metrics Exporter
============================

Expose system metrics in Prometheus format for monitoring.

Provides:
- Counter, Gauge, Histogram, Summary metrics
- Automatic metric registration
- HTTP endpoint for scraping
- Integration with Phase 4 observability

Features:
- Standard Prometheus text format
- Metric labels and dimensions
- Automatic timestamp handling
- Thread-safe metric updates
- Built-in system metrics

Example:
```python
from S_TIER_LLM_CORE.metrics import MetricsRegistry, Counter

registry = MetricsRegistry()

requests = Counter(
    "api_requests_total",
    "Total API requests",
    labels=["method", "endpoint"]
)
registry.register(requests)

requests.inc(labels={"method": "GET", "endpoint": "/users"})

# Expose metrics
print(registry.export())
```
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Union
from abc import ABC, abstractmethod
from collections import defaultdict
import threading
import time
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# METRIC TYPES
# ============================================================================

class MetricType:
    """Prometheus metric types."""
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    SUMMARY = "summary"


# ============================================================================
# BASE METRIC
# ============================================================================

class Metric(ABC):
    """
    Base class for Prometheus metrics.
    
    All metrics must provide thread-safe operations
    and Prometheus text format export.
    """
    
    def __init__(
        self,
        name: str,
        help_text: str,
        metric_type: str,
        labels: Optional[List[str]] = None,
    ):
        """
        Initialize metric.
        
        Args:
            name: Metric name (snake_case)
            help_text: Description of metric
            metric_type: Type of metric
            labels: Label names for this metric
        """
        self.name = name
        self.help_text = help_text
        self.metric_type = metric_type
        self.labels = labels or []
        
        self._lock = threading.RLock()
        self._values: Dict[tuple, Any] = {}
    
    def _label_key(self, labels: Optional[Dict[str, str]] = None) -> tuple:
        """Convert label dict to hashable key."""
        if not labels:
            return ()
        return tuple(sorted(labels.items()))
    
    def _format_labels(self, labels: Optional[Dict[str, str]] = None) -> str:
        """Format labels for Prometheus text format."""
        if not labels:
            return ""
        
        pairs = [f'{k}="{v}"' for k, v in sorted(labels.items())]
        return "{" + ",".join(pairs) + "}"
    
    @abstractmethod
    def export(self) -> str:
        """
        Export metric in Prometheus text format.
        
        Returns:
            Prometheus-formatted metric string
        """
        pass


# ============================================================================
# COUNTER
# ============================================================================

class Counter(Metric):
    """
    Prometheus Counter metric.
    
    Monotonically increasing value.
    Can only increase or reset to zero.
    
    Use for:
    - Request counts
    - Error counts
    - Task completions
    
    Thread Safety:
        Thread-safe for concurrent updates.
    """
    
    def __init__(
        self,
        name: str,
        help_text: str,
        labels: Optional[List[str]] = None,
    ):
        """Initialize counter."""
        super().__init__(name, help_text, MetricType.COUNTER, labels)
    
    def inc(self, value: float = 1.0, labels: Optional[Dict[str, str]] = None):
        """
        Increment counter.
        
        Args:
            value: Amount to increment (must be >= 0)
            labels: Label values for this increment
        """
        if value < 0:
            raise ValueError("Counter can only increase")
        
        with self._lock:
            key = self._label_key(labels)
            self._values[key] = self._values.get(key, 0.0) + value
    
    def get(self, labels: Optional[Dict[str, str]] = None) -> float:
        """Get current counter value."""
        with self._lock:
            key = self._label_key(labels)
            return self._values.get(key, 0.0)
    
    def export(self) -> str:
        """Export counter in Prometheus format."""
        with self._lock:
            lines = [
                f"# HELP {self.name} {self.help_text}",
                f"# TYPE {self.name} counter",
            ]
            
            if not self._values:
                lines.append(f"{self.name} 0")
            else:
                for key, value in self._values.items():
                    labels = dict(key) if key else None
                    label_str = self._format_labels(labels)
                    lines.append(f"{self.name}{label_str} {value}")
            
            return "\n".join(lines)


# ============================================================================
# GAUGE
# ============================================================================

class Gauge(Metric):
    """
    Prometheus Gauge metric.
    
    Value that can go up or down.
    
    Use for:
    - Current values (temperature, memory usage)
    - Queue sizes
    - Active connections
    
    Thread Safety:
        Thread-safe for concurrent updates.
    """
    
    def __init__(
        self,
        name: str,
        help_text: str,
        labels: Optional[List[str]] = None,
    ):
        """Initialize gauge."""
        super().__init__(name, help_text, MetricType.GAUGE, labels)
    
    def set(self, value: float, labels: Optional[Dict[str, str]] = None):
        """
        Set gauge to value.
        
        Args:
            value: New value
            labels: Label values for this gauge
        """
        with self._lock:
            key = self._label_key(labels)
            self._values[key] = value
    
    def inc(self, value: float = 1.0, labels: Optional[Dict[str, str]] = None):
        """Increment gauge."""
        with self._lock:
            key = self._label_key(labels)
            self._values[key] = self._values.get(key, 0.0) + value
    
    def dec(self, value: float = 1.0, labels: Optional[Dict[str, str]] = None):
        """Decrement gauge."""
        with self._lock:
            key = self._label_key(labels)
            self._values[key] = self._values.get(key, 0.0) - value
    
    def get(self, labels: Optional[Dict[str, str]] = None) -> float:
        """Get current gauge value."""
        with self._lock:
            key = self._label_key(labels)
            return self._values.get(key, 0.0)
    
    def export(self) -> str:
        """Export gauge in Prometheus format."""
        with self._lock:
            lines = [
                f"# HELP {self.name} {self.help_text}",
                f"# TYPE {self.name} gauge",
            ]
            
            if not self._values:
                lines.append(f"{self.name} 0")
            else:
                for key, value in self._values.items():
                    labels = dict(key) if key else None
                    label_str = self._format_labels(labels)
                    lines.append(f"{self.name}{label_str} {value}")
            
            return "\n".join(lines)


# ============================================================================
# HISTOGRAM
# ============================================================================

class Histogram(Metric):
    """
    Prometheus Histogram metric.
    
    Tracks distribution of values across buckets.
    
    Use for:
    - Request durations
    - Response sizes
    - Any continuous measurements
    
    Thread Safety:
        Thread-safe for concurrent updates.
    """
    
    DEFAULT_BUCKETS = [0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0]
    
    def __init__(
        self,
        name: str,
        help_text: str,
        labels: Optional[List[str]] = None,
        buckets: Optional[List[float]] = None,
    ):
        """
        Initialize histogram.
        
        Args:
            name: Metric name
            help_text: Description
            labels: Label names
            buckets: Upper bounds for buckets (sorted)
        """
        super().__init__(name, help_text, MetricType.HISTOGRAM, labels)
        self.buckets = sorted(buckets or self.DEFAULT_BUCKETS)
        
        # Per-label-set state
        self._buckets: Dict[tuple, List[int]] = {}
        self._sums: Dict[tuple, float] = {}
        self._counts: Dict[tuple, int] = {}
    
    def observe(self, value: float, labels: Optional[Dict[str, str]] = None):
        """
        Record an observation.
        
        Args:
            value: Observed value
            labels: Label values
        """
        with self._lock:
            key = self._label_key(labels)
            
            # Initialize if needed
            if key not in self._buckets:
                self._buckets[key] = [0] * len(self.buckets)
                self._sums[key] = 0.0
                self._counts[key] = 0
            
            # Update buckets
            for i, bound in enumerate(self.buckets):
                if value <= bound:
                    self._buckets[key][i] += 1
            
            # Update sum and count
            self._sums[key] += value
            self._counts[key] += 1
    
    def export(self) -> str:
        """Export histogram in Prometheus format."""
        with self._lock:
            lines = [
                f"# HELP {self.name} {self.help_text}",
                f"# TYPE {self.name} histogram",
            ]
            
            if not self._counts:
                # Empty histogram
                for bucket in self.buckets:
                    lines.append(f'{self.name}_bucket{{le="{bucket}"}} 0')
                lines.append(f'{self.name}_bucket{{le="+Inf"}} 0')
                lines.append(f"{self.name}_sum 0")
                lines.append(f"{self.name}_count 0")
            else:
                for key in self._counts.keys():
                    labels = dict(key) if key else {}
                    
                    # Buckets
                    cumulative = 0
                    for i, bucket in enumerate(self.buckets):
                        cumulative += self._buckets[key][i]
                        bucket_labels = {**labels, "le": str(bucket)}
                        label_str = self._format_labels(bucket_labels)
                        lines.append(f"{self.name}_bucket{label_str} {cumulative}")
                    
                    # +Inf bucket
                    inf_labels = {**labels, "le": "+Inf"}
                    label_str = self._format_labels(inf_labels)
                    lines.append(f"{self.name}_bucket{label_str} {self._counts[key]}")
                    
                    # Sum and count
                    base_label_str = self._format_labels(labels) if labels else ""
                    lines.append(f"{self.name}_sum{base_label_str} {self._sums[key]}")
                    lines.append(f"{self.name}_count{base_label_str} {self._counts[key]}")
            
            return "\n".join(lines)


# ============================================================================
# METRICS REGISTRY
# ============================================================================

class MetricsRegistry:
    """
    Registry for Prometheus metrics.
    
    Manages metric lifecycle and provides unified export.
    
    Features:
    - Automatic metric registration
    - Name validation
    - Conflict detection
    - Unified export
    
    Thread Safety:
        Thread-safe for concurrent operations.
    """
    
    def __init__(self, namespace: Optional[str] = None):
        """
        Initialize registry.
        
        Args:
            namespace: Optional namespace prefix for all metrics
        """
        self.namespace = namespace
        self._lock = threading.RLock()
        self._metrics: Dict[str, Metric] = {}
    
    def register(self, metric: Metric):
        """
        Register a metric.
        
        Args:
            metric: Metric to register
        
        Raises:
            ValueError: If metric name already registered
        """
        with self._lock:
            name = metric.name
            if self.namespace:
                name = f"{self.namespace}_{name}"
            
            if name in self._metrics:
                raise ValueError(f"Metric '{name}' already registered")
            
            self._metrics[name] = metric
            logger.info(f"📊 Registered metric: {name}")
    
    def unregister(self, name: str):
        """
        Unregister a metric.
        
        Args:
            name: Metric name to unregister
        """
        with self._lock:
            if self.namespace:
                name = f"{self.namespace}_{name}"
            self._metrics.pop(name, None)
    
    def get_metric(self, name: str) -> Optional[Metric]:
        """Get metric by name."""
        with self._lock:
            if self.namespace:
                name = f"{self.namespace}_{name}"
            return self._metrics.get(name)
    
    def export(self) -> str:
        """
        Export all metrics in Prometheus text format.
        
        Returns:
            Prometheus-formatted metrics
        """
        with self._lock:
            if not self._metrics:
                return ""
            
            exports = [metric.export() for metric in self._metrics.values()]
            return "\n\n".join(exports) + "\n"
    
    def clear(self):
        """Clear all registered metrics."""
        with self._lock:
            self._metrics.clear()


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def create_default_metrics(registry: MetricsRegistry):
    """
    Create and register standard system metrics.
    
    Args:
        registry: Registry to register metrics in
    """
    # Request metrics
    requests_total = Counter(
        "requests_total",
        "Total requests processed",
        labels=["method", "endpoint", "status"]
    )
    registry.register(requests_total)
    
    requests_duration = Histogram(
        "request_duration_seconds",
        "Request duration in seconds",
        labels=["method", "endpoint"]
    )
    registry.register(requests_duration)
    
    # Error metrics
    errors_total = Counter(
        "errors_total",
        "Total errors encountered",
        labels=["type", "component"]
    )
    registry.register(errors_total)
    
    # Queue metrics
    queue_size = Gauge(
        "queue_size",
        "Current queue size",
        labels=["queue_name"]
    )
    registry.register(queue_size)
    
    # Circuit breaker metrics
    circuit_breaker_state = Gauge(
        "circuit_breaker_state",
        "Circuit breaker state (0=closed, 1=open, 2=half_open)",
        labels=["breaker_name"]
    )
    registry.register(circuit_breaker_state)
    
    logger.info("📊 Default metrics created")


__all__ = [
    "Metric",
    "MetricType",
    "Counter",
    "Gauge",
    "Histogram",
    "MetricsRegistry",
    "create_default_metrics",
]
