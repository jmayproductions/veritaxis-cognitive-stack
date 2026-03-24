"""
Observability Example - v1.7

Demonstrates:
1. Prometheus metrics (low cardinality, high signal)
2. OpenTelemetry tracing (optional)
3. Structured JSON logging
4. FastAPI metrics endpoint
5. Multi-tenant observability
"""

import time
from gde.engine import GracefulDegradationEngine, EngineConfig
from gde.tenancy_engine import TenantAwareEngine
from gde.tenants import TenantProfile
from gde.signals import SystemSignals
from gde.observability import (
    instrument_engine,
    instrument_tenant_engine,
    get_metrics_app,
    set_global_load,
    set_resilience_score,
    structured_log,
)


def print_section(title: str):
    """Print section header"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print('='*60)


def main():
    print_section("OBSERVABILITY - Graceful Degradation Engine v1.7")
    
    # 1. Initialize engines
    print("\n1️⃣ Initializing Engines...")
    base_config = EngineConfig.default_config()
    base_engine = GracefulDegradationEngine(base_config)
    tenant_engine = TenantAwareEngine(base_engine)
    
    # Instrument for observability
    instrument_engine(base_engine)
    instrument_tenant_engine(tenant_engine)
    print("✓ Engines instrumented with observability")
    
    # 2. Check what's available
    print_section("2️⃣ Available Observability")
    
    from gde.observability.metrics import is_available as metrics_available
    from gde.observability.tracing import is_available as tracing_available
    
    print(f"\n📊 Prometheus Metrics: {'✓ Available' if metrics_available() else '✗ Not installed (pip install prometheus-client)'}")
    print(f"🔍 OpenTelemetry Tracing: {'✓ Available' if tracing_available() else '✗ Not installed (pip install opentelemetry-api)'}")
    print("📝 Structured Logging: ✓ Always available")
    
    # 3. Register tenants
    print_section("3️⃣ Register Tenants")
    
    free_tenant = TenantProfile.for_free_tier("free_001")
    premium_tenant = TenantProfile.for_pro_tier("pro_002")
    enterprise_tenant = TenantProfile.for_enterprise_tier("ent_999")
    
    tenant_engine.register_tenant(free_tenant)
    tenant_engine.register_tenant(premium_tenant)
    tenant_engine.register_tenant(enterprise_tenant)
    
    print(f"✓ Registered 3 tenants (FREE, PREMIUM, ENTERPRISE)")
    
    # 4. Simulate requests with observability
    print_section("4️⃣ Simulate Requests (Watch Logs)")
    
    # Set global metrics
    set_global_load(0.65)
    set_resilience_score(85.0)
    
    print("\n📊 Global Metrics Set:")
    print("   - Global Load: 65%")
    print("   - Resilience Score: 85/100")
    
    print("\n📝 Simulating 10 requests across tenants...")
    print("   (Structured logs will appear below)\n")
    
    signals = SystemSignals()
    signals.model_health.primary.latency_p99_ms = 350
    signals.model_health.primary.error_rate = 0.02
    
    # Simulate requests
    for i in range(10):
        tenant = [free_tenant, premium_tenant, enterprise_tenant][i % 3]
        
        # Log request start
        structured_log(
            "request_started",
            tenant_id=tenant.tenant_id,
            tier=tenant.tier.value,
            request_num=i+1,
        )
        
        # Evaluate
        strategy = tenant_engine.evaluate(
            signals=signals,
            tenant_profile=tenant,
            global_load=0.65,
            cost_usd=0.1 + (i * 0.05),
            latency_ms=100 + (i * 20),
        )
        
        time.sleep(0.1)  # Simulate processing
    
    print("\n✓ 10 requests completed")
    
    # 5. High load scenario
    print_section("5️⃣ High Load Scenario (85% Load)")
    
    set_global_load(0.85)
    
    # Create stress signals
    stress_signals = SystemSignals()
    stress_signals.model_health.primary.latency_p99_ms = 2500
    stress_signals.model_health.primary.error_rate = 0.12
    
    print("\n⚠️  Stress Conditions:")
    print(f"   Latency: {stress_signals.model_health.primary.latency_p99_ms}ms")
    print(f"   Error Rate: {stress_signals.model_health.primary.error_rate*100}%")
    print(f"   Global Load: 85%")
    print("\n📝 Simulating 3 high-load requests...\n")
    
    for tenant in [free_tenant, premium_tenant, enterprise_tenant]:
        strategy = tenant_engine.evaluate(
            signals=stress_signals,
            tenant_profile=tenant,
            global_load=0.85,
            cost_usd=0.8,
            latency_ms=500,
        )
        
        print(f"   {tenant.tier.value:12} → {strategy.value if strategy else 'NONE'}")
    
    # 6. Metrics endpoint
    print_section("6️⃣ Prometheus Metrics Endpoint")
    
    metrics_app = get_metrics_app()
    
    if metrics_app:
        print("\n✓ Metrics app available")
        print("\n📊 To expose metrics in FastAPI:")
        print("""
from fastapi import FastAPI
from gde.observability import get_metrics_app

app = FastAPI()
app.mount("/metrics", get_metrics_app())

# Then Prometheus scrapes: http://your-service/metrics
        """)
        
        print("\n📈 Sample Metrics Exported:")
        print("""
# HELP gde_evaluations_total Total GDE evaluations performed
# TYPE gde_evaluations_total counter
gde_evaluations_total 13.0

# HELP gde_degradations_total Total degradation actions taken
# TYPE gde_degradations_total counter
gde_degradations_total{strategy="latency_queue"} 5.0
gde_degradations_total{strategy="feature_disable_optional"} 3.0

# HELP gde_latency_ms Observed request latency (ms)
# TYPE gde_latency_ms histogram
gde_latency_ms_bucket{le="250.0"} 8.0
gde_latency_ms_bucket{le="500.0"} 12.0
gde_latency_ms_bucket{le="1000.0"} 13.0
gde_latency_ms_sum 3450.0
gde_latency_ms_count 13.0

# HELP gde_global_load Global system load (0.0-1.0)
# TYPE gde_global_load gauge
gde_global_load 0.85

# HELP gde_resilience_score Latest chaos resilience score (0-100)
# TYPE gde_resilience_score gauge
gde_resilience_score 85.0

# HELP gde_tenant_budgets_exceeded Total tenant budget violations
# TYPE gde_tenant_budgets_exceeded counter
gde_tenant_budgets_exceeded{tier="FREE"} 2.0
        """)
    else:
        print("\n✗ Prometheus client not installed")
        print("   Install: pip install prometheus-client")
    
    # 7. Tracing
    print_section("7️⃣ OpenTelemetry Tracing")
    
    from gde.observability.tracing import is_available as tracing_available
    
    if tracing_available():
        print("\n✓ OpenTelemetry available")
        print("\n🔍 Trace attributes captured:")
        print("""
Span: gde.tenant_evaluate
  - correlation_id: "abc-123-def-456"
  - tenant_id: "free_001"
  - tier: "FREE"
  - global_load: 0.85
  - cost_usd: 0.8
  - latency_ms: 500
  - strategy: "latency_queue"
  - status: OK

Span: gde.strategy
  - correlation_id: "abc-123-def-456"
  - strategy: "latency_queue"
  - success: true
  - status: OK
        """)
    else:
        print("\n✗ OpenTelemetry not installed")
        print("   Install: pip install opentelemetry-api opentelemetry-sdk")
    
    # 8. Structured logs
    print_section("8️⃣ Structured Logs")
    
    print("\n✓ All logs emitted as JSON")
    print("\n📝 Sample Log Format:")
    print("""
{
  "ts": "2026-01-07T10:30:15.123456Z",
  "level": "INFO",
  "event": "gde_decision",
  "correlation_id": "abc-123-def-456",
  "strategy": "latency_queue",
  "latency_ms": 500,
  "cost_usd": 0.8
}

{
  "ts": "2026-01-07T10:30:15.234567Z",
  "level": "INFO",
  "event": "gde_tenant_budget_exceeded",
  "correlation_id": "xyz-789-ghi-012",
  "tenant_id": "free_001",
  "tier": "FREE",
  "cost": 1.5,
  "latency_ms": 2100
}
    """)
    
    print("\n💡 Benefits:")
    print("   - Machine parseable (Splunk, Datadog, CloudWatch)")
    print("   - Correlation IDs for request tracing")
    print("   - Easy aggregation and alerting")
    print("   - High cardinality OK in logs (not metrics!)")
    
    # 9. What you can prove
    print_section("9️⃣ What You Can Prove With This")
    
    print("""
📊 With these metrics, you can answer:

1. How often did we degrade?
   → gde_degradations_total

2. Which strategies fire most?
   → gde_degradations_total{strategy="..."}

3. Are we degrading too late?
   → gde_latency_ms vs gde_degradations_total

4. Are costs driving behavior?
   → gde_cost_usd correlation

5. Did chaos tests improve resilience?
   → gde_resilience_score over time

6. Did a release increase flapping?
   → gde_degradations_total rate change

7. Are tenants hitting budgets?
   → gde_tenant_budgets_exceeded{tier="..."}

8. Is fairness working?
   → gde_fairness_degradations{tier="..."}

🎯 That's SRE credibility.
    """)
    
    # 10. Summary
    print_section("🔒 Cardinality Rules (NEVER BREAK)")
    
    print("""
❌ NEVER put in metrics labels:
   - tenant_id
   - request_id
   - user_id
   - error_message
   - free text

✅ OK in metrics labels (bounded enums):
   - strategy (20 values)
   - tier (3 values)
   - circuit (known set)
   - fault_type (8 values)

✅ High cardinality OK in:
   - Logs (tenant_id, request_id, etc)
   - Traces (tenant_id, request_id, etc)

Why: Unbounded metrics labels = Prometheus explosion 💥
    """)


if __name__ == "__main__":
    main()
