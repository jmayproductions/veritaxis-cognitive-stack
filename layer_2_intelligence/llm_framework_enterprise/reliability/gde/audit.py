"""
Audit and Telemetry

Structured logging, metrics, and observability integrations.
Implements patterns from OBSERVABILITY.md.
"""

import json
import time
import logging
from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any
from enum import Enum

from gde.config import Severity, StrategyType
from gde.signals import RequestContext


class LogType(str, Enum):
    """Log event types from OBSERVABILITY.md"""
    DEGRADATION_DECISION = "degradation.decision"
    STRATEGY_EXECUTION = "degradation.strategy_execution"
    RECOVERY_EVENT = "degradation.recovery"
    CIRCUIT_BREAKER = "degradation.circuit_breaker"
    OVERRIDE_APPLIED = "degradation.override"
    LOOP_DETECTED = "degradation.loop_detected"
    AUDIT_TRAIL = "degradation.audit"


@dataclass
class DegradationEvent:
    """Structured log event for degradation decisions"""
    timestamp: float
    request_id: str
    user_id: Optional[str]
    tenant_id: Optional[str]
    
    event_type: LogType
    severity: Severity
    
    failure_class: Optional[str]
    strategy_id: Optional[StrategyType]
    decision_reason: str
    
    degradations_applied: list
    degradation_depth: int
    
    latency_ms: Optional[float] = None
    cost_usd: Optional[float] = None
    
    metadata: Dict[str, Any] = None
    
    def to_json(self) -> str:
        """Convert to JSON log line"""
        data = asdict(self)
        # Convert enums to strings
        data["event_type"] = self.event_type.value
        data["severity"] = self.severity.value
        if self.strategy_id:
            data["strategy_id"] = self.strategy_id.value
        return json.dumps(data)


@dataclass
class StrategyExecutionEvent:
    """Structured log event for strategy execution"""
    timestamp: float
    request_id: str
    strategy_id: StrategyType
    success: bool
    execution_time_ms: float
    error: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def to_json(self) -> str:
        data = asdict(self)
        data["strategy_id"] = self.strategy_id.value
        return json.dumps(data)


@dataclass
class RecoveryEvent:
    """Structured log event for recovery transitions"""
    timestamp: float
    failure_class: str
    from_state: str
    to_state: str
    reason: str
    circuit_breaker_stats: Dict[str, Any] = None
    
    def to_json(self) -> str:
        return json.dumps(asdict(self))


class MetricsCollector:
    """
    Metrics collector for Prometheus-style metrics.
    
    In production, this would integrate with actual Prometheus client.
    For now, maintains in-memory counters.
    """
    
    def __init__(self):
        self.counters: Dict[str, float] = {}
        self.histograms: Dict[str, list] = {}
        self.gauges: Dict[str, float] = {}
    
    def increment_counter(self, name: str, value: float = 1.0, labels: Optional[Dict] = None):
        """Increment a counter metric"""
        key = self._make_key(name, labels)
        self.counters[key] = self.counters.get(key, 0) + value
    
    def observe_histogram(self, name: str, value: float, labels: Optional[Dict] = None):
        """Record histogram observation"""
        key = self._make_key(name, labels)
        if key not in self.histograms:
            self.histograms[key] = []
        self.histograms[key].append(value)
    
    def set_gauge(self, name: str, value: float, labels: Optional[Dict] = None):
        """Set gauge value"""
        key = self._make_key(name, labels)
        self.gauges[key] = value
    
    def _make_key(self, name: str, labels: Optional[Dict]) -> str:
        """Create metric key with labels"""
        if not labels:
            return name
        label_str = ",".join(f"{k}={v}" for k, v in sorted(labels.items()))
        return f"{name}{{{label_str}}}"
    
    def get_metrics_snapshot(self) -> Dict[str, Any]:
        """Get snapshot of all metrics"""
        return {
            "counters": self.counters.copy(),
            "gauges": self.gauges.copy(),
            "histograms": {
                k: {
                    "count": len(v),
                    "sum": sum(v),
                    "min": min(v) if v else 0,
                    "max": max(v) if v else 0,
                    "avg": sum(v) / len(v) if v else 0
                }
                for k, v in self.histograms.items()
            }
        }


class AuditLogger:
    """
    Audit and telemetry logger implementing OBSERVABILITY.md patterns.
    
    Provides:
    - Structured JSON logging
    - Prometheus-style metrics
    - Request tracing support
    - User communication tracking
    """
    
    def __init__(self, logger_name: str = "graceful_degradation_engine"):
        self.logger = logging.getLogger(logger_name)
        self.logger.setLevel(logging.INFO)
        
        # JSON formatter for structured logs
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(message)s"))
        self.logger.addHandler(handler)
        
        self.metrics = MetricsCollector()
    
    def log_degradation_decision(
        self,
        context: RequestContext,
        failure_class: Optional[str],
        strategy_id: Optional[StrategyType],
        severity: Severity,
        reason: str,
        metadata: Optional[Dict] = None
    ):
        """Log degradation decision event"""
        event = DegradationEvent(
            timestamp=time.time(),
            request_id=context.request_id,
            user_id=context.user_id,
            tenant_id=context.tenant_id,
            event_type=LogType.DEGRADATION_DECISION,
            severity=severity,
            failure_class=failure_class,
            strategy_id=strategy_id,
            decision_reason=reason,
            degradations_applied=context.degradations_applied.copy(),
            degradation_depth=context.degradation_count(),
            latency_ms=context.elapsed_time_seconds * 1000,
            cost_usd=context.estimated_cost_usd,
            metadata=metadata or {}
        )
        
        self.logger.info(event.to_json())
        
        # Increment metrics
        self.metrics.increment_counter(
            "gde_degradation_decisions_total",
            labels={
                "severity": severity.value,
                "strategy": strategy_id.value if strategy_id else "none",
                "failure_class": failure_class or "none"
            }
        )
    
    def log_strategy_execution(
        self,
        request_id: str,
        strategy_id: StrategyType,
        success: bool,
        execution_time_ms: float,
        error: Optional[str] = None,
        metadata: Optional[Dict] = None
    ):
        """Log strategy execution event"""
        event = StrategyExecutionEvent(
            timestamp=time.time(),
            request_id=request_id,
            strategy_id=strategy_id,
            success=success,
            execution_time_ms=execution_time_ms,
            error=error,
            metadata=metadata or {}
        )
        
        self.logger.info(event.to_json())
        
        # Metrics
        self.metrics.increment_counter(
            "gde_strategy_executions_total",
            labels={
                "strategy": strategy_id.value,
                "success": str(success)
            }
        )
        
        self.metrics.observe_histogram(
            "gde_strategy_execution_duration_ms",
            execution_time_ms,
            labels={"strategy": strategy_id.value}
        )
        
        if not success:
            self.metrics.increment_counter(
                "gde_strategy_failures_total",
                labels={"strategy": strategy_id.value}
            )
    
    def log_recovery_event(
        self,
        failure_class: str,
        from_state: str,
        to_state: str,
        reason: str,
        circuit_stats: Optional[Dict] = None
    ):
        """Log recovery state transition"""
        event = RecoveryEvent(
            timestamp=time.time(),
            failure_class=failure_class,
            from_state=from_state,
            to_state=to_state,
            reason=reason,
            circuit_breaker_stats=circuit_stats
        )
        
        self.logger.info(event.to_json())
        
        self.metrics.increment_counter(
            "gde_recovery_events_total",
            labels={
                "failure_class": failure_class,
                "from_state": from_state,
                "to_state": to_state
            }
        )
    
    def log_circuit_breaker_state(
        self,
        name: str,
        state: str,
        failure_count: int,
        cooldown_remaining: float
    ):
        """Log circuit breaker state change"""
        log_data = {
            "timestamp": time.time(),
            "event_type": LogType.CIRCUIT_BREAKER.value,
            "circuit_name": name,
            "state": state,
            "failure_count": failure_count,
            "cooldown_remaining_seconds": cooldown_remaining
        }
        
        self.logger.info(json.dumps(log_data))
        
        self.metrics.set_gauge(
            "gde_circuit_breaker_state",
            1 if state == "open" else 0,
            labels={"circuit": name}
        )
    
    def log_loop_detected(
        self,
        context: RequestContext,
        repeated_strategy: str
    ):
        """Log degradation loop detection"""
        log_data = {
            "timestamp": time.time(),
            "event_type": LogType.LOOP_DETECTED.value,
            "request_id": context.request_id,
            "degradations_applied": context.degradations_applied,
            "repeated_strategy": repeated_strategy,
            "severity": Severity.P0.value
        }
        
        self.logger.error(json.dumps(log_data))
        
        self.metrics.increment_counter(
            "gde_loops_detected_total",
            labels={"repeated_strategy": repeated_strategy}
        )
    
    def log_override_applied(
        self,
        context: RequestContext,
        override_type: str,
        original_strategy: Optional[str],
        override_strategy: Optional[str]
    ):
        """Log manual override application"""
        log_data = {
            "timestamp": time.time(),
            "event_type": LogType.OVERRIDE_APPLIED.value,
            "request_id": context.request_id,
            "override_type": override_type,
            "original_strategy": original_strategy,
            "override_strategy": override_strategy
        }
        
        self.logger.info(json.dumps(log_data))
        
        self.metrics.increment_counter(
            "gde_overrides_applied_total",
            labels={"override_type": override_type}
        )
    
    def record_request_latency(self, latency_ms: float, degraded: bool):
        """Record request latency"""
        self.metrics.observe_histogram(
            "gde_request_duration_ms",
            latency_ms,
            labels={"degraded": str(degraded)}
        )
    
    def record_cost(self, cost_usd: float, tier: str):
        """Record request cost"""
        self.metrics.observe_histogram(
            "gde_request_cost_usd",
            cost_usd,
            labels={"tier": tier}
        )
        
        self.metrics.increment_counter(
            "gde_total_cost_usd",
            cost_usd,
            labels={"tier": tier}
        )
    
    def update_active_degradations(self, count: int):
        """Update gauge of active degradations"""
        self.metrics.set_gauge("gde_active_degradations", count)
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get metrics snapshot for exposure endpoint"""
        return self.metrics.get_metrics_snapshot()


# Global logger instance for convenience
_global_logger = AuditLogger()


def audit_log(event_type: str, data: Dict[str, Any]):
    """
    Convenience function for simple audit logging.
    
    For router and other components that need simple logging
    without full context management.
    """
    log_entry = {
        "type": event_type,
        "timestamp": time.time(),
        "data": data
    }
    _global_logger.logger.info(json.dumps(log_entry))


def audit_metric(metric_name: str, value: float, labels: Optional[Dict[str, str]] = None):
    """
    Convenience function for recording metrics.
    
    For router and other components that need simple metric recording.
    """
    if isinstance(value, (int, float)):
        _global_logger.metrics.increment_counter(metric_name, value, labels or {})
