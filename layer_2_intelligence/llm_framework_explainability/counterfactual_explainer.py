"""
CounterfactualExplainer - Strongest Alternative World
======================================================

Plugs directly into GAP 3 adversarial system.
Answers: "What's the best argument against this?"
Courts, analysts, and regulators love this.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum


class PlausibilityLevel(Enum):
    """Plausibility of counterfactual."""
    IMPLAUSIBLE = "implausible"      # Very unlikely
    UNLIKELY = "unlikely"             # Possible but improbable
    PLAUSIBLE = "plausible"           # Reasonably possible
    LIKELY = "likely"                 # Quite possible
    HIGHLY_PLAUSIBLE = "highly_plausible"  # Very possible


@dataclass
class RequiredChange:
    """A change required for counterfactual to hold."""
    factor: str
    current_state: str
    required_state: str
    difficulty: str = "moderate"  # easy, moderate, hard
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "factor": self.factor,
            "from": self.current_state,
            "to": self.required_state,
            "difficulty": self.difficulty,
        }
    
    def to_narrative(self) -> str:
        return f"{self.factor} would need to change from '{self.current_state}' to '{self.required_state}'"


@dataclass
class CounterfactualExplanation:
    """An explained counterfactual."""
    # The alternative conclusion
    alternative_conclusion: str
    
    # How plausible is it
    plausibility_score: float = 0.0  # 0-1
    plausibility_level: PlausibilityLevel = PlausibilityLevel.PLAUSIBLE
    
    # What would need to change
    required_changes: List[RequiredChange] = field(default_factory=list)
    
    # Why it wasn't chosen
    rejection_reason: str = ""
    
    # Strength as an argument
    argument_strength: float = 0.0  # 0-1
    
    # Human explanation
    explanation: str = ""
    
    def __post_init__(self):
        """EXP-005: Validate counterfactual plausibility"""
        # Plausibility score must be in [0.0, 1.0]
        if not 0.0 <= self.plausibility_score <= 1.0:
            from sys import path
            from pathlib import Path
            _core_path = Path(__file__).parent.parent / "core"
            if str(_core_path) not in path:
                path.insert(0, str(_core_path))
            from exceptions import RangeViolationError
            raise RangeViolationError(
                message=f"Plausibility score {self.plausibility_score} out of range [0.0, 1.0]",
                error_code="PLAUSIBILITY_OUT_OF_RANGE",
            )
        
        # Argument strength must be in [0.0, 1.0]
        if not 0.0 <= self.argument_strength <= 1.0:
            from sys import path
            from pathlib import Path
            _core_path = Path(__file__).parent.parent / "core"
            if str(_core_path) not in path:
                path.insert(0, str(_core_path))
            from exceptions import RangeViolationError
            raise RangeViolationError(
                message=f"Argument strength {self.argument_strength} out of range [0.0, 1.0]",
                error_code="ARGUMENT_STRENGTH_OUT_OF_RANGE",
            )
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "alternative": self.alternative_conclusion,
            "plausibility": self.plausibility_level.value,
            "plausibility_score": round(self.plausibility_score, 2),
            "required_changes": [c.to_dict() for c in self.required_changes],
            "rejection_reason": self.rejection_reason,
        }
    
    def to_narrative(self) -> str:
        """Generate narrative explanation."""
        lines = []
        
        lines.append(f"**Alternative view:** {self.alternative_conclusion}")
        lines.append(f"**Plausibility:** {self.plausibility_level.value} ({self.plausibility_score:.0%})")
        
        if self.required_changes:
            lines.append("**Would require:**")
            for change in self.required_changes[:3]:
                lines.append(f"  • {change.to_narrative()}")
        
        if self.rejection_reason:
            lines.append(f"**Why rejected:** {self.rejection_reason}")
        
        return "\n".join(lines)


@dataclass
class CounterfactualReport:
    """Complete counterfactual analysis report."""
    # The original conclusion
    original_conclusion: str
    original_confidence: float
    
    # Top counterfactuals
    counterfactuals: List[CounterfactualExplanation] = field(default_factory=list)
    
    # The strongest counter-argument
    strongest_counter: Optional[CounterfactualExplanation] = None
    
    # How robust is the original
    robustness_score: float = 0.0  # 0 = easily countered, 1 = very robust
    
    # Summary
    summary: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "original_conclusion": self.original_conclusion[:100],
            "original_confidence": round(self.original_confidence, 2),
            "robustness_score": round(self.robustness_score, 2),
            "strongest_counter": self.strongest_counter.to_dict() if self.strongest_counter else None,
            "counterfactuals_count": len(self.counterfactuals),
        }
    
    def to_executive_view(self) -> str:
        """Generate executive-level counterfactual view."""
        lines = []
        
        lines.append(f"**Our conclusion:** {self.original_conclusion[:100]}")
        lines.append(f"**Confidence:** {self.original_confidence:.0%}")
        lines.append(f"**Robustness to challenge:** {self._robustness_label(self.robustness_score)}")
        
        if self.strongest_counter:
            lines.append("")
            lines.append("**Strongest counter-argument:**")
            lines.append(f"{self.strongest_counter.alternative_conclusion}")
            lines.append(f"Plausibility: {self.strongest_counter.plausibility_level.value}")
        
        return "\n".join(lines)
    
    def _robustness_label(self, score: float) -> str:
        if score > 0.8:
            return "Very robust"
        elif score > 0.6:
            return "Robust"
        elif score > 0.4:
            return "Moderately robust"
        return "Sensitive to challenge"


class CounterfactualExplainer:
    """
    Generates and explains counterfactuals.
    
    Integrates with adversarial module (GAP 3).
    """
    
    def __init__(self):
        pass
    
    def explain(
        self,
        conclusion: str,
        confidence: float,
        adversarial_result: Any = None,
        context: Any = None,
    ) -> CounterfactualReport:
        """Generate counterfactual explanations."""
        counterfactuals = []
        
        # Extract from adversarial result if available
        if adversarial_result:
            counterfactuals = self._from_adversarial(adversarial_result)
        
        # If no adversarial result, generate basic counterfactuals
        if not counterfactuals:
            counterfactuals = self._generate_basic(conclusion, confidence)
        
        # Find strongest
        strongest = None
        if counterfactuals:
            counterfactuals.sort(key=lambda c: c.argument_strength, reverse=True)
            strongest = counterfactuals[0]
        
        # Compute robustness
        robustness = self._compute_robustness(confidence, strongest)
        
        # Build summary
        summary = self._build_summary(conclusion, strongest, robustness)
        
        return CounterfactualReport(
            original_conclusion=conclusion,
            original_confidence=confidence,
            counterfactuals=counterfactuals,
            strongest_counter=strongest,
            robustness_score=robustness,
            summary=summary,
        )
    
    def explain_single(
        self,
        original: str,
        alternative: str,
        changes: List[Dict[str, str]],
        plausibility: float = 0.5,
    ) -> CounterfactualExplanation:
        """Create a single counterfactual explanation."""
        required_changes = [
            RequiredChange(
                factor=c.get("factor", "Unknown"),
                current_state=c.get("from", ""),
                required_state=c.get("to", ""),
                difficulty=c.get("difficulty", "moderate"),
            )
            for c in changes
        ]
        
        return CounterfactualExplanation(
            alternative_conclusion=alternative,
            plausibility_score=plausibility,
            plausibility_level=self._plausibility_level(plausibility),
            required_changes=required_changes,
            argument_strength=plausibility * 0.8,
            explanation=f"If {len(changes)} factor(s) changed, the conclusion could be: {alternative}",
        )
    
    def _from_adversarial(self, adversarial_result: Any) -> List[CounterfactualExplanation]:
        """Extract counterfactuals from adversarial result."""
        explanations = []
        
        # Check for counterfactuals attribute
        counterfactuals = getattr(adversarial_result, 'counterfactuals', [])
        
        for cf in counterfactuals:
            explanation = CounterfactualExplanation(
                alternative_conclusion=getattr(cf, 'alternative', getattr(cf, 'description', str(cf))),
                plausibility_score=getattr(cf, 'plausibility', getattr(cf, 'threat_score', 0.5)),
                plausibility_level=self._plausibility_level(
                    getattr(cf, 'plausibility', getattr(cf, 'threat_score', 0.5))
                ),
                argument_strength=getattr(cf, 'threat_score', 0.5),
                rejection_reason=getattr(cf, 'rejection_reason', 'Less supported by evidence'),
            )
            explanations.append(explanation)
        
        return explanations
    
    def _generate_basic(self, conclusion: str, confidence: float) -> List[CounterfactualExplanation]:
        """Generate basic counterfactuals when no adversarial available."""
        explanations = []
        
        # Opposite conclusion
        explanations.append(CounterfactualExplanation(
            alternative_conclusion=f"The opposite of '{conclusion[:50]}...' is true",
            plausibility_score=1.0 - confidence,
            plausibility_level=self._plausibility_level(1.0 - confidence),
            required_changes=[
                RequiredChange(
                    factor="Key evidence",
                    current_state="Supports conclusion",
                    required_state="Contradicts conclusion",
                    difficulty="hard",
                )
            ],
            argument_strength=(1.0 - confidence) * 0.7,
            rejection_reason="Evidence supports original conclusion",
        ))
        
        # Null hypothesis
        explanations.append(CounterfactualExplanation(
            alternative_conclusion="The question cannot be answered with available evidence",
            plausibility_score=0.3,
            plausibility_level=PlausibilityLevel.UNLIKELY,
            required_changes=[
                RequiredChange(
                    factor="Evidence quality",
                    current_state="Sufficient",
                    required_state="Insufficient",
                    difficulty="moderate",
                )
            ],
            argument_strength=0.2,
            rejection_reason="Evidence meets quality threshold",
        ))
        
        return explanations
    
    def _plausibility_level(self, score: float) -> PlausibilityLevel:
        """Convert score to plausibility level."""
        if score >= 0.8:
            return PlausibilityLevel.HIGHLY_PLAUSIBLE
        elif score >= 0.6:
            return PlausibilityLevel.LIKELY
        elif score >= 0.4:
            return PlausibilityLevel.PLAUSIBLE
        elif score >= 0.2:
            return PlausibilityLevel.UNLIKELY
        return PlausibilityLevel.IMPLAUSIBLE
    
    def _compute_robustness(
        self,
        confidence: float,
        strongest: Optional[CounterfactualExplanation]
    ) -> float:
        """Compute robustness score."""
        if not strongest:
            return confidence
        
        # Robustness is reduced by strong plausible alternatives
        threat = strongest.plausibility_score * strongest.argument_strength
        return max(0, confidence - threat * 0.5)
    
    def _build_summary(
        self,
        conclusion: str,
        strongest: Optional[CounterfactualExplanation],
        robustness: float
    ) -> str:
        """Build summary text."""
        parts = []
        
        if robustness > 0.7:
            parts.append("Conclusion is robust to alternatives.")
        elif robustness > 0.4:
            parts.append("Conclusion is moderately robust.")
        else:
            parts.append("Plausible alternatives exist.")
        
        if strongest:
            parts.append(f"Strongest counter: {strongest.plausibility_level.value} alternative.")
        
        return " ".join(parts)


def create_counterfactual_explainer() -> CounterfactualExplainer:
    """Factory function."""
    return CounterfactualExplainer()
