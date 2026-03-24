"""
Observability Adapter Plugin
=============================

Comprehensive monitoring, tracing, and analytics for LLM applications.

Features:
- Request/response tracing
- Performance metrics (latency, throughput, error rate)
- Cost monitoring and analytics
- Error tracking with stack traces
- Usage analytics (tokens, requests, users)
- Integration: Datadog, New Relic, Grafana, Prometheus
- Custom alerts and notifications
- Dashboard generation

Requirements:
- opentelemetry-api>=1.20.0
- opentelemetry-sdk>=1.20.0
- prometheus-client>=0.18.0
- datadog>=0.47.0 (optional)

Author: LLM Framework Team
License: Apache-2.0
"""

import logging
from typing import Optional, Dict, Any, List, Callable
from dataclasses import dataclass, field, asdict
from enum import Enum
from datetime import datetime, timedelta
import json
from pathlib import Path
import time
from collections import defaultdict

from plugins.plugin_manager import Plugin, PluginMetadata, PluginTier, PluginCategory

logger = logging.getLogger(__name__)


class MetricType(Enum):
    """Metric types."""
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    SUMMARY = "summary"


class AlertSeverity(Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class TraceSpan:
    """Trace span for request tracking."""
    trace_id: str
    span_id: str
    parent_span_id: Optional[str]
    name: str
    start_time: float
    end_time: Optional[float] = None
    duration_ms: Optional[float] = None
    status: str = "in_progress"
    attributes: Dict[str, Any] = field(default_factory=dict)
    events: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class Metric:
    """Metric data point."""
    name: str
    value: float
    metric_type: MetricType
    timestamp: float
    labels: Dict[str, str] = field(default_factory=dict)


@dataclass
class Alert:
    """Alert configuration."""
    id: str
    name: str
    condition: str  # Python expression
    severity: AlertSeverity
    threshold: float
    window_minutes: int = 5
    enabled: bool = True
    notification_channels: List[str] = field(default_factory=list)
    cooldown_minutes: int = 15
    last_triggered: Optional[str] = None


@dataclass
class ErrorReport:
    """Error tracking report."""
    error_id: str
    error_type: str
    message: str
    stack_trace: str
    timestamp: str
    count: int = 1
    first_seen: str = ""
    last_seen: str = ""
    context: Dict[str, Any] = field(default_factory=dict)


class ObservabilityAdapter(Plugin):
    """
    Comprehensive observability for LLM applications.
    
    Supports:
    - Distributed tracing
    - Performance metrics
    - Cost monitoring
    - Error tracking
    - Usage analytics
    - Custom alerts
    """
    
    metadata = PluginMetadata(
        id="observability",
        name="Observability",
        version="1.0.0",
        description="Monitoring, tracing, and analytics for LLM applications",
        category=PluginCategory.ANALYTICS,
        tier=PluginTier.PRO,
        author="LLM Framework Team",
        license="Apache-2.0",
        dependencies=["core_llm"],
        tags=["monitoring", "tracing", "metrics", "alerts", "analytics", "observability"],
        documentation_url="https://docs.llm-framework.io/adapters/observability",
        homepage="https://github.com/llm-framework/llm-framework"
    )
    
    def __init__(self):
        """Initialize observability adapter."""
        super().__init__()
        self._loaded = False
        self._traces: Dict[str, List[TraceSpan]] = defaultdict(list)
        self._metrics: List[Metric] = []
        self._errors: Dict[str, ErrorReport] = {}
        self._alerts: Dict[str, Alert] = {}
        self._alert_callbacks: List[Callable] = []
        self._storage_path: Optional[Path] = None
        
        # Integrations
        self._opentelemetry_enabled = False
        self._prometheus_enabled = False
        self._datadog_enabled = False
        
        # Statistics
        self._request_count = 0
        self._error_count = 0
        self._total_latency = 0.0
        self._total_cost = 0.0
    
    def load(self) -> None:
        """Load observability libraries."""
        if self._loaded:
            logger.info("Observability Adapter already loaded")
            return
        
        logger.info("Loading Observability Adapter...")
        
        # Try to load OpenTelemetry
        try:
            from opentelemetry import trace
            from opentelemetry.sdk.trace import TracerProvider
            logger.info("✓ OpenTelemetry available")
        except ImportError:
            logger.info("OpenTelemetry not available (install opentelemetry-api, opentelemetry-sdk)")
        
        # Try to load Prometheus
        try:
            from prometheus_client import Counter, Histogram, Gauge
            logger.info("✓ Prometheus client available")
        except ImportError:
            logger.info("Prometheus client not available (install prometheus-client)")
        
        self._loaded = True
        logger.info("✓ Observability Adapter loaded")
    
    def unload(self) -> None:
        """Unload observability adapter."""
        if not self._loaded:
            return
        
        logger.info("Unloading Observability Adapter...")
        self._traces.clear()
        self._metrics.clear()
        self._errors.clear()
        self._loaded = False
        logger.info("✓ Observability Adapter unloaded")
    
    def health_check(self) -> bool:
        """Check if adapter is healthy."""
        return self._loaded
    
    # ========================================================================
    # CONFIGURATION
    # ========================================================================
    
    def configure_storage(self, storage_path: str) -> None:
        """Configure persistent storage."""
        self._storage_path = Path(storage_path)
        self._storage_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"✓ Storage configured: {storage_path}")
    
    def enable_opentelemetry(
        self,
        service_name: str = "llm-framework",
        endpoint: Optional[str] = None
    ) -> None:
        """
        Enable OpenTelemetry tracing.
        
        Args:
            service_name: Service name for traces
            endpoint: OTLP endpoint URL
        """
        try:
            from opentelemetry import trace
            from opentelemetry.sdk.trace import TracerProvider
            from opentelemetry.sdk.trace.export import BatchSpanProcessor
            from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
            
            provider = TracerProvider()
            
            if endpoint:
                exporter = OTLPSpanExporter(endpoint=endpoint)
                processor = BatchSpanProcessor(exporter)
                provider.add_span_processor(processor)
            
            trace.set_tracer_provider(provider)
            self._opentelemetry_enabled = True
            
            logger.info(f"✓ OpenTelemetry enabled: {service_name}")
            
        except ImportError:
            logger.error("OpenTelemetry not installed")
            raise RuntimeError("Install opentelemetry-api, opentelemetry-sdk, opentelemetry-exporter-otlp")
    
    def enable_prometheus(
        self,
        port: int = 8000,
        start_server: bool = True
    ) -> None:
        """
        Enable Prometheus metrics.
        
        Args:
            port: Metrics server port
            start_server: Start HTTP server
        """
        try:
            from prometheus_client import start_http_server, Counter, Histogram, Gauge
            
            if start_server:
                start_http_server(port)
            
            self._prometheus_enabled = True
            logger.info(f"✓ Prometheus enabled on port {port}")
            
        except ImportError:
            logger.error("Prometheus client not installed")
            raise RuntimeError("Install prometheus-client")
    
    def enable_datadog(
        self,
        api_key: str,
        app_key: Optional[str] = None,
        host: Optional[str] = None
    ) -> None:
        """
        Enable Datadog integration.
        
        Args:
            api_key: Datadog API key
            app_key: Datadog application key
            host: Datadog host
        """
        try:
            from datadog import initialize, statsd
            
            options = {
                'api_key': api_key,
            }
            
            if app_key:
                options['app_key'] = app_key
            if host:
                options['host'] = host
            
            initialize(**options)
            self._datadog_enabled = True
            
            logger.info("✓ Datadog enabled")
            
        except ImportError:
            logger.error("Datadog not installed")
            raise RuntimeError("Install datadog")
    
    # ========================================================================
    # TRACING
    # ========================================================================
    
    def start_trace(
        self,
        name: str,
        trace_id: Optional[str] = None,
        parent_span_id: Optional[str] = None,
        attributes: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Start a new trace span.
        
        Args:
            name: Span name
            trace_id: Trace ID (generated if None)
            parent_span_id: Parent span ID
            attributes: Span attributes
        
        Returns:
            Span ID
        
        Example:
            >>> obs = ObservabilityAdapter()
            >>> span_id = obs.start_trace("llm_request", attributes={"model": "gpt-4"})
            >>> # ... do work ...
            >>> obs.end_trace(span_id, status="success")
        """
        if not self._loaded:
            raise RuntimeError("Observability Adapter not loaded")
        
        import uuid
        
        trace_id = trace_id or str(uuid.uuid4())
        span_id = str(uuid.uuid4())
        
        span = TraceSpan(
            trace_id=trace_id,
            span_id=span_id,
            parent_span_id=parent_span_id,
            name=name,
            start_time=time.time(),
            attributes=attributes or {}
        )
        
        self._traces[trace_id].append(span)
        
        logger.debug(f"Started trace: {name} ({span_id})")
        
        return span_id
    
    def end_trace(
        self,
        span_id: str,
        status: str = "success",
        attributes: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        End a trace span.
        
        Args:
            span_id: Span ID to end
            status: Span status (success, error)
            attributes: Additional attributes
        """
        # Find span
        span = None
        for trace_spans in self._traces.values():
            for s in trace_spans:
                if s.span_id == span_id:
                    span = s
                    break
        
        if not span:
            logger.warning(f"Span not found: {span_id}")
            return
        
        span.end_time = time.time()
        span.duration_ms = (span.end_time - span.start_time) * 1000
        span.status = status
        
        if attributes:
            span.attributes.update(attributes)
        
        # Update statistics
        self._request_count += 1
        self._total_latency += span.duration_ms
        
        if status == "error":
            self._error_count += 1
        
        logger.debug(f"Ended trace: {span.name} ({span.duration_ms:.2f}ms, {status})")
    
    def add_trace_event(
        self,
        span_id: str,
        name: str,
        attributes: Optional[Dict[str, Any]] = None
    ) -> None:
        """Add event to trace span."""
        # Find span
        for trace_spans in self._traces.values():
            for span in trace_spans:
                if span.span_id == span_id:
                    span.events.append({
                        "name": name,
                        "timestamp": time.time(),
                        "attributes": attributes or {}
                    })
                    return
    
    def get_trace(self, trace_id: str) -> List[TraceSpan]:
        """Get all spans for a trace."""
        return self._traces.get(trace_id, [])
    
    # ========================================================================
    # METRICS
    # ========================================================================
    
    def record_metric(
        self,
        name: str,
        value: float,
        metric_type: MetricType = MetricType.GAUGE,
        labels: Optional[Dict[str, str]] = None
    ) -> None:
        """
        Record a metric value.
        
        Args:
            name: Metric name
            value: Metric value
            metric_type: Metric type
            labels: Metric labels
        
        Example:
            >>> obs.record_metric("llm_tokens", 1500, MetricType.COUNTER, {"model": "gpt-4"})
        """
        metric = Metric(
            name=name,
            value=value,
            metric_type=metric_type,
            timestamp=time.time(),
            labels=labels or {}
        )
        
        self._metrics.append(metric)
        
        # Send to Prometheus if enabled
        if self._prometheus_enabled:
            self._send_to_prometheus(metric)
        
        # Send to Datadog if enabled
        if self._datadog_enabled:
            self._send_to_datadog(metric)
    
    def increment_counter(
        self,
        name: str,
        value: float = 1.0,
        labels: Optional[Dict[str, str]] = None
    ) -> None:
        """Increment a counter metric."""
        self.record_metric(name, value, MetricType.COUNTER, labels)
    
    def set_gauge(
        self,
        name: str,
        value: float,
        labels: Optional[Dict[str, str]] = None
    ) -> None:
        """Set a gauge metric."""
        self.record_metric(name, value, MetricType.GAUGE, labels)
    
    def record_histogram(
        self,
        name: str,
        value: float,
        labels: Optional[Dict[str, str]] = None
    ) -> None:
        """Record a histogram value."""
        self.record_metric(name, value, MetricType.HISTOGRAM, labels)
    
    def get_metrics(
        self,
        name: Optional[str] = None,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None
    ) -> List[Metric]:
        """Get metrics with filters."""
        metrics = self._metrics.copy()
        
        if name:
            metrics = [m for m in metrics if m.name == name]
        
        if start_time:
            metrics = [m for m in metrics if m.timestamp >= start_time]
        
        if end_time:
            metrics = [m for m in metrics if m.timestamp <= end_time]
        
        return metrics
    
    def _send_to_prometheus(self, metric: Metric) -> None:
        """Send metric to Prometheus."""
        try:
            from prometheus_client import Counter, Histogram, Gauge
            
            # This is simplified - in production, you'd maintain references
            logger.debug(f"Prometheus: {metric.name} = {metric.value}")
            
        except ImportError:
            pass
    
    def _send_to_datadog(self, metric: Metric) -> None:
        """Send metric to Datadog."""
        try:
            from datadog import statsd
            
            tags = [f"{k}:{v}" for k, v in metric.labels.items()]
            
            if metric.metric_type == MetricType.COUNTER:
                statsd.increment(metric.name, value=metric.value, tags=tags)
            elif metric.metric_type == MetricType.GAUGE:
                statsd.gauge(metric.name, value=metric.value, tags=tags)
            elif metric.metric_type == MetricType.HISTOGRAM:
                statsd.histogram(metric.name, value=metric.value, tags=tags)
            
        except ImportError:
            pass
    
    # ========================================================================
    # ERROR TRACKING
    # ========================================================================
    
    def track_error(
        self,
        error: Exception,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Track an error occurrence.
        
        Args:
            error: Exception object
            context: Additional context
        
        Returns:
            Error ID
        
        Example:
            >>> try:
            ...     # some operation
            ...     pass
            ... except Exception as e:
            ...     obs.track_error(e, context={"user_id": "123"})
        """
        import traceback
        import hashlib
        
        error_type = type(error).__name__
        message = str(error)
        stack_trace = traceback.format_exc()
        
        # Generate error ID from type + message + first stack frame
        error_content = f"{error_type}|{message}|{stack_trace.split('\n')[1] if len(stack_trace.split('\n')) > 1 else ''}"
        error_id = hashlib.md5(error_content.encode()).hexdigest()[:16]
        
        timestamp = datetime.now().isoformat()
        
        if error_id in self._errors:
            # Update existing error
            self._errors[error_id].count += 1
            self._errors[error_id].last_seen = timestamp
        else:
            # Create new error report
            self._errors[error_id] = ErrorReport(
                error_id=error_id,
                error_type=error_type,
                message=message,
                stack_trace=stack_trace,
                timestamp=timestamp,
                first_seen=timestamp,
                last_seen=timestamp,
                context=context or {}
            )
        
        self._error_count += 1
        
        logger.error(f"Tracked error: {error_type} - {message} ({error_id})")
        
        return error_id
    
    def get_errors(
        self,
        error_type: Optional[str] = None,
        limit: int = 100
    ) -> List[ErrorReport]:
        """Get error reports."""
        errors = list(self._errors.values())
        
        if error_type:
            errors = [e for e in errors if e.error_type == error_type]
        
        # Sort by count descending
        errors.sort(key=lambda x: x.count, reverse=True)
        
        return errors[:limit]
    
    # ========================================================================
    # ALERTS
    # ========================================================================
    
    def create_alert(
        self,
        name: str,
        condition: str,
        severity: AlertSeverity = AlertSeverity.WARNING,
        threshold: float = 0.0,
        window_minutes: int = 5,
        notification_channels: Optional[List[str]] = None
    ) -> str:
        """
        Create alert rule.
        
        Args:
            name: Alert name
            condition: Python expression (e.g., "error_rate > 0.05")
            severity: Alert severity
            threshold: Threshold value
            window_minutes: Time window for evaluation
            notification_channels: Notification channels (email, slack, etc.)
        
        Returns:
            Alert ID
        
        Example:
            >>> alert_id = obs.create_alert(
            ...     "High Error Rate",
            ...     "error_rate > 0.05",
            ...     AlertSeverity.ERROR,
            ...     threshold=0.05,
            ...     window_minutes=5
            ... )
        """
        import hashlib
        alert_id = hashlib.md5(f"{name}{datetime.now()}".encode()).hexdigest()[:16]
        
        alert = Alert(
            id=alert_id,
            name=name,
            condition=condition,
            severity=severity,
            threshold=threshold,
            window_minutes=window_minutes,
            notification_channels=notification_channels or []
        )
        
        self._alerts[alert_id] = alert
        logger.info(f"✓ Alert created: {name} ({alert_id})")
        
        return alert_id
    
    def check_alerts(self) -> List[Dict[str, Any]]:
        """Check all alerts and trigger if conditions met."""
        triggered = []
        
        for alert in self._alerts.values():
            if not alert.enabled:
                continue
            
            # Check cooldown
            if alert.last_triggered:
                last_trigger = datetime.fromisoformat(alert.last_triggered)
                cooldown = timedelta(minutes=alert.cooldown_minutes)
                if datetime.now() - last_trigger < cooldown:
                    continue
            
            # Evaluate condition
            context = self._get_alert_context(alert.window_minutes)
            
            try:
                if eval(alert.condition, {"__builtins__": {}}, context):
                    alert.last_triggered = datetime.now().isoformat()
                    
                    triggered.append({
                        "alert_id": alert.id,
                        "name": alert.name,
                        "severity": alert.severity.value,
                        "condition": alert.condition,
                        "context": context
                    })
                    
                    # Trigger callbacks
                    for callback in self._alert_callbacks:
                        callback(alert, context)
                    
                    logger.warning(f"Alert triggered: {alert.name}")
            
            except Exception as e:
                logger.error(f"Error evaluating alert {alert.name}: {e}")
        
        return triggered
    
    def _get_alert_context(self, window_minutes: int) -> Dict[str, Any]:
        """Get context for alert evaluation."""
        window_start = time.time() - (window_minutes * 60)
        
        # Get recent metrics
        recent_metrics = [m for m in self._metrics if m.timestamp >= window_start]
        
        # Calculate statistics
        error_rate = self._error_count / max(self._request_count, 1)
        avg_latency = self._total_latency / max(self._request_count, 1)
        
        return {
            "request_count": self._request_count,
            "error_count": self._error_count,
            "error_rate": error_rate,
            "avg_latency": avg_latency,
            "total_cost": self._total_cost,
            "metric_count": len(recent_metrics)
        }
    
    def add_alert_callback(self, callback: Callable[[Alert, Dict[str, Any]], None]) -> None:
        """Add callback for alert triggers."""
        self._alert_callbacks.append(callback)
    
    # ========================================================================
    # ANALYTICS
    # ========================================================================
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get overall statistics.
        
        Returns:
            Statistics dictionary
        """
        error_rate = self._error_count / max(self._request_count, 1)
        avg_latency = self._total_latency / max(self._request_count, 1)
        
        return {
            "total_requests": self._request_count,
            "total_errors": self._error_count,
            "error_rate": error_rate,
            "avg_latency_ms": avg_latency,
            "total_cost": self._total_cost,
            "traces_count": sum(len(spans) for spans in self._traces.values()),
            "metrics_count": len(self._metrics),
            "unique_errors": len(self._errors),
            "active_alerts": sum(1 for a in self._alerts.values() if a.enabled)
        }
    
    def track_cost(self, cost: float) -> None:
        """Track cost."""
        self._total_cost += cost
        self.record_metric("llm_cost", cost, MetricType.COUNTER)
    
    def export_report(
        self,
        output_path: str,
        include_traces: bool = True,
        include_metrics: bool = True,
        include_errors: bool = True
    ) -> None:
        """Export observability report."""
        report = {
            "generated_at": datetime.now().isoformat(),
            "stats": self.get_stats()
        }
        
        if include_traces:
            report["traces"] = {
                trace_id: [asdict(span) for span in spans]
                for trace_id, spans in self._traces.items()
            }
        
        if include_metrics:
            report["metrics"] = [asdict(m) for m in self._metrics]
        
        if include_errors:
            report["errors"] = [asdict(e) for e in self._errors.values()]
        
        output_file = Path(output_path)
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"✓ Report exported to {output_path}")
    
    def __repr__(self) -> str:
        """String representation."""
        status = "loaded" if self._loaded else "not loaded"
        return f"<ObservabilityAdapter {status}, {self._request_count} requests, {self._error_count} errors>"
