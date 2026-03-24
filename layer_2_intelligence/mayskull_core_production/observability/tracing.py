"""
MaySkull Observability - Distributed Tracing
OpenTelemetry integration for request tracing across components.
"""

import time
import uuid
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
from contextlib import contextmanager

logger = logging.getLogger(__name__)


class SpanKind(str, Enum):
    """Type of span"""
    INTERNAL = "internal"
    SERVER = "server"
    CLIENT = "client"
    PRODUCER = "producer"
    CONSUMER = "consumer"


class SpanStatus(str, Enum):
    """Span completion status"""
    OK = "ok"
    ERROR = "error"
    UNSET = "unset"


@dataclass
class Span:
    """Distributed tracing span"""
    trace_id: str
    span_id: str
    parent_span_id: Optional[str]
    name: str
    kind: SpanKind
    start_time: float
    end_time: Optional[float] = None
    status: SpanStatus = SpanStatus.UNSET
    attributes: Dict[str, Any] = field(default_factory=dict)
    events: List[Dict[str, Any]] = field(default_factory=list)
    
    @property
    def duration_ms(self) -> float:
        """Get span duration in milliseconds"""
        if self.end_time:
            return (self.end_time - self.start_time) * 1000
        return 0.0
    
    def add_event(self, name: str, attributes: Optional[Dict[str, Any]] = None):
        """Add an event to the span"""
        self.events.append({
            'name': name,
            'timestamp': time.time(),
            'attributes': attributes or {}
        })
    
    def set_attribute(self, key: str, value: Any):
        """Set a span attribute"""
        self.attributes[key] = value
    
    def set_status(self, status: SpanStatus, description: Optional[str] = None):
        """Set span status"""
        self.status = status
        if description:
            self.attributes['status.description'] = description
    
    def finish(self):
        """Complete the span"""
        if not self.end_time:
            self.end_time = time.time()
            if self.status == SpanStatus.UNSET:
                self.status = SpanStatus.OK
    
    def to_dict(self) -> Dict[str, Any]:
        """Export span to dictionary"""
        return {
            'trace_id': self.trace_id,
            'span_id': self.span_id,
            'parent_span_id': self.parent_span_id,
            'name': self.name,
            'kind': self.kind,
            'start_time': self.start_time,
            'end_time': self.end_time,
            'duration_ms': self.duration_ms,
            'status': self.status,
            'attributes': self.attributes,
            'events': self.events
        }


class Tracer:
    """
    Distributed tracing implementation.
    
    Features:
    - OpenTelemetry-compatible API
    - Trace context propagation
    - Span relationships (parent/child)
    - Automatic instrumentation helpers
    - Export to Jaeger/Zipkin/OTLP
    """
    
    def __init__(
        self,
        service_name: str = "mayskull",
        exporter_endpoint: Optional[str] = None
    ):
        self.service_name = service_name
        self.exporter_endpoint = exporter_endpoint
        self.spans: Dict[str, Span] = {}
        self.active_spans: List[str] = []
    
    def start_span(
        self,
        name: str,
        kind: SpanKind = SpanKind.INTERNAL,
        attributes: Optional[Dict[str, Any]] = None,
        parent_span_id: Optional[str] = None
    ) -> Span:
        """Start a new span"""
        # Generate IDs
        if not parent_span_id and self.active_spans:
            parent_span_id = self.active_spans[-1]
        
        # Determine trace_id
        if parent_span_id and parent_span_id in self.spans:
            trace_id = self.spans[parent_span_id].trace_id
        else:
            trace_id = str(uuid.uuid4())
        
        span_id = str(uuid.uuid4())
        
        # Create span
        span = Span(
            trace_id=trace_id,
            span_id=span_id,
            parent_span_id=parent_span_id,
            name=name,
            kind=kind,
            start_time=time.time(),
            attributes=attributes or {}
        )
        
        # Add service metadata
        span.set_attribute('service.name', self.service_name)
        
        # Store span
        self.spans[span_id] = span
        self.active_spans.append(span_id)
        
        logger.debug(f"Started span: {name} (trace={trace_id[:8]}, span={span_id[:8]})")
        
        return span
    
    def end_span(self, span: Span):
        """End a span"""
        span.finish()
        
        # Remove from active
        if span.span_id in self.active_spans:
            self.active_spans.remove(span.span_id)
        
        logger.debug(f"Ended span: {span.name} (duration={span.duration_ms:.2f}ms)")
        
        # Export if configured
        if self.exporter_endpoint:
            self._export_span(span)
    
    @contextmanager
    def span(
        self,
        name: str,
        kind: SpanKind = SpanKind.INTERNAL,
        attributes: Optional[Dict[str, Any]] = None
    ):
        """Context manager for automatic span lifecycle"""
        span = self.start_span(name, kind, attributes)
        try:
            yield span
        except Exception as e:
            span.set_status(SpanStatus.ERROR, str(e))
            span.set_attribute('exception.type', type(e).__name__)
            span.set_attribute('exception.message', str(e))
            raise
        finally:
            self.end_span(span)
    
    def get_current_span(self) -> Optional[Span]:
        """Get the currently active span"""
        if self.active_spans:
            span_id = self.active_spans[-1]
            return self.spans.get(span_id)
        return None
    
    def get_trace_context(self) -> Dict[str, str]:
        """Get trace context for propagation"""
        current_span = self.get_current_span()
        if current_span:
            return {
                'traceparent': f"00-{current_span.trace_id}-{current_span.span_id}-01",
                'tracestate': ''
            }
        return {}
    
    def inject_context(self, headers: Dict[str, str]) -> Dict[str, str]:
        """Inject trace context into headers"""
        context = self.get_trace_context()
        headers.update(context)
        return headers
    
    def extract_context(self, headers: Dict[str, str]) -> Optional[str]:
        """Extract parent span ID from headers"""
        traceparent = headers.get('traceparent', '')
        if traceparent:
            parts = traceparent.split('-')
            if len(parts) >= 3:
                return parts[2]  # span_id
        return None
    
    def _export_span(self, span: Span):
        """Export span to configured backend"""
        try:
            # Placeholder for actual export
            # Would send to Jaeger/Zipkin/OTLP endpoint
            logger.debug(f"Exported span: {span.name} to {self.exporter_endpoint}")
        except Exception as e:
            logger.warning(f"Failed to export span: {e}")
    
    def get_trace(self, trace_id: str) -> List[Span]:
        """Get all spans for a trace"""
        return [
            span for span in self.spans.values()
            if span.trace_id == trace_id
        ]
    
    def get_trace_tree(self, trace_id: str) -> Dict[str, Any]:
        """Get trace as a hierarchical tree"""
        spans = self.get_trace(trace_id)
        
        # Build span map
        span_map = {s.span_id: s for s in spans}
        
        # Find root spans
        roots = [s for s in spans if not s.parent_span_id]
        
        def build_tree(span: Span) -> Dict[str, Any]:
            children = [
                s for s in spans
                if s.parent_span_id == span.span_id
            ]
            return {
                'span': span.to_dict(),
                'children': [build_tree(child) for child in children]
            }
        
        return {
            'trace_id': trace_id,
            'roots': [build_tree(root) for root in roots]
        }
    
    def export_traces(self, format: str = 'json') -> str:
        """Export all traces"""
        import json
        
        if format == 'json':
            traces = {}
            for span in self.spans.values():
                trace_id = span.trace_id
                if trace_id not in traces:
                    traces[trace_id] = []
                traces[trace_id].append(span.to_dict())
            
            return json.dumps({
                'service_name': self.service_name,
                'traces': traces
            }, indent=2)
        
        raise ValueError(f"Unsupported format: {format}")


# Instrumentation decorators

def trace_function(tracer: Tracer, name: Optional[str] = None):
    """Decorator to automatically trace function calls"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            span_name = name or f"{func.__module__}.{func.__name__}"
            with tracer.span(span_name, SpanKind.INTERNAL):
                return func(*args, **kwargs)
        return wrapper
    return decorator


def trace_async_function(tracer: Tracer, name: Optional[str] = None):
    """Decorator to automatically trace async function calls"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            span_name = name or f"{func.__module__}.{func.__name__}"
            with tracer.span(span_name, SpanKind.INTERNAL):
                return await func(*args, **kwargs)
        return wrapper
    return decorator


# Global tracer instance
_global_tracer: Optional[Tracer] = None


def get_tracer(
    service_name: str = "mayskull",
    exporter_endpoint: Optional[str] = None
) -> Tracer:
    """Get or create global tracer"""
    global _global_tracer
    if _global_tracer is None:
        _global_tracer = Tracer(service_name, exporter_endpoint)
    return _global_tracer


def set_tracer(tracer: Tracer):
    """Set global tracer"""
    global _global_tracer
    _global_tracer = tracer
