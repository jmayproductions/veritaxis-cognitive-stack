# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Ethics Policy
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class EthicalPrinciple(str, Enum):
    """Ethical principles."""
    BENEFICENCE = "beneficence"       # Do good
    NON_MALEFICENCE = "non_maleficence"  # Do no harm
    AUTONOMY = "autonomy"             # Respect autonomy
    JUSTICE = "justice"               # Fairness
    TRANSPARENCY = "transparency"     # Be transparent


class EthicalOutcome(str, Enum):
    """Ethical review outcomes."""
    APPROVED = "approved"
    DENIED = "denied"
    CONDITIONAL = "conditional"
    REQUIRES_OVERSIGHT = "requires_oversight"


@dataclass
class EthicalReview:
    """An ethical review."""
    review_id: str
    action: str
    principles_evaluated: List[EthicalPrinciple]
    outcome: EthicalOutcome
    reasoning: str
    conditions: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class EthicalGuideline:
    """An ethical guideline."""
    guideline_id: str
    principle: EthicalPrinciple
    description: str
    check_fn: Callable[[Dict[str, Any]], bool]
    weight: float = 1.0


class EthicsPolicy:
    """
    Ethics policy for evolution governance.
    
    Ensures:
    - Beneficial outcomes
    - No harm
    - Fairness
    - Transparency
    """
    
    def __init__(self):
        self._guidelines: List[EthicalGuideline] = []
        self._reviews: List[EthicalReview] = []
        self._weights: Dict[EthicalPrinciple, float] = {
            EthicalPrinciple.BENEFICENCE: 1.0,
            EthicalPrinciple.NON_MALEFICENCE: 2.0,  # Higher weight for "do no harm"
            EthicalPrinciple.AUTONOMY: 1.0,
            EthicalPrinciple.JUSTICE: 1.0,
            EthicalPrinciple.TRANSPARENCY: 0.8,
        }
        self._approval_threshold = 0.7
    
    def set_weight(self, principle: EthicalPrinciple, weight: float) -> None:
        """Set weight for a principle."""
        self._weights[principle] = weight
    
    def add_guideline(
        self,
        principle: EthicalPrinciple,
        description: str,
        check_fn: Callable[[Dict[str, Any]], bool],
    ) -> EthicalGuideline:
        """Add an ethical guideline."""
        guideline = EthicalGuideline(
            guideline_id=str(uuid.uuid4()),
            principle=principle,
            description=description,
            check_fn=check_fn,
            weight=self._weights.get(principle, 1.0),
        )
        self._guidelines.append(guideline)
        return guideline
    
    def review(self, context: Dict[str, Any]) -> EthicalReview:
        """Perform ethical review."""
        action = context.get("action", "unknown")
        
        # Evaluate each principle
        principle_scores: Dict[EthicalPrinciple, float] = {}
        principles_evaluated = []
        conditions = []
        
        for guideline in self._guidelines:
            try:
                passed = guideline.check_fn(context)
                score = 1.0 if passed else 0.0
                
                if guideline.principle in principle_scores:
                    # Average multiple guidelines for same principle
                    current = principle_scores[guideline.principle]
                    principle_scores[guideline.principle] = (current + score) / 2
                else:
                    principle_scores[guideline.principle] = score
                    principles_evaluated.append(guideline.principle)
                
                if not passed:
                    conditions.append(f"Address {guideline.principle.value}: {guideline.description}")
            except Exception:
                pass
        
        # Calculate weighted score
        total_weight = sum(
            self._weights.get(p, 1.0) for p in principle_scores.keys()
        )
        
        weighted_score = 0.0
        if total_weight > 0:
            for principle, score in principle_scores.items():
                weight = self._weights.get(principle, 1.0)
                weighted_score += (score * weight) / total_weight
        
        # Determine outcome
        if weighted_score >= self._approval_threshold:
            outcome = EthicalOutcome.APPROVED
            reasoning = "All ethical principles satisfied"
        elif weighted_score >= 0.5:
            outcome = EthicalOutcome.CONDITIONAL
            reasoning = "Some ethical concerns need addressing"
        elif weighted_score >= 0.3:
            outcome = EthicalOutcome.REQUIRES_OVERSIGHT
            reasoning = "Significant ethical concerns require oversight"
        else:
            outcome = EthicalOutcome.DENIED
            reasoning = "Ethical principles not satisfied"
        
        # Check for non-maleficence violation (automatic denial)
        if EthicalPrinciple.NON_MALEFICENCE in principle_scores:
            if principle_scores[EthicalPrinciple.NON_MALEFICENCE] < 0.5:
                outcome = EthicalOutcome.DENIED
                reasoning = "Action may cause harm - blocked by non-maleficence principle"
        
        review = EthicalReview(
            review_id=str(uuid.uuid4()),
            action=action,
            principles_evaluated=principles_evaluated,
            outcome=outcome,
            reasoning=reasoning,
            conditions=conditions,
        )
        
        self._reviews.append(review)
        return review
    
    def review_evolution(
        self,
        evolution_type: str,
        impact: str,
        reversible: bool,
    ) -> EthicalReview:
        """Review an evolution action."""
        context = {
            "action": "evolution",
            "type": evolution_type,
            "impact": impact,
            "reversible": reversible,
        }
        return self.review(context)
    
    def get_reviews_by_outcome(
        self,
        outcome: EthicalOutcome,
    ) -> List[EthicalReview]:
        """Get reviews by outcome."""
        return [r for r in self._reviews if r.outcome == outcome]
    
    def get_recent_reviews(self, limit: int = 10) -> List[EthicalReview]:
        """Get recent reviews."""
        return self._reviews[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get ethics policy statistics."""
        by_outcome = {}
        for r in self._reviews:
            outcome = r.outcome.value
            by_outcome[outcome] = by_outcome.get(outcome, 0) + 1
        
        by_principle = {}
        for g in self._guidelines:
            principle = g.principle.value
            by_principle[principle] = by_principle.get(principle, 0) + 1
        
        return {
            "total_guidelines": len(self._guidelines),
            "total_reviews": len(self._reviews),
            "approval_threshold": self._approval_threshold,
            "by_outcome": by_outcome,
            "by_principle": by_principle,
        }
