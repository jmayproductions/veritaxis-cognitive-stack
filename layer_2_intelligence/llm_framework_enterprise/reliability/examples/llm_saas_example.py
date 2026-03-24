"""
LLM SaaS Example

Demonstrates using the Graceful Degradation Engine for an LLM SaaS product.

Scenario:
- Primary model: GPT-4
- Fallback model: GPT-3.5-turbo
- Free tier users with cost limits
- Handles model failures, rate limiting, cost overruns, context overflow
"""

import json
from datetime import datetime
from gde.engine import GracefulDegradationEngine
from gde.config import EngineConfig, SubscriptionTier, Priority
from gde.signals import ModelHealth, HealthStatus


def print_section(title: str):
    """Print formatted section header"""
    print("\n" + "=" * 80)
    print(f" {title}")
    print("=" * 80 + "\n")


def print_result(scenario: str, result: dict):
    """Print formatted result"""
    print(f"📋 Scenario: {scenario}")
    print(f"✓ Success: {result['success']}")
    print(f"🔄 Degraded: {result.get('degraded', False)}")
    
    if result.get('degradation_info'):
        info = result['degradation_info']
        print(f"⚠️  Severity: {info.get('severity', 'N/A')}")
        print(f"🛠️  Strategies: {', '.join(info.get('degradations_applied', []))}")
        if info.get('failure_class'):
            print(f"❌ Failure: {info['failure_class']}")
    
    if result.get('response'):
        print(f"📤 Response: {json.dumps(result['response'], indent=2)}")
    
    if result.get('error'):
        print(f"💥 Error: {result['error']}")
    
    print()


def main():
    """Run example scenarios"""
    
    print_section("Graceful Degradation Engine - LLM SaaS Example")
    
    # Initialize engine with default config
    config = EngineConfig.default_config()
    engine = GracefulDegradationEngine(config)
    
    print("🚀 Engine initialized with configuration:")
    print(f"   Primary model: {config.primary_model}")
    print(f"   Fallback model: {config.fallback_model}")
    print(f"   Max degradation depth: {config.max_strategies_per_request}")
    print()
    
    # ==========================================================================
    # Scenario 1: Normal request (no degradation)
    # ==========================================================================
    print_section("Scenario 1: Normal Request (Healthy System)")
    
    result = engine.handle_request(
        request_id="req_001",
        request_payload={
            "model": "gpt-4",
            "messages": [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "What is the capital of France?"}
            ],
            "max_tokens": 100
        },
        user_id="user_alice",
        context_kwargs={
            "subscription_tier": SubscriptionTier.PREMIUM,
            "priority": Priority.NORMAL
        }
    )
    
    print_result("Normal request with healthy system", result)
    
    # ==========================================================================
    # Scenario 2: Cost limit exceeded (Free tier)
    # ==========================================================================
    print_section("Scenario 2: Cost Limit Exceeded (Free Tier)")
    
    result = engine.handle_request(
        request_id="req_002",
        request_payload={
            "model": "gpt-4",
            "messages": [
                {"role": "user", "content": "Write a novel."}
            ],
            "max_tokens": 4000  # Very expensive request
        },
        user_id="user_bob",
        context_kwargs={
            "subscription_tier": SubscriptionTier.FREE,
            "estimated_cost_usd": 0.50,  # Exceeds free tier limit
            "priority": Priority.LOW
        }
    )
    
    print_result("Free tier user with expensive request", result)
    
    # ==========================================================================
    # Scenario 3: Context overflow
    # ==========================================================================
    print_section("Scenario 3: Context Window Overflow")
    
    # Simulate a request with too many tokens
    long_messages = [
        {"role": "system", "content": "You are a helpful assistant."}
    ] + [
        {"role": "user", "content": f"Message {i}: " + "x" * 100}
        for i in range(50)  # Many messages
    ]
    
    result = engine.handle_request(
        request_id="req_003",
        request_payload={
            "model": "gpt-4",
            "messages": long_messages,
            "max_tokens": 500
        },
        user_id="user_charlie",
        context_kwargs={
            "subscription_tier": SubscriptionTier.BASIC,
            "estimated_tokens": 10000,  # Exceeds context window
            "priority": Priority.NORMAL
        }
    )
    
    print_result("Request exceeding context window", result)
    
    # ==========================================================================
    # Scenario 4: Primary model unavailable (fallback to GPT-3.5)
    # ==========================================================================
    print_section("Scenario 4: Primary Model Unavailable (Fallback)")
    
    # Simulate primary model being down
    engine.signal_collector.update_model_health({
        "primary": HealthStatus(
            available=False,
            latency_p99_ms=0,
            consecutive_failures=5,
            last_check=datetime.utcnow(),
            error_rate=1.0
        ),
        "fallback": HealthStatus(
            available=True,
            latency_p99_ms=500,
            consecutive_failures=0,
            last_check=datetime.utcnow(),
            error_rate=0.01
        ),
        "rate_limited": False
    })
    
    result = engine.handle_request(
        request_id="req_004",
        request_payload={
            "model": "gpt-4",
            "messages": [
                {"role": "user", "content": "Translate 'hello' to Spanish"}
            ],
            "max_tokens": 50
        },
        user_id="user_diana",
        context_kwargs={
            "subscription_tier": SubscriptionTier.PREMIUM,
            "allow_fallback": True,
            "priority": Priority.CRITICAL
        }
    )
    
    print_result("Primary model down, fallback to GPT-3.5", result)
    
    # Reset model health
    engine.signal_collector.update_model_health({
        "primary": HealthStatus(
            available=True,
            latency_p99_ms=800,
            consecutive_failures=0,
            last_check=datetime.utcnow(),
            error_rate=0.02
        ),
        "fallback": HealthStatus(
            available=True,
            latency_p99_ms=500,
            consecutive_failures=0,
            last_check=datetime.utcnow(),
            error_rate=0.01
        ),
        "rate_limited": False
    })
    
    # ==========================================================================
    # Scenario 5: System overload (queue or shed)
    # ==========================================================================
    print_section("Scenario 5: System Overload (Queue Request)")
    
    # Simulate overload
    engine.signal_collector.update_infrastructure({
        "cpu_utilization": 0.95,
        "memory_utilization": 0.88,
        "connection_pool_utilization": 0.92
    })
    
    result = engine.handle_request(
        request_id="req_005",
        request_payload={
            "model": "gpt-4",
            "messages": [
                {"role": "user", "content": "What's the weather?"}
            ],
            "max_tokens": 100
        },
        user_id="user_eve",
        context_kwargs={
            "subscription_tier": SubscriptionTier.BASIC,
            "accept_async": True,  # User accepts queuing
            "priority": Priority.NORMAL
        }
    )
    
    print_result("System overloaded, request queued", result)
    
    # Reset infrastructure
    engine.signal_collector.update_infrastructure({
        "cpu_utilization": 0.60,
        "memory_utilization": 0.65,
        "connection_pool_utilization": 0.55
    })
    
    # ==========================================================================
    # Scenario 6: Rate limiting (use cache)
    # ==========================================================================
    print_section("Scenario 6: Rate Limited (Cache Hit)")
    
    # Simulate rate limiting
    engine.signal_collector.update_model_health({
        "primary": HealthStatus(
            available=True,
            latency_p99_ms=800,
            consecutive_failures=0,
            last_check=datetime.utcnow(),
            error_rate=0.02
        ),
        "fallback": HealthStatus(
            available=True,
            latency_p99_ms=500,
            consecutive_failures=0,
            last_check=datetime.utcnow(),
            error_rate=0.01
        ),
        "rate_limited": True  # Rate limited!
    })
    
    # Enable cache
    from gde.signals import CacheStatus
    engine.signal_collector.cache_status = CacheStatus(
        available=True,
        hit_rate=0.65,
        entry_count=10000,
        memory_usage_percent=0.75
    )
    
    result = engine.handle_request(
        request_id="req_006",
        request_payload={
            "model": "gpt-4",
            "messages": [
                {"role": "user", "content": "What is 2+2?"}  # Common query
            ],
            "max_tokens": 50
        },
        user_id="user_frank",
        context_kwargs={
            "subscription_tier": SubscriptionTier.FREE,
            "priority": Priority.LOW
        }
    )
    
    print_result("Rate limited, served from cache", result)
    
    # ==========================================================================
    # Health Check
    # ==========================================================================
    print_section("Engine Health Check")
    
    health = engine.health_check()
    print("🏥 Health Status:")
    print(f"   Overall: {'✅ Healthy' if health['healthy'] else '❌ Unhealthy'}")
    print(f"   Primary model: {'✅' if health['primary_model_available'] else '❌'}")
    print(f"   Fallback model: {'✅' if health['fallback_model_available'] else '❌'}")
    print(f"   Cache: {'✅' if health['cache_available'] else '❌'}")
    print(f"   Queue utilization: {health['queue_utilization']:.1%}")
    print(f"   Open circuits: {health['open_circuits']}")
    print()
    
    # ==========================================================================
    # Metrics
    # ==========================================================================
    print_section("Engine Metrics")
    
    metrics = engine.get_metrics()
    print("📊 Metrics Summary:")
    print(f"   Total counters: {len(metrics['counters'])}")
    print(f"   Total gauges: {len(metrics['gauges'])}")
    print(f"   Total histograms: {len(metrics['histograms'])}")
    print()
    
    if metrics['counters']:
        print("   Sample counters:")
        for key, value in list(metrics['counters'].items())[:5]:
            print(f"      {key}: {value}")
    
    print()
    print("✅ Example completed successfully!")


if __name__ == "__main__":
    main()
