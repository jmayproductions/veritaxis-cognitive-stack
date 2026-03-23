# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Observability Package
# ═══════════════════════════════════════════════════════════════════════════════

"""
Observability Systems

This package provides:
- Structured logging
- Distributed tracing
- Metrics collection
- Health monitoring
- Alerting system
- Cost tracking & budget management
- Drift detection & model health monitoring
- Production monitoring & data flywheel
"""

from .logger import StructuredLogger, LogLevel, LogEntry
from .tracer import (
    Tracer,
    Span,
    SpanContext,
    SpanStatus,
    SpanType,
    TraceTree,
    get_correlation_id,
    inject_correlation_id,
    extract_correlation_id,
)
from .metrics import MetricsCollector, Counter, Gauge, Histogram
from .health import (
    HealthChecker,
    HealthStatus,
    HealthCheck,
    ComponentHealth,
    SystemHealth,
    ProbeType,
)
from .alerts import (
    AlertManager,
    Alert,
    AlertRule,
    AlertSeverity,
    AlertState,
    RuleType,
    ThresholdRule,
    RateRule,
    AnomalyRule,
    AnomalyMethod,
)

# Phase 8: Cost Tracking
from .cost_tracking import (
    ModelProvider,
    ModelPricing,
    TokenUsage,
    CostEstimate,
    BudgetAlert,
    CostTracker,
)

# Phase 8: Drift Detection & Model Health
from .drift_detection import (
    DriftSeverity,
    DriftMetricType,
    TriggerType,
    ConfidenceSnapshot,
    DriftSignal,
    ModelHealthScore,
    RetrainTrigger,
    DriftDetector,
    ModelHealthMonitor,
)

# Phase 8: Production Monitoring & Data Flywheel
from .production_monitor import ProductionMonitor

# Phase 8: Cost-Aware Routing
from .cost_aware_routing import (
    CostStrategy,
    BudgetEnforcementLevel,
    CostRoutingConfig,
    ModelCandidate,
    CostAwareRouter,
)

# Phase 8: Dataset Collection for Retraining
from .dataset_collection import (
    DatasetFormat,
    QualityThreshold,
    DataSplit,
    TrainingExample,
    DatasetStats,
    DataQualityConfig,
    DatasetCollector,
)

# Phase 5: Reliability exports
from ..reliability import (
    CircuitBreaker,
    CircuitState,
    RateLimiter,
    TokenBucketLimiter,
    SlidingWindowLimiter,
    FixedWindowLimiter,
    BackpressureHandler,
    LoadShedder,
    AdaptiveThrottler,
)

# Phase 5: Metrics exports
from ..metrics import (
    MetricsRegistry,
    Counter as PrometheusCounter,
    Gauge as PrometheusGauge,
    Histogram as PrometheusHistogram,
)

# Phase 5: Profiling exports
from ..profiling import (
    profile_function,
    time_function,
    ProfileReport,
    PerformanceTracker,
)

__all__ = [
    # Logging
    "StructuredLogger",
    "LogLevel",
    "LogEntry",
    # Tracing
    "Tracer",
    "Span",
    "SpanContext",
    "SpanStatus",
    "SpanType",
    "TraceTree",
    "get_correlation_id",
    "inject_correlation_id",
    "extract_correlation_id",
    # Metrics
    "MetricsCollector",
    "Counter",
    "Gauge",
    "Histogram",
    # Health
    "HealthChecker",
    "HealthStatus",
    "HealthCheck",
    "ComponentHealth",
    "SystemHealth",
    "ProbeType",
    # Alerts
    "AlertManager",
    "Alert",
    "AlertRule",
    "AlertSeverity",
    "AlertState",
    "RuleType",
    "ThresholdRule",
    "RateRule",
    "AnomalyRule",
    "AnomalyMethod",
    # Cost Tracking (Phase 8)
    "ModelProvider",
    "ModelPricing",
    "TokenUsage",
    "CostEstimate",
    "BudgetAlert",
    "CostTracker",
    # Drift Detection (Phase 8)
    "DriftSeverity",
    "DriftMetricType",
    "TriggerType",
    "ConfidenceSnapshot",
    "DriftSignal",
    "ModelHealthScore",
    "RetrainTrigger",
    "DriftDetector",
    "ModelHealthMonitor",
    # Production Monitoring (Phase 8)
    "ProductionMonitor",
    # Cost-Aware Routing (Phase 8)
    "CostStrategy",
    "BudgetEnforcementLevel",
    "CostRoutingConfig",
    "ModelCandidate",
    "CostAwareRouter",
    # Dataset Collection (Phase 8)
    "DatasetFormat",
    "QualityThreshold",
    "DataSplit",
    "TrainingExample",
    "DatasetStats",
    "DataQualityConfig",
    "DatasetCollector",
    # Reliability (Phase 5)
    "CircuitBreaker",
    "CircuitState",
    "RateLimiter",
    "TokenBucketLimiter",
    "SlidingWindowLimiter",
    "FixedWindowLimiter",
    "BackpressureHandler",
    "LoadShedder",
    "AdaptiveThrottler",
    # Prometheus Metrics (Phase 5)
    "MetricsRegistry",
    "PrometheusCounter",
    "PrometheusGauge",
    "PrometheusHistogram",
    # Profiling (Phase 5)
    "profile_function",
    "time_function",
    "ProfileReport",
    "PerformanceTracker",
]
