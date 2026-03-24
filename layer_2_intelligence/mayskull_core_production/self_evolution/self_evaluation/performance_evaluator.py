# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Performance Evaluator
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class PerformanceMetric(str, Enum):
    """Types of performance metrics."""
    LATENCY = "latency"
    THROUGHPUT = "throughput"
    ACCURACY = "accuracy"
    ERROR_RATE = "error_rate"
    RESOURCE_USAGE = "resource_usage"
    RESPONSE_TIME = "response_time"


class PerformanceGrade(str, Enum):
    """Performance grades."""
    EXCELLENT = "excellent"    # 90-100%
    GOOD = "good"              # 75-90%
    ACCEPTABLE = "acceptable"  # 60-75%
    POOR = "poor"              # 40-60%
    FAILING = "failing"        # <40%


@dataclass
class PerformanceScore:
    """A performance score for a metric."""
    score_id: str
    metric: PerformanceMetric
    value: float
    normalized: float  # 0.0 to 1.0
    grade: PerformanceGrade
    benchmark: float
    timestamp: datetime = field(default_factory=datetime.now)
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PerformanceReport:
    """A comprehensive performance report."""
    report_id: str
    scores: List[PerformanceScore]
    overall_grade: PerformanceGrade
    overall_score: float
    recommendations: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


class PerformanceEvaluator:
    """
    Evaluator for system performance.
    
    Assesses:
    - Latency
    - Throughput
    - Accuracy
    - Resource efficiency
    """
    
    def __init__(self):
        self._benchmarks: Dict[PerformanceMetric, float] = {
            PerformanceMetric.LATENCY: 100.0,  # ms (lower is better)
            PerformanceMetric.THROUGHPUT: 1000.0,  # ops/sec
            PerformanceMetric.ACCURACY: 0.95,
            PerformanceMetric.ERROR_RATE: 0.01,  # (lower is better)
            PerformanceMetric.RESOURCE_USAGE: 0.5,  # (lower is better)
            PerformanceMetric.RESPONSE_TIME: 200.0,  # ms (lower is better)
        }
        self._weights: Dict[PerformanceMetric, float] = {
            PerformanceMetric.LATENCY: 0.2,
            PerformanceMetric.THROUGHPUT: 0.2,
            PerformanceMetric.ACCURACY: 0.25,
            PerformanceMetric.ERROR_RATE: 0.15,
            PerformanceMetric.RESOURCE_USAGE: 0.1,
            PerformanceMetric.RESPONSE_TIME: 0.1,
        }
        self._scores: List[PerformanceScore] = []
        self._reports: List[PerformanceReport] = []
    
    def evaluate(
        self,
        metrics: Dict[PerformanceMetric, float],
    ) -> float:
        """Evaluate overall performance from metrics."""
        if not metrics:
            return 0.0
        
        total = 0.0
        weight_sum = 0.0
        
        for metric, value in metrics.items():
            normalized = self._normalize(metric, value)
            weight = self._weights.get(metric, 0.1)
            total += normalized * weight
            weight_sum += weight
        
        return total / weight_sum if weight_sum > 0 else 0.0
    
    def _normalize(
        self,
        metric: PerformanceMetric,
        value: float,
    ) -> float:
        """Normalize a metric value to 0.0-1.0."""
        benchmark = self._benchmarks.get(metric, 1.0)
        
        # For metrics where lower is better
        if metric in [
            PerformanceMetric.LATENCY,
            PerformanceMetric.ERROR_RATE,
            PerformanceMetric.RESOURCE_USAGE,
            PerformanceMetric.RESPONSE_TIME,
        ]:
            if value <= 0:
                return 1.0
            return min(1.0, benchmark / value)
        
        # For metrics where higher is better
        if benchmark <= 0:
            return 0.0
        return min(1.0, value / benchmark)
    
    def _grade(self, normalized: float) -> PerformanceGrade:
        """Convert normalized score to grade."""
        if normalized >= 0.9:
            return PerformanceGrade.EXCELLENT
        elif normalized >= 0.75:
            return PerformanceGrade.GOOD
        elif normalized >= 0.6:
            return PerformanceGrade.ACCEPTABLE
        elif normalized >= 0.4:
            return PerformanceGrade.POOR
        else:
            return PerformanceGrade.FAILING
    
    def score_metric(
        self,
        metric: PerformanceMetric,
        value: float,
    ) -> PerformanceScore:
        """Score a single metric."""
        normalized = self._normalize(metric, value)
        grade = self._grade(normalized)
        
        score = PerformanceScore(
            score_id=str(uuid.uuid4()),
            metric=metric,
            value=value,
            normalized=normalized,
            grade=grade,
            benchmark=self._benchmarks.get(metric, 1.0),
        )
        
        self._scores.append(score)
        return score
    
    def generate_report(
        self,
        metrics: Dict[PerformanceMetric, float],
    ) -> PerformanceReport:
        """Generate a comprehensive performance report."""
        scores = []
        recommendations = []
        
        for metric, value in metrics.items():
            score = self.score_metric(metric, value)
            scores.append(score)
            
            # Generate recommendations for poor scores
            if score.grade in [PerformanceGrade.POOR, PerformanceGrade.FAILING]:
                recommendations.append(f"Improve {metric.value}: current {value}, target {score.benchmark}")
        
        # Calculate overall
        overall_score = self.evaluate(metrics)
        overall_grade = self._grade(overall_score)
        
        report = PerformanceReport(
            report_id=str(uuid.uuid4()),
            scores=scores,
            overall_grade=overall_grade,
            overall_score=overall_score,
            recommendations=recommendations,
        )
        
        self._reports.append(report)
        return report
    
    def set_benchmark(
        self,
        metric: PerformanceMetric,
        benchmark: float,
    ) -> None:
        """Set benchmark for a metric."""
        self._benchmarks[metric] = benchmark
    
    def set_weight(
        self,
        metric: PerformanceMetric,
        weight: float,
    ) -> None:
        """Set weight for a metric."""
        self._weights[metric] = weight
    
    def get_trend(
        self,
        metric: PerformanceMetric,
        window: int = 10,
    ) -> Dict[str, Any]:
        """Get performance trend for a metric."""
        metric_scores = [
            s for s in self._scores
            if s.metric == metric
        ][-window:]
        
        if not metric_scores:
            return {"trend": "unknown", "samples": 0}
        
        values = [s.normalized for s in metric_scores]
        
        if len(values) < 2:
            return {"trend": "stable", "samples": len(values)}
        
        # Simple trend detection
        first_half = values[:len(values)//2]
        second_half = values[len(values)//2:]
        
        avg_first = sum(first_half) / len(first_half)
        avg_second = sum(second_half) / len(second_half)
        
        if avg_second > avg_first * 1.05:
            trend = "improving"
        elif avg_second < avg_first * 0.95:
            trend = "degrading"
        else:
            trend = "stable"
        
        return {
            "trend": trend,
            "samples": len(values),
            "current_avg": avg_second,
            "previous_avg": avg_first,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get evaluator statistics."""
        by_metric = {}
        by_grade = {}
        
        for score in self._scores:
            by_metric[score.metric.value] = by_metric.get(score.metric.value, 0) + 1
            by_grade[score.grade.value] = by_grade.get(score.grade.value, 0) + 1
        
        return {
            "total_scores": len(self._scores),
            "total_reports": len(self._reports),
            "by_metric": by_metric,
            "by_grade": by_grade,
        }
