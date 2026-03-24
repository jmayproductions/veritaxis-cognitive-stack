"""
Observability Module - Prometheus, OpenTelemetry, Structured Logging

Provides production-grade observability with:
- Prometheus metrics (SLO/SLA-ready, low cardinality)
- OpenTelemetry traces (per request, per decision)
- Structured JSON logs with correlation IDs
- Guarded cardinality (won't melt Prometheus)

Usage:
    from gde.observability import instrument_engine, get_metrics_app
    
    # Instrument engine
    engine = GracefulDegradationEngine(config)
    instrument_engine(engine)
    
    # Expose metrics endpoint
    app.mount("/metrics", get_metrics_app())
"""

from gde.observability.metrics import (
    get_metrics_app,
    record_evaluation,
    record_degradation,
    record_latency,
    record_cost,
    set_global_load,
    set_resilience_score,
    record_tenant_budget,
    record_fairness_action,
)

from gde.observability.tracing import (
    GDESpan,
    trace_evaluation,
    trace_strategy_execution,
    get_correlation_id,
)

from gde.observability.logging import (
    structured_log,
    log_decision,
    log_degradation,
    log_error,
    log_tenant_action,
)

from gde.observability.instrumentation import (
    instrument_engine,
    instrument_tenant_engine,
)

__all__ = [
    # Metrics
    "get_metrics_app",
    "record_evaluation",
    "record_degradation",
    "record_latency",
    "record_cost",
    "set_global_load",
    "set_resilience_score",
    "record_tenant_budget",
    "record_fairness_action",
    
    # Tracing
    "GDESpan",
    "trace_evaluation",
    "trace_strategy_execution",
    "get_correlation_id",
    
    # Logging
    "structured_log",
    "log_decision",
    "log_degradation",
    "log_error",
    "log_tenant_action",
    
    # Instrumentation
    "instrument_engine",
    "instrument_tenant_engine",
]
