# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Trust Scoring
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class TrustDimension(str, Enum):
    """Dimensions of trust."""
    COMPETENCE = "competence"
    INTEGRITY = "integrity"
    BENEVOLENCE = "benevolence"
    PREDICTABILITY = "predictability"
    TRANSPARENCY = "transparency"


@dataclass
class TrustFactor:
    """A factor affecting trust."""
    factor_id: str
    name: str
    dimension: TrustDimension
    weight: float
    evaluator: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TrustScore:
    """Trust score result."""
    agent_id: str
    overall_score: float
    dimension_scores: Dict[TrustDimension, float]
    factor_scores: Dict[str, float]
    confidence: float
    computed_at: datetime
    evidence: Dict[str, Any] = field(default_factory=dict)


class TrustScoring:
    """
    Multi-dimensional trust scoring.
    
    Provides:
    - Factor-based scoring
    - Dimension aggregation
    - Confidence calculation
    """
    
    # Default dimension weights
    DEFAULT_WEIGHTS = {
        TrustDimension.COMPETENCE: 0.25,
        TrustDimension.INTEGRITY: 0.25,
        TrustDimension.BENEVOLENCE: 0.15,
        TrustDimension.PREDICTABILITY: 0.2,
        TrustDimension.TRANSPARENCY: 0.15,
    }
    
    def __init__(self):
        self._factors: Dict[str, TrustFactor] = {}
        self._by_dimension: Dict[TrustDimension, List[str]] = {}
        self._evaluators: Dict[str, Callable] = {}
        self._dimension_weights = self.DEFAULT_WEIGHTS.copy()
        self._cache: Dict[str, TrustScore] = {}
    
    def register_factor(self, factor: TrustFactor) -> None:
        """Register a trust factor."""
        self._factors[factor.factor_id] = factor
        
        if factor.dimension not in self._by_dimension:
            self._by_dimension[factor.dimension] = []
        self._by_dimension[factor.dimension].append(factor.factor_id)
    
    def create_factor(
        self,
        name: str,
        dimension: TrustDimension,
        weight: float = 1.0,
        evaluator: Optional[str] = None,
    ) -> TrustFactor:
        """Create and register a factor."""
        factor = TrustFactor(
            factor_id=str(uuid.uuid4()),
            name=name,
            dimension=dimension,
            weight=weight,
            evaluator=evaluator,
        )
        self.register_factor(factor)
        return factor
    
    def register_evaluator(
        self,
        name: str,
        evaluator: Callable[[str, Dict[str, Any]], float],
    ) -> None:
        """Register a factor evaluator."""
        self._evaluators[name] = evaluator
    
    def set_dimension_weight(
        self,
        dimension: TrustDimension,
        weight: float,
    ) -> None:
        """Set weight for a dimension."""
        self._dimension_weights[dimension] = weight
    
    def compute_score(
        self,
        agent_id: str,
        context: Dict[str, Any],
        use_cache: bool = True,
    ) -> TrustScore:
        """Compute trust score for an agent."""
        # Check cache
        if use_cache and agent_id in self._cache:
            cached = self._cache[agent_id]
            age = (datetime.now() - cached.computed_at).seconds
            if age < 60:  # 1 minute cache
                return cached
        
        factor_scores = {}
        dimension_scores = {d: 0.0 for d in TrustDimension}
        dimension_weights_used = {d: 0.0 for d in TrustDimension}
        evidence = {}
        
        # Evaluate each factor
        for factor in self._factors.values():
            score = self._evaluate_factor(factor, agent_id, context)
            factor_scores[factor.factor_id] = score
            
            # Add to dimension
            dimension_scores[factor.dimension] += score * factor.weight
            dimension_weights_used[factor.dimension] += factor.weight
            
            evidence[factor.name] = score
        
        # Normalize dimension scores
        for dimension in TrustDimension:
            if dimension_weights_used[dimension] > 0:
                dimension_scores[dimension] /= dimension_weights_used[dimension]
            else:
                dimension_scores[dimension] = 0.5  # Neutral if no factors
        
        # Calculate overall score
        overall = 0.0
        total_weight = 0.0
        for dimension, score in dimension_scores.items():
            weight = self._dimension_weights.get(dimension, 0.2)
            overall += score * weight
            total_weight += weight
        
        if total_weight > 0:
            overall /= total_weight
        
        # Calculate confidence
        confidence = self._calculate_confidence(agent_id, context)
        
        result = TrustScore(
            agent_id=agent_id,
            overall_score=overall,
            dimension_scores=dimension_scores,
            factor_scores=factor_scores,
            confidence=confidence,
            computed_at=datetime.now(),
            evidence=evidence,
        )
        
        self._cache[agent_id] = result
        return result
    
    def _evaluate_factor(
        self,
        factor: TrustFactor,
        agent_id: str,
        context: Dict[str, Any],
    ) -> float:
        """Evaluate a single factor."""
        if factor.evaluator and factor.evaluator in self._evaluators:
            try:
                return self._evaluators[factor.evaluator](agent_id, context)
            except Exception:
                pass
        
        # Default evaluation based on context
        factor_key = f"trust.{factor.dimension.value}"
        if factor_key in context:
            return float(context[factor_key])
        
        return 0.5  # Neutral default
    
    def _calculate_confidence(
        self,
        agent_id: str,
        context: Dict[str, Any],
    ) -> float:
        """Calculate confidence in the score."""
        base = 0.5
        
        # More factors = higher confidence
        factor_count = len(self._factors)
        base += min(0.3, factor_count * 0.05)
        
        # Evidence in context increases confidence
        evidence_count = sum(
            1 for k in context
            if k.startswith("trust.") or k.startswith("evidence.")
        )
        base += min(0.2, evidence_count * 0.05)
        
        return min(1.0, base)
    
    def get_dimension_breakdown(
        self,
        agent_id: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Get detailed breakdown by dimension."""
        score = self.compute_score(agent_id, context)
        
        breakdown = {}
        for dimension in TrustDimension:
            factor_ids = self._by_dimension.get(dimension, [])
            factors_detail = []
            
            for fid in factor_ids:
                factor = self._factors.get(fid)
                if factor:
                    factors_detail.append({
                        "name": factor.name,
                        "weight": factor.weight,
                        "score": score.factor_scores.get(fid, 0),
                    })
            
            breakdown[dimension.value] = {
                "score": score.dimension_scores[dimension],
                "weight": self._dimension_weights.get(dimension, 0.2),
                "factors": factors_detail,
            }
        
        return breakdown
    
    def compare_agents(
        self,
        agent_ids: List[str],
        context: Dict[str, Any],
    ) -> List[TrustScore]:
        """Compare trust scores for multiple agents."""
        scores = [self.compute_score(aid, context) for aid in agent_ids]
        return sorted(scores, key=lambda s: s.overall_score, reverse=True)
    
    def invalidate_cache(self, agent_id: Optional[str] = None) -> int:
        """Invalidate cached scores."""
        if agent_id:
            if agent_id in self._cache:
                del self._cache[agent_id]
                return 1
            return 0
        
        count = len(self._cache)
        self._cache.clear()
        return count
    
    def get_stats(self) -> Dict[str, Any]:
        """Get scoring statistics."""
        return {
            "total_factors": len(self._factors),
            "by_dimension": {
                d.value: len(ids)
                for d, ids in self._by_dimension.items()
            },
            "evaluators": list(self._evaluators.keys()),
            "cached_scores": len(self._cache),
            "dimension_weights": {
                d.value: w
                for d, w in self._dimension_weights.items()
            },
        }
