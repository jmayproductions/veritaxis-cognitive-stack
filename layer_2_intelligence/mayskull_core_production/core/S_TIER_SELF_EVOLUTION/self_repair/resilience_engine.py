# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Resilience Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class ResilienceLevel(str, Enum):
    """Levels of resilience."""
    MAXIMUM = "maximum"          # Full redundancy, instant recovery
    HIGH = "high"                # Strong resilience
    MODERATE = "moderate"        # Standard resilience
    LOW = "low"                  # Minimal resilience
    VULNERABLE = "vulnerable"    # No resilience


class ResilienceMetric(str, Enum):
    """Metrics for measuring resilience."""
    RECOVERY_TIME = "recovery_time"
    FAULT_TOLERANCE = "fault_tolerance"
    REDUNDANCY = "redundancy"
    ADAPTABILITY = "adaptability"
    ROBUSTNESS = "robustness"


@dataclass
class ResilienceScore:
    """A resilience score."""
    score_id: str
    metric: ResilienceMetric
    value: float
    level: ResilienceLevel
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ResilienceReport:
    """A complete resilience report."""
    report_id: str
    scores: List[ResilienceScore]
    overall_level: ResilienceLevel
    overall_score: float
    recommendations: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


class ResilienceEngine:
    """
    Engine for managing system resilience.
    
    Provides:
    - Resilience measurement
    - Resilience enhancement
    - Resilience monitoring
    """
    
    def __init__(self):
        self._scores: List[ResilienceScore] = []
        self._reports: List[ResilienceReport] = []
        self._weights: Dict[ResilienceMetric, float] = {
            ResilienceMetric.RECOVERY_TIME: 0.25,
            ResilienceMetric.FAULT_TOLERANCE: 0.25,
            ResilienceMetric.REDUNDANCY: 0.2,
            ResilienceMetric.ADAPTABILITY: 0.15,
            ResilienceMetric.ROBUSTNESS: 0.15,
        }
        self._thresholds: Dict[ResilienceLevel, float] = {
            ResilienceLevel.MAXIMUM: 0.95,
            ResilienceLevel.HIGH: 0.8,
            ResilienceLevel.MODERATE: 0.6,
            ResilienceLevel.LOW: 0.4,
            ResilienceLevel.VULNERABLE: 0.0,
        }
        self._enhancements: List[Dict[str, Any]] = []
    
    def measure(
        self,
        metrics: Dict[ResilienceMetric, float],
    ) -> float:
        """Measure overall resilience."""
        total = 0.0
        weight_sum = 0.0
        
        for metric, value in metrics.items():
            weight = self._weights.get(metric, 0.1)
            total += value * weight
            weight_sum += weight
        
        return total / weight_sum if weight_sum > 0 else 0.0
    
    def _level_from_score(self, score: float) -> ResilienceLevel:
        """Convert score to resilience level."""
        for level in [
            ResilienceLevel.MAXIMUM,
            ResilienceLevel.HIGH,
            ResilienceLevel.MODERATE,
            ResilienceLevel.LOW,
        ]:
            if score >= self._thresholds[level]:
                return level
        return ResilienceLevel.VULNERABLE
    
    def score_metric(
        self,
        metric: ResilienceMetric,
        value: float,
    ) -> ResilienceScore:
        """Score a resilience metric."""
        level = self._level_from_score(value)
        
        score = ResilienceScore(
            score_id=str(uuid.uuid4()),
            metric=metric,
            value=value,
            level=level,
        )
        
        self._scores.append(score)
        return score
    
    def generate_report(
        self,
        metrics: Dict[ResilienceMetric, float],
    ) -> ResilienceReport:
        """Generate a comprehensive resilience report."""
        scores = []
        recommendations = []
        
        for metric, value in metrics.items():
            score = self.score_metric(metric, value)
            scores.append(score)
            
            if score.level in [ResilienceLevel.LOW, ResilienceLevel.VULNERABLE]:
                recommendations.append(f"Improve {metric.value}: currently at {value:.2f}")
        
        overall_score = self.measure(metrics)
        overall_level = self._level_from_score(overall_score)
        
        # Add general recommendations
        if overall_level == ResilienceLevel.VULNERABLE:
            recommendations.append("Critical: System needs immediate resilience improvements")
        elif overall_level == ResilienceLevel.LOW:
            recommendations.append("Warning: Consider adding redundancy and fault tolerance")
        
        report = ResilienceReport(
            report_id=str(uuid.uuid4()),
            scores=scores,
            overall_level=overall_level,
            overall_score=overall_score,
            recommendations=recommendations,
        )
        
        self._reports.append(report)
        return report
    
    def enhance(
        self,
        target: str,
        enhancement_type: str,
        parameters: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Apply a resilience enhancement."""
        enhancement = {
            "enhancement_id": str(uuid.uuid4()),
            "target": target,
            "type": enhancement_type,
            "parameters": parameters,
            "applied_at": datetime.now().isoformat(),
            "status": "applied",
        }
        
        self._enhancements.append(enhancement)
        return enhancement
    
    def recommend_enhancements(
        self,
        current_metrics: Dict[ResilienceMetric, float],
    ) -> List[Dict[str, Any]]:
        """Recommend resilience enhancements."""
        recommendations = []
        
        for metric, value in current_metrics.items():
            if value < 0.6:
                recommendations.append({
                    "metric": metric.value,
                    "current": value,
                    "target": 0.8,
                    "enhancement": self._get_enhancement_for_metric(metric),
                })
        
        # Sort by impact (lowest current value first)
        recommendations.sort(key=lambda r: r["current"])
        
        return recommendations
    
    def _get_enhancement_for_metric(self, metric: ResilienceMetric) -> str:
        """Get enhancement suggestion for a metric."""
        enhancements = {
            ResilienceMetric.RECOVERY_TIME: "Add automated recovery procedures",
            ResilienceMetric.FAULT_TOLERANCE: "Implement circuit breakers and retry logic",
            ResilienceMetric.REDUNDANCY: "Add component redundancy and failover",
            ResilienceMetric.ADAPTABILITY: "Implement adaptive load balancing",
            ResilienceMetric.ROBUSTNESS: "Add input validation and error handling",
        }
        return enhancements.get(metric, "Review and improve")
    
    def simulate_failure(
        self,
        component: str,
        failure_type: str,
        current_metrics: Dict[ResilienceMetric, float],
    ) -> Dict[str, Any]:
        """Simulate a failure to assess resilience."""
        # Calculate impact
        impact_factors = {
            "crash": 0.3,
            "hang": 0.2,
            "performance": 0.1,
            "data_loss": 0.4,
        }
        
        impact = impact_factors.get(failure_type, 0.2)
        
        # Calculate recovery capability
        recovery_capability = current_metrics.get(ResilienceMetric.RECOVERY_TIME, 0.5)
        fault_tolerance = current_metrics.get(ResilienceMetric.FAULT_TOLERANCE, 0.5)
        
        recovery_time_estimate = (1.0 - recovery_capability) * 100  # seconds
        survival_probability = fault_tolerance * (1.0 - impact)
        
        return {
            "component": component,
            "failure_type": failure_type,
            "impact": impact,
            "recovery_time_estimate": recovery_time_estimate,
            "survival_probability": survival_probability,
            "recommendation": "enhance" if survival_probability < 0.7 else "acceptable",
        }
    
    def get_resilience_trend(self, window: int = 10) -> Dict[str, Any]:
        """Get resilience trend."""
        recent_reports = self._reports[-window:]
        
        if not recent_reports:
            return {"trend": "unknown", "samples": 0}
        
        scores = [r.overall_score for r in recent_reports]
        
        if len(scores) < 2:
            return {"trend": "stable", "samples": len(scores)}
        
        first_half = scores[:len(scores)//2]
        second_half = scores[len(scores)//2:]
        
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
            "samples": len(scores),
            "current_avg": avg_second,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get resilience engine statistics."""
        by_level = {}
        for score in self._scores:
            by_level[score.level.value] = by_level.get(score.level.value, 0) + 1
        
        return {
            "total_scores": len(self._scores),
            "total_reports": len(self._reports),
            "total_enhancements": len(self._enhancements),
            "by_level": by_level,
        }
