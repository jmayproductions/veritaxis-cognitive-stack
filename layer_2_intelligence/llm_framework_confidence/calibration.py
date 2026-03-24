"""
Calibration - Mode-Aware Confidence Thresholds
===============================================

Different missions require different trust math.
"""

from dataclasses import dataclass, field
from typing import Dict, Any


@dataclass
class CalibrationProfile:
    """Calibration settings for a mode."""
    confidence_floor: float = 0.7
    abstention_threshold: float = 0.3
    escalation_threshold: float = 0.5
    warning_threshold: float = 0.6
    
    # Component-specific thresholds
    max_adversarial_risk: float = 0.5
    min_epistemic: float = 0.4
    min_data_quality: float = 0.5
    min_reasoning: float = 0.5


# Mode-specific calibration profiles
CALIBRATION_PROFILES: Dict[str, CalibrationProfile] = {
    "conservative": CalibrationProfile(
        confidence_floor=0.85,
        abstention_threshold=0.4,
        escalation_threshold=0.6,
        warning_threshold=0.7,
        max_adversarial_risk=0.3,
        min_epistemic=0.6,
        min_data_quality=0.7,
        min_reasoning=0.7,
    ),
    "investigative": CalibrationProfile(
        confidence_floor=0.60,
        abstention_threshold=0.2,
        escalation_threshold=0.4,
        warning_threshold=0.5,
        max_adversarial_risk=0.6,
        min_epistemic=0.3,
        min_data_quality=0.4,
        min_reasoning=0.4,
    ),
    "legal": CalibrationProfile(
        confidence_floor=0.90,
        abstention_threshold=0.5,
        escalation_threshold=0.7,
        warning_threshold=0.8,
        max_adversarial_risk=0.2,
        min_epistemic=0.7,
        min_data_quality=0.8,
        min_reasoning=0.85,
    ),
    "adversarial": CalibrationProfile(
        confidence_floor=0.75,
        abstention_threshold=0.35,
        escalation_threshold=0.5,
        warning_threshold=0.6,
        max_adversarial_risk=0.7,  # Expect adversarial content
        min_epistemic=0.5,
        min_data_quality=0.5,
        min_reasoning=0.6,
    ),
    "creative": CalibrationProfile(
        confidence_floor=0.50,
        abstention_threshold=0.15,
        escalation_threshold=0.3,
        warning_threshold=0.4,
        max_adversarial_risk=0.4,
        min_epistemic=0.2,
        min_data_quality=0.3,
        min_reasoning=0.3,
    ),
}


class ConfidenceCalibrator:
    """Provides mode-aware calibration for confidence decisions."""
    
    def __init__(self, mode: str = "conservative"):
        self.mode = mode
        self.profile = CALIBRATION_PROFILES.get(mode, CalibrationProfile())
    
    def set_mode(self, mode: str) -> None:
        """Set calibration mode."""
        self.mode = mode
        self.profile = CALIBRATION_PROFILES.get(mode, CalibrationProfile())
    
    @property
    def confidence_floor(self) -> float:
        return self.profile.confidence_floor
    
    @property
    def abstention_threshold(self) -> float:
        return self.profile.abstention_threshold
    
    @property
    def escalation_threshold(self) -> float:
        return self.profile.escalation_threshold
    
    def is_above_floor(self, confidence: float) -> bool:
        """Check if confidence is above floor."""
        return confidence >= self.profile.confidence_floor
    
    def requires_abstention(self, confidence: float) -> bool:
        """Check if abstention is required."""
        return confidence < self.profile.abstention_threshold
    
    def requires_escalation(self, confidence: float) -> bool:
        """Check if escalation is required."""
        return confidence < self.profile.escalation_threshold
    
    def requires_warning(self, confidence: float) -> bool:
        """Check if warning is required."""
        return confidence < self.profile.warning_threshold
    
    def check_components(self, envelope: "ConfidenceEnvelope") -> Dict[str, bool]:
        """Check if components meet thresholds."""
        p = self.profile
        return {
            "adversarial_ok": envelope.adversarial_risk <= p.max_adversarial_risk,
            "epistemic_ok": envelope.epistemic_uncertainty >= p.min_epistemic,
            "data_quality_ok": envelope.data_quality >= p.min_data_quality,
            "reasoning_ok": envelope.reasoning_consistency >= p.min_reasoning,
        }
    
    def detect_calibration_bias(self, envelope: "ConfidenceEnvelope") -> Dict[str, Any]:
        """CONF-007: Detect potential bias in calibration"""
        # Check for systematic over/under-confidence patterns
        bias_indicators = {
            "high_overall_low_components": (
                envelope.overall > 0.75 and 
                envelope.data_quality < 0.5
            ),
            "low_overall_high_reasoning": (
                envelope.overall < 0.5 and 
                envelope.reasoning_consistency > 0.8
            ),
            "adversarial_risk_mismatch": (
                envelope.adversarial_risk > 0.7 and 
                envelope.overall > 0.8
            ),
            "epistemic_uncertainty_mismatch": (
                envelope.epistemic_uncertainty < 0.3 and 
                envelope.overall > 0.7
            ),
        }
        
        detected_biases = [k for k, v in bias_indicators.items() if v]
        
        # Calculate bias score (0-1, higher = more bias detected)
        bias_score = len(detected_biases) / len(bias_indicators)
        
        return {
            "has_bias": len(detected_biases) > 0,
            "detected_biases": detected_biases,
            "bias_score": bias_score,
            "recommendation": "Review calibration settings" if bias_score > 0.5 else "Calibration appears consistent",
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Get current calibration as dict."""
        return {
            "mode": self.mode,
            "confidence_floor": self.profile.confidence_floor,
            "abstention_threshold": self.profile.abstention_threshold,
            "escalation_threshold": self.profile.escalation_threshold,
            "warning_threshold": self.profile.warning_threshold,
        }


def get_calibrator(mode: str = "conservative") -> ConfidenceCalibrator:
    """Factory function."""
    return ConfidenceCalibrator(mode=mode)
