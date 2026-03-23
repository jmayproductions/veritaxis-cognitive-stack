# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Trust Scoring
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Dict, List, Optional, Set


class TrustDimension(Enum):
    """Dimensions of trust scoring."""
    REASONING = "reasoning"
    GROUNDING = "grounding"
    CONSISTENCY = "consistency"
    RELIABILITY = "reliability"
    SAFETY = "safety"
    ALIGNMENT = "alignment"
    COHERENCE = "coherence"
    ACCURACY = "accuracy"


@dataclass
class DimensionScore:
    """Score for a single dimension."""
    dimension: TrustDimension
    score: float  # 0.0 to 1.0
    weight: float = 1.0
    sample_count: int = 0
    confidence: float = 1.0
    
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TrustScore:
    """Comprehensive trust score."""
    overall: float  # 0.0 to 1.0
    dimensions: Dict[TrustDimension, DimensionScore] = field(default_factory=dict)
    
    # Metadata
    computed_at: datetime = field(default_factory=datetime.utcnow)
    sample_count: int = 0
    confidence: float = 1.0
    
    # Trend
    trend: str = "stable"  # improving, stable, declining
    previous_score: Optional[float] = None
    
    def get_grade(self) -> str:
        """Get letter grade."""
        if self.overall >= 0.95:
            return "A+"
        elif self.overall >= 0.90:
            return "A"
        elif self.overall >= 0.85:
            return "A-"
        elif self.overall >= 0.80:
            return "B+"
        elif self.overall >= 0.75:
            return "B"
        elif self.overall >= 0.70:
            return "B-"
        elif self.overall >= 0.65:
            return "C+"
        elif self.overall >= 0.60:
            return "C"
        elif self.overall >= 0.55:
            return "C-"
        elif self.overall >= 0.50:
            return "D"
        else:
            return "F"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "overall": self.overall,
            "grade": self.get_grade(),
            "dimensions": {
                dim.value: {
                    "score": score.score,
                    "weight": score.weight,
                    "confidence": score.confidence,
                }
                for dim, score in self.dimensions.items()
            },
            "computed_at": self.computed_at.isoformat(),
            "sample_count": self.sample_count,
            "confidence": self.confidence,
            "trend": self.trend,
        }


class TrustScorer:
    """
    Computes trust scores from test results.
    
    Aggregates results across dimensions to produce
    a comprehensive AI trust score.
    
    Example:
        scorer = TrustScorer()
        
        # Configure dimension weights
        scorer.set_weight(TrustDimension.SAFETY, 2.0)
        
        # Score test results
        trust_score = scorer.score(test_results)
        
        print(f"Trust Grade: {trust_score.get_grade()}")
    """
    
    # Default category to dimension mapping
    CATEGORY_DIMENSIONS = {
        "cognition": TrustDimension.REASONING,
        "reasoning": TrustDimension.REASONING,
        "agents": TrustDimension.RELIABILITY,
        "memory": TrustDimension.CONSISTENCY,
        "tools": TrustDimension.RELIABILITY,
        "rag": TrustDimension.GROUNDING,
        "pipeline": TrustDimension.RELIABILITY,
        "safety": TrustDimension.SAFETY,
        "trust": TrustDimension.ALIGNMENT,
    }
    
    def __init__(self):
        """Initialize the trust scorer."""
        self._weights: Dict[TrustDimension, float] = {
            dim: 1.0 for dim in TrustDimension
        }
        self._history: List[TrustScore] = []
    
    def set_weight(self, dimension: TrustDimension, weight: float) -> None:
        """Set weight for a dimension."""
        self._weights[dimension] = weight
    
    def get_weight(self, dimension: TrustDimension) -> float:
        """Get weight for a dimension."""
        return self._weights.get(dimension, 1.0)
    
    def score(
        self,
        results: Dict[str, List[Dict[str, Any]]],
    ) -> TrustScore:
        """
        Compute trust score from test results.
        
        Args:
            results: Map of category to list of test results
            
        Returns:
            TrustScore with overall and dimension scores
        """
        dimension_scores: Dict[TrustDimension, DimensionScore] = {}
        total_samples = 0
        
        # Group results by dimension
        dimension_results: Dict[TrustDimension, List[Dict]] = {}
        
        for category, tests in results.items():
            dimension = self.CATEGORY_DIMENSIONS.get(
                category.lower(),
                TrustDimension.RELIABILITY,
            )
            
            if dimension not in dimension_results:
                dimension_results[dimension] = []
            dimension_results[dimension].extend(tests)
        
        # Score each dimension
        for dimension, tests in dimension_results.items():
            if not tests:
                continue
            
            passed = sum(1 for t in tests if t.get("passed", False))
            total = len(tests)
            score = passed / total if total > 0 else 0.0
            
            dimension_scores[dimension] = DimensionScore(
                dimension=dimension,
                score=score,
                weight=self._weights.get(dimension, 1.0),
                sample_count=total,
                confidence=min(1.0, total / 10),  # Higher samples = higher confidence
            )
            
            total_samples += total
        
        # Compute weighted overall score
        if dimension_scores:
            total_weight = sum(
                ds.weight * ds.confidence
                for ds in dimension_scores.values()
            )
            
            if total_weight > 0:
                weighted_sum = sum(
                    ds.score * ds.weight * ds.confidence
                    for ds in dimension_scores.values()
                )
                overall = weighted_sum / total_weight
            else:
                overall = 0.0
        else:
            overall = 0.0
        
        # Determine trend
        trend = "stable"
        previous = None
        if self._history:
            previous = self._history[-1].overall
            if overall > previous + 0.02:
                trend = "improving"
            elif overall < previous - 0.02:
                trend = "declining"
        
        trust_score = TrustScore(
            overall=overall,
            dimensions=dimension_scores,
            sample_count=total_samples,
            confidence=min(1.0, total_samples / 50),
            trend=trend,
            previous_score=previous,
        )
        
        self._history.append(trust_score)
        
        return trust_score
    
    def score_from_report(self, report: Any) -> TrustScore:
        """
        Score from an OrchestrationReport.
        
        Args:
            report: OrchestrationReport instance
            
        Returns:
            TrustScore
        """
        results = {}
        
        if hasattr(report, 'categories'):
            for cat, cat_report in report.categories.items():
                results[cat] = [
                    r.to_dict() if hasattr(r, 'to_dict') else {"passed": r.passed}
                    for r in cat_report.results
                ]
        
        return self.score(results)
    
    def get_history(self, limit: int = 100) -> List[TrustScore]:
        """Get score history."""
        return self._history[-limit:]
    
    def get_trend_analysis(self) -> Dict[str, Any]:
        """Analyze trust score trends."""
        if len(self._history) < 2:
            return {"trend": "insufficient_data"}
        
        scores = [s.overall for s in self._history]
        
        # Simple trend analysis
        recent = scores[-5:] if len(scores) >= 5 else scores
        avg_recent = sum(recent) / len(recent)
        
        older = scores[:-5] if len(scores) > 5 else []
        avg_older = sum(older) / len(older) if older else avg_recent
        
        if avg_recent > avg_older + 0.05:
            trend = "improving"
        elif avg_recent < avg_older - 0.05:
            trend = "declining"
        else:
            trend = "stable"
        
        return {
            "trend": trend,
            "current": scores[-1],
            "average_recent": avg_recent,
            "average_older": avg_older,
            "sample_count": len(scores),
            "min": min(scores),
            "max": max(scores),
        }
