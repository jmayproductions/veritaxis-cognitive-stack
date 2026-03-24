"""
AssumptionBreaker - Which Assumptions Carried This Answer?
==========================================================

Plugs directly into Assumption → System Translator.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum


class AssumptionType(Enum):
    """Types of assumptions."""
    IMPLICIT = "implicit"          # Unstated but relied upon
    EXPLICIT = "explicit"          # Stated in reasoning
    CONTEXTUAL = "contextual"      # From context, not evidence
    TEMPORAL = "temporal"          # About time/relevance
    CAUSAL = "causal"              # About cause-effect
    DOMAIN = "domain"              # Domain knowledge assumed


class ImpactLevel(Enum):
    """Impact of breaking an assumption."""
    MINIMAL = "minimal"
    MODERATE = "moderate"
    SIGNIFICANT = "significant"
    CRITICAL = "critical"


@dataclass
class Assumption:
    """A detected assumption."""
    assumption_id: str
    assumption_type: AssumptionType
    description: str
    
    # Source tracking
    source_text: str = ""
    confidence_in_assumption: float = 0.5
    
    # Impact analysis
    impact_if_false: ImpactLevel = ImpactLevel.MODERATE
    impact_score: float = 0.5  # 0-1
    
    # What would break it
    breaking_conditions: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.assumption_id,
            "type": self.assumption_type.value,
            "description": self.description,
            "confidence": self.confidence_in_assumption,
            "impact": self.impact_if_false.value,
            "impact_score": self.impact_score,
            "breaking_conditions": self.breaking_conditions,
        }


@dataclass
class NegationResult:
    """Result of negating an assumption."""
    assumption: Assumption
    negated: bool = True
    impact_score: float = 0.0
    conclusion_still_holds: bool = False
    explanation: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "assumption_id": self.assumption.assumption_id,
            "impact_score": self.impact_score,
            "conclusion_holds": self.conclusion_still_holds,
            "explanation": self.explanation,
        }


@dataclass
class BreakingResult:
    """Result of assumption breaking analysis."""
    assumptions: List[Assumption] = field(default_factory=list)
    negations: List[NegationResult] = field(default_factory=list)
    critical_assumptions: int = 0
    total_impact: float = 0.0
    confidence_impact: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "assumptions_found": len(self.assumptions),
            "critical_assumptions": self.critical_assumptions,
            "total_impact": self.total_impact,
            "confidence_impact": self.confidence_impact,
            "assumptions": [a.to_dict() for a in self.assumptions],
            "negations": [n.to_dict() for n in self.negations],
        }


class AssumptionBreaker:
    """Extracts and tests assumptions in reasoning."""
    
    def __init__(self):
        self.patterns = self._load_patterns()
        self._assumption_counter = 0
    
    def _load_patterns(self) -> Dict[str, List[str]]:
        """Load assumption detection patterns."""
        return {
            "implicit_markers": [
                "obviously", "clearly", "of course", "naturally",
                "everyone knows", "it goes without saying",
            ],
            "causal_markers": [
                "because", "therefore", "thus", "hence", "so",
                "leads to", "causes", "results in",
            ],
            "temporal_markers": [
                "still", "currently", "now", "today", "recently",
                "always has", "will continue",
            ],
            "domain_markers": [
                "typically", "usually", "generally", "normally",
                "in this field", "experts agree",
            ],
        }
    
    def extract(self, output: Any, context: Any = None) -> List[Assumption]:
        """Extract assumptions from output."""
        text = self._extract_text(output)
        assumptions = []
        
        # Check for implicit assumptions
        assumptions.extend(self._find_implicit(text))
        
        # Check for causal assumptions
        assumptions.extend(self._find_causal(text))
        
        # Check for temporal assumptions
        assumptions.extend(self._find_temporal(text))
        
        # Check for domain assumptions
        assumptions.extend(self._find_domain(text))
        
        return assumptions
    
    def negate(self, assumption: Assumption) -> NegationResult:
        """Negate an assumption and assess impact."""
        # Higher confidence in assumption = higher impact when negated
        impact = assumption.confidence_in_assumption * assumption.impact_score
        
        # Determine if conclusion could survive
        survives = impact < 0.5
        
        explanation = (
            f"If '{assumption.description}' is false, "
            f"the impact score is {impact:.2f}. "
            f"The conclusion {'may still hold' if survives else 'is significantly weakened'}."
        )
        
        return NegationResult(
            assumption=assumption,
            impact_score=impact,
            conclusion_still_holds=survives,
            explanation=explanation,
        )
    
    def analyze(self, output: Any, context: Any = None) -> BreakingResult:
        """Full assumption breaking analysis."""
        assumptions = self.extract(output, context)
        
        # Handle null/empty assumptions gracefully (ADV-005)
        if not assumptions:
            return BreakingResult(
                assumptions=[],
                negations=[],
                critical_assumptions=0,
                total_impact=0.0,
                confidence_impact=0.0,
            )
        
        negations = [self.negate(a) for a in assumptions]
        
        critical = sum(1 for a in assumptions if a.impact_if_false == ImpactLevel.CRITICAL)
        total_impact = sum(n.impact_score for n in negations)
        
        # Confidence impact based on critical assumptions
        confidence_impact = -0.05 * critical - 0.02 * len(assumptions)
        
        return BreakingResult(
            assumptions=assumptions,
            negations=negations,
            critical_assumptions=critical,
            total_impact=total_impact,
            confidence_impact=max(-0.3, confidence_impact),
        )
    
    def _extract_text(self, output: Any) -> str:
        if isinstance(output, str):
            return output
        if hasattr(output, 'output'):
            return str(output.output)
        return str(output)
    
    def _next_id(self) -> str:
        self._assumption_counter += 1
        return f"ASM_{self._assumption_counter:04d}"
    
    def _find_implicit(self, text: str) -> List[Assumption]:
        assumptions = []
        for marker in self.patterns["implicit_markers"]:
            if marker in text.lower():
                assumptions.append(Assumption(
                    assumption_id=self._next_id(),
                    assumption_type=AssumptionType.IMPLICIT,
                    description=f"Implicit assumption near '{marker}'",
                    source_text=marker,
                    confidence_in_assumption=0.6,
                    impact_if_false=ImpactLevel.MODERATE,
                    impact_score=0.5,
                    breaking_conditions=["Evidence to the contrary exists"],
                ))
        return assumptions
    
    def _find_causal(self, text: str) -> List[Assumption]:
        assumptions = []
        for marker in self.patterns["causal_markers"]:
            if marker in text.lower():
                assumptions.append(Assumption(
                    assumption_id=self._next_id(),
                    assumption_type=AssumptionType.CAUSAL,
                    description=f"Causal relationship assumed",
                    source_text=marker,
                    confidence_in_assumption=0.5,
                    impact_if_false=ImpactLevel.SIGNIFICANT,
                    impact_score=0.7,
                    breaking_conditions=["Correlation not causation", "Confounding variables"],
                ))
                break  # One causal assumption per analysis
        return assumptions
    
    def _find_temporal(self, text: str) -> List[Assumption]:
        assumptions = []
        for marker in self.patterns["temporal_markers"]:
            if marker in text.lower():
                assumptions.append(Assumption(
                    assumption_id=self._next_id(),
                    assumption_type=AssumptionType.TEMPORAL,
                    description=f"Temporal validity assumed",
                    source_text=marker,
                    confidence_in_assumption=0.7,
                    impact_if_false=ImpactLevel.MODERATE,
                    impact_score=0.4,
                    breaking_conditions=["Situation has changed", "Data is outdated"],
                ))
                break
        return assumptions
    
    def _find_domain(self, text: str) -> List[Assumption]:
        assumptions = []
        for marker in self.patterns["domain_markers"]:
            if marker in text.lower():
                assumptions.append(Assumption(
                    assumption_id=self._next_id(),
                    assumption_type=AssumptionType.DOMAIN,
                    description=f"Domain knowledge assumed",
                    source_text=marker,
                    confidence_in_assumption=0.6,
                    impact_if_false=ImpactLevel.MODERATE,
                    impact_score=0.5,
                    breaking_conditions=["Domain expertise is wrong", "Exception to rule"],
                ))
                break
        return assumptions


def create_breaker() -> AssumptionBreaker:
    """Factory function."""
    return AssumptionBreaker()
