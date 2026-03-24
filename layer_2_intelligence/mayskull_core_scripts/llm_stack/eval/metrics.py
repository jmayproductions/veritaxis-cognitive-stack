"""
Metrics Collector
==================

Collect and aggregate LLM metrics for monitoring.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
import time
import json
from pathlib import Path
from collections import defaultdict


@dataclass
class Metric:
    """A single metric data point."""
    name: str
    value: float
    timestamp: float
    labels: Dict[str, str] = field(default_factory=dict)


class MetricsCollector:
    """
    Collect LLM operational metrics.
    
    Tracks:
    - Request latency (by model, endpoint)
    - Token usage (input, output)
    - Error rates
    - Cache hit rates
    - Model usage distribution
    
    Usage:
        metrics = MetricsCollector()
        
        # Record metrics
        metrics.record_latency("gpt-4o", 1500)
        metrics.record_tokens("gpt-4o", input=100, output=200)
        metrics.record_error("gpt-4o", "timeout")
        
        # Get summary
        summary = metrics.summary()
        
        # Export for Prometheus
        metrics.export_prometheus("metrics.prom")
    """
    
    def __init__(self, window_seconds: int = 3600):
        self.window_seconds = window_seconds
        self.metrics: List[Metric] = []
        
        # Aggregates
        self._latencies: Dict[str, List[float]] = defaultdict(list)
        self._tokens_in: Dict[str, int] = defaultdict(int)
        self._tokens_out: Dict[str, int] = defaultdict(int)
        self._requests: Dict[str, int] = defaultdict(int)
        self._errors: Dict[str, int] = defaultdict(int)
        self._cache_hits: int = 0
        self._cache_misses: int = 0
    
    def record_latency(self, model: str, latency_ms: float):
        """Record request latency."""
        self._latencies[model].append(latency_ms)
        self._requests[model] += 1
        
        self.metrics.append(Metric(
            name="llm_request_latency_ms",
            value=latency_ms,
            timestamp=time.time(),
            labels={"model": model},
        ))
    
    def record_tokens(self, model: str, input: int = 0, output: int = 0):
        """Record token usage."""
        self._tokens_in[model] += input
        self._tokens_out[model] += output
        
        self.metrics.append(Metric(
            name="llm_tokens_total",
            value=input + output,
            timestamp=time.time(),
            labels={"model": model, "direction": "total"},
        ))
    
    def record_error(self, model: str, error_type: str = "unknown"):
        """Record an error."""
        self._errors[model] += 1
        
        self.metrics.append(Metric(
            name="llm_errors_total",
            value=1,
            timestamp=time.time(),
            labels={"model": model, "error_type": error_type},
        ))
    
    def record_cache_hit(self):
        """Record cache hit."""
        self._cache_hits += 1
    
    def record_cache_miss(self):
        """Record cache miss."""
        self._cache_misses += 1
    
    def summary(self) -> Dict[str, Any]:
        """Get summary statistics."""
        models_summary = {}
        
        for model in set(list(self._latencies.keys()) + list(self._requests.keys())):
            latencies = self._latencies.get(model, [])
            
            models_summary[model] = {
                "requests": self._requests.get(model, 0),
                "errors": self._errors.get(model, 0),
                "error_rate": (
                    self._errors.get(model, 0) / self._requests.get(model, 1)
                    if self._requests.get(model, 0) > 0 else 0
                ),
                "tokens_in": self._tokens_in.get(model, 0),
                "tokens_out": self._tokens_out.get(model, 0),
                "avg_latency_ms": sum(latencies) / len(latencies) if latencies else 0,
                "p50_latency_ms": sorted(latencies)[len(latencies)//2] if latencies else 0,
                "p99_latency_ms": (
                    sorted(latencies)[int(len(latencies)*0.99)]
                    if latencies else 0
                ),
            }
        
        total_requests = sum(self._requests.values())
        total_errors = sum(self._errors.values())
        
        return {
            "total_requests": total_requests,
            "total_errors": total_errors,
            "overall_error_rate": total_errors / total_requests if total_requests > 0 else 0,
            "total_tokens_in": sum(self._tokens_in.values()),
            "total_tokens_out": sum(self._tokens_out.values()),
            "cache_hit_rate": (
                self._cache_hits / (self._cache_hits + self._cache_misses)
                if (self._cache_hits + self._cache_misses) > 0 else 0
            ),
            "models": models_summary,
        }
    
    def export_prometheus(self, path: str):
        """Export metrics in Prometheus format."""
        lines = []
        
        # Aggregate by metric name
        for model, latencies in self._latencies.items():
            if latencies:
                avg = sum(latencies) / len(latencies)
                lines.append(f'llm_request_latency_avg{{model="{model}"}} {avg:.2f}')
        
        for model, count in self._requests.items():
            lines.append(f'llm_requests_total{{model="{model}"}} {count}')
        
        for model, count in self._errors.items():
            lines.append(f'llm_errors_total{{model="{model}"}} {count}')
        
        for model, tokens in self._tokens_in.items():
            lines.append(f'llm_tokens_in_total{{model="{model}"}} {tokens}')
        
        for model, tokens in self._tokens_out.items():
            lines.append(f'llm_tokens_out_total{{model="{model}"}} {tokens}')
        
        lines.append(f'llm_cache_hits_total {self._cache_hits}')
        lines.append(f'llm_cache_misses_total {self._cache_misses}')
        
        with open(path, "w") as f:
            f.write("\n".join(lines))
    
    def export_json(self, path: str):
        """Export all metrics as JSON."""
        data = {
            "summary": self.summary(),
            "metrics": [
                {
                    "name": m.name,
                    "value": m.value,
                    "timestamp": m.timestamp,
                    "labels": m.labels,
                }
                for m in self.metrics[-1000:]  # Last 1000 metrics
            ]
        }
        
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
    
    def reset(self):
        """Reset all metrics."""
        self.metrics.clear()
        self._latencies.clear()
        self._tokens_in.clear()
        self._tokens_out.clear()
        self._requests.clear()
        self._errors.clear()
        self._cache_hits = 0
        self._cache_misses = 0
    
    def prune_old(self):
        """Remove metrics outside the time window."""
        cutoff = time.time() - self.window_seconds
        self.metrics = [m for m in self.metrics if m.timestamp > cutoff]
