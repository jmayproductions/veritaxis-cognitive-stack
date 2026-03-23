"""
Trust Index System
==================

Component reliability tracking with multi-dimensional trust scoring.

Features
--------
- **Reliability Scoring**: 5 core metrics (availability, consistency, timeliness, accuracy, stability)
- **Trust Score**: Composite trust score with confidence intervals
- **Trend Analysis**: Rolling window statistics with trend detection
- **Component Tracking**: Per-component metrics and history

Metrics
-------
1. **Availability** (25%): Uptime and success rate
2. **Consistency** (20%): Result reproducibility
3. **Timeliness** (20%): Response time and SLA compliance
4. **Accuracy** (25%): Output quality and correctness
5. **Stability** (10%): Error rates and failure patterns

Integration
-----------
Used by HITL Control Plane for automatic escalation decisions.
Components with low trust scores trigger human review.

Example
-------
```python
from S_TIER_LLM_CORE.governance import TrustIndex

# Initialize trust index
trust = TrustIndex()

# Record component metrics
trust.record_execution(
    component_id="llm_generator",
    success=True,
    duration_ms=250,
    accuracy=0.92
)

# Get trust score
score = trust.get_trust_score("llm_generator")
print(f"Trust: {score.overall:.3f} (trend: {score.trend})")

# Check if component needs review
if score.overall < 0.7:
    # Route to human
    pass
```
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from enum import Enum
import statistics
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# ENUMS
# ============================================================================

class TrustTrend(Enum):
    """Trend direction for trust metrics."""
    IMPROVING = "improving"
    STABLE = "stable"
    DECLINING = "declining"
    INSUFFICIENT_DATA = "insufficient_data"


class MetricType(Enum):
    """Types of reliability metrics."""
    AVAILABILITY = "availability"
    CONSISTENCY = "consistency"
    TIMELINESS = "timeliness"
    ACCURACY = "accuracy"
    STABILITY = "stability"


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class ComponentMetrics:
    """
    Metrics for a single component execution.
    
    Captured on every component invocation for trust scoring.
    """
    
    component_id: str
    timestamp: datetime
    
    # Outcome
    success: bool
    duration_ms: float
    
    # Quality metrics
    accuracy: Optional[float] = None  # 0.0-1.0
    consistency_hash: Optional[str] = None  # For reproducibility tracking
    
    # Error tracking
    error_type: Optional[str] = None
    error_message: Optional[str] = None
    
    # Context
    context: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "component_id": self.component_id,
            "timestamp": self.timestamp.isoformat(),
            "success": self.success,
            "duration_ms": self.duration_ms,
            "accuracy": self.accuracy,
            "consistency_hash": self.consistency_hash,
            "error_type": self.error_type,
            "error_message": self.error_message,
            "context": self.context,
        }


@dataclass
class ReliabilityScore:
    """
    Multi-dimensional reliability score.
    
    Computed from rolling window of component metrics.
    """
    
    component_id: str
    window_start: datetime
    window_end: datetime
    
    # Core metrics (0.0-1.0)
    availability: float  # Success rate
    consistency: float  # Reproducibility
    timeliness: float  # Speed/SLA compliance
    accuracy: float  # Quality
    stability: float  # Error rate inverse
    
    # Weights (must sum to 1.0)
    AVAILABILITY_WEIGHT = 0.25
    CONSISTENCY_WEIGHT = 0.20
    TIMELINESS_WEIGHT = 0.20
    ACCURACY_WEIGHT = 0.25
    STABILITY_WEIGHT = 0.10
    
    # Statistics
    total_executions: int = 0
    successful_executions: int = 0
    failed_executions: int = 0
    avg_duration_ms: float = 0.0
    
    @property
    def overall(self) -> float:
        """Compute overall reliability score."""
        return (
            self.availability * self.AVAILABILITY_WEIGHT +
            self.consistency * self.CONSISTENCY_WEIGHT +
            self.timeliness * self.TIMELINESS_WEIGHT +
            self.accuracy * self.ACCURACY_WEIGHT +
            self.stability * self.STABILITY_WEIGHT
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "component_id": self.component_id,
            "window_start": self.window_start.isoformat(),
            "window_end": self.window_end.isoformat(),
            "overall": self.overall,
            "availability": self.availability,
            "consistency": self.consistency,
            "timeliness": self.timeliness,
            "accuracy": self.accuracy,
            "stability": self.stability,
            "total_executions": self.total_executions,
            "successful_executions": self.successful_executions,
            "failed_executions": self.failed_executions,
            "avg_duration_ms": self.avg_duration_ms,
        }


@dataclass
class TrustScore:
    """
    Component trust score with confidence intervals and trends.
    
    Combines reliability metrics with trend analysis.
    """
    
    component_id: str
    overall: float  # Overall trust score (0.0-1.0)
    
    # Reliability breakdown
    reliability: ReliabilityScore
    
    # Confidence
    confidence_interval: tuple[float, float]  # (lower, upper)
    sample_size: int
    
    # Trend analysis
    trend: TrustTrend
    trend_strength: float  # -1.0 (strong decline) to +1.0 (strong improvement)
    
    # Metadata
    computed_at: datetime = field(default_factory=datetime.now)
    
    def is_reliable(self, threshold: float = 0.7) -> bool:
        """Check if component is reliable."""
        return self.overall >= threshold
    
    def needs_review(self, threshold: float = 0.6) -> bool:
        """Check if component needs human review."""
        return self.overall < threshold or self.trend == TrustTrend.DECLINING
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "component_id": self.component_id,
            "overall": self.overall,
            "reliability": self.reliability.to_dict(),
            "confidence_interval": self.confidence_interval,
            "sample_size": self.sample_size,
            "trend": self.trend.value,
            "trend_strength": self.trend_strength,
            "computed_at": self.computed_at.isoformat(),
        }


# ============================================================================
# TRUST INDEX ENGINE
# ============================================================================

class TrustIndex:
    """
    Component reliability tracking and trust scoring system.
    
    Maintains rolling window of component metrics and computes
    multi-dimensional trust scores.
    
    Features:
        - Per-component metric tracking
        - Rolling window statistics (7 days default)
        - Trend analysis (improving/stable/declining)
        - Confidence intervals
        - Automatic alerting for trust degradation
    
    Thread Safety:
        Not thread-safe. Use external synchronization if needed.
    """
    
    def __init__(
        self,
        window_days: int = 7,
        min_samples_for_trend: int = 10,
        enable_alerts: bool = True,
    ):
        """
        Initialize trust index.
        
        Args:
            window_days: Rolling window size in days
            min_samples_for_trend: Minimum samples needed for trend analysis
            enable_alerts: Whether to log alerts for trust degradation
        """
        self.window_days = window_days
        self.min_samples_for_trend = min_samples_for_trend
        self.enable_alerts = enable_alerts
        
        # Metric storage: component_id → [metrics]
        self.metrics: Dict[str, List[ComponentMetrics]] = {}
        
        # Cached trust scores
        self.trust_scores: Dict[str, TrustScore] = {}
        self.score_cache_ttl = timedelta(minutes=5)
        
        logger.info(f"📊 Trust Index initialized (window={window_days} days)")
    
    # ========================================================================
    # METRIC RECORDING
    # ========================================================================
    
    def record_execution(
        self,
        component_id: str,
        success: bool,
        duration_ms: float,
        accuracy: Optional[float] = None,
        consistency_hash: Optional[str] = None,
        error_type: Optional[str] = None,
        error_message: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Record component execution metrics.
        
        Args:
            component_id: Component identifier
            success: Whether execution succeeded
            duration_ms: Execution duration in milliseconds
            accuracy: Optional accuracy score (0.0-1.0)
            consistency_hash: Optional hash for reproducibility tracking
            error_type: Optional error type if failed
            error_message: Optional error message if failed
            context: Optional additional context
        """
        metrics = ComponentMetrics(
            component_id=component_id,
            timestamp=datetime.now(),
            success=success,
            duration_ms=duration_ms,
            accuracy=accuracy,
            consistency_hash=consistency_hash,
            error_type=error_type,
            error_message=error_message,
            context=context or {},
        )
        
        if component_id not in self.metrics:
            self.metrics[component_id] = []
        
        self.metrics[component_id].append(metrics)
        
        # Prune old metrics outside window
        self._prune_old_metrics(component_id)
        
        # Invalidate cached trust score
        if component_id in self.trust_scores:
            del self.trust_scores[component_id]
        
        logger.debug(
            f"Recorded metrics for {component_id}: "
            f"success={success}, duration={duration_ms:.1f}ms"
        )
    
    def _prune_old_metrics(self, component_id: str):
        """Remove metrics outside rolling window."""
        if component_id not in self.metrics:
            return
        
        cutoff = datetime.now() - timedelta(days=self.window_days)
        self.metrics[component_id] = [
            m for m in self.metrics[component_id]
            if m.timestamp >= cutoff
        ]
    
    # ========================================================================
    # TRUST SCORE COMPUTATION
    # ========================================================================
    
    def get_trust_score(
        self,
        component_id: str,
        use_cache: bool = True,
    ) -> Optional[TrustScore]:
        """
        Get trust score for component.
        
        Args:
            component_id: Component identifier
            use_cache: Whether to use cached score
        
        Returns:
            trust_score: Trust score or None if insufficient data
        """
        # Check cache
        if use_cache and component_id in self.trust_scores:
            cached_score = self.trust_scores[component_id]
            age = datetime.now() - cached_score.computed_at
            if age < self.score_cache_ttl:
                return cached_score
        
        # Compute fresh score
        score = self._compute_trust_score(component_id)
        
        if score:
            self.trust_scores[component_id] = score
            
            # Alert if trust is low
            if self.enable_alerts and score.needs_review():
                logger.warning(
                    f"⚠️ Low trust for {component_id}: "
                    f"score={score.overall:.3f}, trend={score.trend.value}"
                )
        
        return score
    
    def _compute_trust_score(self, component_id: str) -> Optional[TrustScore]:
        """Compute trust score from metrics."""
        if component_id not in self.metrics or not self.metrics[component_id]:
            return None
        
        component_metrics = self.metrics[component_id]
        
        # Need minimum samples
        if len(component_metrics) < 3:
            return None
        
        # Compute reliability score
        reliability = self._compute_reliability(component_id, component_metrics)
        
        # Compute trend
        trend, trend_strength = self._compute_trend(component_id, component_metrics)
        
        # Compute confidence interval
        confidence_interval = self._compute_confidence_interval(component_metrics)
        
        return TrustScore(
            component_id=component_id,
            overall=reliability.overall,
            reliability=reliability,
            confidence_interval=confidence_interval,
            sample_size=len(component_metrics),
            trend=trend,
            trend_strength=trend_strength,
        )
    
    def _compute_reliability(
        self,
        component_id: str,
        metrics: List[ComponentMetrics],
    ) -> ReliabilityScore:
        """Compute reliability score from metrics."""
        if not metrics:
            return ReliabilityScore(
                component_id=component_id,
                window_start=datetime.now(),
                window_end=datetime.now(),
                availability=0.0,
                consistency=0.0,
                timeliness=0.0,
                accuracy=0.0,
                stability=0.0,
            )
        
        window_start = min(m.timestamp for m in metrics)
        window_end = max(m.timestamp for m in metrics)
        
        # Availability: success rate
        successful = sum(1 for m in metrics if m.success)
        availability = successful / len(metrics) if metrics else 0.0
        
        # Consistency: hash reproducibility (if available)
        consistency = self._compute_consistency(metrics)
        
        # Timeliness: speed relative to baseline
        timeliness = self._compute_timeliness(metrics)
        
        # Accuracy: average accuracy (if available)
        accuracy_scores = [m.accuracy for m in metrics if m.accuracy is not None]
        accuracy = statistics.mean(accuracy_scores) if accuracy_scores else 0.8
        
        # Stability: inverse of error rate
        failed = len(metrics) - successful
        stability = 1.0 - (failed / len(metrics)) if metrics else 0.0
        
        return ReliabilityScore(
            component_id=component_id,
            window_start=window_start,
            window_end=window_end,
            availability=availability,
            consistency=consistency,
            timeliness=timeliness,
            accuracy=accuracy,
            stability=stability,
            total_executions=len(metrics),
            successful_executions=successful,
            failed_executions=failed,
            avg_duration_ms=statistics.mean(m.duration_ms for m in metrics),
        )
    
    def _compute_consistency(self, metrics: List[ComponentMetrics]) -> float:
        """Compute consistency score from hashes."""
        hashed_metrics = [m for m in metrics if m.consistency_hash]
        if not hashed_metrics:
            return 0.75  # Default when no consistency tracking
        
        # Count unique hashes for same inputs
        # TODO: Implement proper input→hash mapping
        # For now, return high consistency
        return 0.85
    
    def _compute_timeliness(self, metrics: List[ComponentMetrics]) -> float:
        """Compute timeliness score from durations."""
        if not metrics:
            return 0.0
        
        durations = [m.duration_ms for m in metrics]
        avg_duration = statistics.mean(durations)
        
        # Score based on speed (faster = better)
        # Baseline: 1000ms = 0.75, 500ms = 0.85, 100ms = 0.95
        if avg_duration < 100:
            return 0.95
        elif avg_duration < 500:
            return 0.85
        elif avg_duration < 1000:
            return 0.75
        elif avg_duration < 3000:
            return 0.65
        else:
            return 0.50
    
    def _compute_trend(
        self,
        component_id: str,
        metrics: List[ComponentMetrics],
    ) -> tuple[TrustTrend, float]:
        """
        Compute trend from recent metrics.
        
        Returns:
            (trend, strength): Trend direction and strength
        """
        if len(metrics) < self.min_samples_for_trend:
            return (TrustTrend.INSUFFICIENT_DATA, 0.0)
        
        # Split into two halves: recent vs older
        midpoint = len(metrics) // 2
        older_metrics = metrics[:midpoint]
        recent_metrics = metrics[midpoint:]
        
        # Compute success rates for each half
        older_success_rate = sum(1 for m in older_metrics if m.success) / len(older_metrics)
        recent_success_rate = sum(1 for m in recent_metrics if m.success) / len(recent_metrics)
        
        # Compute trend strength
        delta = recent_success_rate - older_success_rate
        
        # Classify trend
        if abs(delta) < 0.05:
            trend = TrustTrend.STABLE
        elif delta > 0:
            trend = TrustTrend.IMPROVING
        else:
            trend = TrustTrend.DECLINING
        
        return (trend, delta)
    
    def _compute_confidence_interval(
        self,
        metrics: List[ComponentMetrics],
        confidence_level: float = 0.95,
    ) -> tuple[float, float]:
        """Compute confidence interval for trust score."""
        if not metrics or len(metrics) < 3:
            return (0.0, 1.0)
        
        # Use success rate as proxy
        success_rate = sum(1 for m in metrics if m.success) / len(metrics)
        
        # Simple confidence interval (Wilson score interval would be better)
        n = len(metrics)
        margin = 1.96 * ((success_rate * (1 - success_rate)) / n) ** 0.5
        
        lower = max(0.0, success_rate - margin)
        upper = min(1.0, success_rate + margin)
        
        return (lower, upper)
    
    # ========================================================================
    # QUERIES
    # ========================================================================
    
    def get_all_components(self) -> List[str]:
        """Get list of all tracked components."""
        return list(self.metrics.keys())
    
    def get_component_metrics(
        self,
        component_id: str,
        limit: Optional[int] = None,
    ) -> List[ComponentMetrics]:
        """Get metrics for component."""
        metrics = self.metrics.get(component_id, [])
        if limit:
            metrics = metrics[-limit:]
        return metrics
    
    def get_low_trust_components(self, threshold: float = 0.7) -> List[TrustScore]:
        """Get components with low trust scores."""
        low_trust = []
        for component_id in self.get_all_components():
            score = self.get_trust_score(component_id)
            if score and score.overall < threshold:
                low_trust.append(score)
        return sorted(low_trust, key=lambda s: s.overall)


__all__ = [
    "TrustIndex",
    "TrustScore",
    "TrustTrend",
    "ComponentMetrics",
    "ReliabilityScore",
    "MetricType",
]
