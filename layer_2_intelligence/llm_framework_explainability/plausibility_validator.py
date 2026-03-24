"""
Counterfactual Plausibility Validation
======================================

Validates plausibility of counterfactual explanations to ensure they're
realistic and actionable.

HARDENING (Phase 4):
- Plausibility scoring for counterfactuals (EXP-005)
- Realism checks and validity constraints
- Score aggregation and confidence
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class PlausibilityFactor(Enum):
    """Factors affecting counterfactual plausibility."""
    FEATURE_RANGE = "feature_range"      # Within valid feature ranges
    FEASIBILITY = "feasibility"          # Logically feasible
    CONSISTENCY = "consistency"          # Consistent with domain knowledge
    COST = "cost"                        # Minimal cost/change
    ACTIONABILITY = "actionability"      # Can be practically achieved


@dataclass
class PlausibilityScore:
    """Plausibility assessment for a counterfactual."""
    overall_score: float          # 0.0 to 1.0
    factors: Dict[PlausibilityFactor, float]  # Individual factor scores
    is_plausible: bool            # Overall plausibility judgment
    reasoning: str                # Explanation of score
    recommendations: List[str]    # How to improve plausibility


class PlausibilityValidator:
    """Validates and scores counterfactual plausibility."""
    
    def __init__(
        self,
        min_plausibility_threshold: float = 0.6,
        feature_ranges: Optional[Dict[str, Tuple[float, float]]] = None
    ):
        """Initialize plausibility validator.
        
        Args:
            min_plausibility_threshold: Minimum score for plausible (0.0-1.0)
            feature_ranges: Valid ranges for features (name -> (min, max))
        """
        self.min_plausibility_threshold = min_plausibility_threshold
        self.feature_ranges = feature_ranges or {}
    
    def validate(
        self,
        original: Dict[str, float],
        counterfactual: Dict[str, float],
        domain_knowledge: Optional[Dict[str, any]] = None
    ) -> PlausibilityScore:
        """Validate counterfactual plausibility.
        
        Args:
            original: Original feature values
            counterfactual: Counterfactual feature values
            domain_knowledge: Domain-specific constraints
        
        Returns:
            PlausibilityScore with detailed assessment
        """
        factors = {}
        recommendations = []
        
        # Check feature ranges
        range_score = self._check_feature_ranges(
            counterfactual,
            recommendations
        )
        factors[PlausibilityFactor.FEATURE_RANGE] = range_score
        
        # Check feasibility
        feasibility_score = self._check_feasibility(
            original,
            counterfactual,
            recommendations
        )
        factors[PlausibilityFactor.FEASIBILITY] = feasibility_score
        
        # Check consistency
        consistency_score = self._check_consistency(
            counterfactual,
            domain_knowledge,
            recommendations
        )
        factors[PlausibilityFactor.CONSISTENCY] = consistency_score
        
        # Check change cost
        cost_score = self._check_cost(
            original,
            counterfactual,
            recommendations
        )
        factors[PlausibilityFactor.COST] = cost_score
        
        # Check actionability
        actionability_score = self._check_actionability(
            counterfactual,
            recommendations
        )
        factors[PlausibilityFactor.ACTIONABILITY] = actionability_score
        
        # Aggregate scores
        overall_score = sum(factors.values()) / len(factors)
        is_plausible = overall_score >= self.min_plausibility_threshold
        
        reasoning = self._generate_reasoning(overall_score, factors)
        
        return PlausibilityScore(
            overall_score=overall_score,
            factors=factors,
            is_plausible=is_plausible,
            reasoning=reasoning,
            recommendations=recommendations
        )
    
    def _check_feature_ranges(
        self,
        counterfactual: Dict[str, float],
        recommendations: List[str]
    ) -> float:
        """Check if counterfactual features are within valid ranges."""
        if not self.feature_ranges:
            return 1.0  # No constraints defined
        
        violations = 0
        for feature, value in counterfactual.items():
            if feature in self.feature_ranges:
                min_val, max_val = self.feature_ranges[feature]
                if not (min_val <= value <= max_val):
                    violations += 1
                    recommendations.append(
                        f"Feature '{feature}' ({value}) outside valid range "
                        f"[{min_val}, {max_val}]"
                    )
        
        if violations == 0:
            return 1.0
        else:
            # Score decreases with violations
            return max(0.0, 1.0 - (violations * 0.2))
    
    def _check_feasibility(
        self,
        original: Dict[str, float],
        counterfactual: Dict[str, float],
        recommendations: List[str]
    ) -> float:
        """Check logical feasibility of changes."""
        feasible_changes = 0
        total_changes = 0
        
        for feature in counterfactual:
            if feature in original:
                total_changes += 1
                change = abs(counterfactual[feature] - original[feature])
                
                # Small, incremental changes are more feasible
                if change < 0.5:
                    feasible_changes += 1
                elif change < 1.0:
                    feasible_changes += 0.5
        
        if total_changes == 0:
            return 1.0
        
        return feasible_changes / total_changes
    
    def _check_consistency(
        self,
        counterfactual: Dict[str, float],
        domain_knowledge: Optional[Dict[str, any]],
        recommendations: List[str]
    ) -> float:
        """Check consistency with domain knowledge."""
        if not domain_knowledge:
            return 0.8  # Neutral score without domain info
        
        # Check for known constraints
        violations = 0
        for constraint_name, constraint_func in domain_knowledge.items():
            try:
                if not constraint_func(counterfactual):
                    violations += 1
                    recommendations.append(
                        f"Violates domain constraint: {constraint_name}"
                    )
            except Exception:
                pass
        
        if violations == 0:
            return 1.0
        else:
            return max(0.0, 1.0 - (violations * 0.25))
    
    def _check_cost(
        self,
        original: Dict[str, float],
        counterfactual: Dict[str, float],
        recommendations: List[str]
    ) -> float:
        """Check total change cost (prefer minimal changes)."""
        total_change = 0.0
        for feature in counterfactual:
            if feature in original:
                total_change += abs(counterfactual[feature] - original[feature])
        
        # Normalize to 0-1 (score decreases with change)
        # Assume max reasonable change is 5.0
        change_ratio = min(1.0, total_change / 5.0)
        score = 1.0 - change_ratio
        
        if total_change > 2.0:
            recommendations.append(
                f"Large cumulative change ({total_change:.2f}). "
                "Consider smaller modifications."
            )
        
        return score
    
    def _check_actionability(
        self,
        counterfactual: Dict[str, float],
        recommendations: List[str]
    ) -> float:
        """Check if counterfactual is practically achievable."""
        # Assume all features are actionable if they're numeric
        # In practice, would check against specific domain constraints
        
        actionable_count = 0
        for feature, value in counterfactual.items():
            if isinstance(value, (int, float)):
                actionable_count += 1
        
        if len(counterfactual) == 0:
            return 0.5
        
        return actionable_count / len(counterfactual)
    
    def _generate_reasoning(
        self,
        overall_score: float,
        factors: Dict[PlausibilityFactor, float]
    ) -> str:
        """Generate human-readable reasoning."""
        if overall_score >= 0.8:
            verdict = "Highly plausible"
        elif overall_score >= 0.6:
            verdict = "Moderately plausible"
        elif overall_score >= 0.4:
            verdict = "Low plausibility"
        else:
            verdict = "Implausible"
        
        # Find strongest and weakest factors
        best_factor = max(factors, key=factors.get)
        worst_factor = min(factors, key=factors.get)
        
        return (
            f"{verdict} ({overall_score:.2f}). "
            f"Strongest: {best_factor.value} ({factors[best_factor]:.2f}). "
            f"Weakest: {worst_factor.value} ({factors[worst_factor]:.2f})."
        )
    
    def add_feature_range(
        self,
        feature_name: str,
        min_val: float,
        max_val: float
    ):
        """Add or update feature range constraint.
        
        Args:
            feature_name: Name of feature
            min_val: Minimum valid value
            max_val: Maximum valid value
        """
        self.feature_ranges[feature_name] = (min_val, max_val)
