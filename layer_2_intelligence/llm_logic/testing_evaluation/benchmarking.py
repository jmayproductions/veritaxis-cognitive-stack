"""
Benchmarking Framework

Performance benchmarking and regression detection.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import time
import statistics


class BenchmarkMetric(Enum):
    """Metrics for benchmarking"""
    LATENCY = "latency"
    THROUGHPUT = "throughput"
    MEMORY_USAGE = "memory_usage"
    CPU_USAGE = "cpu_usage"
    ERROR_RATE = "error_rate"
    TOKENS_PER_SECOND = "tokens_per_second"
    REQUESTS_PER_SECOND = "requests_per_second"
    SUCCESS_RATE = "success_rate"


@dataclass
class Benchmark:
    """Performance benchmark definition"""
    benchmark_id: str
    name: str
    metric: BenchmarkMetric
    target_function: Callable
    iterations: int = 100
    warmup_iterations: int = 10
    results: List[float] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)
    
    # Statistics
    mean: float = 0.0
    median: float = 0.0
    p50: float = 0.0
    p95: float = 0.0
    p99: float = 0.0
    min_value: float = 0.0
    max_value: float = 0.0
    std_dev: float = 0.0


@dataclass
class PerformanceBaseline:
    """Baseline for regression detection"""
    baseline_id: str
    benchmark_id: str
    metric: BenchmarkMetric
    baseline_value: float
    threshold: float  # Acceptable deviation (e.g., 0.10 for 10%)
    timestamp: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RegressionDetection:
    """Regression detection result"""
    detection_id: str
    benchmark_id: str
    baseline_value: float
    current_value: float
    deviation: float
    is_regression: bool
    severity: str  # 'minor', 'moderate', 'severe'
    timestamp: datetime = field(default_factory=datetime.now)


class BenchmarkFramework:
    """
    Performance benchmarking and regression detection framework.
    
    Features:
    - Multi-metric benchmarking (latency, throughput, memory, etc.)
    - Statistical analysis (mean, median, percentiles)
    - Baseline establishment and tracking
    - Regression detection with thresholds
    - Performance trend analysis
    - Comparative benchmarking
    """
    
    def __init__(self):
        self.benchmarks: Dict[str, Benchmark] = {}
        self.baselines: Dict[str, PerformanceBaseline] = {}
        self.regressions: List[RegressionDetection] = []
        self.benchmark_history: List[Benchmark] = []
    
    def register_benchmark(
        self,
        benchmark_id: str,
        name: str,
        metric: BenchmarkMetric,
        target_function: Callable,
        iterations: int = 100,
        warmup_iterations: int = 10
    ) -> Benchmark:
        """Register a performance benchmark"""
        benchmark = Benchmark(
            benchmark_id=benchmark_id,
            name=name,
            metric=metric,
            target_function=target_function,
            iterations=iterations,
            warmup_iterations=warmup_iterations
        )
        
        self.benchmarks[benchmark_id] = benchmark
        return benchmark
    
    def run_benchmark(
        self,
        benchmark_id: str,
        test_input: Optional[Dict[str, Any]] = None
    ) -> Benchmark:
        """Execute benchmark with statistical analysis"""
        if benchmark_id not in self.benchmarks:
            raise ValueError(f"Benchmark {benchmark_id} not found")
        
        benchmark = self.benchmarks[benchmark_id]
        results = []
        
        # Warmup iterations
        for _ in range(benchmark.warmup_iterations):
            benchmark.target_function(test_input)
        
        # Actual benchmark iterations
        for _ in range(benchmark.iterations):
            start_time = time.time()
            
            try:
                benchmark.target_function(test_input)
                elapsed = time.time() - start_time
                
                # Convert to appropriate metric
                if benchmark.metric == BenchmarkMetric.LATENCY:
                    results.append(elapsed * 1000)  # ms
                elif benchmark.metric == BenchmarkMetric.THROUGHPUT:
                    results.append(1 / elapsed if elapsed > 0 else 0)  # ops/sec
                elif benchmark.metric == BenchmarkMetric.TOKENS_PER_SECOND:
                    # Assume function returns token count
                    token_count = 100  # Placeholder
                    results.append(token_count / elapsed if elapsed > 0 else 0)
                else:
                    results.append(elapsed)
            
            except Exception as e:
                print(f"Benchmark iteration error: {str(e)}")
                results.append(float('inf'))
        
        # Calculate statistics
        benchmark.results = results
        benchmark.mean = statistics.mean(results)
        benchmark.median = statistics.median(results)
        benchmark.min_value = min(results)
        benchmark.max_value = max(results)
        benchmark.std_dev = statistics.stdev(results) if len(results) > 1 else 0.0
        
        # Calculate percentiles
        sorted_results = sorted(results)
        benchmark.p50 = sorted_results[len(sorted_results) // 2]
        benchmark.p95 = sorted_results[int(len(sorted_results) * 0.95)]
        benchmark.p99 = sorted_results[int(len(sorted_results) * 0.99)]
        
        # Store in history
        self.benchmark_history.append(benchmark)
        
        return benchmark
    
    def establish_baseline(
        self,
        benchmark_id: str,
        threshold: float = 0.10,
        metadata: Optional[Dict[str, Any]] = None
    ) -> PerformanceBaseline:
        """Establish performance baseline from benchmark"""
        if benchmark_id not in self.benchmarks:
            raise ValueError(f"Benchmark {benchmark_id} not found")
        
        benchmark = self.benchmarks[benchmark_id]
        
        if not benchmark.results:
            raise ValueError(f"Benchmark {benchmark_id} has no results")
        
        baseline = PerformanceBaseline(
            baseline_id=f"baseline_{benchmark_id}_{int(time.time())}",
            benchmark_id=benchmark_id,
            metric=benchmark.metric,
            baseline_value=benchmark.p50,  # Use median as baseline
            threshold=threshold,
            timestamp=datetime.now(),
            metadata=metadata or {}
        )
        
        self.baselines[benchmark_id] = baseline
        return baseline
    
    def detect_regression(
        self,
        benchmark_id: str,
        current_benchmark: Optional[Benchmark] = None
    ) -> Optional[RegressionDetection]:
        """Detect performance regression against baseline"""
        if benchmark_id not in self.baselines:
            return None
        
        baseline = self.baselines[benchmark_id]
        
        # Use provided benchmark or latest run
        if current_benchmark is None:
            if benchmark_id not in self.benchmarks:
                return None
            current_benchmark = self.benchmarks[benchmark_id]
        
        if not current_benchmark.results:
            return None
        
        # Calculate deviation
        current_value = current_benchmark.p50
        baseline_value = baseline.baseline_value
        deviation = abs(current_value - baseline_value) / baseline_value
        
        # Determine if regression
        is_regression = deviation > baseline.threshold
        
        # Determine severity
        if deviation < baseline.threshold:
            severity = 'none'
        elif deviation < baseline.threshold * 2:
            severity = 'minor'
        elif deviation < baseline.threshold * 5:
            severity = 'moderate'
        else:
            severity = 'severe'
        
        detection = RegressionDetection(
            detection_id=f"regression_{benchmark_id}_{int(time.time())}",
            benchmark_id=benchmark_id,
            baseline_value=baseline_value,
            current_value=current_value,
            deviation=deviation,
            is_regression=is_regression,
            severity=severity
        )
        
        if is_regression:
            self.regressions.append(detection)
        
        return detection
    
    def compare_benchmarks(
        self,
        benchmark_id_a: str,
        benchmark_id_b: str
    ) -> Dict[str, Any]:
        """Compare two benchmarks"""
        if benchmark_id_a not in self.benchmarks or benchmark_id_b not in self.benchmarks:
            return {'error': 'One or both benchmarks not found'}
        
        bench_a = self.benchmarks[benchmark_id_a]
        bench_b = self.benchmarks[benchmark_id_b]
        
        if not bench_a.results or not bench_b.results:
            return {'error': 'One or both benchmarks have no results'}
        
        # Calculate relative performance
        speedup = bench_a.p50 / bench_b.p50 if bench_b.p50 > 0 else 0
        
        return {
            'benchmark_a': {
                'name': bench_a.name,
                'p50': bench_a.p50,
                'p95': bench_a.p95,
                'p99': bench_a.p99
            },
            'benchmark_b': {
                'name': bench_b.name,
                'p50': bench_b.p50,
                'p95': bench_b.p95,
                'p99': bench_b.p99
            },
            'speedup': speedup,
            'faster': benchmark_id_a if speedup > 1 else benchmark_id_b
        }
    
    def get_performance_trends(
        self,
        benchmark_id: str,
        window: int = 10
    ) -> Dict[str, Any]:
        """Analyze performance trends over time"""
        # Filter history for this benchmark
        history = [
            b for b in self.benchmark_history
            if b.benchmark_id == benchmark_id
        ][-window:]
        
        if len(history) < 2:
            return {'error': 'Insufficient history for trend analysis'}
        
        # Calculate trend
        p50_values = [b.p50 for b in history]
        trend = 'improving' if p50_values[-1] < p50_values[0] else 'degrading'
        
        # Calculate average change
        changes = [
            (p50_values[i] - p50_values[i-1]) / p50_values[i-1]
            for i in range(1, len(p50_values))
        ]
        avg_change = statistics.mean(changes) if changes else 0.0
        
        return {
            'benchmark_id': benchmark_id,
            'samples': len(history),
            'trend': trend,
            'average_change': avg_change,
            'current_p50': p50_values[-1],
            'best_p50': min(p50_values),
            'worst_p50': max(p50_values)
        }
    
    def run_all_benchmarks(
        self,
        test_input: Optional[Dict[str, Any]] = None
    ) -> List[Benchmark]:
        """Execute all registered benchmarks"""
        results = []
        
        for benchmark_id in self.benchmarks:
            benchmark = self.run_benchmark(benchmark_id, test_input)
            results.append(benchmark)
        
        return results
