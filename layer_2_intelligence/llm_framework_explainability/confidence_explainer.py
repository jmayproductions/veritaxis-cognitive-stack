"""
ConfidenceExplainer - Why the Number Is What It Is
===================================================

Answers "Why only 0.67?" without defensiveness.
Shows strongest/weakest contributors, dominant uncertainty type,
and whether confidence is rising or decaying.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List, Tuple
from enum import Enum


class UncertaintyType(Enum):
    """Types of uncertainty."""
    EPISTEMIC = "epistemic"        # Lack of knowledge
    ALEATORIC = "aleatoric"        # Inherent randomness
    MODEL = "model"                # Model limitations
    DATA = "data"                  # Data quality/coverage
    TEMPORAL = "temporal"          # Time-based decay
    ADVERSARIAL = "adversarial"    # Susceptibility to attack


class TrendDirection(Enum):
    """Confidence trend."""
    RISING = "rising"
    STABLE = "stable"
    DECAYING = "decaying"
    VOLATILE = "volatile"


@dataclass
class ComponentExplanation:
    """Explanation for a confidence component."""
    name: str
    value: float
    contribution: str  # "strengthens", "weakens", "neutral"
    explanation: str
    improvement_hint: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "component": self.name,
            "value": round(self.value, 2),
            "contribution": self.contribution,
            "explanation": self.explanation,
        }


@dataclass
class ConfidenceExplanation:
    """Complete explanation of confidence."""
    overall_confidence: float
    confidence_label: str  # "high", "moderate", "low", "insufficient"
    
    # Contributors
    strongest_contributor: ComponentExplanation = None
    weakest_contributor: ComponentExplanation = None
    all_components: List[ComponentExplanation] = field(default_factory=list)
    
    # Uncertainty
    dominant_uncertainty: UncertaintyType = UncertaintyType.EPISTEMIC
    uncertainty_explanation: str = ""
    
    # Trend
    trend: TrendDirection = TrendDirection.STABLE
    trend_explanation: str = ""
    
    # Human-readable summary
    summary: str = ""
    
    # What would improve it
    improvement_suggestions: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "overall": round(self.overall_confidence, 2),
            "label": self.confidence_label,
            "strongest": self.strongest_contributor.to_dict() if self.strongest_contributor else None,
            "weakest": self.weakest_contributor.to_dict() if self.weakest_contributor else None,
            "uncertainty_type": self.dominant_uncertainty.value,
            "trend": self.trend.value,
            "summary": self.summary,
        }
    
    def to_narrative(self) -> str:
        """Generate narrative explanation."""
        lines = []
        
        lines.append(f"Overall confidence is {self.confidence_label} ({self.overall_confidence:.0%}).")
        
        if self.strongest_contributor:
            lines.append(f"The strongest contributor is {self.strongest_contributor.name} "
                        f"({self.strongest_contributor.value:.0%}): {self.strongest_contributor.explanation}")
        
        if self.weakest_contributor:
            lines.append(f"The weakest contributor is {self.weakest_contributor.name} "
                        f"({self.weakest_contributor.value:.0%}): {self.weakest_contributor.explanation}")
        
        lines.append(f"The dominant source of uncertainty is {self.dominant_uncertainty.value}: "
                    f"{self.uncertainty_explanation}")
        
        if self.trend != TrendDirection.STABLE:
            lines.append(f"Confidence is {self.trend.value}: {self.trend_explanation}")
        
        return " ".join(lines)


class ConfidenceExplainer:
    """
    Explains confidence values in human-understandable terms.
    
    Answers questions like:
    - "Why only 0.67?"
    - "What's the main uncertainty?"
    - "Is this getting more or less certain?"
    """
    
    def __init__(self):
        self.component_explanations = self._load_component_explanations()
    
    def explain(self, envelope: Any) -> ConfidenceExplanation:
        """Explain a confidence envelope.
        
        HARDENING (Phase 2):
        - Handles extreme confidence values specially (EXP-003)
        """
        # Extract components
        components = self._extract_components(envelope)
        
        # Get overall
        overall = getattr(envelope, 'overall', 0.0)
        if isinstance(envelope, (int, float)):
            overall = float(envelope)
        
        # EXP-003: Clamp confidence to valid range [0, 1]
        if overall < 0.0:
            overall = 0.0
        elif overall > 1.0:
            overall = 1.0
        
        # Build component explanations
        explained = []
        for name, value in components.items():
            # EXP-003: Clamp component values to [0, 1]
            value = max(0.0, min(1.0, value))
            explained.append(self._explain_component(name, value, overall))
        
        # Sort by value
        explained.sort(key=lambda x: x.value, reverse=True)
        
        strongest = explained[0] if explained else None
        weakest = explained[-1] if explained else None
        
        # Determine dominant uncertainty
        uncertainty, uncertainty_exp = self._determine_uncertainty(components, weakest)
        
        # Determine trend
        trend, trend_exp = self._determine_trend(envelope)
        
        # Build summary
        summary = self._build_summary(overall, strongest, weakest, uncertainty)
        
        # EXP-003: Add special note for extreme values
        if overall >= 0.95:
            summary = f"[EXTREME CONFIDENCE] {summary}"
        elif overall <= 0.05:
            summary = f"[EXTREME UNCERTAINTY] {summary}"
        
        # Improvement suggestions
        suggestions = self._generate_suggestions(weakest, uncertainty)
        
        return ConfidenceExplanation(
            overall_confidence=overall,
            confidence_label=self._confidence_label(overall),
            strongest_contributor=strongest,
            weakest_contributor=weakest,
            all_components=explained,
            dominant_uncertainty=uncertainty,
            uncertainty_explanation=uncertainty_exp,
            trend=trend,
            trend_explanation=trend_exp,
            summary=summary,
            improvement_suggestions=suggestions,
        )
    
    def explain_delta(self, before: float, after: float, reason: str = "") -> str:
        """Explain a confidence change."""
        delta = after - before
        
        if abs(delta) < 0.01:
            return "Confidence unchanged."
        
        direction = "increased" if delta > 0 else "decreased"
        magnitude = abs(delta)
        
        if magnitude > 0.2:
            strength = "significantly"
        elif magnitude > 0.1:
            strength = "moderately"
        else:
            strength = "slightly"
        
        base = f"Confidence {strength} {direction} from {before:.0%} to {after:.0%}."
        
        if reason:
            return f"{base} Reason: {reason}"
        return base
    
    def _extract_components(self, envelope: Any) -> Dict[str, float]:
        """Extract confidence components from envelope."""
        if isinstance(envelope, (int, float)):
            return {"overall": float(envelope)}
        
        components = {}
        for attr in ['source_quality', 'reasoning_strength', 'domain_expertise',
                     'temporal_validity', 'consensus', 'adversarial_robustness']:
            if hasattr(envelope, attr):
                components[attr] = getattr(envelope, attr)
        
        return components
    
    def _explain_component(self, name: str, value: float, overall: float) -> ComponentExplanation:
        """Create explanation for a component."""
        # Determine contribution
        if value > overall + 0.1:
            contribution = "strengthens"
        elif value < overall - 0.1:
            contribution = "weakens"
        else:
            contribution = "neutral"
        
        # Get explanation template
        explanation = self.component_explanations.get(name, {})
        
        # Build explanation text
        if value >= 0.8:
            exp_text = explanation.get("high", f"{name} is strong")
        elif value >= 0.5:
            exp_text = explanation.get("moderate", f"{name} is moderate")
        else:
            exp_text = explanation.get("low", f"{name} is weak")
        
        # Improvement hint
        hint = explanation.get("improve", "")
        
        return ComponentExplanation(
            name=self._friendly_name(name),
            value=value,
            contribution=contribution,
            explanation=exp_text,
            improvement_hint=hint,
        )
    
    def _determine_uncertainty(
        self,
        components: Dict[str, float],
        weakest: Optional[ComponentExplanation]
    ) -> Tuple[UncertaintyType, str]:
        """Determine dominant uncertainty type."""
        if not weakest:
            return UncertaintyType.EPISTEMIC, "General knowledge limitations"
        
        name = weakest.name.lower()
        
        if "source" in name:
            return UncertaintyType.DATA, "Source quality or coverage is limited"
        elif "temporal" in name:
            return UncertaintyType.TEMPORAL, "Information may be outdated"
        elif "adversarial" in name:
            return UncertaintyType.ADVERSARIAL, "Assessment may be vulnerable to challenge"
        elif "domain" in name:
            return UncertaintyType.MODEL, "Domain expertise is limited"
        elif "reasoning" in name:
            return UncertaintyType.EPISTEMIC, "Reasoning chain has gaps"
        elif "consensus" in name:
            return UncertaintyType.EPISTEMIC, "Multiple sources disagree"
        
        return UncertaintyType.EPISTEMIC, "Knowledge limitations"
    
    def _determine_trend(self, envelope: Any) -> Tuple[TrendDirection, str]:
        """Determine confidence trend."""
        # Check for trend data
        if hasattr(envelope, 'trend'):
            trend_val = envelope.trend
            if trend_val > 0.05:
                return TrendDirection.RISING, "Recent information strengthens assessment"
            elif trend_val < -0.05:
                return TrendDirection.DECAYING, "Information may be aging"
        
        # Check temporal validity
        if hasattr(envelope, 'temporal_validity'):
            if envelope.temporal_validity < 0.5:
                return TrendDirection.DECAYING, "Time-sensitive information is aging"
        
        return TrendDirection.STABLE, "Assessment is stable"
    
    def _build_summary(
        self,
        overall: float,
        strongest: Optional[ComponentExplanation],
        weakest: Optional[ComponentExplanation],
        uncertainty: UncertaintyType
    ) -> str:
        """Build human-readable summary."""
        label = self._confidence_label(overall)
        
        parts = [f"Confidence is {label} ({overall:.0%})."]
        
        if strongest and weakest and strongest.name != weakest.name:
            parts.append(f"Strongest: {strongest.name}. Weakest: {weakest.name}.")
        
        parts.append(f"Main uncertainty: {uncertainty.value}.")
        
        return " ".join(parts)
    
    def _generate_suggestions(
        self,
        weakest: Optional[ComponentExplanation],
        uncertainty: UncertaintyType
    ) -> List[str]:
        """Generate improvement suggestions."""
        suggestions = []
        
        if weakest and weakest.improvement_hint:
            suggestions.append(weakest.improvement_hint)
        
        uncertainty_suggestions = {
            UncertaintyType.DATA: "Seek additional authoritative sources",
            UncertaintyType.TEMPORAL: "Verify information is still current",
            UncertaintyType.ADVERSARIAL: "Run additional adversarial tests",
            UncertaintyType.MODEL: "Consider domain expert review",
            UncertaintyType.EPISTEMIC: "Gather more evidence",
        }
        
        if uncertainty in uncertainty_suggestions:
            suggestions.append(uncertainty_suggestions[uncertainty])
        
        return suggestions[:3]
    
    def _confidence_label(self, value: float) -> str:
        if value >= 0.85:
            return "high"
        elif value >= 0.65:
            return "moderate"
        elif value >= 0.4:
            return "low"
        return "insufficient"
    
    def _friendly_name(self, name: str) -> str:
        """Convert technical name to friendly name."""
        mapping = {
            "source_quality": "Source Quality",
            "reasoning_strength": "Reasoning Strength",
            "domain_expertise": "Domain Expertise",
            "temporal_validity": "Temporal Validity",
            "consensus": "Source Consensus",
            "adversarial_robustness": "Adversarial Robustness",
        }
        return mapping.get(name, name.replace("_", " ").title())
    
    def _load_component_explanations(self) -> Dict[str, Dict[str, str]]:
        """Load explanation templates."""
        return {
            "source_quality": {
                "high": "Sources are authoritative and reliable",
                "moderate": "Sources are generally trustworthy",
                "low": "Source quality or coverage is limited",
                "improve": "Seek additional authoritative sources",
            },
            "reasoning_strength": {
                "high": "Reasoning chain is robust and well-supported",
                "moderate": "Reasoning is sound but has some gaps",
                "low": "Reasoning has significant gaps or assumptions",
                "improve": "Strengthen logical connections in reasoning",
            },
            "domain_expertise": {
                "high": "Strong domain knowledge applied",
                "moderate": "Adequate domain knowledge available",
                "low": "Limited domain expertise available",
                "improve": "Consult domain expert",
            },
            "temporal_validity": {
                "high": "Information is current and relevant",
                "moderate": "Information is reasonably current",
                "low": "Information may be outdated",
                "improve": "Verify with recent sources",
            },
            "consensus": {
                "high": "Multiple sources agree",
                "moderate": "Some source agreement",
                "low": "Sources disagree significantly",
                "improve": "Reconcile conflicting sources",
            },
            "adversarial_robustness": {
                "high": "Assessment withstands challenge well",
                "moderate": "Assessment has some vulnerabilities",
                "low": "Assessment is vulnerable to challenge",
                "improve": "Address identified vulnerabilities",
            },
        }


def create_explainer() -> ConfidenceExplainer:
    """Factory function."""
    return ConfidenceExplainer()
