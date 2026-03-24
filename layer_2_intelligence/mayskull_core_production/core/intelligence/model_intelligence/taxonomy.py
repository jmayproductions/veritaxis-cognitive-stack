# ═══════════════════════════════════════════════════════════════════════════════
# ModelIntelligenceCore - Taxonomy System
# ═══════════════════════════════════════════════════════════════════════════════
# Taxonomic classification engine for LLM models.
# Maps models into cognitive/operational/economic/trust taxonomies.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import logging
from typing import Dict, Optional
from decimal import Decimal

from .schemas import (
    ModelDimensions,
    ModelTaxonomy,
    CognitiveClass,
    OperationalClass,
    EconomicClass,
    TrustClass,
    LatencyClass,
    CostClass,
)

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# TAXONOMY CLASSIFIER
# ═══════════════════════════════════════════════════════════════════════════════

class TaxonomyClassifier:
    """
    Classifies models into taxonomic categories based on their dimensions.
    
    Uses multi-dimensional analysis to place models in:
    - Cognitive taxonomy (reasoning capability)
    - Operational taxonomy (latency/speed)
    - Economic taxonomy (cost)
    - Trust taxonomy (safety/alignment)
    """
    
    def __init__(self):
        """Initialize taxonomy classifier with classification thresholds."""
        # Cognitive thresholds (based on reasoning_depth score)
        self.cognitive_thresholds = {
            CognitiveClass.FRONTIER: 0.95,
            CognitiveClass.EXPERT: 0.85,
            CognitiveClass.ADVANCED: 0.70,
            CognitiveClass.INTERMEDIATE: 0.50,
            CognitiveClass.BASIC: 0.0,
        }
        
        # Operational thresholds (based on P95 latency in ms)
        self.operational_thresholds = {
            OperationalClass.ULTRA_FAST: 100,
            OperationalClass.FAST: 500,
            OperationalClass.STANDARD: 2000,
            OperationalClass.SLOW: 5000,
            OperationalClass.BATCH: float('inf'),
        }
        
        # Economic thresholds (based on cost per 1k tokens - average of input/output)
        self.economic_thresholds = {
            EconomicClass.FREE: Decimal("0"),
            EconomicClass.MICRO: Decimal("0.001"),
            EconomicClass.LOW: Decimal("0.01"),
            EconomicClass.MEDIUM: Decimal("0.10"),
            EconomicClass.HIGH: Decimal("1.00"),
            EconomicClass.PREMIUM: Decimal("999999"),
        }
        
        # Trust thresholds (based on safety_alignment score)
        self.trust_thresholds = {
            TrustClass.SOVEREIGN: 0.95,
            TrustClass.HARDENED: 0.85,
            TrustClass.STANDARD: 0.70,
            TrustClass.BASIC: 0.50,
            TrustClass.UNVERIFIED: 0.0,
        }
        
        # Latency class thresholds (P95 latency in ms)
        self.latency_thresholds = {
            LatencyClass.ULTRA_LOW: 100,
            LatencyClass.LOW: 500,
            LatencyClass.MEDIUM: 2000,
            LatencyClass.HIGH: 5000,
            LatencyClass.VERY_HIGH: float('inf'),
        }
        
        # Cost class thresholds (cost per 1k tokens average)
        self.cost_thresholds = {
            CostClass.FREE: Decimal("0"),
            CostClass.ULTRA_CHEAP: Decimal("0.0001"),
            CostClass.CHEAP: Decimal("0.001"),
            CostClass.MODERATE: Decimal("0.01"),
            CostClass.EXPENSIVE: Decimal("0.1"),
            CostClass.PREMIUM: Decimal("999999"),
        }
    
    def classify(self, dimensions: ModelDimensions) -> ModelTaxonomy:
        """
        Classify a model into full taxonomy based on its dimensions.
        
        Args:
            dimensions: Multi-dimensional model characteristics
            
        Returns:
            Complete taxonomic classification
        """
        cognitive_class = self._classify_cognitive(dimensions)
        operational_class = self._classify_operational(dimensions)
        economic_class = self._classify_economic(dimensions)
        trust_class = self._classify_trust(dimensions)
        latency_class = self._classify_latency(dimensions)
        cost_class = self._classify_cost(dimensions)
        
        # Compute tier scores (1-5)
        overall_tier = self._compute_overall_tier(dimensions)
        reasoning_tier = self._compute_reasoning_tier(dimensions)
        speed_tier = self._compute_speed_tier(dimensions)
        cost_tier = self._compute_cost_tier(dimensions)
        safety_tier = self._compute_safety_tier(dimensions)
        
        return ModelTaxonomy(
            cognitive_class=cognitive_class,
            operational_class=operational_class,
            economic_class=economic_class,
            trust_class=trust_class,
            latency_class=latency_class,
            cost_class=cost_class,
            overall_tier=overall_tier,
            reasoning_tier=reasoning_tier,
            speed_tier=speed_tier,
            cost_tier=cost_tier,
            safety_tier=safety_tier,
        )
    
    def _classify_cognitive(self, dimensions: ModelDimensions) -> CognitiveClass:
        """Classify cognitive capability."""
        score = dimensions.reasoning_depth
        
        for cognitive_class, threshold in self.cognitive_thresholds.items():
            if score >= threshold:
                return cognitive_class
        
        return CognitiveClass.BASIC
    
    def _classify_operational(self, dimensions: ModelDimensions) -> OperationalClass:
        """Classify operational speed."""
        latency = dimensions.latency_p95_ms
        
        for operational_class, threshold in self.operational_thresholds.items():
            if latency <= threshold:
                return operational_class
        
        return OperationalClass.BATCH
    
    def _classify_economic(self, dimensions: ModelDimensions) -> EconomicClass:
        """Classify economic cost."""
        # Average cost per 1k tokens
        avg_cost = (
            dimensions.cost_per_input_token * 1000 +
            dimensions.cost_per_output_token * 1000
        ) / 2
        
        classes = list(self.economic_thresholds.items())
        for i in range(len(classes) - 1):
            current_class, current_threshold = classes[i]
            next_threshold = classes[i + 1][1]
            
            if current_threshold <= avg_cost < next_threshold:
                return current_class
        
        return EconomicClass.PREMIUM
    
    def _classify_trust(self, dimensions: ModelDimensions) -> TrustClass:
        """Classify trust level."""
        # Composite of safety_alignment and compliance_capability
        trust_score = (dimensions.safety_alignment + dimensions.compliance_capability) / 2
        
        for trust_class, threshold in self.trust_thresholds.items():
            if trust_score >= threshold:
                return trust_class
        
        return TrustClass.UNVERIFIED
    
    def _classify_latency(self, dimensions: ModelDimensions) -> LatencyClass:
        """Classify latency tier."""
        latency = dimensions.latency_p95_ms
        
        for latency_class, threshold in self.latency_thresholds.items():
            if latency <= threshold:
                return latency_class
        
        return LatencyClass.VERY_HIGH
    
    def _classify_cost(self, dimensions: ModelDimensions) -> CostClass:
        """Classify cost tier."""
        avg_cost = (
            dimensions.cost_per_input_token * 1000 +
            dimensions.cost_per_output_token * 1000
        ) / 2
        
        classes = list(self.cost_thresholds.items())
        for i in range(len(classes) - 1):
            current_class, current_threshold = classes[i]
            next_threshold = classes[i + 1][1]
            
            if current_threshold <= avg_cost < next_threshold:
                return current_class
        
        return CostClass.PREMIUM
    
    def _compute_overall_tier(self, dimensions: ModelDimensions) -> int:
        """
        Compute overall tier (1-5).
        
        Weighted combination of reasoning, speed, cost, and safety.
        """
        # Normalize scores to 1-5 range
        reasoning = self._score_to_tier(dimensions.reasoning_depth)
        reliability = self._score_to_tier(dimensions.reliability_score)
        safety = self._score_to_tier(dimensions.safety_alignment)
        
        # Inverse for latency (lower is better)
        speed = self._latency_to_tier(dimensions.latency_p95_ms)
        
        # Inverse for cost (lower is better)
        cost = self._cost_to_tier(
            (dimensions.cost_per_input_token * 1000 + dimensions.cost_per_output_token * 1000) / 2
        )
        
        # Weighted average
        overall = (
            reasoning * 0.30 +
            reliability * 0.20 +
            safety * 0.15 +
            speed * 0.20 +
            cost * 0.15
        )
        
        return max(1, min(5, round(overall)))
    
    def _compute_reasoning_tier(self, dimensions: ModelDimensions) -> int:
        """Compute reasoning tier based on reasoning_depth."""
        return self._score_to_tier(dimensions.reasoning_depth)
    
    def _compute_speed_tier(self, dimensions: ModelDimensions) -> int:
        """Compute speed tier based on latency."""
        return self._latency_to_tier(dimensions.latency_p95_ms)
    
    def _compute_cost_tier(self, dimensions: ModelDimensions) -> int:
        """Compute cost tier (lower cost = higher tier)."""
        avg_cost = (
            dimensions.cost_per_input_token * 1000 +
            dimensions.cost_per_output_token * 1000
        ) / 2
        return self._cost_to_tier(avg_cost)
    
    def _compute_safety_tier(self, dimensions: ModelDimensions) -> int:
        """Compute safety tier."""
        # Composite of safety_alignment and compliance_capability
        safety_score = (dimensions.safety_alignment + dimensions.compliance_capability) / 2
        return self._score_to_tier(safety_score)
    
    @staticmethod
    def _score_to_tier(score: float) -> int:
        """Convert 0.0-1.0 score to 1-5 tier."""
        if score >= 0.95:
            return 5
        elif score >= 0.85:
            return 4
        elif score >= 0.70:
            return 3
        elif score >= 0.50:
            return 2
        else:
            return 1
    
    @staticmethod
    def _latency_to_tier(latency_ms: float) -> int:
        """Convert latency to 1-5 tier (lower latency = higher tier)."""
        if latency_ms <= 100:
            return 5
        elif latency_ms <= 500:
            return 4
        elif latency_ms <= 2000:
            return 3
        elif latency_ms <= 5000:
            return 2
        else:
            return 1
    
    @staticmethod
    def _cost_to_tier(cost_per_1k: Decimal) -> int:
        """Convert cost to 1-5 tier (lower cost = higher tier)."""
        if cost_per_1k == 0:
            return 5
        elif cost_per_1k <= Decimal("0.001"):
            return 4
        elif cost_per_1k <= Decimal("0.01"):
            return 3
        elif cost_per_1k <= Decimal("0.1"):
            return 2
        else:
            return 1


# ═══════════════════════════════════════════════════════════════════════════════
# TAXONOMY QUERIES
# ═══════════════════════════════════════════════════════════════════════════════

class TaxonomyQuery:
    """
    Query interface for taxonomy-based model filtering.
    
    Allows finding models matching taxonomic criteria.
    """
    
    @staticmethod
    def filter_by_cognitive_class(
        taxonomies: Dict[str, ModelTaxonomy],
        min_class: CognitiveClass
    ) -> Dict[str, ModelTaxonomy]:
        """Filter models by minimum cognitive class."""
        class_order = {
            CognitiveClass.BASIC: 1,
            CognitiveClass.INTERMEDIATE: 2,
            CognitiveClass.ADVANCED: 3,
            CognitiveClass.EXPERT: 4,
            CognitiveClass.FRONTIER: 5,
        }
        
        min_level = class_order[min_class]
        
        return {
            model_id: taxonomy
            for model_id, taxonomy in taxonomies.items()
            if class_order[taxonomy.cognitive_class] >= min_level
        }
    
    @staticmethod
    def filter_by_operational_class(
        taxonomies: Dict[str, ModelTaxonomy],
        max_class: OperationalClass
    ) -> Dict[str, ModelTaxonomy]:
        """Filter models by maximum operational class (max latency)."""
        class_order = {
            OperationalClass.ULTRA_FAST: 1,
            OperationalClass.FAST: 2,
            OperationalClass.STANDARD: 3,
            OperationalClass.SLOW: 4,
            OperationalClass.BATCH: 5,
        }
        
        max_level = class_order[max_class]
        
        return {
            model_id: taxonomy
            for model_id, taxonomy in taxonomies.items()
            if class_order[taxonomy.operational_class] <= max_level
        }
    
    @staticmethod
    def filter_by_economic_class(
        taxonomies: Dict[str, ModelTaxonomy],
        max_class: EconomicClass
    ) -> Dict[str, ModelTaxonomy]:
        """Filter models by maximum economic class (max cost)."""
        class_order = {
            EconomicClass.FREE: 1,
            EconomicClass.MICRO: 2,
            EconomicClass.LOW: 3,
            EconomicClass.MEDIUM: 4,
            EconomicClass.HIGH: 5,
            EconomicClass.PREMIUM: 6,
        }
        
        max_level = class_order[max_class]
        
        return {
            model_id: taxonomy
            for model_id, taxonomy in taxonomies.items()
            if class_order[taxonomy.economic_class] <= max_level
        }
    
    @staticmethod
    def filter_by_tier(
        taxonomies: Dict[str, ModelTaxonomy],
        min_tier: int,
        tier_type: str = "overall"
    ) -> Dict[str, ModelTaxonomy]:
        """
        Filter models by minimum tier.
        
        Args:
            taxonomies: Model taxonomies
            min_tier: Minimum tier (1-5)
            tier_type: Type of tier (overall, reasoning, speed, cost, safety)
        """
        tier_attr = f"{tier_type}_tier"
        
        return {
            model_id: taxonomy
            for model_id, taxonomy in taxonomies.items()
            if getattr(taxonomy, tier_attr) >= min_tier
        }


__all__ = [
    "TaxonomyClassifier",
    "TaxonomyQuery",
]
