"""
OpenTelemetry Tracing - Decision-Level Visibility

Provides distributed tracing for:
- Per-request degradation decisions
- Strategy execution paths
- Signal collection timing
- Multi-tenant policy enforcement

This lets you see:
- Why a strategy was chosen
- What signals triggered it
- Where latency entered the system
- Tenant-specific decision paths
"""

import uuid
import time
from typing import Optional, Any
from contextlib import contextmanager

# OpenTelemetry is optional
try:
    from opentelemetry import trace
    from opentelemetry.trace import Status, StatusCode, Span
    _HAS_OTEL = True
except ImportError:
    _HAS_OTEL = False
    trace = None
    Status = None
    StatusCode = None
    Span = None


# Thread-local correlation ID storage
import threading
_correlation_ids = threading.local()


def get_correlation_id() -> str:
    """
    Get or create correlation ID for current request.
    
    Returns:
        Correlation ID string (UUID)
    """
    if not hasattr(_correlation_ids, 'value') or not _correlation_ids.value:
        _correlation_ids.value = str(uuid.uuid4())
    return _correlation_ids.value


def set_correlation_id(correlation_id: str):
    """
    Set correlation ID for current request.
    
    Args:
        correlation_id: Correlation ID to set
    """
    _correlation_ids.value = correlation_id


def clear_correlation_id():
    """Clear correlation ID for current request"""
    _correlation_ids.value = None


class NoOpSpan:
    """No-op span when OpenTelemetry not installed"""
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        pass
    
    def set_attribute(self, key: str, value: Any):
        pass
    
    def set_status(self, status):
        pass
    
    def record_exception(self, exception: Exception):
        pass
    
    def end(self):
        pass


class GDESpan:
    """
    Wrapper for OpenTelemetry spans with simplified API.
    
    Example:
        with GDESpan("gde.evaluate") as span:
            span.set("latency_ms", 150)
            span.set("strategy", "cache_stale")
            result = do_work()
            span.ok()
    """
    
    def __init__(self, name: str, correlation_id: Optional[str] = None):
        """
        Create a new span.
        
        Args:
            name: Span name
            correlation_id: Optional correlation ID
        """
        self.name = name
        self.correlation_id = correlation_id or get_correlation_id()
        
        if _HAS_OTEL and trace:
            tracer = trace.get_tracer("gde")
            self.span = tracer.start_span(name)
            self.span.set_attribute("correlation_id", self.correlation_id)
        else:
            self.span = NoOpSpan()
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        if exc_val:
            self.error(exc_val)
        else:
            self.ok()
        self.end()
        return False
    
    def set(self, key: str, value: Any):
        """
        Set span attribute.
        
        Args:
            key: Attribute name
            value: Attribute value
        """
        self.span.set_attribute(key, value)
    
    def ok(self):
        """Mark span as successful"""
        if _HAS_OTEL and StatusCode:
            self.span.set_status(Status(StatusCode.OK))
    
    def error(self, err: Exception):
        """
        Mark span as error.
        
        Args:
            err: Exception that occurred
        """
        self.span.record_exception(err)
        if _HAS_OTEL and StatusCode:
            self.span.set_status(Status(StatusCode.ERROR))
    
    def end(self):
        """End the span"""
        self.span.end()


@contextmanager
def trace_evaluation(
    latency_ms: float,
    cost_usd: float,
    correlation_id: Optional[str] = None
):
    """
    Trace a degradation evaluation.
    
    Args:
        latency_ms: Request latency
        cost_usd: Request cost
        correlation_id: Optional correlation ID
        
    Yields:
        GDESpan for the evaluation
        
    Example:
        with trace_evaluation(150, 0.5) as span:
            strategy = engine.evaluate(signals)
            if strategy:
                span.set("strategy", strategy.value)
    """
    with GDESpan("gde.evaluate", correlation_id) as span:
        span.set("latency_ms", latency_ms)
        span.set("cost_usd", cost_usd)
        yield span


@contextmanager
def trace_strategy_execution(
    strategy: str,
    correlation_id: Optional[str] = None
):
    """
    Trace strategy execution.
    
    Args:
        strategy: Strategy name
        correlation_id: Optional correlation ID
        
    Yields:
        GDESpan for the execution
        
    Example:
        with trace_strategy_execution("cache_stale") as span:
            result = executor.execute(strategy, context)
            span.set("success", result.success)
    """
    with GDESpan("gde.strategy", correlation_id) as span:
        span.set("strategy", strategy)
        yield span


@contextmanager
def trace_tenant_evaluation(
    tenant_id: str,
    tier: str,
    correlation_id: Optional[str] = None
):
    """
    Trace tenant-aware evaluation.
    
    Args:
        tenant_id: Tenant identifier (HIGH CARDINALITY - trace only!)
        tier: Tenant tier (bounded)
        correlation_id: Optional correlation ID
        
    Yields:
        GDESpan for tenant evaluation
        
    Example:
        with trace_tenant_evaluation("tenant_123", "FREE") as span:
            strategy = tenant_engine.evaluate(...)
            span.set("budget_exceeded", True)
    """
    with GDESpan("gde.tenant_evaluate", correlation_id) as span:
        # Note: tenant_id is OK in traces (not metrics!)
        span.set("tenant_id", tenant_id)
        span.set("tier", tier)
        yield span


@contextmanager
def trace_chaos_scenario(
    scenario_name: str,
    correlation_id: Optional[str] = None
):
    """
    Trace chaos scenario execution.
    
    Args:
        scenario_name: Scenario name
        correlation_id: Optional correlation ID
        
    Yields:
        GDESpan for scenario execution
    """
    with GDESpan("gde.chaos_scenario", correlation_id) as span:
        span.set("scenario", scenario_name)
        yield span


def is_available() -> bool:
    """Check if OpenTelemetry tracing is available"""
    return _HAS_OTEL
