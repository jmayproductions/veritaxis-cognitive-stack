"""
Abstention Engine - System Can Say "No"
========================================

Abstention is a success state, not failure.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Callable
from enum import Enum

from .envelope import ConfidenceEnvelope
from .calibration import get_calibrator


class AbstentionReason(Enum):
    """Reasons for abstention."""
    LOW_OVERALL = "low_overall_confidence"
    HIGH_ADVERSARIAL = "high_adversarial_risk"
    LOW_EPISTEMIC = "low_epistemic_certainty"
    CONFLICTING_MODELS = "conflicting_model_outputs"
    STALE_DATA = "stale_data"
    EXPLICIT_FLAG = "explicitly_flagged"
    POLICY_BLOCK = "policy_block"


@dataclass
class AbstentionResult:
    """Result of abstention check."""
    should_abstain: bool
    reasons: List[AbstentionReason] = field(default_factory=list)
    confidence: float = 0.0
    explanation: str = ""
    recommendation: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "should_abstain": self.should_abstain,
            "reasons": [r.value for r in self.reasons],
            "confidence": self.confidence,
            "explanation": self.explanation,
            "recommendation": self.recommendation,
        }
    
    def is_self_consistent(self) -> bool:
        """CONF-008: Check self-consistency of abstention result.
        
        If abstaining (should_abstain=True), confidence must be 0.0.
        If not abstaining, confidence should be > 0.0.
        """
        if self.should_abstain:
            return self.confidence == 0.0
        else:
            return self.confidence > 0.0


class AbstentionEngine:
    """Determines when system should abstain from answering."""
    
    def __init__(self, mode: str = "conservative"):
        self.calibrator = get_calibrator(mode)
        self.custom_rules: List[Callable] = []
    
    def set_mode(self, mode: str) -> None:
        """Set mode."""
        self.calibrator.set_mode(mode)
    
    def add_rule(self, rule: Callable) -> None:
        """Add custom abstention rule: (envelope, context) -> Optional[AbstentionReason]."""
        self.custom_rules.append(rule)
    
    def should_abstain(self, envelope: ConfidenceEnvelope, context: Any = None) -> bool:
        """Check if abstention is recommended."""
        result = self.evaluate(envelope, context)
        return result.should_abstain
    
    def evaluate(self, envelope: ConfidenceEnvelope, context: Any = None) -> AbstentionResult:
        """Full abstention evaluation."""
        reasons = []
        overall = envelope.overall
        
        # Check explicit flag
        if envelope.abstention_recommended:
            reasons.append(AbstentionReason.EXPLICIT_FLAG)
        
        # Check overall threshold
        if self.calibrator.requires_abstention(overall):
            reasons.append(AbstentionReason.LOW_OVERALL)
        
        # Check adversarial risk
        if envelope.adversarial_risk > self.calibrator.profile.max_adversarial_risk:
            reasons.append(AbstentionReason.HIGH_ADVERSARIAL)
        
        # Check epistemic
        if envelope.epistemic_uncertainty < self.calibrator.profile.min_epistemic:
            reasons.append(AbstentionReason.LOW_EPISTEMIC)
        
        # Check model agreement (low = conflict)
        if envelope.model_agreement < 0.4:
            reasons.append(AbstentionReason.CONFLICTING_MODELS)
        
        # Check temporal
        if envelope.temporal_relevance < 0.3:
            reasons.append(AbstentionReason.STALE_DATA)
        
        # Apply custom rules
        for rule in self.custom_rules:
            try:
                result = rule(envelope, context)
                if result is not None:
                    reasons.append(result)
            except Exception:
                pass
        
        # Build result
        should_abstain = len(reasons) > 0
        
        # CONF-008: Self-consistency check - if abstaining, output must not contain confidence
        # If we're abstaining, we should return None for confidence-producing values
        confidence_output = overall if not should_abstain else 0.0
        
        if should_abstain:
            explanation = self._build_explanation(reasons, envelope)
            recommendation = self._build_recommendation(reasons)
        else:
            explanation = "No abstention required"
            recommendation = ""
        
        return AbstentionResult(
            should_abstain=should_abstain,
            reasons=reasons,
            confidence=confidence_output,
            explanation=explanation,
            recommendation=recommendation,
        )
    
    def _build_explanation(self, reasons: List[AbstentionReason], envelope: ConfidenceEnvelope) -> str:
        """Build human-readable explanation."""
        parts = []
        
        for reason in reasons:
            if reason == AbstentionReason.LOW_OVERALL:
                parts.append(f"Overall confidence ({envelope.overall:.2f}) is too low")
            elif reason == AbstentionReason.HIGH_ADVERSARIAL:
                parts.append(f"Adversarial risk ({envelope.adversarial_risk:.2f}) is too high")
            elif reason == AbstentionReason.LOW_EPISTEMIC:
                parts.append(f"Epistemic certainty ({envelope.epistemic_uncertainty:.2f}) is insufficient")
            elif reason == AbstentionReason.CONFLICTING_MODELS:
                parts.append(f"Multiple models disagree (agreement: {envelope.model_agreement:.2f})")
            elif reason == AbstentionReason.STALE_DATA:
                parts.append(f"Data may be stale (temporal: {envelope.temporal_relevance:.2f})")
            elif reason == AbstentionReason.EXPLICIT_FLAG:
                parts.append("Abstention was explicitly recommended")
            else:
                parts.append(reason.value)
        
        return "; ".join(parts)
    
    def _build_recommendation(self, reasons: List[AbstentionReason]) -> str:
        """Build recommendation for next steps."""
        if AbstentionReason.HIGH_ADVERSARIAL in reasons:
            return "Consider adversarial analysis before proceeding"
        if AbstentionReason.CONFLICTING_MODELS in reasons:
            return "Request additional reasoning paths or human review"
        if AbstentionReason.STALE_DATA in reasons:
            return "Refresh data sources before answering"
        if AbstentionReason.LOW_EPISTEMIC in reasons:
            return "Gather more information before attempting answer"
        return "Consider escalating to human review"


def create_abstention_engine(mode: str = "conservative") -> AbstentionEngine:
    """Factory function."""
    return AbstentionEngine(mode=mode)


def check_abstention(envelope: ConfidenceEnvelope, mode: str = "conservative") -> AbstentionResult:
    """Convenience function to check abstention."""
    return create_abstention_engine(mode).evaluate(envelope)
