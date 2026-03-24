"""
Global ConfidenceEnvelope System
================================

The Trust Contract That Every Output Must Carry.

An S-tier intelligence system must be able to say, precisely:
"Here is what I think, how sure I am, why I'm unsure, and what would change my mind."

NON-NEGOTIABLE CONFIDENCE LAWS:
1. No output without a ConfidenceEnvelope
2. No manual override without flagging
3. Low confidence ≠ error
4. Abstention is allowed
5. Confidence must decay
"""

from .envelope import (
    ConfidenceEnvelope,
    ConfidenceLevel,
    create_envelope,
    create_high_confidence,
    create_low_confidence,
    create_uncertain,
)

from .components import (
    ComponentComputer,
    ComponentRegistry,
    EpistemicUncertaintyComputer,
    DataQualityComputer,
    ModelAgreementComputer,
    TemporalRelevanceComputer,
    AdversarialRiskComputer,
    ReasoningConsistencyComputer,
    get_component_registry,
)

from .aggregation import (
    ConfidenceAggregator,
    AggregationWeights,
    MODE_WEIGHTS,
    create_aggregator,
    aggregate_envelopes,
)

from .decay import (
    ConfidenceDecay,
    DecayProfile,
    DECAY_PROFILES,
    create_decay_engine,
    apply_decay,
)

from .calibration import (
    ConfidenceCalibrator,
    CalibrationProfile,
    CALIBRATION_PROFILES,
    get_calibrator,
)

from .confidence_policy import (
    ConfidencePolicy,
    PolicyDecision,
    PolicyResult,
    create_policy,
    validate_envelope,
)

from .abstention import (
    AbstentionEngine,
    AbstentionResult,
    AbstentionReason,
    create_abstention_engine,
    check_abstention,
)

from .serialization import (
    ConfidenceSerializer,
    serialize_envelope,
    deserialize_envelope,
)


__all__ = [
    # Envelope
    'ConfidenceEnvelope',
    'ConfidenceLevel',
    'create_envelope',
    'create_high_confidence',
    'create_low_confidence',
    'create_uncertain',
    
    # Components
    'ComponentComputer',
    'ComponentRegistry',
    'EpistemicUncertaintyComputer',
    'DataQualityComputer',
    'ModelAgreementComputer',
    'TemporalRelevanceComputer',
    'AdversarialRiskComputer',
    'ReasoningConsistencyComputer',
    'get_component_registry',
    
    # Aggregation
    'ConfidenceAggregator',
    'AggregationWeights',
    'MODE_WEIGHTS',
    'create_aggregator',
    'aggregate_envelopes',
    
    # Decay
    'ConfidenceDecay',
    'DecayProfile',
    'DECAY_PROFILES',
    'create_decay_engine',
    'apply_decay',
    
    # Calibration
    'ConfidenceCalibrator',
    'CalibrationProfile',
    'CALIBRATION_PROFILES',
    'get_calibrator',
    
    # Policy
    'ConfidencePolicy',
    'PolicyDecision',
    'PolicyResult',
    'create_policy',
    'validate_envelope',
    
    # Abstention
    'AbstentionEngine',
    'AbstentionResult',
    'AbstentionReason',
    'create_abstention_engine',
    'check_abstention',
    
    # Serialization
    'ConfidenceSerializer',
    'serialize_envelope',
    'deserialize_envelope',
]

__version__ = "1.0.0"
