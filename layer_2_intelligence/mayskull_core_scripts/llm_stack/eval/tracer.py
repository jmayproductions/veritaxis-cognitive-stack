"""
LLM Tracer
===========

Trace LLM calls with full context for debugging and evaluation.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from datetime import datetime
import json
import time
import uuid
from pathlib import Path
from contextlib import contextmanager


@dataclass
class Span:
    """A single traced operation."""
    span_id: str
    name: str
    start_time: float
    end_time: Optional[float] = None
    
    # Input/output
    input_text: Optional[str] = None
    output_text: Optional[str] = None
    
    # Model info
    model_id: Optional[str] = None
    runtime: Optional[str] = None
    
    # Metrics
    tokens_in: int = 0
    tokens_out: int = 0
    latency_ms: float = 0
    
    # Status
    status: str = "running"  # running, success, error
    error: Optional[str] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Hierarchy
    parent_id: Optional[str] = None
    children: List["Span"] = field(default_factory=list)
    
    def finish(self, output: Optional[str] = None, error: Optional[str] = None):
        """Mark span as complete."""
        self.end_time = time.time()
        self.latency_ms = (self.end_time - self.start_time) * 1000
        
        if error:
            self.status = "error"
            self.error = error
        else:
            self.status = "success"
            if output:
                self.output_text = output
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "span_id": self.span_id,
            "name": self.name,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "input_text": self.input_text[:500] if self.input_text else None,
            "output_text": self.output_text[:500] if self.output_text else None,
            "model_id": self.model_id,
            "runtime": self.runtime,
            "tokens_in": self.tokens_in,
            "tokens_out": self.tokens_out,
            "latency_ms": self.latency_ms,
            "status": self.status,
            "error": self.error,
            "metadata": self.metadata,
            "parent_id": self.parent_id,
            "children": [c.to_dict() for c in self.children],
        }


class LLMTracer:
    """
    Trace LLM calls for debugging and evaluation.
    
    Usage:
        tracer = LLMTracer()
        
        with tracer.span("my_task") as span:
            result = model.generate("Hello")
            span.output_text = result.text
            span.tokens_out = result.tokens_used
        
        # Get all traces
        traces = tracer.get_traces()
        
        # Export for analysis
        tracer.export("traces.jsonl")
    """
    
    def __init__(self, export_path: Optional[str] = None):
        self.traces: List[Span] = []
        self.current_span: Optional[Span] = None
        self.export_path = Path(export_path) if export_path else None
    
    @contextmanager
    def span(
        self,
        name: str,
        input_text: Optional[str] = None,
        model_id: Optional[str] = None,
        **metadata
    ):
        """Create a traced span."""
        span = Span(
            span_id=str(uuid.uuid4())[:8],
            name=name,
            start_time=time.time(),
            input_text=input_text,
            model_id=model_id,
            metadata=metadata,
            parent_id=self.current_span.span_id if self.current_span else None,
        )
        
        # Handle nesting
        parent = self.current_span
        if parent:
            parent.children.append(span)
        else:
            self.traces.append(span)
        
        self.current_span = span
        
        try:
            yield span
            span.finish()
        except Exception as e:
            span.finish(error=str(e))
            raise
        finally:
            self.current_span = parent
            
            # Auto-export if configured
            if self.export_path and not parent:
                self._append_trace(span)
    
    def _append_trace(self, span: Span):
        """Append trace to export file."""
        with open(self.export_path, "a") as f:
            f.write(json.dumps(span.to_dict()) + "\n")
    
    def get_traces(self, limit: int = 100) -> List[Span]:
        """Get recent traces."""
        return self.traces[-limit:]
    
    def get_by_model(self, model_id: str) -> List[Span]:
        """Get traces for a specific model."""
        return [t for t in self.traces if t.model_id == model_id]
    
    def get_errors(self) -> List[Span]:
        """Get all error traces."""
        return [t for t in self.traces if t.status == "error"]
    
    def get_slow_traces(self, threshold_ms: float = 5000) -> List[Span]:
        """Get traces exceeding latency threshold."""
        return [t for t in self.traces if t.latency_ms > threshold_ms]
    
    def export(self, path: str, format: str = "jsonl"):
        """Export all traces to file."""
        path = Path(path)
        
        if format == "jsonl":
            with open(path, "w") as f:
                for trace in self.traces:
                    f.write(json.dumps(trace.to_dict()) + "\n")
        
        elif format == "json":
            with open(path, "w") as f:
                json.dump([t.to_dict() for t in self.traces], f, indent=2)
        
        else:
            raise ValueError(f"Unknown format: {format}")
    
    def load(self, path: str):
        """Load traces from file."""
        path = Path(path)
        
        with open(path) as f:
            for line in f:
                if line.strip():
                    data = json.loads(line)
                    # Reconstruct span (simplified)
                    span = Span(
                        span_id=data["span_id"],
                        name=data["name"],
                        start_time=data["start_time"],
                        end_time=data.get("end_time"),
                        input_text=data.get("input_text"),
                        output_text=data.get("output_text"),
                        model_id=data.get("model_id"),
                        tokens_in=data.get("tokens_in", 0),
                        tokens_out=data.get("tokens_out", 0),
                        latency_ms=data.get("latency_ms", 0),
                        status=data.get("status", "unknown"),
                        error=data.get("error"),
                        metadata=data.get("metadata", {}),
                    )
                    self.traces.append(span)
    
    def summary(self) -> Dict[str, Any]:
        """Get summary statistics."""
        if not self.traces:
            return {}
        
        total = len(self.traces)
        errors = len(self.get_errors())
        latencies = [t.latency_ms for t in self.traces if t.latency_ms > 0]
        
        return {
            "total_traces": total,
            "error_count": errors,
            "error_rate": errors / total if total > 0 else 0,
            "avg_latency_ms": sum(latencies) / len(latencies) if latencies else 0,
            "p50_latency_ms": sorted(latencies)[len(latencies)//2] if latencies else 0,
            "p99_latency_ms": sorted(latencies)[int(len(latencies)*0.99)] if latencies else 0,
            "total_tokens_in": sum(t.tokens_in for t in self.traces),
            "total_tokens_out": sum(t.tokens_out for t in self.traces),
        }
    
    def clear(self):
        """Clear all traces."""
        self.traces.clear()
