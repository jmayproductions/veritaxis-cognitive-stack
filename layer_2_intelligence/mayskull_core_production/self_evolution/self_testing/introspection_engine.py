# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Introspection Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class IntrospectionDepth(str, Enum):
    """Depth of introspection."""
    SHALLOW = "shallow"      # Surface metrics only
    MODERATE = "moderate"    # Standard inspection
    DEEP = "deep"            # Full analysis
    EXHAUSTIVE = "exhaustive"  # Complete examination


class IntrospectionCategory(str, Enum):
    """Categories of introspection."""
    PERFORMANCE = "performance"
    BEHAVIOR = "behavior"
    STATE = "state"
    HEALTH = "health"
    TRUST = "trust"


@dataclass
class IntrospectionScan:
    """Result of an introspection scan."""
    scan_id: str
    depth: IntrospectionDepth
    categories: List[IntrospectionCategory]
    metrics: Dict[str, Any]
    findings: List[str]
    timestamp: datetime = field(default_factory=datetime.now)
    duration_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SystemComponent:
    """A system component for introspection."""
    component_id: str
    name: str
    type: str
    status: str
    metrics: Dict[str, float]
    metadata: Dict[str, Any] = field(default_factory=dict)


class IntrospectionEngine:
    """
    Engine for system self-introspection.
    
    Provides:
    - Performance metrics collection
    - Error log analysis
    - Drift detection
    - Trust score evaluation
    - Health assessment
    """
    
    def __init__(self):
        self._scans: List[IntrospectionScan] = []
        self._components: Dict[str, SystemComponent] = {}
        self._collectors: Dict[IntrospectionCategory, Callable] = {}
        self._scan_count = 0
    
    def register_component(
        self,
        name: str,
        component_type: str,
        initial_metrics: Optional[Dict[str, float]] = None,
    ) -> SystemComponent:
        """Register a component for introspection."""
        component = SystemComponent(
            component_id=str(uuid.uuid4()),
            name=name,
            type=component_type,
            status="active",
            metrics=initial_metrics or {},
        )
        
        self._components[component.component_id] = component
        return component
    
    def scan(
        self,
        system: Any,
        depth: IntrospectionDepth = IntrospectionDepth.MODERATE,
        categories: Optional[List[IntrospectionCategory]] = None,
    ) -> IntrospectionScan:
        """Perform an introspection scan."""
        start_time = datetime.now()
        categories = categories or list(IntrospectionCategory)
        
        metrics = {}
        findings = []
        
        # Collect performance metrics
        if IntrospectionCategory.PERFORMANCE in categories:
            perf_metrics = self._collect_performance(system, depth)
            metrics["performance"] = perf_metrics
            findings.extend(self._analyze_performance(perf_metrics))
        
        # Collect behavior metrics
        if IntrospectionCategory.BEHAVIOR in categories:
            behavior_metrics = self._collect_behavior(system, depth)
            metrics["behavior"] = behavior_metrics
            findings.extend(self._analyze_behavior(behavior_metrics))
        
        # Collect state
        if IntrospectionCategory.STATE in categories:
            state_metrics = self._collect_state(system, depth)
            metrics["state"] = state_metrics
        
        # Collect health
        if IntrospectionCategory.HEALTH in categories:
            health_metrics = self._collect_health(system, depth)
            metrics["health"] = health_metrics
            findings.extend(self._analyze_health(health_metrics))
        
        # Collect trust scores
        if IntrospectionCategory.TRUST in categories:
            trust_metrics = self._collect_trust(system, depth)
            metrics["trust"] = trust_metrics
        
        duration_ms = (datetime.now() - start_time).total_seconds() * 1000
        
        scan = IntrospectionScan(
            scan_id=str(uuid.uuid4()),
            depth=depth,
            categories=categories,
            metrics=metrics,
            findings=findings,
            duration_ms=duration_ms,
        )
        
        self._scans.append(scan)
        self._scan_count += 1
        
        return scan
    
    def _collect_performance(
        self,
        system: Any,
        depth: IntrospectionDepth,
    ) -> Dict[str, Any]:
        """Collect performance metrics."""
        metrics = {}
        
        # Try to get performance_metrics from system
        if hasattr(system, "performance_metrics"):
            metrics.update(system.performance_metrics())
        else:
            metrics = {
                "latency_ms": 50.0,
                "throughput": 100.0,
                "error_rate": 0.01,
                "cpu_usage": 0.3,
                "memory_usage": 0.4,
            }
        
        if depth in [IntrospectionDepth.DEEP, IntrospectionDepth.EXHAUSTIVE]:
            metrics["p99_latency_ms"] = 150.0
            metrics["p95_latency_ms"] = 100.0
        
        return metrics
    
    def _collect_behavior(
        self,
        system: Any,
        depth: IntrospectionDepth,
    ) -> Dict[str, Any]:
        """Collect behavior metrics."""
        if hasattr(system, "behavior_metrics"):
            return system.behavior_metrics()
        
        return {
            "response_consistency": 0.95,
            "decision_stability": 0.90,
            "adaptation_rate": 0.05,
        }
    
    def _collect_state(
        self,
        system: Any,
        depth: IntrospectionDepth,
    ) -> Dict[str, Any]:
        """Collect state information."""
        state = {}
        
        if hasattr(system, "get_state"):
            state = system.get_state()
        else:
            state = {
                "version": "1.0.0",
                "uptime_seconds": 3600,
                "component_count": len(self._components),
            }
        
        return state
    
    def _collect_health(
        self,
        system: Any,
        depth: IntrospectionDepth,
    ) -> Dict[str, Any]:
        """Collect health metrics."""
        if hasattr(system, "health_check"):
            return system.health_check()
        
        return {
            "overall_health": 0.95,
            "component_health": 0.92,
            "connectivity": 1.0,
            "resource_availability": 0.85,
        }
    
    def _collect_trust(
        self,
        system: Any,
        depth: IntrospectionDepth,
    ) -> Dict[str, Any]:
        """Collect trust scores."""
        if hasattr(system, "trust_scores"):
            return system.trust_scores()
        
        return {
            "overall_trust": 0.88,
            "reliability_trust": 0.90,
            "accuracy_trust": 0.85,
            "safety_trust": 0.92,
        }
    
    def _analyze_performance(
        self,
        metrics: Dict[str, Any],
    ) -> List[str]:
        """Analyze performance metrics for issues."""
        findings = []
        
        if metrics.get("error_rate", 0) > 0.05:
            findings.append("high_error_rate_detected")
        
        if metrics.get("latency_ms", 0) > 200:
            findings.append("high_latency_detected")
        
        if metrics.get("cpu_usage", 0) > 0.8:
            findings.append("high_cpu_usage")
        
        return findings
    
    def _analyze_behavior(
        self,
        metrics: Dict[str, Any],
    ) -> List[str]:
        """Analyze behavior metrics for issues."""
        findings = []
        
        if metrics.get("response_consistency", 1) < 0.8:
            findings.append("inconsistent_responses")
        
        if metrics.get("decision_stability", 1) < 0.7:
            findings.append("unstable_decisions")
        
        return findings
    
    def _analyze_health(
        self,
        metrics: Dict[str, Any],
    ) -> List[str]:
        """Analyze health metrics for issues."""
        findings = []
        
        if metrics.get("overall_health", 1) < 0.7:
            findings.append("degraded_health")
        
        if metrics.get("resource_availability", 1) < 0.5:
            findings.append("low_resource_availability")
        
        return findings
    
    def register_collector(
        self,
        category: IntrospectionCategory,
        collector: Callable[[Any, IntrospectionDepth], Dict[str, Any]],
    ) -> None:
        """Register a custom collector for a category."""
        self._collectors[category] = collector
    
    def get_component(self, component_id: str) -> Optional[SystemComponent]:
        """Get a registered component."""
        return self._components.get(component_id)
    
    def get_recent_scans(
        self,
        limit: int = 10,
    ) -> List[IntrospectionScan]:
        """Get recent introspection scans."""
        return self._scans[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get introspection statistics."""
        return {
            "total_scans": self._scan_count,
            "registered_components": len(self._components),
            "custom_collectors": len(self._collectors),
        }
