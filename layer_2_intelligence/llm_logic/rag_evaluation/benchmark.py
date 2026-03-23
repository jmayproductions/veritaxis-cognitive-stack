"""
Benchmark Runner

Run automated benchmarks and compare RAG systems.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Callable
from datetime import datetime
import time


@dataclass
class BenchmarkConfig:
    """
    Benchmark configuration.
    
    Controls benchmark execution:
    - Which metrics to calculate
    - Number of runs for averaging
    - Warmup runs
    - Timeout settings
    """
    name: str
    
    # Metrics to calculate
    calculate_retrieval: bool = True
    calculate_answer: bool = True
    calculate_latency: bool = True
    calculate_cost: bool = True
    
    # Execution settings
    num_runs: int = 1  # Number of runs per query
    warmup_runs: int = 0  # Warmup runs (not counted)
    timeout: Optional[float] = None  # Timeout per query (seconds)
    
    # Sampling
    sample_size: Optional[int] = None  # Sample N queries (None = all)
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ComparisonResult:
    """
    Comparison between two systems.
    
    Shows which system performs better on each metric.
    """
    system_a_name: str
    system_b_name: str
    
    # Metric comparisons (positive = A better, negative = B better)
    precision_diff: float = 0.0
    recall_diff: float = 0.0
    mrr_diff: float = 0.0
    ndcg_diff: float = 0.0
    
    correctness_diff: float = 0.0
    relevance_diff: float = 0.0
    completeness_diff: float = 0.0
    fluency_diff: float = 0.0
    
    latency_diff: float = 0.0  # Negative is better (faster)
    cost_diff: float = 0.0  # Negative is better (cheaper)
    
    winner: str = ""  # Which system won overall
    
    def __post_init__(self):
        """Determine winner"""
        if not self.winner:
            # Count wins
            a_wins = 0
            b_wins = 0
            
            metrics = [
                self.precision_diff, self.recall_diff, self.mrr_diff, self.ndcg_diff,
                self.correctness_diff, self.relevance_diff, 
                self.completeness_diff, self.fluency_diff,
                -self.latency_diff,  # Flip (lower is better)
                -self.cost_diff  # Flip (lower is better)
            ]
            
            for diff in metrics:
                if diff > 0.01:  # A wins
                    a_wins += 1
                elif diff < -0.01:  # B wins
                    b_wins += 1
            
            if a_wins > b_wins:
                self.winner = self.system_a_name
            elif b_wins > a_wins:
                self.winner = self.system_b_name
            else:
                self.winner = "tie"


@dataclass
class PerformanceProfile:
    """
    Performance profile for a system.
    
    Tracks latency and throughput over time.
    """
    system_name: str
    
    # Latency statistics
    avg_latency: float = 0.0
    min_latency: float = 0.0
    max_latency: float = 0.0
    p50_latency: float = 0.0
    p95_latency: float = 0.0
    p99_latency: float = 0.0
    
    # Throughput
    queries_per_second: float = 0.0
    
    # Cost
    total_cost: float = 0.0
    cost_per_query: float = 0.0


@dataclass
class BenchmarkResult:
    """
    Complete benchmark results.
    
    Includes:
    - System performance
    - Per-query results
    - Aggregate metrics
    - Performance profile
    """
    config: BenchmarkConfig
    system_name: str
    
    # Aggregate metrics
    avg_precision: float = 0.0
    avg_recall: float = 0.0
    avg_f1: float = 0.0
    avg_mrr: float = 0.0
    avg_ndcg: float = 0.0
    
    avg_correctness: float = 0.0
    avg_relevance: float = 0.0
    avg_completeness: float = 0.0
    avg_fluency: float = 0.0
    
    # Performance
    performance: Optional[PerformanceProfile] = None
    
    # Per-query results
    query_results: List[Any] = field(default_factory=list)
    
    # Metadata
    timestamp: str = ""
    duration: float = 0.0
    num_queries: int = 0
    
    def __post_init__(self):
        """Set timestamp"""
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()


class BenchmarkRunner:
    """
    Run automated benchmarks on RAG systems.
    
    Supports:
    - Single system evaluation
    - A/B comparison
    - Performance profiling
    - Latency/cost tracking
    
    Example:
        runner = BenchmarkRunner()
        
        # Configure benchmark
        config = BenchmarkConfig(
            name="redis_benchmark",
            num_runs=3,
            warmup_runs=1,
            sample_size=100
        )
        
        # Run benchmark
        result = runner.run(
            system=my_rag_system,
            dataset=ground_truth,
            config=config
        )
        
        print(f"Precision: {result.avg_precision:.1%}")
        print(f"Latency: {result.performance.avg_latency:.0f}ms")
        
        # Compare systems
        comparison = runner.compare(
            system_a=my_rag_system,
            system_b=baseline_system,
            dataset=ground_truth,
            config=config
        )
        
        print(f"Winner: {comparison.winner}")
    """
    
    def __init__(self):
        """Initialize benchmark runner"""
        self.evaluator = None  # Lazy load
    
    def run(
        self,
        system: Any,
        dataset: Any,
        config: BenchmarkConfig
    ) -> BenchmarkResult:
        """
        Run benchmark on a system.
        
        Args:
            system: RAG system to evaluate
            dataset: Ground truth dataset
            config: Benchmark configuration
            
        Returns:
            Benchmark results
        """
        from .core import RAGEvaluator, EvaluationConfig
        
        if self.evaluator is None:
            self.evaluator = RAGEvaluator()
        
        # Sample dataset if needed
        items = list(dataset.items)
        if config.sample_size and config.sample_size < len(items):
            import random
            items = random.sample(items, config.sample_size)
        
        # Warmup runs
        if config.warmup_runs > 0:
            for _ in range(config.warmup_runs):
                if items:
                    _ = system.query(items[0].query)
        
        # Run benchmark
        start_time = time.time()
        latencies = []
        results = []
        
        for item in items:
            # Run query with timing
            query_start = time.time()
            
            try:
                # Execute query (with timeout if specified)
                if config.timeout:
                    import signal
                    signal.alarm(int(config.timeout))
                
                answer = system.query(item.query)
                
                if config.timeout:
                    signal.alarm(0)  # Cancel timeout
                
            except Exception as e:
                print(f"Error on query {item.query_id}: {e}")
                continue
            
            query_time = time.time() - query_start
            latencies.append(query_time)
            
            # Evaluate
            eval_config = EvaluationConfig(
                calculate_precision=config.calculate_retrieval,
                calculate_recall=config.calculate_retrieval,
                calculate_mrr=config.calculate_retrieval,
                calculate_ndcg=config.calculate_retrieval,
                calculate_correctness=config.calculate_answer,
                calculate_relevance=config.calculate_answer,
                calculate_completeness=config.calculate_answer,
                calculate_fluency=config.calculate_answer
            )
            
            result = self.evaluator.evaluate_single(
                query=item.query,
                retrieved_docs=getattr(answer, 'sources', []),
                generated_answer=str(answer),
                relevant_docs=item.relevant_docs,
                reference_answer=item.reference_answer,
                config=eval_config
            )
            
            results.append(result)
        
        duration = time.time() - start_time
        
        # Calculate aggregate metrics
        benchmark_result = BenchmarkResult(
            config=config,
            system_name=getattr(system, 'name', 'unknown'),
            num_queries=len(results),
            duration=duration,
            query_results=results
        )
        
        if results:
            benchmark_result.avg_precision = sum(r.retrieval_metrics.precision for r in results) / len(results)
            benchmark_result.avg_recall = sum(r.retrieval_metrics.recall for r in results) / len(results)
            benchmark_result.avg_f1 = sum(r.retrieval_metrics.f1 for r in results) / len(results)
            benchmark_result.avg_mrr = sum(r.retrieval_metrics.mrr for r in results) / len(results)
            benchmark_result.avg_ndcg = sum(r.retrieval_metrics.ndcg for r in results) / len(results)
            
            benchmark_result.avg_correctness = sum(r.answer_metrics.correctness for r in results) / len(results)
            benchmark_result.avg_relevance = sum(r.answer_metrics.relevance for r in results) / len(results)
            benchmark_result.avg_completeness = sum(r.answer_metrics.completeness for r in results) / len(results)
            benchmark_result.avg_fluency = sum(r.answer_metrics.fluency for r in results) / len(results)
        
        # Performance profile
        if latencies:
            benchmark_result.performance = self._create_performance_profile(
                system_name=benchmark_result.system_name,
                latencies=latencies,
                duration=duration
            )
        
        return benchmark_result
    
    def compare(
        self,
        system_a: Any,
        system_b: Any,
        dataset: Any,
        config: BenchmarkConfig
    ) -> ComparisonResult:
        """
        Compare two systems.
        
        Args:
            system_a: First system
            system_b: Second system
            dataset: Ground truth dataset
            config: Benchmark configuration
            
        Returns:
            Comparison results
        """
        # Run benchmarks
        result_a = self.run(system_a, dataset, config)
        result_b = self.run(system_b, dataset, config)
        
        # Compare
        comparison = ComparisonResult(
            system_a_name=result_a.system_name,
            system_b_name=result_b.system_name,
            precision_diff=result_a.avg_precision - result_b.avg_precision,
            recall_diff=result_a.avg_recall - result_b.avg_recall,
            mrr_diff=result_a.avg_mrr - result_b.avg_mrr,
            ndcg_diff=result_a.avg_ndcg - result_b.avg_ndcg,
            correctness_diff=result_a.avg_correctness - result_b.avg_correctness,
            relevance_diff=result_a.avg_relevance - result_b.avg_relevance,
            completeness_diff=result_a.avg_completeness - result_b.avg_completeness,
            fluency_diff=result_a.avg_fluency - result_b.avg_fluency,
            latency_diff=result_a.performance.avg_latency - result_b.performance.avg_latency if result_a.performance and result_b.performance else 0.0,
            cost_diff=result_a.performance.total_cost - result_b.performance.total_cost if result_a.performance and result_b.performance else 0.0
        )
        
        return comparison
    
    def _create_performance_profile(
        self,
        system_name: str,
        latencies: List[float],
        duration: float
    ) -> PerformanceProfile:
        """Create performance profile from latency data"""
        if not latencies:
            return PerformanceProfile(system_name=system_name)
        
        sorted_latencies = sorted(latencies)
        
        return PerformanceProfile(
            system_name=system_name,
            avg_latency=sum(latencies) / len(latencies),
            min_latency=min(latencies),
            max_latency=max(latencies),
            p50_latency=sorted_latencies[len(latencies) // 2],
            p95_latency=sorted_latencies[int(len(latencies) * 0.95)],
            p99_latency=sorted_latencies[int(len(latencies) * 0.99)],
            queries_per_second=len(latencies) / duration if duration > 0 else 0.0
        )
