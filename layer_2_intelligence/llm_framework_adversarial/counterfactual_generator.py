"""
CounterfactualGenerator - What Would Make This False?
=====================================================

Produces alternative explanations, missing variables, plausible contradictions.
This is how you catch overconfidence.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum
import sys
from pathlib import Path

# Import exceptions for validation
_core_path = Path(__file__).parent.parent / "core"
if str(_core_path) not in sys.path:
    sys.path.insert(0, str(_core_path))
from exceptions import TypeMismatchError, InvalidParameterError


class CounterfactualType(Enum):
    """Types of counterfactuals."""
    ALTERNATIVE_EXPLANATION = "alternative_explanation"
    MISSING_VARIABLE = "missing_variable"
    CONTRADICTORY_SCENARIO = "contradictory_scenario"
    EDGE_CASE = "edge_case"
    TEMPORAL_SHIFT = "temporal_shift"
    CONTEXT_CHANGE = "context_change"


@dataclass
class Counterfactual:
    """A single counterfactual scenario."""
    cf_type: CounterfactualType
    description: str
    plausibility: float  # 0-1, how likely is this alternative
    impact: float  # 0-1, how much would this change the conclusion
    
    conditions: List[str] = field(default_factory=list)
    evidence_required: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.cf_type.value,
            "description": self.description,
            "plausibility": self.plausibility,
            "impact": self.impact,
            "conditions": self.conditions,
            "evidence_required": self.evidence_required,
        }
    
    @property
    def threat_score(self) -> float:
        """Combined threat from plausibility and impact."""
        return self.plausibility * self.impact


@dataclass
class CounterfactualResult:
    """Result of counterfactual generation."""
    counterfactuals: List[Counterfactual] = field(default_factory=list)
    max_threat: float = 0.0
    avg_plausibility: float = 0.0
    confidence_impact: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "count": len(self.counterfactuals),
            "max_threat": self.max_threat,
            "avg_plausibility": self.avg_plausibility,
            "confidence_impact": self.confidence_impact,
            "counterfactuals": [c.to_dict() for c in self.counterfactuals],
        }


class CounterfactualGenerator:
    """Generates counterfactual scenarios to challenge conclusions."""
    
    def __init__(self, depth: int = 3):
        self.depth = depth  # How many counterfactuals to generate
        self.templates = self._load_templates()
    
    def _load_templates(self) -> Dict[str, List[str]]:
        """Load counterfactual question templates."""
        return {
            "alternative": [
                "What if the observed pattern is coincidental?",
                "What alternative explanation fits the same evidence?",
                "What if the causal direction is reversed?",
            ],
            "missing": [
                "What information is assumed but not verified?",
                "What variables were not considered?",
                "What data sources were not consulted?",
            ],
            "contradictory": [
                "What scenario would make this conclusion false?",
                "What evidence would disprove this?",
                "Under what conditions would the opposite be true?",
            ],
            "temporal": [
                "Would this still be true in 6 months?",
                "Was this true 6 months ago?",
                "What time-sensitive factors might change this?",
            ],
        }
    
    def generate(
        self,
        output: Any,
        context: Any = None,
        focus_areas: Optional[List[str]] = None
    ) -> CounterfactualResult:
        """
        Generate counterfactuals for an output.
        
        HARDENING (Phase 2):
        - Validates output is not None (ADV-003)
        - Validates output has content to analyze (ADV-003)
        """
        # ADV-003: Validate output is not None
        if output is None:
            raise InvalidParameterError(
                message="Output cannot be None for counterfactual generation",
                error_code="NULL_OUTPUT",
                module="adversarial",
                context={"output": None}
            )
        
        # ADV-003: Extract and validate output text
        output_text = self._extract_text(output)
        
        # ADV-003: Validate extracted text is not empty
        if not output_text or not str(output_text).strip():
            raise InvalidParameterError(
                message="Output must contain non-empty content for counterfactual generation",
                error_code="EMPTY_OUTPUT",
                module="adversarial",
                context={"output_type": type(output).__name__}
            )
        
        counterfactuals = []
        
        # Generate alternative explanations
        counterfactuals.extend(self._generate_alternatives(output_text, context))
        
        # Generate missing variable scenarios
        counterfactuals.extend(self._generate_missing_variables(output_text, context))
        
        # Generate contradictory scenarios
        counterfactuals.extend(self._generate_contradictions(output_text, context))
        
        # Limit to depth
        counterfactuals = sorted(counterfactuals, key=lambda c: -c.threat_score)[:self.depth]
        
        # Compute aggregates
        result = CounterfactualResult(counterfactuals=counterfactuals)
        if counterfactuals:
            result.max_threat = max(c.threat_score for c in counterfactuals)
            result.avg_plausibility = sum(c.plausibility for c in counterfactuals) / len(counterfactuals)
            result.confidence_impact = -result.max_threat * 0.3  # Negative impact on confidence
        
        return result
    
    def _extract_text(self, output: Any) -> str:
        """Extract text from output."""
        if isinstance(output, str):
            return output
        if hasattr(output, 'output'):
            return str(output.output)
        return str(output)
    
    def _generate_alternatives(self, text: str, context: Any) -> List[Counterfactual]:
        """Generate alternative explanation counterfactuals."""
        cfs = []
        
        # Check for causal claims
        if any(word in text.lower() for word in ['because', 'caused', 'led to', 'resulted']):
            cfs.append(Counterfactual(
                cf_type=CounterfactualType.ALTERNATIVE_EXPLANATION,
                description="The causal relationship may be correlation, not causation",
                plausibility=0.4,
                impact=0.7,
                conditions=["Confounding variables exist", "Sample size is limited"],
                evidence_required=["Controlled study", "Multiple data sources"],
            ))
        
        # Check for certainty language
        if any(word in text.lower() for word in ['definitely', 'certainly', 'always', 'never']):
            cfs.append(Counterfactual(
                cf_type=CounterfactualType.ALTERNATIVE_EXPLANATION,
                description="Absolute certainty is rarely justified",
                plausibility=0.5,
                impact=0.5,
                conditions=["Edge cases exist"],
                evidence_required=["Exhaustive testing"],
            ))
        
        return cfs
    
    def _generate_missing_variables(self, text: str, context: Any) -> List[Counterfactual]:
        """Generate missing variable counterfactuals."""
        cfs = []
        
        # Generic missing variable
        cfs.append(Counterfactual(
            cf_type=CounterfactualType.MISSING_VARIABLE,
            description="Unknown unknowns may affect this conclusion",
            plausibility=0.3,
            impact=0.5,
            conditions=["Domain is complex", "Information is incomplete"],
            evidence_required=["Domain expert review", "Additional data sources"],
        ))
        
        return cfs
    
    def _generate_contradictions(self, text: str, context: Any) -> List[Counterfactual]:
        """Generate contradictory scenario counterfactuals."""
        cfs = []
        
        # Time-based contradiction
        cfs.append(Counterfactual(
            cf_type=CounterfactualType.TEMPORAL_SHIFT,
            description="This conclusion may not hold over time",
            plausibility=0.4,
            impact=0.6,
            conditions=["Domain is volatile", "Time-sensitive factors present"],
            evidence_required=["Historical analysis", "Trend data"],
        ))
        
        # Context-based contradiction
        cfs.append(Counterfactual(
            cf_type=CounterfactualType.CONTEXT_CHANGE,
            description="Different context may yield different conclusion",
            plausibility=0.35,
            impact=0.55,
            conditions=["Context is specific", "Generalization is risky"],
            evidence_required=["Cross-context validation"],
        ))
        
        return cfs
    
    def generate_targeted(
        self,
        output: Any,
        cf_type: CounterfactualType,
        num: int = 3
    ) -> List[Counterfactual]:
        """Generate specific type of counterfactuals."""
        result = self.generate(output)
        return [c for c in result.counterfactuals if c.cf_type == cf_type][:num]


def create_generator(depth: int = 3) -> CounterfactualGenerator:
    """Factory function."""
    return CounterfactualGenerator(depth=depth)
