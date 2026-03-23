"""
Confidence System
=================

Multi-dimensional confidence tracking for S_TIER_LLM_CORE outputs.

Provides:
- ConfidenceEnvelope: Multi-axis uncertainty representation
- ConfidenceCalibrator: Mode-aware thresholds
- Abstention policies
- Confidence decay over time

Philosophy: Single scalar confidence is insufficient. This provides
orthogonal uncertainty axes for epistemic, data quality, model agreement,
temporal relevance, adversarial risk, and reasoning consistency.

Integration: Ported from llm_framework, adapted to S_TIER types.
"""

from .envelope import (
    ConfidenceEnvelope,
    ConfidenceLevel,
)

from .calibration import (
    ConfidenceCalibrator,
    CalibrationProfile,
    CALIBRATION_PROFILES,
)

from .abstention import (
    AbstentionPolicy,
    AbstentionDecision,
    AbstentionReason,
)

from .decay import (
    ConfidenceDecay,
    DecayStrategy,
)

from .policy import (
    ConfidencePolicy,
    PolicyDecision,
)


__all__ = [
    # Envelope
    'ConfidenceEnvelope',
    'ConfidenceLevel',
    
    # Calibration
    'ConfidenceCalibrator',
    'CalibrationProfile',
    'CALIBRATION_PROFILES',
    
    # Abstention
    'AbstentionPolicy',
    'AbstentionDecision',
    'AbstentionReason',
    
    # Decay
    'ConfidenceDecay',
    'DecayStrategy',
    
    # Policy
    'ConfidencePolicy',
    'PolicyDecision',
]
