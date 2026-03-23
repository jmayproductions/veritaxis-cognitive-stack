# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Tracer
# ═══════════════════════════════════════════════════════════════════════════════
# Distributed tracing for request flow tracking.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import uuid
from contextvars import ContextVar
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, ClassVar, Dict, List, Optional


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class SpanStatus(Enum):
    """Status of a span."""
    OK = auto()
    ERROR = auto()
    UNSET = auto()


class SpanType(Enum):
    """Types of trace spans for categorization."""
    REQUEST = auto()
    MODEL_CALL = auto()
    RETRIEVAL = auto()
    REASONING = auto()
    TOOL_CALL = auto()
    PREPROCESSING = auto()
    POSTPROCESSING = auto()
    CACHE_LOOKUP = auto()
    DATABASE_QUERY = auto()


@dataclass
class SpanContext:
    """Context for span propagation."""
    trace_id: str
    span_id: str
    parent_span_id: Optional[str] = None
    baggage: Dict[str, str] = field(default_factory=dict)
    
    @classmethod
    def new_root(cls) -> 'SpanContext':
        """Create a new root context."""
        return cls(
            trace_id=str(uuid.uuid4()),
            span_id=str(uuid.uuid4())[:16],
        )
    
    def new_child(self) -> 'SpanContext':
        """Create a child context."""
        return SpanContext(
            trace_id=self.trace_id,
            span_id=str(uuid.uuid4())[:16],
            parent_span_id=self.span_id,
            baggage=self.baggage.copy(),
        )


@dataclass
class SpanEvent:
    """An event within a span."""
    name: str
    timestamp: datetime
    attributes: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Span:
    """A span representing a unit of work."""
    name: str
    context: SpanContext
    span_type: SpanType = SpanType.REQUEST
    start_time: datetime = field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    status: SpanStatus = SpanStatus.UNSET
    attributes: Dict[str, Any] = field(default_factory=dict)
    events: List[SpanEvent] = field(default_factory=list)
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def duration_ms(self) -> Optional[float]:
        """Get span duration in milliseconds."""
        if self.end_time:
            return (self.end_time - self.start_time).total_seconds() * 1000
        return None
    
    @property
    def trace_id(self) -> str:
        return self.context.trace_id
    
    @property
    def span_id(self) -> str:
        return self.context.span_id
    
    def set_attribute(self, key: str, value: Any) -> None:
        """Set a span attribute."""
        self.attributes[key] = value
    
    def add_event(self, name: str, **attributes) -> None:
        """Add an event to the span."""
        self.events.append(SpanEvent(
            name=name,
            timestamp=datetime.utcnow(),
            attributes=attributes,
        ))
    
    def set_status(self, status: SpanStatus, error: Optional[str] = None) -> None:
        """Set span status."""
        self.status = status
        if error:
            self.error = error
    
    def end(self) -> None:
        """End the span."""
        if not self.end_time:
            self.end_time = datetime.utcnow()
            if self.status == SpanStatus.UNSET:
                self.status = SpanStatus.OK
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "name": self.name,
            "trace_id": self.trace_id,
            "span_id": self.span_id,
            "parent_span_id": self.context.parent_span_id,
            "span_type": self.span_type.name,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_ms": self.duration_ms,
            "status": self.status.name,
            "attributes": self.attributes,
            "metadata": self.metadata,
            "events": [
                {
                    "name": e.name,
                    "timestamp": e.timestamp.isoformat(),
                    "attributes": e.attributes,
                }
                for e in self.events
            ],
            "error": self.error,
        }


# ═══════════════════════════════════════════════════════════════════════════════
# CONTEXT MANAGEMENT
# ═══════════════════════════════════════════════════════════════════════════════

_current_span: ContextVar[Optional[Span]] = ContextVar('current_span', default=None)


# ═══════════════════════════════════════════════════════════════════════════════
# TRACER
# ═══════════════════════════════════════════════════════════════════════════════

class Tracer:
    """
    Distributed tracer for request flow tracking.
    
    Features:
    - Span creation and management
    - Context propagation
    - Automatic parent-child relationships
    - Event recording
    
    Example:
        tracer = Tracer("my_service")
        
        with tracer.start_span("process_request") as span:
            span.set_attribute("user_id", "123")
            
            with tracer.start_span("call_llm") as child:
                # LLM call here
                child.add_event("response_received")
    """
    
    _instance: ClassVar[Optional['Tracer']] = None
    
    def __init__(
        self,
        service_name: str = "s_tier_llm",
    ):
        """
        Initialize the tracer.
        
        Args:
            service_name: Name of the service
        """
        self._service_name = service_name
        self._spans: List[Span] = []
        self._exporters: List[callable] = []
        
        Tracer._instance = self
    
    @classmethod
    def get(cls) -> 'Tracer':
        """Get the global tracer instance."""
        if cls._instance is None:
            cls._instance = Tracer()
        return cls._instance
    
    @classmethod
    def current_span(cls) -> Optional[Span]:
        """Get the current span."""
        return _current_span.get()
    
    def start_span(
        self,
        name: str,
        span_type: SpanType = SpanType.REQUEST,
        parent: Optional[SpanContext] = None,
        attributes: Optional[Dict[str, Any]] = None,
    ) -> 'SpanContextManager':
        """
        Start a new span.
        
        Args:
            name: Span name
            span_type: Type of span for categorization
            parent: Optional parent context
            attributes: Initial attributes
            
        Returns:
            Context manager for the span
        """
        # Determine parent
        if parent is None:
            current = _current_span.get()
            if current:
                parent = current.context
        
        # Create context
        if parent:
            context = parent.new_child()
        else:
            context = SpanContext.new_root()
        
        # Create span
        span = Span(
            name=name,
            context=context,
            span_type=span_type,
            attributes={
                "service": self._service_name,
                **(attributes or {}),
            },
        )
        
        return SpanContextManager(self, span)
    
    def record_span(self, span: Span) -> None:
        """Record a completed span."""
        self._spans.append(span)
        
        # Export
        for exporter in self._exporters:
            try:
                exporter(span)
            except Exception:
                pass
    
    def add_exporter(self, exporter: callable) -> None:
        """Add a span exporter."""
        self._exporters.append(exporter)
    
    def get_trace(self, trace_id: str) -> List[Span]:
        """Get all spans for a trace."""
        return [s for s in self._spans if s.trace_id == trace_id]
    
    def get_latency_breakdown(self, trace_id: str) -> Dict[SpanType, float]:
        """
        Get latency breakdown by span type.
        
        Args:
            trace_id: Trace ID
            
        Returns:
            Dictionary mapping span types to total duration in ms
        """
        spans = self.get_trace(trace_id)
        breakdown = {t: 0.0 for t in SpanType}
        
        for span in spans:
            if span.duration_ms:
                breakdown[span.span_type] += span.duration_ms
        
        return breakdown
    
    def build_trace_tree(self, trace_id: str) -> Optional['TraceTree']:
        """
        Build hierarchical trace tree for visualization.
        
        Args:
            trace_id: Trace ID
            
        Returns:
            TraceTree or None if trace not found
        """
        spans = self.get_trace(trace_id)
        if not spans:
            return None
        
        # Find root span
        root_span = next((s for s in spans if s.context.parent_span_id is None), None)
        if not root_span:
            return None
        
        # Build parent-child mapping
        children: Dict[str, List[Span]] = {}
        for span in spans:
            parent_id = span.context.parent_span_id
            if parent_id:
                if parent_id not in children:
                    children[parent_id] = []
                children[parent_id].append(span)
        
        # Calculate metrics
        total_duration = sum(s.duration_ms or 0 for s in spans)
        error_count = sum(1 for s in spans if s.status == SpanStatus.ERROR)
        
        return TraceTree(
            root_span=root_span,
            children=children,
            total_duration_ms=total_duration,
            span_count=len(spans),
            error_count=error_count,
        )
    
    def get_critical_path(self, trace_id: str) -> List[Span]:
        """
        Identify critical path (longest sequential path) in trace.
        
        Args:
            trace_id: Trace ID
            
        Returns:
            List of spans forming the critical path
        """
        tree = self.build_trace_tree(trace_id)
        if not tree:
            return []
        
        def find_longest_path(span: Span, children: Dict[str, List[Span]]) -> List[Span]:
            """Recursively find longest path."""
            span_id = span.span_id
            if span_id not in children:
                return [span]
            
            child_spans = children[span_id]
            
            # Find longest child path
            longest_child_path = []
            max_duration = 0
            
            for child in child_spans:
                child_path = find_longest_path(child, children)
                child_duration = sum(s.duration_ms or 0 for s in child_path)
                
                if child_duration > max_duration:
                    max_duration = child_duration
                    longest_child_path = child_path
            
            return [span] + longest_child_path
        
        return find_longest_path(tree.root_span, tree.children)
    
    def clear(self) -> None:
        """Clear recorded spans."""
        self._spans.clear()


# ═══════════════════════════════════════════════════════════════════════════════
# TRACE TREE
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class TraceTree:
    """Hierarchical trace visualization."""
    root_span: Span
    children: Dict[str, List[Span]]
    total_duration_ms: float
    span_count: int
    error_count: int
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "root_span": self.root_span.to_dict(),
            "total_duration_ms": self.total_duration_ms,
            "span_count": self.span_count,
            "error_count": self.error_count,
        }


class SpanContextManager:
    """Context manager for span lifecycle."""
    
    def __init__(self, tracer: Tracer, span: Span):
        self._tracer = tracer
        self._span = span
        self._token = None
    
    def __enter__(self) -> Span:
        self._token = _current_span.set(self._span)
        return self._span
    
    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if exc_type is not None:
            self._span.set_status(SpanStatus.ERROR, str(exc_val))
        
        self._span.end()
        self._tracer.record_span(self._span)
        _current_span.reset(self._token)


# ═══════════════════════════════════════════════════════════════════════════════
# CORRELATION ID UTILITIES
# ═══════════════════════════════════════════════════════════════════════════════

def get_correlation_id() -> Optional[str]:
    """
    Get correlation ID for current request.
    
    Returns:
        Trace ID if span is active, None otherwise
    """
    current = _current_span.get()
    return current.trace_id if current else None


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
        headers["X-Trace-ID"] = correlation_id
    return headers


def extract_correlation_id(headers: Dict[str, str]) -> Optional[str]:
    """
    Extract correlation ID from HTTP headers.
    
    Args:
        headers: HTTP headers dictionary
        
    Returns:
        Correlation ID if present
    """
    return (
        headers.get("X-Correlation-ID") or
        headers.get("X-Request-ID") or
        headers.get("X-Trace-ID")
    )

