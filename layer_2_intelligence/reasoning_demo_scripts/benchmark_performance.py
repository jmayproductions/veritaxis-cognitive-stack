"""
S_TIER_LLM_CORE Performance Benchmarks
=======================================

Benchmark critical components across all phases.
"""

import time
import statistics
from typing import List, Callable
import sys

# Add project root to path
sys.path.insert(0, "S:/Stack Template/frameworks")


def benchmark(func: Callable, iterations: int = 1000, warmup: int = 100) -> dict:
    """
    Benchmark a function.
    
    Args:
        func: Function to benchmark
        iterations: Number of iterations
        warmup: Warmup iterations
    
    Returns:
        Statistics dict
    """
    # Warmup
    for _ in range(warmup):
        func()
    
    # Benchmark
    times = []
    for _ in range(iterations):
        start = time.perf_counter()
        func()
        end = time.perf_counter()
        times.append((end - start) * 1_000_000)  # microseconds
    
    return {
        "count": len(times),
        "min_us": min(times),
        "max_us": max(times),
        "mean_us": statistics.mean(times),
        "median_us": statistics.median(times),
        "p95_us": statistics.quantiles(times, n=20)[18],  # 95th percentile
        "p99_us": statistics.quantiles(times, n=100)[98],  # 99th percentile
        "stdev_us": statistics.stdev(times) if len(times) > 1 else 0,
    }


def print_stats(name: str, stats: dict):
    """Print benchmark statistics."""
    print(f"\n{name}")
    print("-" * 60)
    print(f"  Iterations: {stats['count']}")
    print(f"  Min:        {stats['min_us']:.2f} μs")
    print(f"  Mean:       {stats['mean_us']:.2f} μs")
    print(f"  Median:     {stats['median_us']:.2f} μs")
    print(f"  P95:        {stats['p95_us']:.2f} μs")
    print(f"  P99:        {stats['p99_us']:.2f} μs")
    print(f"  Max:        {stats['max_us']:.2f} μs")
    print(f"  StdDev:     {stats['stdev_us']:.2f} μs")


def benchmark_phase1():
    """Benchmark Phase 1 components."""
    print("\n" + "=" * 70)
    print("PHASE 1: Core Infrastructure")
    print("=" * 70)
    
    # FileLock overhead
    from S_TIER_LLM_CORE.core import FileLock
    
    lock = FileLock("benchmark_test.lock")
    
    def test_lock_acquire_release():
        lock.acquire()
        lock.release()
    
    stats = benchmark(test_lock_acquire_release, iterations=1000)
    print_stats("FileLock acquire + release", stats)
    
    # SynchronizedDict overhead
    from S_TIER_LLM_CORE.core import SynchronizedDict
    
    sync_dict = SynchronizedDict()
    
    def test_dict_set():
        sync_dict["test"] = 123
    
    stats = benchmark(test_dict_set, iterations=10000)
    print_stats("SynchronizedDict set", stats)
    
    def test_dict_get():
        _ = sync_dict.get("test", None)
    
    stats = benchmark(test_dict_get, iterations=10000)
    print_stats("SynchronizedDict get", stats)
    
    # Confidence Envelope
    from S_TIER_LLM_CORE import ConfidenceEnvelope
    
    def test_confidence_create():
        ConfidenceEnvelope(
            epistemic=0.8,
            data_quality=0.9,
            model_agreement=0.85,
            temporal=0.95,
            adversarial_risk=0.1,
            reasoning=0.9
        )
    
    stats = benchmark(test_confidence_create, iterations=10000)
    print_stats("ConfidenceEnvelope creation", stats)


def benchmark_phase4():
    """Benchmark Phase 4 components."""
    print("\n" + "=" * 70)
    print("PHASE 4: Observability")
    print("=" * 70)
    
    # Health Check
    from S_TIER_LLM_CORE.observability import HealthChecker
    
    checker = HealthChecker()
    checker.register_check("test", lambda: True)
    
    def test_health_check():
        checker.check("test")
    
    stats = benchmark(test_health_check, iterations=1000)
    print_stats("HealthChecker.check()", stats)


def benchmark_phase5():
    """Benchmark Phase 5 components."""
    print("\n" + "=" * 70)
    print("PHASE 5: Reliability & Metrics")
    print("=" * 70)
    
    # Circuit Breaker
    from S_TIER_LLM_CORE.observability import CircuitBreaker, CircuitConfig
    
    breaker = CircuitBreaker("test", CircuitConfig())
    
    def dummy_func():
        return "success"
    
    def test_circuit_breaker():
        breaker.call(dummy_func)
    
    stats = benchmark(test_circuit_breaker, iterations=10000)
    print_stats("CircuitBreaker.call() overhead", stats)
    
    # Rate Limiter
    from S_TIER_LLM_CORE.observability import TokenBucketLimiter
    
    limiter = TokenBucketLimiter(rate=1000000, capacity=1000000, window_seconds=1)
    
    def test_rate_limiter():
        limiter.allow("user")
    
    stats = benchmark(test_rate_limiter, iterations=10000)
    print_stats("TokenBucketLimiter.allow()", stats)
    
    # Metrics - Counter
    from S_TIER_LLM_CORE.observability import MetricsRegistry, PrometheusCounter
    
    registry = MetricsRegistry()
    counter = PrometheusCounter("test_counter", "Test counter")
    registry.register(counter)
    
    def test_counter_inc():
        counter.inc()
    
    stats = benchmark(test_counter_inc, iterations=10000)
    print_stats("Counter.inc()", stats)
    
    # Metrics - Gauge
    from S_TIER_LLM_CORE.observability import PrometheusGauge
    
    gauge = PrometheusGauge("test_gauge", "Test gauge")
    
    def test_gauge_set():
        gauge.set(42.0)
    
    stats = benchmark(test_gauge_set, iterations=10000)
    print_stats("Gauge.set()", stats)
    
    # Metrics - Histogram
    from S_TIER_LLM_CORE.observability import PrometheusHistogram
    
    histogram = PrometheusHistogram("test_histogram", "Test histogram")
    
    def test_histogram_observe():
        histogram.observe(0.5)
    
    stats = benchmark(test_histogram_observe, iterations=10000)
    print_stats("Histogram.observe()", stats)


def main():
    """Run all benchmarks."""
    print("=" * 70)
    print("S_TIER_LLM_CORE Performance Benchmarks")
    print("=" * 70)
    print("\nNote: Times in microseconds (μs), 1000 μs = 1 ms")
    
    try:
        benchmark_phase1()
    except Exception as e:
        print(f"\n❌ Phase 1 benchmark failed: {e}")
    
    try:
        benchmark_phase4()
    except Exception as e:
        print(f"\n❌ Phase 4 benchmark failed: {e}")
    
    try:
        benchmark_phase5()
    except Exception as e:
        print(f"\n❌ Phase 5 benchmark failed: {e}")
    
    print("\n" + "=" * 70)
    print("Benchmarks Complete")
    print("=" * 70)


if __name__ == "__main__":
    main()
