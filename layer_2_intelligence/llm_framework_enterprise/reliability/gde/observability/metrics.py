"""
Prometheus Metrics - Low Cardinality, High Signal

CRITICAL CARDINALITY RULES (DO NOT BREAK):
- Never label metrics with: tenant_id, request_id, user_id, error_message, free text
- Use bounded enums only (strategy names, severity levels)
- Put high-cardinality data in logs/traces only

This keeps Prometheus from exploding and your SRE team from hunting you down.
"""

from typing import Optional

# Prometheus is optional
try:
    from prometheus_client import Counter, Histogram, Gauge, make_asgi_app
    _HAS_PROMETHEUS = True
except ImportError:
    _HAS_PROMETHEUS = False
    Counter = None
    Histogram = None
    Gauge = None
    make_asgi_app = None


class NoOpMetric:
    """No-op metric when prometheus_client not installed"""
    def inc(self, *args, **kwargs):
        pass
    
    def observe(self, *args, **kwargs):
        pass
    
    def set(self, *args, **kwargs):
        pass
    
    def labels(self, *args, **kwargs):
        return self


# ---- Core Counters ----

if _HAS_PROMETHEUS:
    gde_evaluations_total = Counter(
        "gde_evaluations_total",
        "Total GDE evaluations performed",
    )
    
    gde_degradations_total = Counter(
        "gde_degradations_total",
        "Total degradation actions taken",
        ["strategy"],  # Bounded enum - safe for cardinality
    )
    
    gde_recoveries_total = Counter(
        "gde_recoveries_total",
        "Total recovery actions completed",
        ["strategy"],  # Bounded enum
    )
else:
    gde_evaluations_total = NoOpMetric()
    gde_degradations_total = NoOpMetric()
    gde_recoveries_total = NoOpMetric()


# ---- Latency & Cost ----

if _HAS_PROMETHEUS:
    gde_latency_ms = Histogram(
        "gde_latency_ms",
        "Observed request latency (ms)",
        buckets=(50, 100, 250, 500, 1000, 2000, 5000, 10000),
    )
    
    gde_cost_usd = Histogram(
        "gde_cost_usd",
        "Observed request cost (USD)",
        buckets=(0.001, 0.01, 0.05, 0.1, 0.5, 1, 2, 5, 10, 50),
    )
    
    gde_decision_latency_ms = Histogram(
        "gde_decision_latency_ms",
        "Time spent in decision engine (ms)",
        buckets=(1, 5, 10, 25, 50, 100, 250, 500),
    )
else:
    gde_latency_ms = NoOpMetric()
    gde_cost_usd = NoOpMetric()
    gde_decision_latency_ms = NoOpMetric()


# ---- System Health ----

if _HAS_PROMETHEUS:
    gde_global_load = Gauge(
        "gde_global_load",
        "Global system load (0.0-1.0)",
    )
    
    gde_resilience_score = Gauge(
        "gde_resilience_score",
        "Latest chaos resilience score (0-100)",
    )
    
    gde_circuit_breaker_state = Gauge(
        "gde_circuit_breaker_state",
        "Circuit breaker state (0=closed, 1=half_open, 2=open)",
        ["circuit"],  # Circuit name
    )
else:
    gde_global_load = NoOpMetric()
    gde_resilience_score = NoOpMetric()
    gde_circuit_breaker_state = NoOpMetric()


# ---- Multi-Tenant Metrics (Aggregated Only) ----

if _HAS_PROMETHEUS:
    gde_tenant_budgets_exceeded = Counter(
        "gde_tenant_budgets_exceeded",
        "Total tenant budget violations",
        ["tier"],  # FREE, PREMIUM, ENTERPRISE - bounded
    )
    
    gde_fairness_degradations = Counter(
        "gde_fairness_degradations",
        "Total fairness-based degradations",
        ["tier"],  # Bounded
    )
    
    gde_tenant_strategy_blocked = Counter(
        "gde_tenant_strategy_blocked",
        "Strategies blocked by tenant policy",
        ["strategy"],  # Bounded
    )
else:
    gde_tenant_budgets_exceeded = NoOpMetric()
    gde_fairness_degradations = NoOpMetric()
    gde_tenant_strategy_blocked = NoOpMetric()


# ---- Chaos Testing Metrics ----

if _HAS_PROMETHEUS:
    gde_chaos_scenarios_total = Counter(
        "gde_chaos_scenarios_total",
        "Total chaos scenarios executed",
    )
    
    gde_chaos_faults_injected = Counter(
        "gde_chaos_faults_injected",
        "Total chaos faults injected",
        ["fault_type"],  # latency_spike, dependency_outage, etc - bounded
    )
else:
    gde_chaos_scenarios_total = NoOpMetric()
    gde_chaos_faults_injected = NoOpMetric()


# ---- Helper Functions ----

def record_evaluation():
    """Record a degradation evaluation"""
    gde_evaluations_total.inc()


def record_degradation(strategy: str):
    """
    Record a degradation action.
    
    Args:
        strategy: Strategy enum value (bounded)
    """
    gde_degradations_total.labels(strategy=strategy).inc()


def record_recovery(strategy: str):
    """
    Record a recovery action.
    
    Args:
        strategy: Strategy enum value (bounded)
    """
    gde_recoveries_total.labels(strategy=strategy).inc()


def record_latency(latency_ms: float):
    """
    Record observed request latency.
    
    Args:
        latency_ms: Latency in milliseconds
    """
    gde_latency_ms.observe(latency_ms)


def record_cost(cost_usd: float):
    """
    Record observed request cost.
    
    Args:
        cost_usd: Cost in USD
    """
    gde_cost_usd.observe(cost_usd)


def record_decision_latency(latency_ms: float):
    """
    Record decision engine latency.
    
    Args:
        latency_ms: Decision time in milliseconds
    """
    gde_decision_latency_ms.observe(latency_ms)


def set_global_load(load: float):
    """
    Set current global system load.
    
    Args:
        load: Load value (0.0-1.0)
    """
    gde_global_load.set(load)


def set_resilience_score(score: float):
    """
    Set current resilience score from chaos testing.
    
    Args:
        score: Score value (0-100)
    """
    gde_resilience_score.set(score)


def set_circuit_breaker_state(circuit: str, state: int):
    """
    Set circuit breaker state.
    
    Args:
        circuit: Circuit name (bounded)
        state: 0=closed, 1=half_open, 2=open
    """
    gde_circuit_breaker_state.labels(circuit=circuit).set(state)


def record_tenant_budget(tier: str):
    """
    Record tenant budget exceeded event.
    
    Args:
        tier: Tenant tier (FREE, PREMIUM, ENTERPRISE - bounded)
    """
    gde_tenant_budgets_exceeded.labels(tier=tier).inc()


def record_fairness_action(tier: str):
    """
    Record fairness degradation.
    
    Args:
        tier: Tenant tier (bounded)
    """
    gde_fairness_degradations.labels(tier=tier).inc()


def record_strategy_blocked(strategy: str):
    """
    Record strategy blocked by tenant policy.
    
    Args:
        strategy: Strategy name (bounded)
    """
    gde_tenant_strategy_blocked.labels(strategy=strategy).inc()


def record_chaos_scenario():
    """Record chaos scenario execution"""
    gde_chaos_scenarios_total.inc()


def record_chaos_fault(fault_type: str):
    """
    Record chaos fault injection.
    
    Args:
        fault_type: Fault type (bounded enum)
    """
    gde_chaos_faults_injected.labels(fault_type=fault_type).inc()


def get_metrics_app():
    """
    Get ASGI app for Prometheus metrics endpoint.
    
    Returns:
        ASGI app to mount at /metrics, or None if prometheus not installed
        
    Example:
        app = FastAPI()
        metrics_app = get_metrics_app()
        if metrics_app:
            app.mount("/metrics", metrics_app)
    """
    if _HAS_PROMETHEUS and make_asgi_app:
        return make_asgi_app()
    return None


def is_available() -> bool:
    """Check if Prometheus metrics are available"""
    return _HAS_PROMETHEUS
