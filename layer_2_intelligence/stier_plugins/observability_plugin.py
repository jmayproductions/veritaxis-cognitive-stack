"""
Observability Plugin Base Class

Base class for observability plugins (e.g., Prometheus, DataDog, custom monitoring).
"""

from typing import Any, Dict, List, Optional
from abc import abstractmethod
import logging
import time

from .base import Plugin
from .types import PluginType, ObservabilityPluginProtocol

logger = logging.getLogger(__name__)


class ObservabilityPlugin(Plugin, ObservabilityPluginProtocol):
    """Base class for observability plugins.
    
    Observability plugins provide:
    - Metrics collection (counters, gauges, histograms)
    - Structured logging
    - Distributed tracing
    - Performance monitoring
    
    Subclasses must implement:
    - record_metric(): Record a metric value
    - log(): Log a message
    - start_trace(): Start a trace span
    - end_trace(): End a trace span
    """
    
    def __init__(self, manifest: Optional[Any] = None, config: Optional[Dict[str, Any]] = None):
        """Initialize observability plugin.
        
        Args:
            manifest: Plugin manifest (can be None for testing)
            config: Plugin configuration dict
        """
        if manifest is None:
            from .base import PluginManifest, PluginType as PT
            manifest = PluginManifest(
                name="test-observability",
                version="1.0.0",
                author="test",
                description="Test observability plugin",
                type=PT.OBSERVABILITY,
                entry_point="test:TestObservability"
            )
        config = config or {}
        super().__init__(manifest, config)
        self._plugin_type = PluginType.OBSERVABILITY
        
        # Observability-specific config
        self.service_name: str = "s-tier-llm"
        self.environment: str = "production"
        self.sample_rate: float = 1.0
        self.enable_metrics: bool = True
        self.enable_logging: bool = True
        self.enable_tracing: bool = True
        
        # Active traces
        self._active_traces: Dict[str, Dict[str, Any]] = {}
        
    def validate_config(self) -> None:
        """Validate observability configuration.
        
        Raises:
            PluginConfigError: If configuration is invalid
        """
        super().validate_config()
        
        # Extract observability config
        obs_config = self.config.get('observability', {})
        
        # Service name
        self.service_name = obs_config.get('service_name', 's-tier-llm')
        
        # Environment
        self.environment = obs_config.get('environment', 'production')
        
        # Sample rate
        sample_rate = obs_config.get('sample_rate', 1.0)
        if not isinstance(sample_rate, (int, float)) or not 0 <= sample_rate <= 1:
            raise ValueError(f"sample_rate must be in [0, 1], got: {sample_rate}")
        self.sample_rate = float(sample_rate)
        
        # Feature flags
        self.enable_metrics = obs_config.get('enable_metrics', True)
        self.enable_logging = obs_config.get('enable_logging', True)
        self.enable_tracing = obs_config.get('enable_tracing', True)
        
        logger.debug(
            f"Observability config validated: service={self.service_name}, "
            f"env={self.environment}, sample_rate={self.sample_rate}, "
            f"metrics={self.enable_metrics}, logging={self.enable_logging}, "
            f"tracing={self.enable_tracing}"
        )
    
    @abstractmethod
    def record_metric(
        self,
        name: str,
        value: float,
        tags: Optional[Dict[str, str]] = None,
        metric_type: str = "gauge"
    ) -> None:
        """Record a metric.
        
        Args:
            name: Metric name
            value: Metric value
            tags: Optional tags/labels
            metric_type: Type of metric (gauge, counter, histogram, timer)
            
        Raises:
            PluginError: If metric recording fails
        """
        pass
    
    @abstractmethod
    def log(
        self,
        level: str,
        message: str,
        extra: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log a message.
        
        Args:
            level: Log level (debug, info, warning, error, critical)
            message: Log message
            extra: Optional extra fields
            
        Raises:
            PluginError: If logging fails
        """
        pass
    
    @abstractmethod
    def start_trace(
        self,
        trace_id: str,
        operation: str,
        tags: Optional[Dict[str, str]] = None
    ) -> None:
        """Start a trace span.
        
        Args:
            trace_id: Unique trace identifier
            operation: Operation name
            tags: Optional tags for the span
            
        Raises:
            PluginError: If trace start fails
        """
        pass
    
    @abstractmethod
    def end_trace(
        self,
        trace_id: str,
        status: str = "success",
        error: Optional[str] = None
    ) -> None:
        """End a trace span.
        
        Args:
            trace_id: Trace identifier
            status: Trace status (success, error)
            error: Optional error message
            
        Raises:
            PluginError: If trace end fails
        """
        pass
    
    def increment_counter(
        self,
        name: str,
        value: float = 1.0,
        tags: Optional[Dict[str, str]] = None
    ) -> None:
        """Increment a counter metric.
        
        Optional convenience method.
        
        Args:
            name: Counter name
            value: Increment value
            tags: Optional tags
        """
        if self.enable_metrics:
            self.record_metric(name, value, tags, metric_type="counter")
    
    def record_duration(
        self,
        name: str,
        duration_seconds: float,
        tags: Optional[Dict[str, str]] = None
    ) -> None:
        """Record a duration metric.
        
        Optional convenience method.
        
        Args:
            name: Duration metric name
            duration_seconds: Duration in seconds
            tags: Optional tags
        """
        if self.enable_metrics:
            self.record_metric(name, duration_seconds, tags, metric_type="histogram")
    
    def log_info(self, message: str, **kwargs: Any) -> None:
        """Log info message.
        
        Convenience method.
        
        Args:
            message: Log message
            **kwargs: Extra fields
        """
        if self.enable_logging:
            self.log("info", message, kwargs)
    
    def log_error(self, message: str, error: Optional[Exception] = None, **kwargs: Any) -> None:
        """Log error message.
        
        Convenience method.
        
        Args:
            message: Log message
            error: Optional exception
            **kwargs: Extra fields
        """
        if self.enable_logging:
            extra = kwargs
            if error:
                extra["error_type"] = error.__class__.__name__
                extra["error_message"] = str(error)
            self.log("error", message, extra)
    
    def trace_operation(
        self,
        operation: str,
        tags: Optional[Dict[str, str]] = None
    ):
        """Context manager for tracing an operation.
        
        Usage:
            with plugin.trace_operation("generate_text"):
                result = provider.generate(prompt)
        
        Args:
            operation: Operation name
            tags: Optional tags
            
        Returns:
            Context manager
        """
        return TraceContext(self, operation, tags)
    
    def get_trace_info(self, trace_id: str) -> Optional[Dict[str, Any]]:
        """Get information about an active trace.
        
        Optional method.
        
        Args:
            trace_id: Trace identifier
            
        Returns:
            Trace info dict or None
        """
        return self._active_traces.get(trace_id)
    
    def list_active_traces(self) -> List[str]:
        """List active trace IDs.
        
        Optional method.
        
        Returns:
            List of active trace IDs
        """
        return list(self._active_traces.keys())


class TraceContext:
    """Context manager for tracing operations."""
    
    def __init__(
        self,
        plugin: ObservabilityPlugin,
        operation: str,
        tags: Optional[Dict[str, str]] = None
    ):
        """Initialize trace context.
        
        Args:
            plugin: Observability plugin
            operation: Operation name
            tags: Optional tags
        """
        self.plugin = plugin
        self.operation = operation
        self.tags = tags or {}
        self.trace_id = f"{operation}_{int(time.time() * 1000000)}"
        self.start_time: Optional[float] = None
    
    def __enter__(self):
        """Enter context - start trace."""
        self.start_time = time.time()
        if self.plugin.enable_tracing:
            self.plugin.start_trace(self.trace_id, self.operation, self.tags)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context - end trace."""
        if self.start_time:
            duration = time.time() - self.start_time
            self.plugin.record_duration(
                f"{self.operation}.duration",
                duration,
                self.tags
            )
        
        if self.plugin.enable_tracing:
            status = "error" if exc_type else "success"
            error = str(exc_val) if exc_val else None
            self.plugin.end_trace(self.trace_id, status, error)
        
        return False  # Don't suppress exceptions
