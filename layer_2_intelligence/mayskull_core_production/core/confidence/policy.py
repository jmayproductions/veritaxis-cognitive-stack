"""
Confidence Policy
=================

Runtime enforcement of confidence requirements.

Philosophy: No output bypasses policy. Confidence enforcement is mandatory.
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List
from enum import Enum

from .envelope import ConfidenceEnvelope
from .calibration import ConfidenceCalibrator
from ..core.exceptions import ValidationError, ErrorCode, create_error_context


class PolicyDecision(Enum):
    """Confidence policy decisions."""
    ALLOW = "allow"
    ALLOW_WITH_WARNING = "allow_with_warning"
    ABSTAIN = "abstain"
    ESCALATE_TO_HUMAN = "escalate_to_human"
    BLOCK = "block"


@dataclass
class PolicyResult:
    """Result of confidence policy evaluation."""
    decision: PolicyDecision
    confidence: float
    reason: str = ""
    warnings: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def allowed(self) -> bool:
        """Check if output is allowed."""
        return self.decision in (PolicyDecision.ALLOW, PolicyDecision.ALLOW_WITH_WARNING)


class ConfidencePolicy:
    """Runtime enforcement of confidence requirements.
    
    Example:
        ```python
        policy = ConfidencePolicy(mode="conservative")
        
        result = policy.validate(confidence_envelope)
        
        if result.decision == PolicyDecision.ALLOW:
            # Output allowed
            pass
        elif result.decision == PolicyDecision.ESCALATE_TO_HUMAN:
            # Send to human review
            pass
        elif result.decision == PolicyDecision.ABSTAIN:
            # Don't output, abstain
            pass
        ```
    """
    
    def __init__(
        self,
        mode: str = "conservative",
        abstain_below: Optional[float] = None,
        require_human_review: Optional[float] = None
    ):
        """Initialize confidence policy.
        
        Args:
            mode: Calibration mode
            abstain_below: Optional override for abstention threshold
            require_human_review: Optional override for human review threshold
        
        Raises:
            ValidationError: If policy settings are contradictory
        """
        self.calibrator = ConfidenceCalibrator(mode)
        self.abstain_below = abstain_below
        self.require_human_review = require_human_review
        self._validate_policy_consistency()
    
    def _validate_policy_consistency(self) -> None:
        """Validate that policy settings are not contradictory."""
        if self.abstain_below is not None and self.require_human_review is not None:
            if self.abstain_below >= self.require_human_review:
                raise ValidationError(
                    message=(
                        f"Contradictory policy: abstain_below ({self.abstain_below}) "
                        f">= require_human_review ({self.require_human_review})"
                    ),
                    error_code=ErrorCode.VALIDATION_ERROR,
                    context=create_error_context(
                        component="confidence_policy",
                        operation="validate_consistency",
                        metadata={
                            "abstain_below": self.abstain_below,
                            "require_human_review": self.require_human_review
                        }
                    )
                )
    
    def set_mode(self, mode: str) -> None:
        """Change policy mode.
        
        Args:
            mode: New calibration mode
        """
        self.calibrator.set_mode(mode)
    
    def validate(
        self, 
        envelope: ConfidenceEnvelope, 
        context: Any = None
    ) -> PolicyResult:
        """Validate confidence envelope against policy.
        
        Args:
            envelope: Confidence envelope to validate
            context: Optional context for policy decisions
        
        Returns:
            PolicyResult with decision and reasoning
        """
        warnings = []
        overall = envelope.overall
        
        # Check explicit abstention flag
        if envelope.abstention_recommended:
            return PolicyResult(
                decision=PolicyDecision.ABSTAIN,
                confidence=overall,
                reason=envelope.notes.get("abstention_reason", "Abstention recommended"),
            )
        
        # Check custom abstention threshold if set
        abstain_threshold = (
            self.abstain_below 
            if self.abstain_below is not None 
            else self.calibrator.abstention_threshold
        )
        
        if overall < abstain_threshold:
            return PolicyResult(
                decision=PolicyDecision.ABSTAIN,
                confidence=overall,
                reason=f"Confidence {overall:.2f} below abstention threshold {abstain_threshold:.2f}",
            )
        
        # Check component thresholds
        component_checks = self.calibrator.check_components(envelope)
        
        # Critical: adversarial risk too high
        if not component_checks["adversarial_ok"]:
            return PolicyResult(
                decision=PolicyDecision.ESCALATE_TO_HUMAN,
                confidence=overall,
                reason=(
                    f"Adversarial risk {envelope.adversarial_risk:.2f} exceeds "
                    f"threshold {self.calibrator.profile.max_adversarial_risk:.2f}"
                ),
            )
        
        # Critical: reasoning consistency too low
        if not component_checks["reasoning_ok"]:
            return PolicyResult(
                decision=PolicyDecision.ESCALATE_TO_HUMAN,
                confidence=overall,
                reason=(
                    f"Reasoning consistency {envelope.reasoning_consistency:.2f} below "
                    f"threshold {self.calibrator.profile.min_reasoning:.2f}"
                ),
            )
        
        # Check custom human review threshold if set
        review_threshold = (
            self.require_human_review 
            if self.require_human_review is not None 
            else self.calibrator.escalation_threshold
        )
        
        if overall < review_threshold:
            return PolicyResult(
                decision=PolicyDecision.ESCALATE_TO_HUMAN,
                confidence=overall,
                reason=f"Confidence {overall:.2f} requires human review (threshold: {review_threshold:.2f})",
            )
        
        # Check warning threshold
        if self.calibrator.requires_warning(overall):
            warnings.append(
                f"Confidence {overall:.2f} below warning threshold "
                f"{self.calibrator.profile.warning_threshold:.2f}"
            )
        
        # Check component warnings
        if not component_checks["epistemic_ok"]:
            warnings.append(
                f"Low epistemic certainty ({envelope.epistemic_uncertainty:.2f})"
            )
        
        if not component_checks["data_quality_ok"]:
            warnings.append(
                f"Low data quality ({envelope.data_quality:.2f})"
            )
        
        # Determine final decision
        if warnings:
            decision = PolicyDecision.ALLOW_WITH_WARNING
        else:
            decision = PolicyDecision.ALLOW
        
        return PolicyResult(
            decision=decision,
            confidence=overall,
            reason="Output meets policy requirements" if not warnings else "Output allowed with warnings",
            warnings=warnings,
            metadata={
                "mode": self.calibrator.mode,
                "component_checks": component_checks,
            }
        )


__all__ = [
    'ConfidencePolicy',
    'PolicyDecision',
    'PolicyResult',
]
