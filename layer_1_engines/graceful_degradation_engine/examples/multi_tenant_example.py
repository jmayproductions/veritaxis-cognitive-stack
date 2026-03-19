"""
Multi-Tenant Control Example - v1.6

Demonstrates:
1. Tenant profiles (free, pro, enterprise)
2. Budget tracking and enforcement
3. Fairness under load
4. Strategy restrictions
5. SLA awareness
6. Audit trails
"""

import time
from gde.engine import GracefulDegradationEngine, EngineConfig
from gde.signals import SystemSignals
from gde.tenancy_engine import TenantAwareEngine
from gde.tenants import TenantProfile
from gde.config import StrategyType, SubscriptionTier


def print_section(title: str):
    """Print section header"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print('='*60)


def simulate_request(
    engine: TenantAwareEngine,
    profile: TenantProfile,
    signals: SystemSignals,
    global_load: float,
    cost: float,
    latency: int,
):
    """Simulate a single request"""
    strategy = engine.evaluate(
        signals=signals,
        tenant_profile=profile,
        global_load=global_load,
        cost_usd=cost,
        latency_ms=latency,
    )
    
    return strategy


def main():
    print_section("MULTI-TENANT CONTROL - Graceful Degradation Engine v1.6")
    
    # 1. Initialize engines
    print("\n1️⃣ Initializing Engines...")
    base_config = EngineConfig.default_config()
    base_engine = GracefulDegradationEngine(base_config)
    tenant_engine = TenantAwareEngine(base_engine, budget_window_seconds=60)
    print("✓ Base engine ready")
    print("✓ Tenant-aware engine ready")
    
    # 2. Define tenant profiles
    print_section("2️⃣ Tenant Profiles")
    
    free_tenant = TenantProfile.for_free_tier("free_001")
    pro_tenant = TenantProfile.for_pro_tier("pro_002")
    enterprise_tenant = TenantProfile.for_enterprise_tier("ent_999")
    
    tenant_engine.register_tenant(free_tenant)
    tenant_engine.register_tenant(pro_tenant)
    tenant_engine.register_tenant(enterprise_tenant)
    
    print("\n📊 Free Tier (free_001):")
    print(f"   - Max Cost: ${free_tenant.max_cost_usd}/window")
    print(f"   - Max Latency: {free_tenant.max_latency_ms}ms")
    print(f"   - Allowed Strategies: {len(free_tenant.allowed_strategies)}")
    print(f"   - SLA P99: {free_tenant.sla_latency_p99_ms}ms, Error Rate: {free_tenant.sla_error_rate*100}%")
    
    print("\n📊 Pro Tier (pro_002):")
    print(f"   - Max Cost: ${pro_tenant.max_cost_usd}/window")
    print(f"   - Max Latency: {pro_tenant.max_latency_ms}ms")
    print(f"   - Blocked Strategies: {[s.value for s in pro_tenant.blocked_strategies]}")
    print(f"   - Priority Boost: +{pro_tenant.priority_boost}")
    print(f"   - SLA P99: {pro_tenant.sla_latency_p99_ms}ms, Error Rate: {pro_tenant.sla_error_rate*100}%")
    
    print("\n📊 Enterprise Tier (ent_999):")
    print(f"   - Max Cost: ${enterprise_tenant.max_cost_usd}/window")
    print(f"   - Max Latency: {enterprise_tenant.max_latency_ms}ms")
    print(f"   - All Strategies Allowed: {len(enterprise_tenant.allowed_strategies)} strategies")
    print(f"   - Priority Boost: +{enterprise_tenant.priority_boost}")
    print(f"   - SLA P99: {enterprise_tenant.sla_latency_p99_ms}ms, Error Rate: {enterprise_tenant.sla_error_rate*100}%")
    
    # 3. Budget tracking
    print_section("3️⃣ Budget Tracking & Enforcement")
    
    print("\nSimulating requests for free_001...")
    signals = SystemSignals()
    
    # Simulate 5 requests that exceed budget
    for i in range(5):
        cost = 0.3  # $0.30 per request
        latency = 150  # 150ms per request
        
        strategy = simulate_request(
            tenant_engine, free_tenant, signals, 
            global_load=0.5, cost=cost, latency=latency
        )
        
        print(f"   Request {i+1}: ${cost}, {latency}ms → Strategy: {strategy.value if strategy else 'NONE'}")
    
    # Check stats
    stats = tenant_engine.get_tenant_stats("free_001")
    print(f"\n📈 Budget Status:")
    print(f"   - Total Cost: ${stats['total_cost_usd']:.2f} / ${free_tenant.max_cost_usd}")
    print(f"   - Avg Latency: {stats['avg_latency_ms']:.0f}ms / {free_tenant.max_latency_ms}ms")
    print(f"   - Over Budget: {stats['is_over_budget']}")
    
    # 4. Fairness under load
    print_section("4️⃣ Fairness Under Load (Noisy Neighbor Protection)")
    
    test_loads = [0.5, 0.85, 0.92, 0.96]
    
    for load in test_loads:
        print(f"\n🔥 Global Load: {load*100:.0f}%")
        
        for profile in [free_tenant, pro_tenant, enterprise_tenant]:
            strategy = simulate_request(
                tenant_engine, profile, signals,
                global_load=load, cost=0.1, latency=100
            )
            
            print(f"   {profile.tier.value:12} ({profile.tenant_id}): {strategy.value if strategy else 'NONE':30}")
    
    # Show fairness metrics
    fairness_metrics = tenant_engine.get_fairness_metrics()
    print(f"\n📊 Fairness Metrics:")
    print(f"   Degradations: {fairness_metrics['degradations']}")
    print(f"   Protections:  {fairness_metrics['protections']}")
    
    # 5. Strategy restrictions
    print_section("5️⃣ Strategy Restrictions")
    
    print("\n🚫 Free Tier Blocked Strategies:")
    blocked = [s for s in StrategyType if s not in free_tenant.allowed_strategies]
    for s in blocked[:5]:
        print(f"   - {s.value}")
    print(f"   ... and {len(blocked)-5} more")
    
    print("\n✅ Free Tier Allowed Strategies:")
    for s in free_tenant.allowed_strategies:
        print(f"   - {s.value}")
    
    # 6. Forced overrides
    print_section("6️⃣ Forced Strategy Override (Support/Contract)")
    
    print("\n📝 Setting forced strategy for enterprise_tenant...")
    enterprise_tenant.forced_strategy = StrategyType.CACHE_STALE
    
    print(f"   Forced Strategy: {enterprise_tenant.forced_strategy.value}")
    
    strategy = simulate_request(
        tenant_engine, enterprise_tenant, signals,
        global_load=0.5, cost=0.1, latency=100
    )
    
    print(f"   Result: {strategy.value if strategy else 'NONE'}")
    print("   ✓ Override applied regardless of conditions")
    
    # Reset override
    enterprise_tenant.forced_strategy = None
    
    # 7. SLA awareness
    print_section("7️⃣ SLA Awareness")
    
    for profile in [free_tenant, pro_tenant, enterprise_tenant]:
        print(f"\n📋 {profile.tier.value} SLA:")
        print(f"   Tenant: {profile.tenant_id}")
        print(f"   P99 Latency: {profile.sla_latency_p99_ms}ms")
        print(f"   Error Rate: {profile.sla_error_rate*100}%")
        
        # Check current performance
        stats = tenant_engine.get_tenant_stats(profile.tenant_id)
        latency_ok = stats['avg_latency_ms'] <= profile.sla_latency_p99_ms
        
        print(f"   Current Latency: {stats['avg_latency_ms']:.0f}ms {'✓' if latency_ok else '✗'}")
    
    # 8. Comparative analysis
    print_section("8️⃣ Comparative Analysis: All Tiers Under Stress")
    
    # Create high-latency signals
    stress_signals = SystemSignals()
    stress_signals.model_health.primary.latency_p99_ms = 3500
    stress_signals.model_health.primary.error_rate = 0.15
    
    print("\n⚠️  Stress Conditions:")
    print(f"   Latency: {stress_signals.model_health.primary.latency_p99_ms}ms")
    print(f"   Error Rate: {stress_signals.model_health.primary.error_rate*100}%")
    print(f"   Global Load: 88%")
    
    print("\n📊 Tenant Responses:")
    
    for profile in [free_tenant, pro_tenant, enterprise_tenant]:
        strategy = simulate_request(
            tenant_engine, profile, stress_signals,
            global_load=0.88, cost=0.5, latency=300
        )
        
        stats = tenant_engine.get_tenant_stats(profile.tenant_id)
        
        print(f"\n   {profile.tier.value}:")
        print(f"      Strategy: {strategy.value if strategy else 'NONE'}")
        print(f"      Cost Usage: ${stats['total_cost_usd']:.2f} / ${profile.max_cost_usd}")
        print(f"      Latency: {stats['avg_latency_ms']:.0f}ms / {profile.max_latency_ms}ms")
        print(f"      Over Budget: {stats['is_over_budget']}")
    
    # 9. Summary
    print_section("9️⃣ Summary - Multi-Tenant Guarantees")
    
    print("""
✔ Strict tenant isolation
✔ Predictable budgets (rolling windows)
✔ Fairness under surge (tier-based load shedding)
✔ SLA-aware degradation
✔ Contractual overrides (support/emergency)
✔ Full auditability (every decision logged)

📚 Audit Logs:
   - tenant_budget_exceeded
   - fairness_degradation
   - tenant_forced_strategy
   - strategy_blocked_by_tenant_policy

🎯 This is the difference between:
   "multi-tenant" vs actually safe multi-tenant
    """)


if __name__ == "__main__":
    main()
