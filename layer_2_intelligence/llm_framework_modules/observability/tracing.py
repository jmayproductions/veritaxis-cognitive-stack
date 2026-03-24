"""
Distributed Tracing - Trace LLM operations across components.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Set
from datetime import datetime, timedelta
import uuid
import logging


class SpanType(Enum):
    """Types of trace spans."""
    REQUEST = "request"
    MODEL_CALL = "model_call"
    RETRIEVAL = "retrieval"
    REASONING = "reasoning"
    TOOL_CALL = "tool_call"
    PREPROCESSING = "preprocessing"
    POSTPROCESSING = "postprocessing"
    CACHE_LOOKUP = "cache_lookup"
    DATABASE_QUERY = "database_query"


@dataclass
class TraceContext:
    """Context for distributed tracing."""
    trace_id: str
    parent_span_id: Optional[str]
    baggage: Dict[str, str] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'trace_id': self.trace_id,
            'parent_span_id': self.parent_span_id,
            'baggage': self.baggage
        }


@dataclass
class Span:
    """Trace span representing a unit of work."""
    span_id: str
    trace_id: str
    parent_span_id: Optional[str]
    name: str
    span_type: SpanType
    start_time: datetime
    end_time: Optional[datetime]
    duration_ms: Optional[float]
    status: str  # success, error, timeout
    tags: Dict[str, str] = field(default_factory=dict)
    logs: List[Dict[str, Any]] = field(default_factory=list)
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'span_id': self.span_id,
            'trace_id': self.trace_id,
            'parent_span_id': self.parent_span_id,
            'name': self.name,
            'span_type': self.span_type.value,
            'start_time': self.start_time.isoformat(),
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'duration_ms': self.duration_ms,
            'status': self.status,
            'tags': self.tags,
            'logs': self.logs,
            'error': self.error
        }


@dataclass
class TraceTree:
    """Hierarchical trace visualization."""
    root_span: Span
    children: Dict[str, List[Span]] = field(default_factory=dict)
    total_duration_ms: float = 0.0
    span_count: int = 0
    error_count: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'root_span': self.root_span.to_dict(),
            'total_duration_ms': self.total_duration_ms,
            'span_count': self.span_count,
            'error_count': self.error_count
        }


class DistributedTracing:
    """
    Distributed tracing engine for LLM operations.
    
    Features:
    - Span creation and management
    - Context propagation
    - Trace tree construction
    - Latency waterfall analysis
    - Critical path identification
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.sample_rate = self.config.get('sample_rate', 1.0)
        
        # Active spans
        self.active_spans: Dict[str, Span] = {}
        
        # Completed traces
        self.traces: Dict[str, List[Span]] = {}
        
        # Statistics
        self.stats = {
            'total_traces': 0,
            'total_spans': 0,
            'avg_trace_duration': 0.0,
            'by_span_type': {t: 0 for t in SpanType}
        }
        
        self.logger = logging.getLogger(__name__)
    
    def start_trace(self, name: str, tags: Optional[Dict[str, str]] = None) -> TraceContext:
        """Start a new trace."""
        trace_id = str(uuid.uuid4())
        
        # Create root span
        root_span = self.start_span(
            name=name,
            span_type=SpanType.REQUEST,
            trace_id=trace_id,
            parent_span_id=None,
            tags=tags or {}
        )
        
        self.stats['total_traces'] += 1
        
        return TraceContext(
            trace_id=trace_id,
            parent_span_id=root_span.span_id,
            baggage=tags or {}
        )
    
    def start_span(
        self,
        name: str,
        span_type: SpanType,
        trace_id: str,
        parent_span_id: Optional[str] = None,
        tags: Optional[Dict[str, str]] = None
    ) -> Span:
        """Start a new span."""
        span_id = str(uuid.uuid4())
        
        span = Span(
            span_id=span_id,
            trace_id=trace_id,
            parent_span_id=parent_span_id,
            name=name,
            span_type=span_type,
            start_time=datetime.now(),
            end_time=None,
            duration_ms=None,
            status='running',
            tags=tags or {},
            logs=[],
            error=None
        )
        
        # Store as active
        self.active_spans[span_id] = span
        
        # Update stats
        self.stats['total_spans'] += 1
        self.stats['by_span_type'][span_type] += 1
        
        return span
    
    def end_span(
        self,
        span_id: str,
        status: str = 'success',
        error: Optional[str] = None
    ) -> Span:
        """End a span."""
        if span_id not in self.active_spans:
            self.logger.warning(f"Span {span_id} not found in active spans")
            return None
        
        span = self.active_spans[span_id]
        span.end_time = datetime.now()
        span.duration_ms = (span.end_time - span.start_time).total_seconds() * 1000
        span.status = status
        span.error = error
        
        # Move to completed
        del self.active_spans[span_id]
        
        if span.trace_id not in self.traces:
            self.traces[span.trace_id] = []
        self.traces[span.trace_id].append(span)
        
        return span
    
    def add_span_log(self, span_id: str, message: str, data: Optional[Dict[str, Any]] = None):
        """Add log entry to span."""
        if span_id in self.active_spans:
            self.active_spans[span_id].logs.append({
                'timestamp': datetime.now().isoformat(),
                'message': message,
                'data': data or {}
            })
    
    def add_span_tag(self, span_id: str, key: str, value: str):
        """Add tag to span."""
        if span_id in self.active_spans:
            self.active_spans[span_id].tags[key] = value
    
    def get_trace(self, trace_id: str) -> List[Span]:
        """Get all spans for a trace."""
        return self.traces.get(trace_id, [])
    
    def build_trace_tree(self, trace_id: str) -> Optional[TraceTree]:
        """Build hierarchical trace tree."""
        spans = self.get_trace(trace_id)
        
        if not spans:
            return None
        
        # Find root span
        root_span = next((s for s in spans if s.parent_span_id is None), None)
        
        if not root_span:
            return None
        
        # Build parent-child mapping
        children: Dict[str, List[Span]] = {}
        for span in spans:
            if span.parent_span_id:
                if span.parent_span_id not in children:
                    children[span.parent_span_id] = []
                children[span.parent_span_id].append(span)
        
        # Calculate metrics
        total_duration = sum(s.duration_ms or 0 for s in spans)
        error_count = sum(1 for s in spans if s.status == 'error')
        
        return TraceTree(
            root_span=root_span,
            children=children,
            total_duration_ms=total_duration,
            span_count=len(spans),
            error_count=error_count
        )
    
    def get_critical_path(self, trace_id: str) -> List[Span]:
        """Identify critical path (longest sequential path)."""
        tree = self.build_trace_tree(trace_id)
        
        if not tree:
            return []
        
        def find_longest_path(span: Span, children: Dict[str, List[Span]]) -> List[Span]:
            """Recursively find longest path."""
            if span.span_id not in children:
                return [span]
            
            child_spans = children[span.span_id]
            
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
    
    def get_latency_breakdown(self, trace_id: str) -> Dict[SpanType, float]:
        """Get latency breakdown by span type."""
        spans = self.get_trace(trace_id)
        
        breakdown = {t: 0.0 for t in SpanType}
        
        for span in spans:
            if span.duration_ms:
                breakdown[span.span_type] += span.duration_ms
        
        return breakdown
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get tracing statistics."""
        all_spans = [span for spans in self.traces.values() for span in spans]
        
        if all_spans:
            total_duration = sum(s.duration_ms or 0 for s in all_spans)
            avg_duration = total_duration / len(all_spans)
        else:
            avg_duration = 0.0
        
        return {
            'total_traces': self.stats['total_traces'],
            'total_spans': self.stats['total_spans'],
            'active_spans': len(self.active_spans),
            'avg_span_duration_ms': avg_duration,
            'span_type_distribution': self.stats['by_span_type']
        }
