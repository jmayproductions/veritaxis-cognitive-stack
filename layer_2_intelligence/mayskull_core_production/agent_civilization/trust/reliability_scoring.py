# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Reliability Scoring
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class ReliabilityMetricType(str, Enum):
    """Types of reliability metrics."""
    AVAILABILITY = "availability"
    CONSISTENCY = "consistency"
    TIMELINESS = "timeliness"
    ACCURACY = "accuracy"
    STABILITY = "stability"


@dataclass
class ReliabilityMetric:
    """A reliability metric measurement."""
    metric_id: str
    agent_id: str
    metric_type: ReliabilityMetricType
    value: float
    sample_size: int
    measured_at: datetime
    window: timedelta
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ReliabilityScore:
    """Reliability score result."""
    agent_id: str
    overall_score: float
    metric_scores: Dict[ReliabilityMetricType, float]
    sample_size: int
    computed_at: datetime
    trend: str  # "improving", "stable", "declining"


class ReliabilityScoring:
    """
    Reliability scoring based on historical performance.
    
    Provides:
    - Metric tracking
    - Rolling window calculations
    - Trend analysis
    """
    
    # Default metric weights
    DEFAULT_WEIGHTS = {
        ReliabilityMetricType.AVAILABILITY: 0.25,
        ReliabilityMetricType.CONSISTENCY: 0.2,
        ReliabilityMetricType.TIMELINESS: 0.2,
        ReliabilityMetricType.ACCURACY: 0.25,
        ReliabilityMetricType.STABILITY: 0.1,
    }
    
    def __init__(
        self,
        window: timedelta = timedelta(days=7),
        history_limit: int = 1000,
    ):
        self._metrics: Dict[str, ReliabilityMetric] = {}
        self._by_agent: Dict[str, List[str]] = {}
        self._weights = self.DEFAULT_WEIGHTS.copy()
        self._window = window
        self._history_limit = history_limit
    
    def record_metric(
        self,
        agent_id: str,
        metric_type: ReliabilityMetricType,
        value: float,
        sample_size: int = 1,
    ) -> ReliabilityMetric:
        """Record a reliability metric."""
        metric = ReliabilityMetric(
            metric_id=str(uuid.uuid4()),
            agent_id=agent_id,
            metric_type=metric_type,
            value=max(0.0, min(1.0, value)),
            sample_size=sample_size,
            measured_at=datetime.now(),
            window=self._window,
        )
        
        self._metrics[metric.metric_id] = metric
        
        if agent_id not in self._by_agent:
            self._by_agent[agent_id] = []
        self._by_agent[agent_id].append(metric.metric_id)
        
        # Trim history
        if len(self._by_agent[agent_id]) > self._history_limit:
            old_ids = self._by_agent[agent_id][:-self._history_limit]
            for mid in old_ids:
                del self._metrics[mid]
            self._by_agent[agent_id] = self._by_agent[agent_id][-self._history_limit:]
        
        return metric
    
    def record_availability(
        self,
        agent_id: str,
        available: bool,
    ) -> ReliabilityMetric:
        """Record availability observation."""
        return self.record_metric(
            agent_id,
            ReliabilityMetricType.AVAILABILITY,
            1.0 if available else 0.0,
        )
    
    def record_task_completion(
        self,
        agent_id: str,
        on_time: bool,
        accurate: bool,
    ) -> List[ReliabilityMetric]:
        """Record task completion metrics."""
        return [
            self.record_metric(
                agent_id,
                ReliabilityMetricType.TIMELINESS,
                1.0 if on_time else 0.0,
            ),
            self.record_metric(
                agent_id,
                ReliabilityMetricType.ACCURACY,
                1.0 if accurate else 0.0,
            ),
        ]
    
    def get_recent_metrics(
        self,
        agent_id: str,
        metric_type: Optional[ReliabilityMetricType] = None,
        window: Optional[timedelta] = None,
    ) -> List[ReliabilityMetric]:
        """Get recent metrics for an agent."""
        if agent_id not in self._by_agent:
            return []
        
        cutoff = datetime.now() - (window or self._window)
        metrics = []
        
        for mid in self._by_agent[agent_id]:
            metric = self._metrics.get(mid)
            if not metric:
                continue
            if metric.measured_at < cutoff:
                continue
            if metric_type and metric.metric_type != metric_type:
                continue
            metrics.append(metric)
        
        return metrics
    
    def compute_score(self, agent_id: str) -> ReliabilityScore:
        """Compute reliability score."""
        metrics = self.get_recent_metrics(agent_id)
        
        if not metrics:
            return ReliabilityScore(
                agent_id=agent_id,
                overall_score=0.5,
                metric_scores={mt: 0.5 for mt in ReliabilityMetricType},
                sample_size=0,
                computed_at=datetime.now(),
                trend="stable",
            )
        
        # Calculate per-type scores
        metric_scores = {}
        for metric_type in ReliabilityMetricType:
            type_metrics = [m for m in metrics if m.metric_type == metric_type]
            if type_metrics:
                total_samples = sum(m.sample_size for m in type_metrics)
                weighted_sum = sum(m.value * m.sample_size for m in type_metrics)
                metric_scores[metric_type] = weighted_sum / total_samples
            else:
                metric_scores[metric_type] = 0.5
        
        # Calculate overall score
        overall = 0.0
        total_weight = 0.0
        for metric_type, score in metric_scores.items():
            weight = self._weights.get(metric_type, 0.2)
            overall += score * weight
            total_weight += weight
        
        if total_weight > 0:
            overall /= total_weight
        
        # Calculate trend
        trend = self._calculate_trend(agent_id)
        
        return ReliabilityScore(
            agent_id=agent_id,
            overall_score=overall,
            metric_scores=metric_scores,
            sample_size=sum(m.sample_size for m in metrics),
            computed_at=datetime.now(),
            trend=trend,
        )
    
    def _calculate_trend(self, agent_id: str) -> str:
        """Calculate reliability trend."""
        metrics = self.get_recent_metrics(agent_id)
        if len(metrics) < 10:
            return "stable"
        
        # Sort by time
        sorted_metrics = sorted(metrics, key=lambda m: m.measured_at)
        
        # Compare first half to second half
        mid = len(sorted_metrics) // 2
        first_half = sorted_metrics[:mid]
        second_half = sorted_metrics[mid:]
        
        first_avg = sum(m.value for m in first_half) / len(first_half)
        second_avg = sum(m.value for m in second_half) / len(second_half)
        
        diff = second_avg - first_avg
        
        if diff > 0.05:
            return "improving"
        elif diff < -0.05:
            return "declining"
        return "stable"
    
    def get_availability_rate(
        self,
        agent_id: str,
        window: Optional[timedelta] = None,
    ) -> float:
        """Get availability rate."""
        metrics = self.get_recent_metrics(
            agent_id,
            ReliabilityMetricType.AVAILABILITY,
            window,
        )
        if not metrics:
            return 0.0
        
        return sum(m.value for m in metrics) / len(metrics)
    
    def get_accuracy_rate(
        self,
        agent_id: str,
        window: Optional[timedelta] = None,
    ) -> float:
        """Get accuracy rate."""
        metrics = self.get_recent_metrics(
            agent_id,
            ReliabilityMetricType.ACCURACY,
            window,
        )
        if not metrics:
            return 0.0
        
        return sum(m.value for m in metrics) / len(metrics)
    
    def compare_agents(
        self,
        agent_ids: List[str],
    ) -> List[ReliabilityScore]:
        """Compare reliability of agents."""
        scores = [self.compute_score(aid) for aid in agent_ids]
        return sorted(scores, key=lambda s: s.overall_score, reverse=True)
    
    def set_weight(
        self,
        metric_type: ReliabilityMetricType,
        weight: float,
    ) -> None:
        """Set weight for a metric type."""
        self._weights[metric_type] = weight
    
    def get_stats(self) -> Dict[str, Any]:
        """Get reliability scoring statistics."""
        return {
            "total_metrics": len(self._metrics),
            "agents_tracked": len(self._by_agent),
            "window": str(self._window),
            "weights": {
                mt.value: w
                for mt, w in self._weights.items()
            },
        }
