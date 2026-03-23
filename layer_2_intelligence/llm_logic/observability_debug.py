"""
Function #10: Observability & Debugging
========================================

Advanced observability and debugging patterns inspired by LangGraph/LangChain 2025.

Features:
- Execution tracing and spans
- Performance monitoring
- Debug breakpoints and inspection
- Event logging and replay
- Visual debugging tools
- Metrics collection and aggregation

Integration: Unified logging with AuditTrail for compliance
"""

import asyncio
import json
import logging
import time
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set
from uuid import uuid4

try:
    from .audit_trail import AuditTrail, EventType
except ImportError:
    AuditTrail = None
    EventType = None

logger = logging.getLogger(__name__)


# Enums

class TraceLevel(Enum):
    """Trace detail levels"""
    MINIMAL = "minimal"  # Only start/end
    BASIC = "basic"  # Key events
    DETAILED = "detailed"  # All events
    VERBOSE = "verbose"  # Everything + internals


class SpanType(Enum):
    """Types of trace spans"""
    WORKFLOW = "workflow"
    AGENT = "agent"
    TOOL = "tool"
    LLM = "llm"
    RETRIEVAL = "retrieval"
    CUSTOM = "custom"


class EventSeverity(Enum):
    """Event severity levels"""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class BreakpointType(Enum):
    """Breakpoint types for debugging"""
    FUNCTION = "function"  # Break on function entry
    CONDITION = "condition"  # Break on condition
    ERROR = "error"  # Break on error
    STEP = "step"  # Step through execution


# Data Classes

@dataclass
class TraceSpan:
    """A span in execution trace"""
    span_id: str = field(default_factory=lambda: str(uuid4()))
    parent_id: Optional[str] = None
    trace_id: str = ""
    name: str = ""
    span_type: SpanType = SpanType.CUSTOM
    start_time: datetime = field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    duration_ms: Optional[float] = None
    attributes: Dict[str, Any] = field(default_factory=dict)
    events: List['TraceEvent'] = field(default_factory=list)
    status: str = "running"  # running, success, error
    error: Optional[str] = None
    
    def finish(self, status: str = "success", error: Optional[str] = None) -> None:
        """Mark span as finished"""
        self.end_time = datetime.now()
        self.duration_ms = (self.end_time - self.start_time).total_seconds() * 1000
        self.status = status
        self.error = error
    
    def add_event(self, event: 'TraceEvent') -> None:
        """Add event to span"""
        self.events.append(event)


@dataclass
class TraceEvent:
    """Event within a trace"""
    event_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    name: str = ""
    severity: EventSeverity = EventSeverity.INFO
    message: str = ""
    attributes: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Metric:
    """Performance metric"""
    name: str
    value: float
    unit: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    tags: Dict[str, str] = field(default_factory=dict)


@dataclass
class Breakpoint:
    """Debug breakpoint"""
    breakpoint_id: str = field(default_factory=lambda: str(uuid4()))
    breakpoint_type: BreakpointType = BreakpointType.FUNCTION
    location: str = ""  # Function name, line number, etc.
    condition: Optional[Callable[[Dict[str, Any]], bool]] = None
    enabled: bool = True
    hit_count: int = 0


@dataclass
class DebugSnapshot:
    """Snapshot of execution state at breakpoint"""
    snapshot_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    breakpoint_id: str = ""
    location: str = ""
    local_variables: Dict[str, Any] = field(default_factory=dict)
    stack_trace: List[str] = field(default_factory=list)
    span_stack: List[str] = field(default_factory=list)


# Tracer

class ExecutionTracer:
    """
    Distributed tracing for workflows
    
    Features:
    - Hierarchical span tracking
    - Event logging
    - Performance measurement
    - Trace export
    """
    
    def __init__(
        self,
        trace_level: TraceLevel = TraceLevel.BASIC,
        audit_trail: Optional[Any] = None
    ):
        self.trace_level = trace_level
        self.traces: Dict[str, List[TraceSpan]] = {}  # trace_id -> spans
        self.active_spans: Dict[str, TraceSpan] = {}  # span_id -> span
        self.current_trace_id: Optional[str] = None
        self.span_stack: List[str] = []  # Stack of active span IDs
        
        # Audit integration
        self.audit_trail = audit_trail or (AuditTrail() if AuditTrail else None)
    
    def start_trace(self, name: str, trace_id: Optional[str] = None) -> str:
        """Start a new trace"""
        trace_id = trace_id or str(uuid4())
        self.current_trace_id = trace_id
        self.traces[trace_id] = []
        logger.info(f"Started trace: {name} ({trace_id})")
        return trace_id
    
    def start_span(
        self,
        name: str,
        span_type: SpanType = SpanType.CUSTOM,
        attributes: Optional[Dict[str, Any]] = None
    ) -> TraceSpan:
        """Start a new span"""
        if not self.current_trace_id:
            self.current_trace_id = self.start_trace(name)
        
        # Determine parent
        parent_id = self.span_stack[-1] if self.span_stack else None
        
        span = TraceSpan(
            trace_id=self.current_trace_id,
            parent_id=parent_id,
            name=name,
            span_type=span_type,
            attributes=attributes or {}
        )
        
        self.active_spans[span.span_id] = span
        self.traces[self.current_trace_id].append(span)
        self.span_stack.append(span.span_id)
        
        if self.trace_level != TraceLevel.MINIMAL:
            logger.debug(f"Started span: {name} ({span.span_id})")
        
        return span
    
    def end_span(
        self,
        span: TraceSpan,
        status: str = "success",
        error: Optional[str] = None
    ) -> None:
        """End a span"""
        span.finish(status, error)
        
        if span.span_id in self.active_spans:
            del self.active_spans[span.span_id]
        
        if self.span_stack and self.span_stack[-1] == span.span_id:
            self.span_stack.pop()
        
        # NEW: Log to audit trail for compliance
        if self.audit_trail and AuditTrail:
            try:
                event_type = EventType.ERROR if status == "error" else EventType.COMPLETION
                self.audit_trail.log_event(
                    event_type=event_type,
                    component="observability_tracer",
                    details={
                        "span_id": span.span_id,
                        "span_name": span.name,
                        "span_type": span.span_type.value,
                        "duration_ms": span.duration_ms,
                        "status": status,
                        "error": error,
                        "trace_id": span.trace_id
                    }
                )
            except Exception as e:
                pass
        
        if self.trace_level != TraceLevel.MINIMAL:
            logger.debug(f"Ended span: {span.name} ({span.duration_ms:.2f}ms)")
    
    def add_event(
        self,
        name: str,
        message: str = "",
        severity: EventSeverity = EventSeverity.INFO,
        attributes: Optional[Dict[str, Any]] = None
    ) -> None:
        """Add event to current span"""
        if not self.span_stack:
            return
        
        current_span_id = self.span_stack[-1]
        if current_span_id in self.active_spans:
            event = TraceEvent(
                name=name,
                message=message,
                severity=severity,
                attributes=attributes or {}
            )
            self.active_spans[current_span_id].add_event(event)
            
            if self.trace_level == TraceLevel.VERBOSE:
                logger.debug(f"Event: {name} - {message}")
    
    def get_trace(self, trace_id: str) -> List[TraceSpan]:
        """Get all spans for a trace"""
        return self.traces.get(trace_id, [])
    
    def export_trace(self, trace_id: str) -> Dict[str, Any]:
        """Export trace as JSON-serializable dict"""
        spans = self.get_trace(trace_id)
        
        return {
            "trace_id": trace_id,
            "spans": [
                {
                    "span_id": s.span_id,
                    "parent_id": s.parent_id,
                    "name": s.name,
                    "type": s.span_type.value,
                    "start_time": s.start_time.isoformat(),
                    "end_time": s.end_time.isoformat() if s.end_time else None,
                    "duration_ms": s.duration_ms,
                    "status": s.status,
                    "error": s.error,
                    "attributes": s.attributes,
                    "events": [
                        {
                            "name": e.name,
                            "timestamp": e.timestamp.isoformat(),
                            "severity": e.severity.value,
                            "message": e.message,
                            "attributes": e.attributes
                        }
                        for e in s.events
                    ]
                }
                for s in spans
            ]
        }
    
    def get_statistics(self, trace_id: str) -> Dict[str, Any]:
        """Get trace statistics"""
        spans = self.get_trace(trace_id)
        
        if not spans:
            return {}
        
        total_spans = len(spans)
        successful = sum(1 for s in spans if s.status == "success")
        errors = sum(1 for s in spans if s.status == "error")
        
        durations = [s.duration_ms for s in spans if s.duration_ms is not None]
        avg_duration = sum(durations) / len(durations) if durations else 0
        
        # Group by type
        by_type = {}
        for s in spans:
            type_name = s.span_type.value
            if type_name not in by_type:
                by_type[type_name] = {"count": 0, "total_duration_ms": 0}
            by_type[type_name]["count"] += 1
            if s.duration_ms:
                by_type[type_name]["total_duration_ms"] += s.duration_ms
        
        return {
            "trace_id": trace_id,
            "total_spans": total_spans,
            "successful": successful,
            "errors": errors,
            "average_duration_ms": avg_duration,
            "by_type": by_type
        }


# Metrics Collector

class MetricsCollector:
    """
    Collect and aggregate metrics
    
    Features:
    - Counter, gauge, histogram metrics
    - Tag-based filtering
    - Time-series aggregation
    - Export to monitoring systems
    """
    
    def __init__(self):
        self.metrics: List[Metric] = []
        self.counters: Dict[str, float] = {}
        self.gauges: Dict[str, float] = {}
    
    def record_counter(
        self,
        name: str,
        value: float = 1.0,
        tags: Optional[Dict[str, str]] = None
    ) -> None:
        """Record a counter metric"""
        key = self._get_metric_key(name, tags)
        self.counters[key] = self.counters.get(key, 0) + value
        
        metric = Metric(
            name=name,
            value=value,
            unit="count",
            tags=tags or {}
        )
        self.metrics.append(metric)
    
    def record_gauge(
        self,
        name: str,
        value: float,
        tags: Optional[Dict[str, str]] = None
    ) -> None:
        """Record a gauge metric"""
        key = self._get_metric_key(name, tags)
        self.gauges[key] = value
        
        metric = Metric(
            name=name,
            value=value,
            unit="gauge",
            tags=tags or {}
        )
        self.metrics.append(metric)
    
    def record_timing(
        self,
        name: str,
        duration_ms: float,
        tags: Optional[Dict[str, str]] = None
    ) -> None:
        """Record a timing metric"""
        metric = Metric(
            name=name,
            value=duration_ms,
            unit="ms",
            tags=tags or {}
        )
        self.metrics.append(metric)
    
    def _get_metric_key(self, name: str, tags: Optional[Dict[str, str]]) -> str:
        """Generate unique key for metric"""
        if not tags:
            return name
        tag_str = ",".join(f"{k}={v}" for k, v in sorted(tags.items()))
        return f"{name}[{tag_str}]"
    
    def get_counter(self, name: str, tags: Optional[Dict[str, str]] = None) -> float:
        """Get counter value"""
        key = self._get_metric_key(name, tags)
        return self.counters.get(key, 0.0)
    
    def get_gauge(self, name: str, tags: Optional[Dict[str, str]] = None) -> Optional[float]:
        """Get gauge value"""
        key = self._get_metric_key(name, tags)
        return self.gauges.get(key)
    
    def get_metrics(
        self,
        name: Optional[str] = None,
        tags: Optional[Dict[str, str]] = None
    ) -> List[Metric]:
        """Get metrics with optional filtering"""
        filtered = self.metrics
        
        if name:
            filtered = [m for m in filtered if m.name == name]
        
        if tags:
            filtered = [
                m for m in filtered
                if all(m.tags.get(k) == v for k, v in tags.items())
            ]
        
        return filtered
    
    def aggregate_timings(
        self,
        name: str,
        tags: Optional[Dict[str, str]] = None
    ) -> Dict[str, float]:
        """Aggregate timing metrics"""
        timings = [
            m.value for m in self.get_metrics(name, tags)
            if m.unit == "ms"
        ]
        
        if not timings:
            return {}
        
        return {
            "count": len(timings),
            "min": min(timings),
            "max": max(timings),
            "avg": sum(timings) / len(timings),
            "total": sum(timings)
        }


# Debugger

class WorkflowDebugger:
    """
    Interactive debugger for workflows
    
    Features:
    - Breakpoint management
    - Step execution
    - Variable inspection
    - State snapshots
    """
    
    def __init__(self):
        self.breakpoints: Dict[str, Breakpoint] = {}
        self.snapshots: List[DebugSnapshot] = []
        self.enabled = False
        self.step_mode = False
        self.pause_event = asyncio.Event()
        self.pause_event.set()  # Start unpaused
    
    def enable(self) -> None:
        """Enable debugging"""
        self.enabled = True
        logger.info("Debugger enabled")
    
    def disable(self) -> None:
        """Disable debugging"""
        self.enabled = False
        self.resume()
        logger.info("Debugger disabled")
    
    def add_breakpoint(
        self,
        location: str,
        breakpoint_type: BreakpointType = BreakpointType.FUNCTION,
        condition: Optional[Callable[[Dict[str, Any]], bool]] = None
    ) -> Breakpoint:
        """Add a breakpoint"""
        bp = Breakpoint(
            location=location,
            breakpoint_type=breakpoint_type,
            condition=condition
        )
        self.breakpoints[bp.breakpoint_id] = bp
        logger.info(f"Added breakpoint at {location}")
        return bp
    
    def remove_breakpoint(self, breakpoint_id: str) -> None:
        """Remove a breakpoint"""
        if breakpoint_id in self.breakpoints:
            del self.breakpoints[breakpoint_id]
            logger.info(f"Removed breakpoint {breakpoint_id}")
    
    async def check_breakpoint(
        self,
        location: str,
        context: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Check if should break at location"""
        if not self.enabled:
            return False
        
        # Check for matching breakpoints
        for bp in self.breakpoints.values():
            if not bp.enabled:
                continue
            
            if bp.location == location:
                # Check condition if present
                if bp.condition and context:
                    if not bp.condition(context):
                        continue
                
                bp.hit_count += 1
                await self._handle_breakpoint(bp, location, context)
                return True
        
        # Check step mode
        if self.step_mode:
            await self._handle_step(location, context)
            return True
        
        return False
    
    async def _handle_breakpoint(
        self,
        breakpoint: Breakpoint,
        location: str,
        context: Optional[Dict[str, Any]]
    ) -> None:
        """Handle hitting a breakpoint"""
        logger.info(f"Breakpoint hit at {location}")
        
        # Create snapshot
        snapshot = DebugSnapshot(
            breakpoint_id=breakpoint.breakpoint_id,
            location=location,
            local_variables=context or {}
        )
        self.snapshots.append(snapshot)
        
        # Pause execution
        self.pause_event.clear()
        await self.pause_event.wait()
    
    async def _handle_step(
        self,
        location: str,
        context: Optional[Dict[str, Any]]
    ) -> None:
        """Handle step execution"""
        logger.debug(f"Step at {location}")
        
        # Create snapshot
        snapshot = DebugSnapshot(
            location=location,
            local_variables=context or {}
        )
        self.snapshots.append(snapshot)
        
        # Pause for step
        self.pause_event.clear()
        await self.pause_event.wait()
    
    def resume(self) -> None:
        """Resume execution"""
        self.step_mode = False
        self.pause_event.set()
        logger.info("Resumed execution")
    
    def step(self) -> None:
        """Step to next execution point"""
        self.step_mode = True
        self.pause_event.set()
        logger.info("Stepping...")
    
    def get_snapshots(
        self,
        limit: Optional[int] = None
    ) -> List[DebugSnapshot]:
        """Get debug snapshots"""
        snapshots = self.snapshots
        if limit:
            snapshots = snapshots[-limit:]
        return snapshots


# Observability Manager

class ObservabilityManager:
    """
    Unified observability manager
    
    Combines:
    - Distributed tracing
    - Metrics collection
    - Debug capabilities
    """
    
    def __init__(
        self,
        trace_level: TraceLevel = TraceLevel.BASIC,
        enable_debugger: bool = False
    ):
        self.tracer = ExecutionTracer(trace_level)
        self.metrics = MetricsCollector()
        self.debugger = WorkflowDebugger()
        
        if enable_debugger:
            self.debugger.enable()
    
    async def trace_execution(
        self,
        func: Callable,
        *args,
        span_name: Optional[str] = None,
        span_type: SpanType = SpanType.CUSTOM,
        **kwargs
    ) -> Any:
        """Trace function execution"""
        name = span_name or func.__name__
        span = self.tracer.start_span(name, span_type)
        
        # Record start metric
        self.metrics.record_counter(f"{name}.calls")
        
        try:
            # Check breakpoint
            await self.debugger.check_breakpoint(name, kwargs)
            
            # Execute
            start_time = time.time()
            
            if asyncio.iscoroutinefunction(func):
                result = await func(*args, **kwargs)
            else:
                result = func(*args, **kwargs)
            
            # Record timing
            duration_ms = (time.time() - start_time) * 1000
            self.metrics.record_timing(f"{name}.duration", duration_ms)
            
            # End span
            self.tracer.end_span(span, "success")
            self.metrics.record_counter(f"{name}.success")
            
            return result
            
        except Exception as e:
            # Record error
            self.tracer.end_span(span, "error", str(e))
            self.metrics.record_counter(f"{name}.errors")
            self.tracer.add_event("error", str(e), EventSeverity.ERROR)
            raise
    
    def get_trace_report(self, trace_id: str) -> Dict[str, Any]:
        """Get comprehensive trace report"""
        return {
            "trace": self.tracer.export_trace(trace_id),
            "statistics": self.tracer.get_statistics(trace_id)
        }


# Decorator for tracing

def trace(
    span_name: Optional[str] = None,
    span_type: SpanType = SpanType.CUSTOM
):
    """Decorator to trace function execution"""
    def decorator(func: Callable):
        async def async_wrapper(*args, **kwargs):
            # Would use global observability manager
            return await func(*args, **kwargs)
        
        def sync_wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper
    
    return decorator


if __name__ == "__main__":
    # Example usage
    async def main():
        print("Observability & Debugging Example")
        print("=" * 60)
        
        obs = ObservabilityManager(trace_level=TraceLevel.DETAILED)
        
        # Start trace
        trace_id = obs.tracer.start_trace("example_workflow")
        
        # Traced function
        async def step1():
            span = obs.tracer.start_span("step1", SpanType.AGENT)
            await asyncio.sleep(0.01)
            obs.tracer.add_event("processing", "Step 1 processing")
            obs.tracer.end_span(span)
            return "step1_result"
        
        async def step2():
            span = obs.tracer.start_span("step2", SpanType.TOOL)
            await asyncio.sleep(0.01)
            obs.tracer.add_event("processing", "Step 2 processing")
            obs.tracer.end_span(span)
            return "step2_result"
        
        # Execute with tracing
        result1 = await obs.trace_execution(step1, span_name="step1", span_type=SpanType.AGENT)
        result2 = await obs.trace_execution(step2, span_name="step2", span_type=SpanType.TOOL)
        
        # Get report
        report = obs.get_trace_report(trace_id)
        stats = report["statistics"]
        
        print(f"\nTrace Statistics:")
        print(f"  Total spans: {stats['total_spans']}")
        print(f"  Successful: {stats['successful']}")
        print(f"  Avg duration: {stats['average_duration_ms']:.2f}ms")
        
        # Metrics
        timing_stats = obs.metrics.aggregate_timings("step1.duration")
        if timing_stats:
            print(f"\nStep1 Timing:")
            print(f"  Count: {timing_stats['count']}")
            print(f"  Avg: {timing_stats['avg']:.2f}ms")
        
        print("\n✅ Observability complete!")
    
    asyncio.run(main())
