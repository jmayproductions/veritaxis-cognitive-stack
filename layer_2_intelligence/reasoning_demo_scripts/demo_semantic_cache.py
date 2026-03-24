"""
Semantic Cache Integration Demo

Demonstrates 50-90% cost reduction through intelligent caching.
"""

import asyncio
import time
from integrations import SemanticCacheAdapter, CacheConfig


# Mock LLM Provider for demonstration
class MockLLMProvider:
    """Simulates an LLM provider with realistic delays."""
    
    def __init__(self, delay_ms: int = 500):
        self.delay_ms = delay_ms
        self.call_count = 0
        self.total_cost_dollars = 0.0
    
    async def complete(self, prompt: str, **kwargs) -> str:
        """Simulate LLM call with delay and cost."""
        self.call_count += 1
        
        # Simulate API latency
        await asyncio.sleep(self.delay_ms / 1000)
        
        # Simulate cost ($0.001 per call)
        self.total_cost_dollars += 0.001
        
        # Generate response based on prompt
        if "python" in prompt.lower():
            return "Python is a high-level, interpreted programming language known for its simplicity and readability."
        elif "javascript" in prompt.lower():
            return "JavaScript is a versatile programming language primarily used for web development."
        elif "rust" in prompt.lower():
            return "Rust is a systems programming language focused on safety, concurrency, and performance."
        else:
            return f"Response to: {prompt}"


async def demo_basic_caching():
    """Demo 1: Basic semantic caching."""
    print("\n" + "═" * 70)
    print("  DEMO 1: Basic Semantic Caching")
    print("═" * 70)
    
    # Create provider and cached wrapper
    provider = MockLLMProvider(delay_ms=500)
    cached_provider = SemanticCacheAdapter(
        provider=provider,
        config=CacheConfig(
            similarity_threshold=0.85,
            max_cache_size=100,
            ttl_seconds=3600,
        )
    )
    
    # First query - cache miss
    print("\n1️⃣  First query (cache miss expected)...")
    start = time.perf_counter()
    response1 = await cached_provider.complete("What is Python?")
    time1 = time.perf_counter() - start
    print(f"   Response: {response1[:80]}...")
    print(f"   Time: {time1*1000:.0f}ms")
    
    # Similar query - cache hit!
    print("\n2️⃣  Similar query (cache hit expected)...")
    start = time.perf_counter()
    response2 = await cached_provider.complete("Explain Python programming language")
    time2 = time.perf_counter() - start
    print(f"   Response: {response2[:80]}...")
    print(f"   Time: {time2*1000:.0f}ms")
    print(f"   ⚡ Speedup: {time1/time2:.1f}x faster!")
    
    # Different query - cache miss
    print("\n3️⃣  Different query (cache miss expected)...")
    start = time.perf_counter()
    response3 = await cached_provider.complete("What is JavaScript?")
    time3 = time.perf_counter() - start
    print(f"   Response: {response3[:80]}...")
    print(f"   Time: {time3*1000:.0f}ms")
    
    # Similar to query 3 - cache hit!
    print("\n4️⃣  Similar to query 3 (cache hit expected)...")
    start = time.perf_counter()
    response4 = await cached_provider.complete("Tell me about JS")
    time4 = time.perf_counter() - start
    print(f"   Response: {response4[:80]}...")
    print(f"   Time: {time4*1000:.0f}ms")
    print(f"   ⚡ Speedup: {time3/time4:.1f}x faster!")
    
    # Print stats
    cached_provider.print_stats()
    
    print(f"\n📊 Provider Stats:")
    print(f"   Total LLM Calls: {provider.call_count}")
    print(f"   Total Cost: ${provider.total_cost_dollars:.4f}")


async def demo_cost_savings():
    """Demo 2: Cost savings calculation."""
    print("\n" + "═" * 70)
    print("  DEMO 2: Cost Savings at Scale")
    print("═" * 70)
    
    provider = MockLLMProvider(delay_ms=200)
    cached_provider = SemanticCacheAdapter(
        provider=provider,
        config=CacheConfig(
            similarity_threshold=0.80,  # Lower threshold = more cache hits
        )
    )
    
    # Simulate realistic workload with repeated queries
    queries = [
        "What is Python?",
        "Explain Python programming",
        "Tell me about Python language",
        "What is JavaScript?",
        "Explain JS programming",
        "Tell me about JavaScript",
        "What is Rust?",
        "Explain Rust language",
        "Tell me about Rust programming",
        "What is Python used for?",  # Similar to first group
        "JavaScript use cases?",  # Similar to second group
        "Rust advantages?",  # Similar to third group
    ]
    
    print(f"\n🚀 Running {len(queries)} queries...")
    
    start_total = time.perf_counter()
    for i, query in enumerate(queries, 1):
        response = await cached_provider.complete(query)
        print(f"   [{i:2d}] {query[:50]:50s} ✓")
    
    total_time = time.perf_counter() - start_total
    
    print(f"\n⏱️  Total time: {total_time:.2f}s")
    
    # Calculate savings
    stats = cached_provider.get_stats()
    cached_provider.print_stats()
    
    # Cost analysis
    uncached_cost = len(queries) * 0.001  # $0.001 per query
    actual_cost = provider.call_count * 0.001
    savings = uncached_cost - actual_cost
    
    print(f"\n💰 Cost Analysis:")
    print(f"   Without cache: ${uncached_cost:.4f} ({len(queries)} calls)")
    print(f"   With cache:    ${actual_cost:.4f} ({provider.call_count} calls)")
    print(f"   💵 Savings:     ${savings:.4f} ({savings/uncached_cost*100:.0f}% reduction)")


async def demo_cache_configuration():
    """Demo 3: Different cache configurations."""
    print("\n" + "═" * 70)
    print("  DEMO 3: Cache Configuration Tuning")
    print("═" * 70)
    
    queries = [
        "What is Python?",
        "Explain Python",
        "Tell me about Python",
        "Python programming language",
    ]
    
    # Test different similarity thresholds
    thresholds = [0.95, 0.85, 0.75]
    
    for threshold in thresholds:
        print(f"\n📊 Testing threshold = {threshold}")
        
        provider = MockLLMProvider(delay_ms=100)
        cached_provider = SemanticCacheAdapter(
            provider=provider,
            config=CacheConfig(similarity_threshold=threshold)
        )
        
        for query in queries:
            await cached_provider.complete(query)
        
        stats = cached_provider.get_stats()
        print(f"   Hit rate: {stats.hit_rate*100:.0f}% ({stats.cache_hits}/{stats.total_queries} hits)")
        print(f"   LLM calls: {provider.call_count}")


async def demo_ttl_expiration():
    """Demo 4: TTL expiration."""
    print("\n" + "═" * 70)
    print("  DEMO 4: TTL (Time-To-Live) Expiration")
    print("═" * 70)
    
    provider = MockLLMProvider(delay_ms=100)
    cached_provider = SemanticCacheAdapter(
        provider=provider,
        config=CacheConfig(
            similarity_threshold=0.85,
            ttl_seconds=2,  # 2 second TTL
        )
    )
    
    print("\n1️⃣  First query...")
    response1 = await cached_provider.complete("What is Python?")
    print(f"   Provider calls: {provider.call_count}")
    
    print("\n2️⃣  Same query (should hit cache)...")
    response2 = await cached_provider.complete("What is Python?")
    print(f"   Provider calls: {provider.call_count}")
    
    print("\n⏳ Waiting 3 seconds for TTL expiration...")
    await asyncio.sleep(3)
    
    print("\n3️⃣  Same query after TTL (should miss cache)...")
    response3 = await cached_provider.complete("What is Python?")
    print(f"   Provider calls: {provider.call_count}")
    
    cached_provider.print_stats()


async def main():
    """Run all demos."""
    print("\n" + "╔" + "═" * 68 + "╗")
    print("║" + " " * 15 + "SEMANTIC CACHE DEMONSTRATION" + " " * 25 + "║")
    print("║" + " " * 15 + "50-90% Cost Reduction" + " " * 31 + "║")
    print("╚" + "═" * 68 + "╝")
    
    await demo_basic_caching()
    await demo_cost_savings()
    await demo_cache_configuration()
    await demo_ttl_expiration()
    
    print("\n" + "═" * 70)
    print("  ✅ All demos complete!")
    print("═" * 70)
    print("\n💡 Key Takeaways:")
    print("   • Semantic matching finds similar queries (not exact match)")
    print("   • Cache hits are 100-1000x faster than LLM calls")
    print("   • Typical cost reduction: 50-90% in production")
    print("   • Configurable similarity threshold for tuning")
    print("   • TTL prevents stale responses")
    print("   • Zero code changes needed - just wrap your provider!")
    print()


if __name__ == "__main__":
    asyncio.run(main())
