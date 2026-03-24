"""
LLM Router Example - Simple Provider Routing

Demonstrates LLM Router with multiple providers.
This shows provider abstraction without full GDE integration.
"""

import time
from gde.router import LLMRouter, RoutingPolicy
from gde.providers import OpenAIProvider, AnthropicProvider, LocalProvider
from gde.config import StrategyType


def main():
    """Simple router example"""
    
    print("=" * 80)
    print("LLM Router Example - Graceful Degradation Engine v1.3")
    print("=" * 80)
    print()
    
    # =========================================================================
    # Initialize LLM Router with Providers
    # =========================================================================
    print("🔀 Initializing LLM Router with providers...")
    
    # NOTE: For production, provide real API keys:
    #   OpenAIProvider(api_key=os.getenv("OPENAI_API_KEY"))
    #   AnthropicProvider(api_key=os.getenv("ANTHROPIC_API_KEY"))
    
    router = LLMRouter(
        providers=[
            OpenAIProvider(
                api_key="demo-key-replace-in-production",
                model="gpt-4-turbo-preview"
            ),
            AnthropicProvider(
                api_key="demo-key-replace-in-production",
                model="claude-3-opus-20240229"
            ),
            LocalProvider(
                endpoint="http://localhost:8080",
                model="llama-2-7b",
                max_context=8_000
            )
        ],
        default_policy=RoutingPolicy.LOWEST_COST
    )
    
    print("✓ Router initialized with 3 providers:")
    for provider in router.providers:
        metrics = provider.metrics()
        print(f"  - {provider.name:12s} ${metrics.cost_per_1k_input_tokens:.4f}/1K input tokens, {metrics.max_context_tokens:,} max context")
    print()
    
    # =========================================================================
    # Demonstrate Strategy-Specific Routing
    # =========================================================================
    
    scenarios = [
        {
            "name": "Default Routing (Lowest Cost)",
            "strategy": None,
            "prompt": "Explain AI"
        },
        {
            "name": "Switch Model (Cost-Aware)",
            "strategy": StrategyType.MODEL_SWITCH_FALLBACK,
            "prompt": "What is machine learning?"
        },
        {
            "name": "Truncate Context (Large Context)",
            "strategy": StrategyType.CONTEXT_TRUNCATE,
            "prompt": "A" * 1000 + " Summarize this."
        },
        {
            "name": "Cache Response (Low Latency)",
            "strategy": StrategyType.CACHE_STALE,
            "prompt": "Quick question"
        },
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"{'=' * 80}")
        print(f"Scenario {i}: {scenario['name']}")
        print(f"{'=' * 80}")
        
        # Show available providers
        print("\n📊 Available providers:")
        provider_stats = router.get_provider_stats()
        for stat in provider_stats:
            status_emoji = "✓" if stat['available'] else "✗"
            print(f"  {status_emoji} {stat['name']:12s} - ${stat['cost_per_1k_input']:.4f}/1K, {stat['latency_ms']:.0f}ms latency")
        
        # Route request
        print(f"\n🔀 Routing with strategy: {scenario['strategy'].value if scenario['strategy'] else 'default'}...")
        
        try:
            start_time = time.time()
            
            response = router.route(
                prompt=scenario['prompt'],
                strategy=scenario['strategy'],
                max_tokens=100,
                temperature=0.7
            )
            
            duration_ms = (time.time() - start_time) * 1000
            
            print(f"\n✓ Response generated in {duration_ms:.0f}ms:")
            print(f"  {response[:80]}...")
            
        except Exception as e:
            print(f"\n✗ Error: {e}")
        
        print()
        time.sleep(0.3)  # Pause between scenarios
    
    # =========================================================================
    # Show Provider Statistics
    # =========================================================================
    print("=" * 80)
    print("Provider Statistics")
    print("=" * 80)
    print()
    
    stats = router.get_provider_stats()
    
    for stat in stats:
        print(f"{stat['name'].upper()}")
        print(f"  Status: {stat['status']}")
        print(f"  Available: {'Yes' if stat['available'] else 'No'}")
        print(f"  Latency: {stat['latency_ms']:.0f}ms")
        print(f"  Error Rate: {stat['error_rate']:.2%}")
        print(f"  Cost: ${stat['cost_per_1k_input']:.4f}/1K input, ${stat['cost_per_1k_output']:.4f}/1K output")
        print(f"  Context: {stat['max_context']:,} tokens max")
        print(f"  Output: {stat['max_output']:,} tokens max")
        print()
    
    print("=" * 80)
    print("✓ Example complete!")
    print("=" * 80)
    print()
    print("Key Features Demonstrated:")
    print("  1. Multiple provider support (OpenAI, Anthropic, Local)")
    print("  2. Cost-aware routing (lowest cost by default)")
    print("  3. Strategy-based routing (SWITCH_MODEL, TRUNCATE_CONTEXT, etc.)")
    print("  4. Health-aware fallback (automatic provider selection)")
    print("  5. Zero cascading retries (deterministic behavior)")
    print()
    print("For production:")
    print("  - Add real API keys for OpenAI/Anthropic")
    print("  - Configure real health checks")
    print("  - Monitor provider statistics")
    print("  - Integrate with GDE engine for full degradation logic")


if __name__ == "__main__":
    main()
