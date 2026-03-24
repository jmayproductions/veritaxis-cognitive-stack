"""
Evaluation Framework

Comprehensive evaluation and benchmarking.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class ComparisonReport:
    """Comparison between systems or versions"""
    report_id: str
    baseline_name: str
    candidate_name: str
    metrics_comparison: Dict[str, Dict[str, float]]
    winner: str
    improvement_percentage: float
    timestamp: datetime = field(default_factory=datetime.now)


class MetricCalculator:
    """
    Calculate evaluation metrics.
    
    Features:
    - Accuracy metrics
    - Performance metrics
    - Cost metrics
    - Custom metrics
    """
    
    def __init__(self):
        self.custom_metrics: Dict[str, Callable] = {}
    
    def add_custom_metric(
        self,
        metric_name: str,
        calculator: Callable
    ) -> None:
        """Add custom metric calculator"""
        self.custom_metrics[metric_name] = calculator
    
    def calculate_accuracy(
        self,
        predictions: List[Any],
        ground_truth: List[Any]
    ) -> float:
        """Calculate accuracy"""
        if len(predictions) != len(ground_truth):
            return 0.0
        
        correct = sum(1 for p, g in zip(predictions, ground_truth) if p == g)
        return correct / len(predictions)
    
    def calculate_precision_recall(
        self,
        predictions: List[bool],
        ground_truth: List[bool]
    ) -> Dict[str, float]:
        """Calculate precision and recall"""
        tp = sum(1 for p, g in zip(predictions, ground_truth) if p and g)
        fp = sum(1 for p, g in zip(predictions, ground_truth) if p and not g)
        fn = sum(1 for p, g in zip(predictions, ground_truth) if not p and g)
        
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        
        return {
            'precision': precision,
            'recall': recall,
            'f1': 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
        }


class PerformanceAnalyzer:
    """
    Analyze performance metrics.
    
    Features:
    - Latency analysis
    - Throughput calculation
    - Resource usage
    - Bottleneck identification
    """
    
    def __init__(self):
        self.performance_data: List[Dict[str, Any]] = []
    
    def analyze_latency(
        self,
        execution_times: List[float]
    ) -> Dict[str, float]:
        """Analyze latency metrics"""
        if not execution_times:
            return {}
        
        sorted_times = sorted(execution_times)
        
        return {
            'min': min(execution_times),
            'max': max(execution_times),
            'avg': sum(execution_times) / len(execution_times),
            'median': sorted_times[len(sorted_times) // 2],
            'p95': sorted_times[int(len(sorted_times) * 0.95)],
            'p99': sorted_times[int(len(sorted_times) * 0.99)]
        }
    
    def calculate_throughput(
        self,
        total_requests: int,
        total_time: float
    ) -> float:
        """Calculate requests per second"""
        if total_time == 0:
            return 0.0
        return total_requests / total_time


class BenchmarkSuite:
    """
    Benchmarking suite for comparing systems.
    
    Features:
    - Multi-system comparison
    - Baseline tracking
    - Performance regression detection
    """
    
    def __init__(self):
        self.baselines: Dict[str, Dict[str, float]] = {}
        self.benchmarks: List[Dict[str, Any]] = []
    
    def set_baseline(
        self,
        baseline_name: str,
        metrics: Dict[str, float]
    ) -> None:
        """Set baseline metrics"""
        self.baselines[baseline_name] = metrics
    
    def compare(
        self,
        baseline_name: str,
        candidate_metrics: Dict[str, float],
        candidate_name: str = "candidate"
    ) -> ComparisonReport:
        """Compare against baseline"""
        if baseline_name not in self.baselines:
            return ComparisonReport(
                report_id=f"compare_{len(self.benchmarks)}",
                baseline_name=baseline_name,
                candidate_name=candidate_name,
                metrics_comparison={},
                winner="unknown",
                improvement_percentage=0.0
            )
        
        baseline = self.baselines[baseline_name]
        
        comparison = {}
        improvements = []
        
        for metric_name in baseline.keys():
            if metric_name in candidate_metrics:
                baseline_val = baseline[metric_name]
                candidate_val = candidate_metrics[metric_name]
                
                comparison[metric_name] = {
                    'baseline': baseline_val,
                    'candidate': candidate_val,
                    'delta': candidate_val - baseline_val,
                    'improvement_pct': ((candidate_val - baseline_val) / baseline_val * 100) if baseline_val != 0 else 0.0
                }
                
                improvements.append(comparison[metric_name]['improvement_pct'])
        
        avg_improvement = sum(improvements) / len(improvements) if improvements else 0.0
        winner = candidate_name if avg_improvement > 0 else baseline_name
        
        report = ComparisonReport(
            report_id=f"compare_{len(self.benchmarks)}",
            baseline_name=baseline_name,
            candidate_name=candidate_name,
            metrics_comparison=comparison,
            winner=winner,
            improvement_percentage=avg_improvement
        )
        
        self.benchmarks.append({
            'report': report,
            'timestamp': datetime.now()
        })
        
        return report


class Evaluator:
    """
    Comprehensive evaluation orchestrator.
    
    Features:
    - Multi-metric evaluation
    - Statistical analysis
    - Confidence intervals
    """
    
    def __init__(self):
        self.metric_calculator = MetricCalculator()
        self.performance_analyzer = PerformanceAnalyzer()
    
    def evaluate(
        self,
        predictions: List[Any],
        ground_truth: List[Any],
        execution_times: Optional[List[float]] = None
    ) -> Dict[str, Any]:
        """Comprehensive evaluation"""
        results = {}
        
        # Accuracy
        results['accuracy'] = self.metric_calculator.calculate_accuracy(
            predictions,
            ground_truth
        )
        
        # Performance
        if execution_times:
            results['performance'] = self.performance_analyzer.analyze_latency(
                execution_times
            )
        
        return results


class EvaluationFramework:
    """
    Complete evaluation framework.
    
    Features:
    - Evaluator management
    - Benchmark suite
    - Metric calculation
    - Performance analysis
    - Comparison reporting
    """
    
    def __init__(self):
        self.evaluator = Evaluator()
        self.benchmark_suite = BenchmarkSuite()
        self.evaluation_history: List[Dict[str, Any]] = []
    
    def evaluate_system(
        self,
        system_name: str,
        predictions: List[Any],
        ground_truth: List[Any],
        execution_times: Optional[List[float]] = None
    ) -> Dict[str, Any]:
        """Evaluate system performance"""
        results = self.evaluator.evaluate(
            predictions,
            ground_truth,
            execution_times
        )
        
        evaluation = {
            'system_name': system_name,
            'results': results,
            'timestamp': datetime.now()
        }
        
        self.evaluation_history.append(evaluation)
        
        return evaluation
    
    def compare_systems(
        self,
        baseline_name: str,
        candidate_name: str,
        candidate_metrics: Dict[str, float]
    ) -> ComparisonReport:
        """Compare two systems"""
        return self.benchmark_suite.compare(
            baseline_name,
            candidate_metrics,
            candidate_name
        )
    
    def get_evaluation_summary(self) -> Dict[str, Any]:
        """Get evaluation summary"""
        return {
            'total_evaluations': len(self.evaluation_history),
            'systems_evaluated': list(set(
                e['system_name'] for e in self.evaluation_history
            )),
            'benchmarks_run': len(self.benchmark_suite.benchmarks),
            'baselines': list(self.benchmark_suite.baselines.keys())
        }
