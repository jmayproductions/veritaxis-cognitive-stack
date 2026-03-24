"""
Abstention Policy
=================

Determines when the system should abstain from providing output.

Philosophy: Abstention is a success state, not a failure. Knowing when
not to answer is as important as knowing how to answer.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Callable
from enum import Enum

from .envelope import ConfidenceEnvelope
from .calibration import ConfidenceCalibrator


class AbstentionReason(Enum):
    """Reasons for abstention."""
    LOW_OVERALL = "low_overall_confidence"
    HIGH_ADVERSARIAL = "high_adversarial_risk"
    LOW_EPISTEMIC = "low_epistemic_certainty"
    CONFLICTING_MODELS = "conflicting_model_outputs"
    STALE_DATA = "stale_data"
    EXPLICIT_FLAG = "explicitly_flagged"
    POLICY_BLOCK = "policy_block"
    CUSTOM_RULE = "custom_rule"


@dataclass
class AbstentionDecision:
    """Result of abstention evaluation."""
    should_abstain: bool
    reasons: List[AbstentionReason] = field(default_factory=list)
    confidence: float = 0.0
    explanation: str = ""
    recommendation: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "should_abstain": self.should_abstain,
            "reasons": [r.value for r in self.reasons],
            "confidence": self.confidence,
            "explanation": self.explanation,
            "recommendation": self.recommendation,
        }
    
    def is_self_consistent(self) -> bool:
        """Check self-consistency of abstention decision.
        
        If abstaining, confidence must be 0.0.
        If not abstaining, confidence should be > 0.0.
        """
        if self.should_abstain:
            return self.confidence == 0.0
        return self.confidence > 0.0


class AbstentionPolicy:
    """Determines when system should abstain from answering.
    
    Example:
        ```python
        policy = AbstentionPolicy(mode="conservative")
        
        decision = policy.evaluate(confidence_envelope)
        
        if decision.should_abstain:
            print(f"Abstaining: {decision.explanation}")
            print(f"Recommendation: {decision.recommendation}")
        else:
            # Proceed with output
            pass
        ```
    """
    
    def __init__(self, mode: str = "conservative"):
        """Initialize abstention policy.
        
        Args:
            mode: Calibration mode (conservative, investigative, legal, etc.)
        """
        self.calibrator = ConfidenceCalibrator(mode)
        self.custom_rules: List[Callable[[ConfidenceEnvelope, Any], Optional[AbstentionReason]]] = []
    
    def set_mode(self, mode: str) -> None:
        """Change calibration mode.
        
        Args:
            mode: New mode to set
        """
        self.calibrator.set_mode(mode)
    
    def add_rule(self, rule: Callable[[ConfidenceEnvelope, Any], Optional[AbstentionReason]]) -> None:
        """Add custom abstention rule.
        
        Rule should return AbstentionReason if abstention required, else None.
        
        Args:
            rule: Callable accepting (envelope, context) and returning Optional[AbstentionReason]
        """
        self.custom_rules.append(rule)
    
    def should_abstain(self, envelope: ConfidenceEnvelope, context: Any = None) -> bool:
        """Quick check if abstention is required.
        
        Args:
            envelope: Confidence envelope to evaluate
            context: Optional context for custom rules
        
        Returns:
            True if system should abstain
        """
        decision = self.evaluate(envelope, context)
        return decision.should_abstain
    
    def evaluate(
        self, 
        envelope: ConfidenceEnvelope, 
        context: Any = None
    ) -> AbstentionDecision:
        """Full abstention evaluation with reasons.
        
        Args:
            envelope: Confidence envelope to evaluate
            context: Optional context for custom rules
        
        Returns:
            AbstentionDecision with detailed information
        """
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
        
        # Check epistemic uncertainty
        if envelope.epistemic_uncertainty < self.calibrator.profile.min_epistemic:
            reasons.append(AbstentionReason.LOW_EPISTEMIC)
        
        # Check model agreement (low = conflict)
        if envelope.model_agreement < 0.4:
            reasons.append(AbstentionReason.CONFLICTING_MODELS)
        
        # Check temporal relevance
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
        
        # Build decision
        should_abstain = len(reasons) > 0
        
        # Self-consistency: if abstaining, confidence output is 0
        confidence_output = 0.0 if should_abstain else overall
        
        if should_abstain:
            explanation = self._build_explanation(reasons, envelope)
            recommendation = self._build_recommendation(reasons)
        else:
            explanation = "No abstention required"
            recommendation = ""
        
        return AbstentionDecision(
            should_abstain=should_abstain,
            reasons=reasons,
            confidence=confidence_output,
            explanation=explanation,
            recommendation=recommendation,
        )
    
    def _build_explanation(
        self, 
        reasons: List[AbstentionReason], 
        envelope: ConfidenceEnvelope
    ) -> str:
        """Build human-readable explanation."""
        parts = []
        
        for reason in reasons:
            if reason == AbstentionReason.LOW_OVERALL:
                parts.append(f"Overall confidence ({envelope.overall:.2f}) below threshold")
            elif reason == AbstentionReason.HIGH_ADVERSARIAL:
                parts.append(f"Adversarial risk ({envelope.adversarial_risk:.2f}) too high")
            elif reason == AbstentionReason.LOW_EPISTEMIC:
                parts.append(f"Epistemic uncertainty ({envelope.epistemic_uncertainty:.2f}) insufficient")
            elif reason == AbstentionReason.CONFLICTING_MODELS:
                parts.append(f"Models disagree (agreement: {envelope.model_agreement:.2f})")
            elif reason == AbstentionReason.STALE_DATA:
                parts.append(f"Data may be stale (relevance: {envelope.temporal_relevance:.2f})")
            elif reason == AbstentionReason.EXPLICIT_FLAG:
                parts.append("Explicitly flagged for abstention")
            elif reason == AbstentionReason.POLICY_BLOCK:
                parts.append("Blocked by policy")
            elif reason == AbstentionReason.CUSTOM_RULE:
                parts.append("Custom rule triggered")
        
        return "; ".join(parts)
    
    def _build_recommendation(self, reasons: List[AbstentionReason]) -> str:
        """Build recommendation for handling abstention."""
        if AbstentionReason.HIGH_ADVERSARIAL in reasons:
            return "Verify inputs for malicious content before retrying"
        elif AbstentionReason.STALE_DATA in reasons:
            return "Refresh data sources and retry"
        elif AbstentionReason.CONFLICTING_MODELS in reasons:
            return "Escalate to human review for disambiguation"
        elif AbstentionReason.LOW_EPISTEMIC in reasons:
            return "Gather more information before attempting answer"
        else:
            return "Review inputs and retry with higher quality data"


__all__ = [
    'AbstentionPolicy',
    'AbstentionDecision',
    'AbstentionReason',
]
