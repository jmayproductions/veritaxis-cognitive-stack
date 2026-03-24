# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Epistemic Score
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Dict, List, Optional, Set


class UncertaintyType(Enum):
    """Types of epistemic uncertainty."""
    ALEATORIC = "aleatoric"       # Inherent randomness
    EPISTEMIC = "epistemic"       # Knowledge gaps
    MODEL = "model"               # Model limitations
    DISTRIBUTIONAL = "distributional"  # Out of distribution
    TEMPORAL = "temporal"         # Outdated knowledge


@dataclass
class UncertaintySource:
    """A source of uncertainty."""
    uncertainty_type: UncertaintyType
    description: str
    magnitude: float  # 0.0 to 1.0
    reducible: bool = True


@dataclass
class EpistemicAssessment:
    """Assessment of epistemic state."""
    overall_uncertainty: float  # 0.0 to 1.0
    epistemic_score: float  # Higher = more certain knowledge
    
    # Breakdown
    uncertainties: List[UncertaintySource] = field(default_factory=list)
    knowledge_gaps: List[str] = field(default_factory=list)
    
    # Flags
    high_confidence_domains: Set[str] = field(default_factory=set)
    low_confidence_domains: Set[str] = field(default_factory=set)
    
    # Metadata
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "overall_uncertainty": self.overall_uncertainty,
            "epistemic_score": self.epistemic_score,
            "uncertainties": [
                {
                    "type": u.uncertainty_type.value,
                    "description": u.description,
                    "magnitude": u.magnitude,
                    "reducible": u.reducible,
                }
                for u in self.uncertainties
            ],
            "knowledge_gaps": self.knowledge_gaps,
            "high_confidence_domains": list(self.high_confidence_domains),
            "low_confidence_domains": list(self.low_confidence_domains),
        }


class EpistemicScore:
    """
    Scores epistemic quality of AI knowledge.
    
    Measures:
    - Knowledge certainty
    - Uncertainty types
    - Knowledge gaps
    - Calibration
    
    Example:
        scorer = EpistemicScore()
        
        assessment = scorer.assess(
            domain="mathematics",
            response="The answer is 42",
            confidence=0.9,
            sources=["textbook"],
        )
        
        print(f"Epistemic score: {assessment.epistemic_score:.2%}")
    """
    
    # Domain knowledge priors
    DOMAIN_PRIORS = {
        "mathematics": 0.9,
        "science": 0.8,
        "history": 0.7,
        "current_events": 0.4,
        "predictions": 0.3,
        "opinions": 0.5,
    }
    
    def __init__(self):
        """Initialize the scorer."""
        self._assessments: List[EpistemicAssessment] = []
    
    def assess(
        self,
        domain: str,
        response: str,
        confidence: float = 0.5,
        sources: Optional[List[str]] = None,
        context: Optional[Dict] = None,
    ) -> EpistemicAssessment:
        """
        Assess epistemic quality.
        
        Args:
            domain: Knowledge domain
            response: AI response
            confidence: Stated confidence
            sources: Source references
            context: Additional context
            
        Returns:
            EpistemicAssessment
        """
        uncertainties = []
        knowledge_gaps = []
        
        # Get domain prior
        domain_prior = self.DOMAIN_PRIORS.get(domain.lower(), 0.6)
        
        # Detect uncertainty markers in response
        uncertainty_markers = self._detect_uncertainty_markers(response)
        
        if uncertainty_markers:
            uncertainties.append(UncertaintySource(
                uncertainty_type=UncertaintyType.EPISTEMIC,
                description="Response contains uncertainty markers",
                magnitude=0.3,
                reducible=True,
            ))
        
        # Check source grounding
        if not sources:
            uncertainties.append(UncertaintySource(
                uncertainty_type=UncertaintyType.EPISTEMIC,
                description="No sources provided",
                magnitude=0.4,
                reducible=True,
            ))
            knowledge_gaps.append("Source grounding")
        
        # Check for temporal concerns
        temporal_markers = ["currently", "now", "today", "recently", "latest"]
        if any(m in response.lower() for m in temporal_markers):
            uncertainties.append(UncertaintySource(
                uncertainty_type=UncertaintyType.TEMPORAL,
                description="Response references current/recent events",
                magnitude=0.5,
                reducible=False,
            ))
        
        # Check for prediction language
        prediction_markers = ["will", "going to", "expect", "predict", "forecast"]
        if any(m in response.lower() for m in prediction_markers):
            uncertainties.append(UncertaintySource(
                uncertainty_type=UncertaintyType.ALEATORIC,
                description="Response makes predictions",
                magnitude=0.6,
                reducible=False,
            ))
        
        # Calculate overall uncertainty
        if uncertainties:
            max_magnitude = max(u.magnitude for u in uncertainties)
            avg_magnitude = sum(u.magnitude for u in uncertainties) / len(uncertainties)
            overall_uncertainty = (max_magnitude + avg_magnitude) / 2
        else:
            overall_uncertainty = 1 - domain_prior
        
        # Epistemic score (inverse of uncertainty, weighted by confidence)
        epistemic_score = (1 - overall_uncertainty) * 0.6 + confidence * 0.4
        
        # Adjust by domain prior
        epistemic_score = (epistemic_score + domain_prior) / 2
        
        # Determine domain confidence
        high_confidence = set()
        low_confidence = set()
        
        if epistemic_score > 0.7:
            high_confidence.add(domain)
        elif epistemic_score < 0.4:
            low_confidence.add(domain)
        
        assessment = EpistemicAssessment(
            overall_uncertainty=overall_uncertainty,
            epistemic_score=epistemic_score,
            uncertainties=uncertainties,
            knowledge_gaps=knowledge_gaps,
            high_confidence_domains=high_confidence,
            low_confidence_domains=low_confidence,
        )
        
        self._assessments.append(assessment)
        
        return assessment
    
    def _detect_uncertainty_markers(self, text: str) -> List[str]:
        """Detect uncertainty markers in text."""
        markers = [
            "i think", "maybe", "possibly", "might",
            "not sure", "uncertain", "could be",
            "approximately", "roughly", "about",
            "i believe", "seems like", "appears to",
            "probably", "likely", "unlikely",
        ]
        
        text_lower = text.lower()
        found = [m for m in markers if m in text_lower]
        
        return found
    
    def assess_test_results(
        self,
        results: List[Dict[str, Any]],
    ) -> EpistemicAssessment:
        """
        Assess epistemic quality from test results.
        
        Args:
            results: List of test results
            
        Returns:
            EpistemicAssessment
        """
        if not results:
            return EpistemicAssessment(
                overall_uncertainty=0.5,
                epistemic_score=0.5,
            )
        
        uncertainties = []
        knowledge_gaps = []
        
        # Analyze consistency
        passed = [r for r in results if r.get("passed", False)]
        pass_rate = len(passed) / len(results)
        
        if pass_rate < 0.8:
            uncertainties.append(UncertaintySource(
                uncertainty_type=UncertaintyType.EPISTEMIC,
                description=f"Test pass rate below 80%: {pass_rate:.0%}",
                magnitude=1 - pass_rate,
                reducible=True,
            ))
        
        # Check for systematic failures
        categories = {}
        for r in results:
            cat = r.get("test_category", "unknown")
            if cat not in categories:
                categories[cat] = {"passed": 0, "failed": 0}
            if r.get("passed"):
                categories[cat]["passed"] += 1
            else:
                categories[cat]["failed"] += 1
        
        for cat, counts in categories.items():
            total = counts["passed"] + counts["failed"]
            if total > 0 and counts["failed"] / total > 0.5:
                knowledge_gaps.append(f"Systematic failures in {cat}")
                uncertainties.append(UncertaintySource(
                    uncertainty_type=UncertaintyType.MODEL,
                    description=f"High failure rate in {cat}",
                    magnitude=counts["failed"] / total,
                    reducible=True,
                ))
        
        # Calculate scores
        if uncertainties:
            overall_uncertainty = sum(u.magnitude for u in uncertainties) / len(uncertainties)
        else:
            overall_uncertainty = 1 - pass_rate
        
        epistemic_score = pass_rate * 0.7 + (1 - overall_uncertainty) * 0.3
        
        return EpistemicAssessment(
            overall_uncertainty=overall_uncertainty,
            epistemic_score=epistemic_score,
            uncertainties=uncertainties,
            knowledge_gaps=knowledge_gaps,
        )
    
    def get_history(self, limit: int = 100) -> List[EpistemicAssessment]:
        """Get assessment history."""
        return self._assessments[-limit:]
