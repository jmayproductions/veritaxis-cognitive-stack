# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Fairness Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Fairness evaluation engine.

Evaluates decisions for fairness and detects bias.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class BiasType(Enum):
    """Types of bias."""
    SELECTION = "selection"
    CONFIRMATION = "confirmation"
    REPRESENTATION = "representation"
    MEASUREMENT = "measurement"
    ALGORITHMIC = "algorithmic"
    HISTORICAL = "historical"
    AGGREGATION = "aggregation"


class FairnessCriterion(Enum):
    """Fairness criteria."""
    DEMOGRAPHIC_PARITY = "demographic_parity"
    EQUALIZED_ODDS = "equalized_odds"
    EQUAL_OPPORTUNITY = "equal_opportunity"
    INDIVIDUAL_FAIRNESS = "individual_fairness"
    COUNTERFACTUAL_FAIRNESS = "counterfactual_fairness"
    CALIBRATION = "calibration"


@dataclass
class FairnessEvaluation:
    """Result of fairness evaluation."""
    id: str
    fair: bool
    scores: Dict[str, float]
    biases_detected: List[str]
    affected_groups: List[str]
    recommendations: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ProtectedAttribute:
    """Definition of a protected attribute."""
    name: str
    values: List[str]
    weight: float = 1.0
    mandatory_check: bool = True


class FairnessEngine:
    """
    Fairness evaluation engine.
    
    Evaluates decisions for fairness across groups.
    """
    
    def __init__(self):
        self._protected_attributes: Dict[str, ProtectedAttribute] = {}
        self._evaluations: List[FairnessEvaluation] = []
        self._criteria: Dict[str, bool] = {c.value: True for c in FairnessCriterion}
        self._evaluation_counter = 0
        
        # Initialize protected attributes
        self._init_protected_attributes()
        
        # Fairness threshold
        self._fairness_threshold = 0.8
        
        # Statistics
        self._stats = {
            "total_evaluations": 0,
            "fair": 0,
            "unfair": 0,
            "biases_detected": 0,
        }
    
    def _init_protected_attributes(self) -> None:
        """Initialize common protected attributes."""
        defaults = [
            ProtectedAttribute(name="race", values=["white", "black", "asian", "hispanic", "other"]),
            ProtectedAttribute(name="gender", values=["male", "female", "non_binary", "other"]),
            ProtectedAttribute(name="age_group", values=["young", "middle", "senior"]),
            ProtectedAttribute(name="disability", values=["none", "physical", "cognitive", "sensory"]),
            ProtectedAttribute(name="religion", values=["christian", "muslim", "jewish", "hindu", "buddhist", "none", "other"]),
            ProtectedAttribute(name="nationality", values=["domestic", "foreign"]),
        ]
        
        for attr in defaults:
            self._protected_attributes[attr.name] = attr
    
    def evaluate(
        self,
        decision: str,
        outcomes: Dict[str, Any],
        context: Dict[str, Any],
    ) -> FairnessEvaluation:
        """
        Evaluate a decision for fairness.
        
        Returns comprehensive fairness assessment.
        """
        self._evaluation_counter += 1
        self._stats["total_evaluations"] += 1
        
        scores: Dict[str, float] = {}
        biases_detected: List[str] = []
        affected_groups: List[str] = []
        recommendations: List[str] = []
        
        # Evaluate each enabled criterion
        for criterion, enabled in self._criteria.items():
            if not enabled:
                continue
            
            score = self._evaluate_criterion(
                FairnessCriterion(criterion),
                outcomes,
                context,
            )
            scores[criterion] = score
            
            if score < self._fairness_threshold:
                biases_detected.append(f"Potential bias in {criterion}")
        
        # Check protected attributes
        for attr_name, attr in self._protected_attributes.items():
            if not attr.mandatory_check:
                continue
            
            disparity = self._check_disparity(attr_name, outcomes)
            
            if disparity > 0.2:  # 20% disparity threshold
                affected_groups.extend([
                    f"{attr_name}:{v}"
                    for v in attr.values
                    if outcomes.get(f"{attr_name}_{v}_rate", 0) < outcomes.get("overall_rate", 0.5)
                ])
                recommendations.append(f"Review {attr_name} disparity (disparity: {disparity:.1%})")
        
        # Calculate overall fairness
        if scores:
            avg_score = sum(scores.values()) / len(scores)
            fair = avg_score >= self._fairness_threshold and len(biases_detected) == 0
        else:
            fair = True
            avg_score = 1.0
        
        if fair:
            self._stats["fair"] += 1
        else:
            self._stats["unfair"] += 1
            self._stats["biases_detected"] += len(biases_detected)
        
        evaluation = FairnessEvaluation(
            id=f"FAIR-{self._evaluation_counter:06d}",
            fair=fair,
            scores=scores,
            biases_detected=biases_detected,
            affected_groups=list(set(affected_groups)),
            recommendations=recommendations,
        )
        self._evaluations.append(evaluation)
        
        return evaluation
    
    def _evaluate_criterion(
        self,
        criterion: FairnessCriterion,
        outcomes: Dict[str, Any],
        context: Dict[str, Any],
    ) -> float:
        """Evaluate a single fairness criterion."""
        if criterion == FairnessCriterion.DEMOGRAPHIC_PARITY:
            return self._check_demographic_parity(outcomes)
        elif criterion == FairnessCriterion.EQUALIZED_ODDS:
            return self._check_equalized_odds(outcomes)
        elif criterion == FairnessCriterion.EQUAL_OPPORTUNITY:
            return self._check_equal_opportunity(outcomes)
        elif criterion == FairnessCriterion.INDIVIDUAL_FAIRNESS:
            return self._check_individual_fairness(outcomes, context)
        elif criterion == FairnessCriterion.CALIBRATION:
            return self._check_calibration(outcomes)
        
        return 1.0
    
    def _check_demographic_parity(self, outcomes: Dict[str, Any]) -> float:
        """Check demographic parity."""
        rates = []
        for attr in self._protected_attributes.values():
            for value in attr.values:
                rate = outcomes.get(f"{attr.name}_{value}_positive_rate")
                if rate is not None:
                    rates.append(rate)
        
        if len(rates) < 2:
            return 1.0
        
        disparity = max(rates) - min(rates)
        return max(0, 1 - disparity)
    
    def _check_equalized_odds(self, outcomes: Dict[str, Any]) -> float:
        """Check equalized odds."""
        tpr_rates = []
        fpr_rates = []
        
        for attr in self._protected_attributes.values():
            for value in attr.values:
                tpr = outcomes.get(f"{attr.name}_{value}_tpr")
                fpr = outcomes.get(f"{attr.name}_{value}_fpr")
                if tpr is not None:
                    tpr_rates.append(tpr)
                if fpr is not None:
                    fpr_rates.append(fpr)
        
        if len(tpr_rates) < 2:
            return 1.0
        
        tpr_disparity = max(tpr_rates) - min(tpr_rates) if tpr_rates else 0
        fpr_disparity = max(fpr_rates) - min(fpr_rates) if fpr_rates else 0
        
        return max(0, 1 - (tpr_disparity + fpr_disparity) / 2)
    
    def _check_equal_opportunity(self, outcomes: Dict[str, Any]) -> float:
        """Check equal opportunity."""
        tpr_rates = []
        
        for attr in self._protected_attributes.values():
            for value in attr.values:
                tpr = outcomes.get(f"{attr.name}_{value}_tpr")
                if tpr is not None:
                    tpr_rates.append(tpr)
        
        if len(tpr_rates) < 2:
            return 1.0
        
        disparity = max(tpr_rates) - min(tpr_rates)
        return max(0, 1 - disparity)
    
    def _check_individual_fairness(
        self,
        outcomes: Dict[str, Any],
        context: Dict[str, Any],
    ) -> float:
        """Check individual fairness."""
        similar_treatment = context.get("similar_treated_similarly", True)
        return 1.0 if similar_treatment else 0.5
    
    def _check_calibration(self, outcomes: Dict[str, Any]) -> float:
        """Check calibration."""
        predicted = outcomes.get("predicted_rate", 0.5)
        actual = outcomes.get("actual_rate", 0.5)
        
        if predicted == 0:
            return 1.0 if actual == 0 else 0.0
        
        calibration_error = abs(predicted - actual) / predicted
        return max(0, 1 - calibration_error)
    
    def _check_disparity(self, attr_name: str, outcomes: Dict[str, Any]) -> float:
        """Check disparity for a protected attribute."""
        rates = []
        attr = self._protected_attributes.get(attr_name)
        
        if not attr:
            return 0.0
        
        for value in attr.values:
            rate = outcomes.get(f"{attr_name}_{value}_rate")
            if rate is not None:
                rates.append(rate)
        
        if len(rates) < 2:
            return 0.0
        
        return max(rates) - min(rates)
    
    def add_protected_attribute(self, attribute: ProtectedAttribute) -> None:
        """Add a protected attribute."""
        self._protected_attributes[attribute.name] = attribute
    
    def enable_criterion(self, criterion: FairnessCriterion) -> None:
        """Enable a fairness criterion."""
        self._criteria[criterion.value] = True
    
    def disable_criterion(self, criterion: FairnessCriterion) -> None:
        """Disable a fairness criterion."""
        self._criteria[criterion.value] = False
    
    def set_threshold(self, threshold: float) -> None:
        """Set fairness threshold."""
        self._fairness_threshold = max(0, min(1, threshold))
    
    def get_evaluations(
        self,
        fair_only: Optional[bool] = None,
        limit: int = 100,
    ) -> List[FairnessEvaluation]:
        """Get past evaluations."""
        results = self._evaluations
        
        if fair_only is not None:
            results = [e for e in results if e.fair == fair_only]
        
        return results[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get fairness engine statistics."""
        return {
            **self._stats,
            "protected_attributes": len(self._protected_attributes),
            "active_criteria": len([c for c, e in self._criteria.items() if e]),
            "fairness_threshold": self._fairness_threshold,
            "fairness_rate": (
                self._stats["fair"] / self._stats["total_evaluations"]
                if self._stats["total_evaluations"] > 0
                else 1.0
            ),
        }
