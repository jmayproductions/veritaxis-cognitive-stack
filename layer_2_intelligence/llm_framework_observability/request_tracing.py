"""
Request Tracing - Distributed tracing with correlation IDs.

⚠️ DEPRECATED: This module is deprecated in favor of S_TIER_LLM_CORE.observability.tracer
   - Migration: Use Tracer with SpanType categorization
   - Location: S_TIER_LLM_CORE.observability.tracer
   - New features: TraceTree, critical path analysis, latency breakdown, SpanType enum
   - Compatibility: get_correlation_id(), inject_correlation_id(), extract_correlation_id() available

Tracks requests across services for debugging and observability.
"""

import uuid
import time
import threading
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from datetime import datetime
from contextvars import ContextVar


# Context variable for request tracing
_trace_context: ContextVar[Optional['TraceContext']] = ContextVar('trace_context', default=None)


@dataclass
class TraceSpan:
    """A span in a distributed trace."""
    span_id: str
    parent_span_id: Optional[str]
    operation: str
    start_time: float
    end_time: Optional[float] = None
    duration_ms: Optional[float] = None
    tags: Dict[str, Any] = field(default_factory=dict)
    logs: List[Dict[str, Any]] = field(default_factory=list)
    error: Optional[str] = None
    
    def finish(self):
        """Mark span as finished."""
        if self.end_time is None:
            self.end_time = time.time()
            self.duration_ms = (self.end_time - self.start_time) * 1000
    
    def set_tag(self, key: str, value: Any):
        """Add tag to span."""
        self.tags[key] = value
    
    def log(self, message: str, **kwargs):
        """Add log entry to span."""
        self.logs.append({
            "timestamp": time.time(),
            "message": message,
            **kwargs
        })
    
    def set_error(self, error: Exception):
        """Mark span as errored."""
        self.error = str(error)
        self.tags["error"] = True
        self.tags["error.type"] = type(error).__name__
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert span to dictionary."""
        return {
            "span_id": self.span_id,
            "parent_span_id": self.parent_span_id,
            "operation": self.operation,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration_ms": self.duration_ms,
            "tags": self.tags,
            "logs": self.logs,
            "error": self.error,
        }


@dataclass
class TraceContext:
    """
    Context for distributed tracing.
    
    Tracks correlation ID and spans across a request.
    """
    trace_id: str
    parent_span_id: Optional[str] = None
    spans: List[TraceSpan] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    start_time: float = field(default_factory=time.time)
    
    def create_span(
        self,
        operation: str,
        parent_span_id: Optional[str] = None
    ) -> TraceSpan:
        """
        Create a new span.
        
        Args:
            operation: Operation name
            parent_span_id: Parent span ID (or use current span)
            
        Returns:
            New trace span
        """
        span = TraceSpan(
            span_id=self._generate_span_id(),
            parent_span_id=parent_span_id or self.parent_span_id,
            operation=operation,
            start_time=time.time()
        )
        
        self.spans.append(span)
        return span
    
    def _generate_span_id(self) -> str:
        """Generate unique span ID."""
        return str(uuid.uuid4())[:8]
    
    def set_metadata(self, key: str, value: Any):
        """Add metadata to trace."""
        self.metadata[key] = value
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert trace to dictionary."""
        return {
            "trace_id": self.trace_id,
            "start_time": self.start_time,
            "duration_ms": (time.time() - self.start_time) * 1000,
            "metadata": self.metadata,
            "spans": [span.to_dict() for span in self.spans],
        }


class Tracer:
    """
    Request tracer for distributed tracing.
    
    Example:
        tracer = Tracer()
        
        with tracer.start_trace("user_request") as trace:
            trace.set_metadata("user_id", "123")
            
            with tracer.start_span("database_query"):
                # Database operation
                pass
            
            with tracer.start_span("llm_call"):
                # LLM API call
                pass
    """
    
    def __init__(self):
        """Initialize tracer."""
        self._traces: Dict[str, TraceContext] = {}
        self._lock = threading.Lock()
    
    def start_trace(
        self,
        operation: str,
        trace_id: Optional[str] = None
    ) -> 'TraceContextManager':
        """
        Start a new trace.
        
        Args:
            operation: Root operation name
            trace_id: Optional trace ID (generated if not provided)
            
        Returns:
            Context manager for trace
        """
        if trace_id is None:
            trace_id = self._generate_trace_id()
        
        trace = TraceContext(trace_id=trace_id)
        trace.set_metadata("root_operation", operation)
        
        with self._lock:
            self._traces[trace_id] = trace
        
        return TraceContextManager(trace, self)
    
    def start_span(
        self,
        operation: str,
        parent_span_id: Optional[str] = None
    ) -> 'SpanContextManager':
        """
        Start a new span in the current trace.
        
        Args:
            operation: Operation name
            parent_span_id: Optional parent span ID
            
        Returns:
            Context manager for span
        """
        trace = self.get_current_trace()
        if not trace:
            # No active trace, create one
            return self.start_trace(operation)
        
        span = trace.create_span(operation, parent_span_id)
        return SpanContextManager(span)
    
    def get_current_trace(self) -> Optional[TraceContext]:
        """Get current trace from context."""
        return _trace_context.get()
    
    def _generate_trace_id(self) -> str:
        """Generate unique trace ID."""
        return str(uuid.uuid4())
    
    def get_trace(self, trace_id: str) -> Optional[TraceContext]:
        """Get trace by ID."""
        return self._traces.get(trace_id)
    
    def get_all_traces(self) -> List[TraceContext]:
        """Get all traces."""
        return list(self._traces.values())


class TraceContextManager:
    """Context manager for traces."""
    
    def __init__(self, trace: TraceContext, tracer: Tracer):
        self.trace = trace
        self.tracer = tracer
        self._token = None
    
    def __enter__(self) -> TraceContext:
        self._token = _trace_context.set(self.trace)
        return self.trace
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_val:
            self.trace.set_metadata("error", str(exc_val))
            self.trace.set_metadata("error_type", type(exc_val).__name__)
        
        _trace_context.reset(self._token)
        return False


class SpanContextManager:
    """Context manager for spans."""
    
    def __init__(self, span: TraceSpan):
        self.span = span
    
    def __enter__(self) -> TraceSpan:
        return self.span
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_val:
            self.span.set_error(exc_val)
        
        self.span.finish()
        return False


# Global tracer instance
_global_tracer: Optional[Tracer] = None


def get_tracer() -> Tracer:
    """Get global tracer instance."""
    global _global_tracer
    if _global_tracer is None:
        _global_tracer = Tracer()
    return _global_tracer


def set_tracer(tracer: Tracer):
    """Set global tracer instance."""
    global _global_tracer
    _global_tracer = tracer


def get_correlation_id() -> Optional[str]:
    """
    Get correlation ID for current request.
    
    Returns:
        Trace ID if trace is active, None otherwise
    """
    trace = _trace_context.get()
    return trace.trace_id if trace else None


def inject_correlation_id(headers: Dict[str, str]) -> Dict[str, str]:
    """
    Inject correlation ID into HTTP headers.
    
    Args:
        headers: HTTP headers dictionary
        
    Returns:
        Updated headers with correlation ID
    """
    correlation_id = get_correlation_id()
    if correlation_id:
        headers["X-Correlation-ID"] = correlation_id
        headers["X-Request-ID"] = correlation_id
    return headers


def extract_correlation_id(headers: Dict[str, str]) -> Optional[str]:
    """
    Extract correlation ID from HTTP headers.
    
    Args:
        headers: HTTP headers dictionary
        
    Returns:
        Correlation ID if present
    """
    return headers.get("X-Correlation-ID") or headers.get("X-Request-ID")


__all__ = [
    'Tracer',
    'TraceContext',
    'TraceSpan',
    'get_tracer',
    'set_tracer',
    'get_correlation_id',
    'inject_correlation_id',
    'extract_correlation_id',
]
