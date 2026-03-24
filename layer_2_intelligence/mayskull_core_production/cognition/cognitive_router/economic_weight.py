#!/usr/bin/env python3
"""
CognitiveRouter - Economic Weight Analyzer
==========================================

Analyzes economic impact and cost sensitivity for tasks.

Determines:
- Economic weight classification (trivial, moderate, expensive, critical)
- Cost constraints and targets
- Cost sensitivity
- Budget tracking requirements
"""

from decimal import Decimal
from typing import List, Dict, Any, Optional

from .schemas import (
    CognitiveLoad,
    EconomicWeight,
    EconomicConstraints,
)


class EconomicWeightAnalyzer:
    """
    Economic impact and cost sensitivity analysis engine.
    
    Classifies economic requirements and cost constraints.
    """
    
    # Cost-sensitive keywords
    COST_SENSITIVE_KEYWORDS = {
        "cheap", "affordable", "budget", "cost-effective", "economical",
        "inexpensive", "save money", "low cost", "minimize cost",
    }
    
    COST_INSENSITIVE_KEYWORDS = {
        "best", "highest quality", "premium", "optimal", "maximum",
        "top-tier", "enterprise", "mission-critical", "no budget",
    }
    
    # Base cost estimates by cognitive load (per 1K tokens)
    BASE_COST_PER_1K_TOKENS = Decimal("0.01")
    
    def analyze(
        self,
        messages: List[Dict[str, Any]],
        cognitive_load: CognitiveLoad,
        max_cost_usd: Optional[Decimal] = None
    ) -> EconomicConstraints:
        """
        Analyze economic constraints for a request.
        
        Args:
            messages: Message history
            cognitive_load: Cognitive load profile
            max_cost_usd: Optional hard cost constraint
            
        Returns:
            Economic constraints analysis
        """
        # Extract text content
        text_content = " ".join(
            msg.get("content", "")
            for msg in messages
        ).lower()
        
        # Classify economic weight
        weight = self._classify_economic_weight(
            text_content,
            cognitive_load,
            max_cost_usd
        )
        
        # Estimate cost
        estimated_cost_usd = self._estimate_cost(cognitive_load)
        
        # Determine cost targets
        target_cost_usd, max_cost_override = self._determine_cost_targets(
            weight,
            estimated_cost_usd,
            max_cost_usd
        )
        
        # Determine cost sensitivity
        cost_sensitivity = self._determine_cost_sensitivity(text_content, weight)
        
        # Check if cost tracking needed
        requires_cost_tracking = weight in [
            EconomicWeight.EXPENSIVE,
            EconomicWeight.CRITICAL,
        ]
        
        # Confidence
        confidence = self._compute_confidence(text_content, max_cost_usd)
        
        return EconomicConstraints(
            weight=weight,
            max_cost_usd=max_cost_override,
            target_cost_usd=target_cost_usd,
            cost_sensitivity=cost_sensitivity,
            requires_cost_tracking=requires_cost_tracking,
            estimated_cost_usd=estimated_cost_usd,
            confidence=confidence,
        )
    
    def _classify_economic_weight(
        self,
        text: str,
        cognitive_load: CognitiveLoad,
        max_cost_usd: Optional[Decimal]
    ) -> EconomicWeight:
        """
        Classify economic weight level.
        
        Returns:
            Economic weight classification
        """
        # Explicit cost constraint provided
        if max_cost_usd is not None:
            if max_cost_usd < Decimal("0.01"):
                return EconomicWeight.TRIVIAL
            elif max_cost_usd < Decimal("0.10"):
                return EconomicWeight.MODERATE
            elif max_cost_usd < Decimal("1.00"):
                return EconomicWeight.EXPENSIVE
            else:
                return EconomicWeight.CRITICAL
        
        # Check for cost-sensitive keywords
        sensitive_count = sum(1 for kw in self.COST_SENSITIVE_KEYWORDS if kw in text)
        insensitive_count = sum(1 for kw in self.COST_INSENSITIVE_KEYWORDS if kw in text)
        
        if sensitive_count >= 1:
            return EconomicWeight.TRIVIAL
        
        if insensitive_count >= 1:
            return EconomicWeight.CRITICAL
        
        # Infer from cognitive load
        if cognitive_load.total_load < 0.3:
            return EconomicWeight.TRIVIAL
        elif cognitive_load.total_load < 0.6:
            return EconomicWeight.MODERATE
        elif cognitive_load.total_load < 0.85:
            return EconomicWeight.EXPENSIVE
        else:
            return EconomicWeight.CRITICAL
    
    def _estimate_cost(self, cognitive_load: CognitiveLoad) -> Decimal:
        """
        Estimate request cost based on cognitive load.
        
        Returns:
            Estimated cost in USD
        """
        # Estimate tokens
        tokens = cognitive_load.estimated_tokens
        
        # Cost per token increases with load complexity
        cost_multiplier = Decimal("1.0") + Decimal(str(cognitive_load.total_load))
        
        # Base cost * tokens * complexity
        cost = (self.BASE_COST_PER_1K_TOKENS * Decimal(str(tokens)) / Decimal("1000.0")) * cost_multiplier
        
        return cost.quantize(Decimal("0.0001"))
    
    def _determine_cost_targets(
        self,
        weight: EconomicWeight,
        estimated_cost: Decimal,
        max_cost_usd: Optional[Decimal]
    ) -> tuple[Decimal, Optional[Decimal]]:
        """
        Determine target and max cost.
        
        Returns:
            (target_cost_usd, max_cost_usd)
        """
        # Target costs by weight
        target_multipliers = {
            EconomicWeight.TRIVIAL: Decimal("0.5"),
            EconomicWeight.MODERATE: Decimal("1.0"),
            EconomicWeight.EXPENSIVE: Decimal("2.0"),
            EconomicWeight.CRITICAL: Decimal("5.0"),
        }
        
        target = estimated_cost * target_multipliers.get(weight, Decimal("1.0"))
        
        # Max cost is 2x target or explicit constraint
        if max_cost_usd is not None:
            max_cost = max_cost_usd
        else:
            max_cost = target * Decimal("2.0")
        
        return target, max_cost
    
    def _determine_cost_sensitivity(
        self,
        text: str,
        weight: EconomicWeight
    ) -> float:
        """
        Determine cost optimization priority.
        
        Returns:
            Cost sensitivity (0.0 - 1.0)
        """
        # Check for explicit cost sensitivity
        sensitive_count = sum(1 for kw in self.COST_SENSITIVE_KEYWORDS if kw in text)
        
        if sensitive_count >= 2:
            return 0.95
        elif sensitive_count >= 1:
            return 0.80
        
        # Base sensitivity by weight
        base_sensitivities = {
            EconomicWeight.TRIVIAL: 0.90,  # Very cost-sensitive
            EconomicWeight.MODERATE: 0.60,
            EconomicWeight.EXPENSIVE: 0.30,
            EconomicWeight.CRITICAL: 0.10,  # Cost not a priority
        }
        
        return base_sensitivities.get(weight, 0.50)
    
    def _compute_confidence(
        self,
        text: str,
        max_cost_usd: Optional[Decimal]
    ) -> float:
        """
        Compute economic classification confidence.
        
        Returns:
            Confidence (0.0 - 1.0)
        """
        # Explicit cost constraint = high confidence
        if max_cost_usd is not None:
            return 0.95
        
        # Explicit cost keywords = high confidence
        cost_keyword_count = sum(
            1 for kw in self.COST_SENSITIVE_KEYWORDS | self.COST_INSENSITIVE_KEYWORDS
            if kw in text
        )
        
        if cost_keyword_count >= 2:
            return 0.90
        elif cost_keyword_count >= 1:
            return 0.85
        else:
            return 0.75


__all__ = ["EconomicWeightAnalyzer"]
