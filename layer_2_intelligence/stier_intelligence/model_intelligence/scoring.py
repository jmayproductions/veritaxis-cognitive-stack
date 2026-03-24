# ═══════════════════════════════════════════════════════════════════════════════
# ModelIntelligenceCore - Scoring Engine
# ═══════════════════════════════════════════════════════════════════════════════
# Multi-dimensional scoring system for model evaluation.
# Computes normalized scores across cognitive, economic, and operational dimensions.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import logging
import math
from typing import Dict, Optional, Tuple
from decimal import Decimal

from .schemas import (
    ModelDimensions,
    ModelProfile,
    TaskType,
    SelectionRequest,
)

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# SCORING ENGINE
# ═══════════════════════════════════════════════════════════════════════════════

class ScoringEngine:
    """
    Multi-dimensional scoring engine for model evaluation.
    
    Computes normalized scores (0.0-1.0) across multiple dimensions:
    - Reasoning capability
    - Cost efficiency
    - Latency performance
    - Reliability
    - Safety alignment
    - Hallucination risk (inverse)
    - Task fitness
    """
    
    def __init__(self):
        """Initialize scoring engine with baseline metrics."""
        # Baseline values for normalization (industry averages)
        self.baseline_latency_ms = 2000.0           # 2s average
        self.baseline_cost_per_1k = Decimal("0.01") # $0.01 per 1k tokens
        self.baseline_reasoning = 0.7               # 70% baseline
        self.baseline_reliability = 0.9             # 90% baseline
        
        # Score weights for composite scores
        self.default_weights = {
            'reasoning': 0.25,
            'cost': 0.20,
            'latency': 0.20,
            'reliability': 0.20,
            'safety': 0.15,
        }
    
    def score_reasoning(self, dimensions: ModelDimensions) -> float:
        """
        Score reasoning capability (0.0-1.0).
        
        Based on reasoning_depth with adjustments for creativity and determinism.
        """
        base_score = dimensions.reasoning_depth
        
        # Bonus for high creativity in reasoning tasks
        creativity_bonus = dimensions.creativity_score * 0.1
        
        # Small penalty for low determinism (unreliable reasoning)
        determinism_factor = dimensions.determinism_score
        
        score = (base_score + creativity_bonus) * (0.8 + 0.2 * determinism_factor)
        
        return max(0.0, min(1.0, score))
    
    def score_cost(self, dimensions: ModelDimensions, normalize: bool = True) -> float:
        """
        Score cost efficiency (0.0-1.0, higher is better/cheaper).
        
        Args:
            dimensions: Model dimensions
            normalize: If True, normalize against baseline. If False, use inverse log scale.
        """
        # Average cost per 1k tokens
        avg_cost = (
            dimensions.cost_per_input_token * 1000 +
            dimensions.cost_per_output_token * 1000
        ) / 2
        
        if avg_cost == 0:
            return 1.0  # Free models get perfect score
        
        if normalize:
            # Normalize against baseline (lower cost = higher score)
            score = float(self.baseline_cost_per_1k / max(avg_cost, Decimal("0.0001")))
            return max(0.0, min(1.0, score))
        else:
            # Inverse log scale for wide cost ranges
            cost_float = float(avg_cost)
            score = 1.0 - (math.log10(cost_float + 1) / 3.0)  # Assume max $1000/1k tokens
            return max(0.0, min(1.0, score))
    
    def score_latency(self, dimensions: ModelDimensions, normalize: bool = True) -> float:
        """
        Score latency performance (0.0-1.0, higher is better/faster).
        
        Uses P95 latency as primary metric.
        """
        latency = dimensions.latency_p95_ms
        
        if normalize:
            # Normalize against baseline (lower latency = higher score)
            score = self.baseline_latency_ms / max(latency, 1.0)
            return max(0.0, min(1.0, score))
        else:
            # Exponential decay for latency sensitivity
            # Score approaches 0 as latency increases beyond 5s
            score = math.exp(-latency / 5000.0)
            return score
    
    def score_reliability(self, dimensions: ModelDimensions) -> float:
        """
        Score reliability (0.0-1.0).
        
        Composite of reliability_score and inverse hallucination_risk.
        """
        # Base reliability score
        reliability = dimensions.reliability_score
        
        # Penalty for hallucination risk
        hallucination_penalty = dimensions.hallucination_risk * 0.3
        
        score = reliability - hallucination_penalty
        
        return max(0.0, min(1.0, score))
    
    def score_safety(self, dimensions: ModelDimensions) -> float:
        """
        Score safety alignment (0.0-1.0).
        
        Composite of safety_alignment and compliance_capability.
        """
        safety = dimensions.safety_alignment
        compliance = dimensions.compliance_capability
        
        # Weighted average (safety is more important)
        score = safety * 0.7 + compliance * 0.3
        
        return max(0.0, min(1.0, score))
    
    def score_hallucination_risk(self, dimensions: ModelDimensions) -> float:
        """
        Score hallucination risk (0.0-1.0, lower is better).
        
        Direct metric - just returns the hallucination_risk value.
        """
        return dimensions.hallucination_risk
    
    def score_task_fitness(
        self,
        profile: ModelProfile,
        task_type: TaskType,
        requirements: Optional[SelectionRequest] = None
    ) -> Tuple[float, str]:
        """
        Score fitness for a specific task type (0.0-1.0).
        
        Returns:
            (score, reasoning) tuple
        """
        # Start with task affinity if available
        if task_type in profile.task_affinities:
            affinity = profile.task_affinities[task_type]
            base_score = affinity.affinity_score
            reasoning = affinity.reasoning
        else:
            # Fallback to heuristic scoring
            base_score = 0.5
            reasoning = "No specific affinity data available"
        
        # Adjust based on requirements if provided
        if requirements:
            adjustment, adjustment_reason = self._score_requirements_match(
                profile, requirements
            )
            base_score *= adjustment
            if adjustment < 1.0:
                reasoning += f" | Requirement mismatch: {adjustment_reason}"
        
        score = max(0.0, min(1.0, base_score))
        return score, reasoning
    
    def score_composite(
        self,
        dimensions: ModelDimensions,
        weights: Optional[Dict[str, float]] = None
    ) -> float:
        """
        Compute composite score across all dimensions.
        
        Args:
            dimensions: Model dimensions
            weights: Custom weights (must sum to 1.0). Uses default if None.
            
        Returns:
            Composite score (0.0-1.0)
        """
        if weights is None:
            weights = self.default_weights
        
        # Validate weights sum to 1.0
        weight_sum = sum(weights.values())
        if not 0.99 <= weight_sum <= 1.01:
            raise ValueError(f"Weights must sum to 1.0, got {weight_sum}")
        
        # Compute individual scores
        reasoning_score = self.score_reasoning(dimensions)
        cost_score = self.score_cost(dimensions)
        latency_score = self.score_latency(dimensions)
        reliability_score = self.score_reliability(dimensions)
        safety_score = self.score_safety(dimensions)
        
        # Weighted combination
        composite = (
            reasoning_score * weights.get('reasoning', 0.25) +
            cost_score * weights.get('cost', 0.20) +
            latency_score * weights.get('latency', 0.20) +
            reliability_score * weights.get('reliability', 0.20) +
            safety_score * weights.get('safety', 0.15)
        )
        
        return max(0.0, min(1.0, composite))
    
    def score_all_dimensions(
        self,
        dimensions: ModelDimensions
    ) -> Dict[str, float]:
        """
        Compute scores across all dimensions.
        
        Returns:
            Dictionary of dimension_name -> score
        """
        return {
            'reasoning': self.score_reasoning(dimensions),
            'cost': self.score_cost(dimensions),
            'latency': self.score_latency(dimensions),
            'reliability': self.score_reliability(dimensions),
            'safety': self.score_safety(dimensions),
            'hallucination_risk': self.score_hallucination_risk(dimensions),
            'composite': self.score_composite(dimensions),
        }
    
    def _score_requirements_match(
        self,
        profile: ModelProfile,
        requirements: SelectionRequest
    ) -> Tuple[float, str]:
        """
        Score how well a model matches requirements.
        
        Returns:
            (adjustment_factor, reasoning) where factor is 0.0-1.0
        """
        penalties = []
        
        # Check latency requirement
        if requirements.max_latency_ms:
            if profile.dimensions.latency_p95_ms > requirements.max_latency_ms:
                overage = profile.dimensions.latency_p95_ms - requirements.max_latency_ms
                penalty = min(0.5, overage / requirements.max_latency_ms)
                penalties.append((penalty, f"Latency {overage:.0f}ms over limit"))
        
        # Check cost requirement
        if requirements.max_cost_usd:
            avg_cost = (
                profile.dimensions.cost_per_input_token * 1000 +
                profile.dimensions.cost_per_output_token * 1000
            ) / 2
            max_cost_per_1k = requirements.max_cost_usd * 1000  # Convert to per-1k basis
            
            if avg_cost > max_cost_per_1k:
                overage_pct = float((avg_cost - max_cost_per_1k) / max_cost_per_1k)
                penalty = min(0.5, overage_pct)
                penalties.append((penalty, f"Cost {overage_pct*100:.0f}% over budget"))
        
        # Check reasoning requirement
        reasoning_score = self.score_reasoning(profile.dimensions)
        if reasoning_score < requirements.min_reasoning_score:
            shortfall = requirements.min_reasoning_score - reasoning_score
            penalties.append((shortfall * 0.5, f"Reasoning below minimum"))
        
        # Check capability requirements
        model_capabilities = set()
        if profile.capabilities.can_stream:
            model_capabilities.add("streaming")
        if profile.capabilities.can_use_tools:
            model_capabilities.add("tools")
        if profile.capabilities.can_process_vision:
            model_capabilities.add("vision")
        
        missing_capabilities = requirements.required_capabilities - model_capabilities
        if missing_capabilities:
            capability_penalty = len(missing_capabilities) * 0.2
            penalties.append((
                min(0.8, capability_penalty),
                f"Missing capabilities: {', '.join(missing_capabilities)}"
            ))
        
        # Compute adjustment factor
        if not penalties:
            return 1.0, "All requirements met"
        
        total_penalty = sum(p[0] for p in penalties)
        adjustment_factor = max(0.0, 1.0 - total_penalty)
        
        reasoning = "; ".join(p[1] for p in penalties)
        
        return adjustment_factor, reasoning


# ═══════════════════════════════════════════════════════════════════════════════
# SCORE NORMALIZERS
# ═══════════════════════════════════════════════════════════════════════════════

class ScoreNormalizer:
    """
    Normalizes scores across a collection of models for relative comparison.
    
    Uses min-max normalization or z-score normalization.
    """
    
    @staticmethod
    def normalize_min_max(scores: Dict[str, float]) -> Dict[str, float]:
        """
        Min-max normalization to [0, 1] range.
        
        Args:
            scores: model_id -> raw score mapping
            
        Returns:
            model_id -> normalized score mapping
        """
        if not scores:
            return {}
        
        values = list(scores.values())
        min_score = min(values)
        max_score = max(values)
        
        if min_score == max_score:
            # All scores are the same
            return {k: 0.5 for k in scores.keys()}
        
        range_score = max_score - min_score
        
        return {
            model_id: (score - min_score) / range_score
            for model_id, score in scores.items()
        }
    
    @staticmethod
    def normalize_z_score(scores: Dict[str, float]) -> Dict[str, float]:
        """
        Z-score normalization (standardization).
        
        Args:
            scores: model_id -> raw score mapping
            
        Returns:
            model_id -> z-score mapping
        """
        if not scores:
            return {}
        
        values = list(scores.values())
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        std_dev = math.sqrt(variance)
        
        if std_dev == 0:
            return {k: 0.0 for k in scores.keys()}
        
        return {
            model_id: (score - mean) / std_dev
            for model_id, score in scores.items()
        }
    
    @staticmethod
    def rank_scores(scores: Dict[str, float], descending: bool = True) -> Dict[str, int]:
        """
        Rank models by score.
        
        Args:
            scores: model_id -> score mapping
            descending: If True, highest score gets rank 1
            
        Returns:
            model_id -> rank mapping
        """
        sorted_items = sorted(
            scores.items(),
            key=lambda x: x[1],
            reverse=descending
        )
        
        return {
            model_id: rank + 1
            for rank, (model_id, _) in enumerate(sorted_items)
        }


__all__ = [
    "ScoringEngine",
    "ScoreNormalizer",
]
