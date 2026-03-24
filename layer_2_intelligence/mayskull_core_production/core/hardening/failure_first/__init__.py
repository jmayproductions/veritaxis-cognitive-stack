"""
Failure-First Architecture
===========================

Machine-readable failure taxonomy for deterministic failure handling.

Philosophy: Failures must be classified, not just caught. This provides
a standardized taxonomy for failure detection, classification, and recovery.

Integration: Ported from llm_framework FFAP, adapted to S_TIER protocols.
"""

from .taxonomy import (
    FailureClass,
    Severity,
    BlastRadius,
    Detectability,
    TaxonomyEntry,
    FailureTaxonomy,
    DEFAULT_TAXONOMY,
)

from .detection import (
    FailureDetector,
    FailureSignal,
    DetectionResult,
    SignalType,
)

from .recovery import (
    RecoveryStrategy,
    RecoveryAction,
    RecoveryEngine,
)

from .escalation import (
    EscalationPolicy,
    EscalationTrigger,
    EscalationResult,
)

from .contract import (
    FailureContract,
    ContractViolation,
)


__all__ = [
    # Taxonomy
    'FailureClass',
    'Severity',
    'BlastRadius',
    'Detectability',
    'TaxonomyEntry',
    'FailureTaxonomy',
    'DEFAULT_TAXONOMY',
    
    # Detection
    'FailureDetector',
    'FailureSignal',
    'DetectionResult',
    'SignalType',
    
    # Recovery
    'RecoveryStrategy',
    'RecoveryAction',
    'RecoveryEngine',
    
    # Escalation
    'EscalationPolicy',
    'EscalationTrigger',
    'EscalationResult',
    
    # Contract
    'FailureContract',
    'ContractViolation',
]
