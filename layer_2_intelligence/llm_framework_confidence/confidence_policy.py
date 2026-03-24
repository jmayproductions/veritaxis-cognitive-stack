"""
Confidence Policy - Runtime Enforcement
========================================

No output bypasses this. Confidence is law.
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any
from enum import Enum
import sys
from pathlib import Path

from .envelope import ConfidenceEnvelope
from .calibration import ConfidenceCalibrator, get_calibrator

# Import exceptions
_core_path = Path(__file__).parent.parent / "core"
if str(_core_path) not in sys.path:
    sys.path.insert(0, str(_core_path))

from exceptions import PolicyConfigurationError


class PolicyDecision(Enum):
    """Confidence policy decisions."""
    ALLOW = "allow"
    ALLOW_WITH_WARNING = "allow_with_warning"
    ABSTAIN = "abstain"
    ESCALATE_TO_HUMAN = "escalate_to_human"
    BLOCK = "block"


@dataclass
class PolicyResult:
    """Result of policy evaluation."""
    decision: PolicyDecision
    confidence: float
    reason: str = ""
    warnings: list = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.warnings is None:
            self.warnings = []
        if self.metadata is None:
            self.metadata = {}
    
    @property
    def allowed(self) -> bool:
        return self.decision in (PolicyDecision.ALLOW, PolicyDecision.ALLOW_WITH_WARNING)


class ConfidencePolicy:
    """Runtime enforcement of confidence requirements."""
    
    def __init__(self, mode: str = "conservative", abstain_below: Optional[float] = None, require_human_review: Optional[float] = None):
        self.calibrator = get_calibrator(mode)
        # CONF-006: Store explicit policy settings for validation
        self.abstain_below = abstain_below
        self.require_human_review = require_human_review
        # Validate no mutual exclusivity
        self._validate_policy_consistency()
    
    def _validate_policy_consistency(self) -> None:
        """CONF-006: Validate that policy settings are not mutually exclusive"""
        # Both settings should not create impossible situations
        if self.abstain_below is not None and self.require_human_review is not None:
            # If abstain_below >= require_human_review, all cases below abstain_below
            # would also trigger human review, creating contradiction
            if self.abstain_below >= self.require_human_review:
                raise PolicyConfigurationError(
                    error_code="POLICY_CONTRADICTION",
                    message=f"Contradictory policy: abstain_below ({self.abstain_below}) >= require_human_review ({self.require_human_review})",
                )
    
    def set_mode(self, mode: str) -> None:
        """Set policy mode."""
        self.calibrator.set_mode(mode)
    
    def validate(self, envelope: ConfidenceEnvelope, context: Any = None) -> PolicyResult:
        """Validate envelope against policy."""
        warnings = []
        overall = envelope.overall
        
        # Check abstention recommendation
        if envelope.abstention_recommended:
            return PolicyResult(
                decision=PolicyDecision.ABSTAIN,
                confidence=overall,
                reason=envelope.notes.get("abstention_reason", "Abstention recommended"),
            )
        
        # Check if below abstention threshold
        if self.calibrator.requires_abstention(overall):
            return PolicyResult(
                decision=PolicyDecision.ABSTAIN,
                confidence=overall,
                reason=f"Confidence {overall:.2f} below abstention threshold",
            )
        
        # Check component thresholds
        component_checks = self.calibrator.check_components(envelope)
        
        # Critical: adversarial risk too high
        if not component_checks["adversarial_ok"]:
            return PolicyResult(
                decision=PolicyDecision.ESCALATE_TO_HUMAN,
                confidence=overall,
                reason=f"Adversarial risk {envelope.adversarial_risk:.2f} exceeds threshold",
            )
        
        # Critical: reasoning consistency too low
        if not component_checks["reasoning_ok"]:
            return PolicyResult(
                decision=PolicyDecision.ESCALATE_TO_HUMAN,
                confidence=overall,
                reason=f"Reasoning consistency {envelope.reasoning_consistency:.2f} below threshold",
            )
        
        # Check escalation threshold
        if self.calibrator.requires_escalation(overall):
            return PolicyResult(
                decision=PolicyDecision.ESCALATE_TO_HUMAN,
                confidence=overall,
                reason=f"Confidence {overall:.2f} requires human review",
            )
        
        # Check warnings
        if not component_checks["epistemic_ok"]:
            warnings.append(f"Low epistemic certainty: {envelope.epistemic_uncertainty:.2f}")
        
        if not component_checks["data_quality_ok"]:
            warnings.append(f"Data quality concerns: {envelope.data_quality:.2f}")
        
        if self.calibrator.requires_warning(overall):
            warnings.append(f"Confidence {overall:.2f} below warning threshold")
        
        # Check floor
        if not self.calibrator.is_above_floor(overall):
            warnings.append(f"Confidence {overall:.2f} below floor {self.calibrator.confidence_floor}")
        
        # Final decision
        if warnings:
            return PolicyResult(
                decision=PolicyDecision.ALLOW_WITH_WARNING,
                confidence=overall,
                reason="Allowed with warnings",
                warnings=warnings,
            )
        
        return PolicyResult(
            decision=PolicyDecision.ALLOW,
            confidence=overall,
            reason="All checks passed",
        )
    
    def quick_check(self, envelope: ConfidenceEnvelope) -> bool:
        """Quick check if envelope is allowed."""
        result = self.validate(envelope)
        return result.allowed


def create_policy(mode: str = "conservative") -> ConfidencePolicy:
    """Factory function."""
    return ConfidencePolicy(mode=mode)


def validate_envelope(envelope: ConfidenceEnvelope, mode: str = "conservative") -> PolicyResult:
    """Convenience function to validate envelope."""
    return create_policy(mode).validate(envelope)
