# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Reliability Index
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Any, Dict, List, Optional


class ReliabilityMetric(Enum):
    """Reliability metrics."""
    UPTIME = "uptime"
    MTBF = "mean_time_between_failures"
    MTTR = "mean_time_to_recovery"
    ERROR_RATE = "error_rate"
    SUCCESS_RATE = "success_rate"
    CONSISTENCY = "consistency"
    LATENCY_P50 = "latency_p50"
    LATENCY_P99 = "latency_p99"


@dataclass
class ReliabilityMeasurement:
    """A reliability measurement."""
    metric: ReliabilityMetric
    value: float
    unit: str = ""
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Context
    component: str = ""
    window: Optional[timedelta] = None


@dataclass
class ReliabilityReport:
    """Reliability report."""
    overall_index: float  # 0.0 to 1.0
    metrics: Dict[ReliabilityMetric, ReliabilityMeasurement] = field(default_factory=dict)
    
    # Status
    status: str = "healthy"  # healthy, degraded, critical
    issues: List[str] = field(default_factory=list)
    
    # Metadata
    computed_at: datetime = field(default_factory=datetime.utcnow)
    window: Optional[timedelta] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "overall_index": self.overall_index,
            "status": self.status,
            "metrics": {
                m.value: {
                    "value": v.value,
                    "unit": v.unit,
                }
                for m, v in self.metrics.items()
            },
            "issues": self.issues,
            "computed_at": self.computed_at.isoformat(),
        }


class ReliabilityIndex:
    """
    Computes reliability index for AI system components.
    
    Tracks:
    - Success rates
    - Error rates
    - Latency distributions
    - Consistency
    - Recovery times
    
    Example:
        index = ReliabilityIndex()
        
        # Record events
        index.record_success("llm_call", latency_ms=150)
        index.record_failure("llm_call", error="timeout")
        
        # Get report
        report = index.compute_report()
        print(f"Reliability: {report.overall_index:.2%}")
    """
    
    def __init__(self, window: timedelta = timedelta(hours=24)):
        """
        Initialize the reliability index.
        
        Args:
            window: Time window for calculations
        """
        self._window = window
        self._events: List[Dict[str, Any]] = []
        self._components: Dict[str, Dict] = {}
    
    def record_success(
        self,
        component: str,
        latency_ms: float = 0,
        metadata: Optional[Dict] = None,
    ) -> None:
        """
        Record a successful operation.
        
        Args:
            component: Component name
            latency_ms: Operation latency
            metadata: Additional metadata
        """
        self._events.append({
            "type": "success",
            "component": component,
            "latency_ms": latency_ms,
            "timestamp": datetime.utcnow(),
            "metadata": metadata or {},
        })
        
        self._update_component_stats(component, success=True, latency_ms=latency_ms)
    
    def record_failure(
        self,
        component: str,
        error: str = "",
        latency_ms: float = 0,
        metadata: Optional[Dict] = None,
    ) -> None:
        """
        Record a failed operation.
        
        Args:
            component: Component name
            error: Error description
            latency_ms: Operation latency
            metadata: Additional metadata
        """
        self._events.append({
            "type": "failure",
            "component": component,
            "error": error,
            "latency_ms": latency_ms,
            "timestamp": datetime.utcnow(),
            "metadata": metadata or {},
        })
        
        self._update_component_stats(component, success=False, latency_ms=latency_ms)
    
    def _update_component_stats(
        self,
        component: str,
        success: bool,
        latency_ms: float,
    ) -> None:
        """Update component statistics."""
        if component not in self._components:
            self._components[component] = {
                "successes": 0,
                "failures": 0,
                "latencies": [],
                "last_failure": None,
                "failure_times": [],
            }
        
        stats = self._components[component]
        
        if success:
            stats["successes"] += 1
        else:
            stats["failures"] += 1
            stats["last_failure"] = datetime.utcnow()
            stats["failure_times"].append(datetime.utcnow())
        
        stats["latencies"].append(latency_ms)
        
        # Keep only recent latencies
        if len(stats["latencies"]) > 1000:
            stats["latencies"] = stats["latencies"][-1000:]
    
    def _prune_old_events(self) -> None:
        """Remove events outside the window."""
        cutoff = datetime.utcnow() - self._window
        self._events = [
            e for e in self._events
            if e["timestamp"] > cutoff
        ]
    
    def compute_report(
        self,
        component: Optional[str] = None,
    ) -> ReliabilityReport:
        """
        Compute reliability report.
        
        Args:
            component: Specific component or None for all
            
        Returns:
            ReliabilityReport
        """
        self._prune_old_events()
        
        metrics = {}
        issues = []
        
        # Filter events
        if component:
            events = [e for e in self._events if e["component"] == component]
            components = {component: self._components.get(component, {})}
        else:
            events = self._events
            components = self._components
        
        # Calculate metrics
        total = len(events)
        successes = sum(1 for e in events if e["type"] == "success")
        failures = total - successes
        
        # Success rate
        success_rate = successes / total if total > 0 else 1.0
        metrics[ReliabilityMetric.SUCCESS_RATE] = ReliabilityMeasurement(
            metric=ReliabilityMetric.SUCCESS_RATE,
            value=success_rate,
            unit="ratio",
            window=self._window,
        )
        
        # Error rate
        error_rate = failures / total if total > 0 else 0.0
        metrics[ReliabilityMetric.ERROR_RATE] = ReliabilityMeasurement(
            metric=ReliabilityMetric.ERROR_RATE,
            value=error_rate,
            unit="ratio",
            window=self._window,
        )
        
        if error_rate > 0.1:
            issues.append(f"High error rate: {error_rate:.1%}")
        
        # Latency metrics
        latencies = [e["latency_ms"] for e in events if e["latency_ms"] > 0]
        if latencies:
            sorted_lat = sorted(latencies)
            p50_idx = int(len(sorted_lat) * 0.5)
            p99_idx = int(len(sorted_lat) * 0.99)
            
            metrics[ReliabilityMetric.LATENCY_P50] = ReliabilityMeasurement(
                metric=ReliabilityMetric.LATENCY_P50,
                value=sorted_lat[p50_idx],
                unit="ms",
            )
            
            metrics[ReliabilityMetric.LATENCY_P99] = ReliabilityMeasurement(
                metric=ReliabilityMetric.LATENCY_P99,
                value=sorted_lat[min(p99_idx, len(sorted_lat) - 1)],
                unit="ms",
            )
        
        # Compute overall index
        # Weight: success_rate (40%), low error rate (30%), latency (30%)
        overall = 0.0
        
        overall += success_rate * 0.4
        overall += (1 - error_rate) * 0.3
        
        if latencies:
            # Normalize latency (lower is better)
            avg_latency = sum(latencies) / len(latencies)
            latency_score = max(0, 1 - (avg_latency / 5000))  # 5s = 0
            overall += latency_score * 0.3
        else:
            overall += 0.3  # Default
        
        # Determine status
        if overall >= 0.9:
            status = "healthy"
        elif overall >= 0.7:
            status = "degraded"
        else:
            status = "critical"
            issues.append("Overall reliability below threshold")
        
        return ReliabilityReport(
            overall_index=overall,
            metrics=metrics,
            status=status,
            issues=issues,
            window=self._window,
        )
    
    def get_component_stats(self, component: str) -> Dict[str, Any]:
        """Get statistics for a component."""
        stats = self._components.get(component, {})
        
        total = stats.get("successes", 0) + stats.get("failures", 0)
        success_rate = stats.get("successes", 0) / total if total > 0 else 1.0
        
        latencies = stats.get("latencies", [])
        avg_latency = sum(latencies) / len(latencies) if latencies else 0
        
        return {
            "component": component,
            "total_operations": total,
            "success_rate": success_rate,
            "avg_latency_ms": avg_latency,
            "last_failure": stats.get("last_failure"),
        }
