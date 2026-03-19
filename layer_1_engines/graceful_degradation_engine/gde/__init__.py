"""
Graceful Degradation Engine (GDE) v1.7

A production-ready reliability module for LLM SaaS, APIs, and AI tools.
Ensures systems never hard-crash unless explicitly configured to do so.

Features:
- Core degradation engine with strategy execution
- FastAPI middleware integration
- LLM router with provider abstraction
- YAML-based configuration with hot reload
- Chaos testing for quantitative resilience validation
- Multi-tenant control with budgets, fairness, and SLA awareness
- Production observability (Prometheus, OpenTelemetry, structured logs)

Usage:
    from gde import GracefulDegradationEngine, EngineConfig
    
    engine = GracefulDegradationEngine(EngineConfig.default_config())
    result = engine.handle_request(request_id, request_payload, user_id)
"""

__version__ = "1.7.0"
__author__ = "Reliability Engineering Team"

# Main engine - most users only need this
from gde.engine import GracefulDegradationEngine

# Configuration
from gde.config import (
    EngineConfig,
    DegradationPolicy,
    Severity,
    Priority,
    SubscriptionTier,
    StrategyType,
    ModelEndpoint,
    FeatureDefinition,
    HealthCheckConfig,
    ThresholdConfig,
    CircuitBreakerConfig,
    RecoveryConfig,
    SubscriptionTierConfig,
)

# Signals
from gde.signals import (
    SystemSignals,
    HealthStatus,
    ModelHealth,
    CacheStatus,
    QueueStatus,
    RequestContext,
    SignalCollector,
)

# Decisions
from gde.decisions import (
    DecisionEngine,
    Decision,
    FailureClass,
    assess_severity,
)

# Strategies
from gde.strategies import (
    StrategyExecutor,
    StrategyResult,
    get_executor,
)

# Recovery
from gde.recovery import (
    RecoveryManager,
    CircuitBreaker,
    CircuitState,
    RecoveryCondition,
)

# Audit
from gde.audit import (
    AuditLogger,
    DegradationEvent,
    StrategyExecutionEvent,
    RecoveryEvent,
    MetricsCollector,
    LogType,
)

# FastAPI Integration (optional)
try:
    from gde.middleware import GracefulDegradationMiddleware
    from gde.fastapi_integration import (
        attach_graceful_degradation,
        add_observability_endpoints,
    )
    _HAS_FASTAPI = True
except ImportError:
    _HAS_FASTAPI = False
    GracefulDegradationMiddleware = None
    attach_graceful_degradation = None
    add_observability_endpoints = None

# Router and Providers (always available)
from gde.router import LLMRouter, RoutingPolicy
from gde.providers import (
    LLMProvider,
    ProviderHealth,
    ProviderMetrics,
    OpenAIProvider,
    AnthropicProvider,
    LocalProvider,
)

# YAML Configuration (optional - requires PyYAML)
try:
    from gde.config_loader import YAMLConfigLoader, ConfigValidationError
    from gde.watcher import ConfigWatcher
    _HAS_YAML = True
except ImportError:
    _HAS_YAML = False
    YAMLConfigLoader = None
    ConfigValidationError = None
    ConfigWatcher = None

# Chaos Testing
from gde.chaos import (
    ChaosRunner,
    ChaosResult,
    SCENARIOS,
    resilience_score,
    score_with_details,
)

# Multi-Tenant Control
from gde.tenants import (
    TenantProfile,
    TenantRegistry,
)
from gde.budgets import (
    BudgetTracker,
    BudgetManager,
    BudgetSnapshot,
)
from gde.fairness import (
    FairnessPolicy,
    FairnessMetrics,
    LoadCalculator,
    enforce_fairness,
)
from gde.tenancy_engine import (
    TenantAwareEngine,
)

# Observability
from gde.observability import (
    instrument_engine,
    instrument_tenant_engine,
    get_metrics_app,
    record_evaluation,
    record_degradation,
    record_latency,
    record_cost,
    set_global_load,
    set_resilience_score,
    GDESpan,
    trace_evaluation,
    get_correlation_id,
    structured_log,
    log_decision,
    log_degradation as log_degradation_event,
    log_error,
)

__all__ = [
    # Core
    "GracefulDegradationEngine",
    
    # Config
    "EngineConfig",
    "DegradationPolicy",
    "Severity",
    "Priority",
    "SubscriptionTier",
    "StrategyType",
    "ModelEndpoint",
    "FeatureDefinition",
    "HealthCheckConfig",
    "ThresholdConfig",
    "CircuitBreakerConfig",
    "RecoveryConfig",
    "SubscriptionTierConfig",
    
    # Signals
    "SystemSignals",
    "HealthStatus",
    "ModelHealth",
    "CacheStatus",
    "QueueStatus",
    "RequestContext",
    "SignalCollector",
    
    # Decisions
    "DecisionEngine",
    "Decision",
    "FailureClass",
    "assess_severity",
    
    # Strategies
    "StrategyExecutor",
    "StrategyResult",
    "get_executor",
    
    # Recovery
    "RecoveryManager",
    "CircuitBreaker",
    "CircuitState",
    "RecoveryCondition",
    
    # Audit
    "AuditLogger",
    
    # YAML Configuration (if available)
    "YAMLConfigLoader",
    "ConfigValidationError",
    "ConfigWatcher",
    
    # Chaos Testing
    "ChaosRunner",
    "ChaosResult",
    "SCENARIOS",
    "resilience_score",
    "score_with_details",
    "DegradationEvent",
    "StrategyExecutionEvent",
    "RecoveryEvent",
    "MetricsCollector",
    "LogType",
    
    # Multi-Tenant Control
    "TenantProfile",
    "TenantRegistry",
    "BudgetTracker",
    "BudgetManager",
    "BudgetSnapshot",
    "FairnessPolicy",
    "FairnessMetrics",
    "LoadCalculator",
    "enforce_fairness",
    "TenantAwareEngine",
    
    # Observability
    "instrument_engine",
    "instrument_tenant_engine",
    "get_metrics_app",
    "record_evaluation",
    "record_degradation",
    "record_latency",
    "record_cost",
    "set_global_load",
    "set_resilience_score",
    "GDESpan",
    "trace_evaluation",
    "get_correlation_id",
    "structured_log",
    "log_decision",
    "log_degradation_event",
    "log_error",
    "FairnessMetrics",
    "LoadCalculator",
    "enforce_fairness",
    "TenantAwareEngine",
    
    # FastAPI Integration (if available)
    "GracefulDegradationMiddleware",
    "attach_graceful_degradation",
    "add_observability_endpoints",
    
    # Router and Providers
    "LLMRouter",
    "RoutingPolicy",
    "LLMProvider",
    "ProviderHealth",
    "ProviderMetrics",
    "OpenAIProvider",
    "AnthropicProvider",
    "LocalProvider",
]