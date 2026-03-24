"""
memory - System Memory & Learning From Failure
===============================================

GAP 4: The System Remembers Where It Was Wrong — Permanently

Memory is not retrieval.
Memory is experience crystallized into policy pressure.

Modules:
    decision_memory      - What the system decided
    failure_memory       - How the system broke
    confidence_outcomes  - Did confidence match reality?
    override_log         - Human corrections
    vulnerability_registry - Known weak spots
    pattern_extractor    - Learning without training
    memory_policy        - What can influence behavior
    memory_query         - Runtime access

NON-NEGOTIABLE MEMORY LAWS:
    1. Mistakes are never deleted
    2. Memory influences policy, not raw outputs
    3. Human overrides are sacred
    4. Patterns beat anecdotes
    5. Memory decays — but never disappears
"""

# Decision memory
from .decision_memory import (
    DecisionMemory,
    DecisionRecord,
    DecisionOutcome,
    ContextSnapshot,
    ConfidenceSnapshot,
    create_decision_memory,
)

# Failure memory
from .failure_memory import (
    FailureMemory,
    FailureRecord,
    FailureType,
    ImpactLevel,
    ResolutionStatus,
    TriggeringCondition,
    create_failure_memory,
)

# Confidence outcomes
from .confidence_outcomes import (
    ConfidenceOutcomeStore,
    ConfidenceOutcome,
    ObservedOutcome,
    CalibrationBucket,
    CalibrationReport,
    create_outcome_store,
)

# Override log
from .override_log import (
    OverrideLog,
    OverrideRecord,
    OverrideType,
    OverrideSeverity,
    create_override_log,
)

# Vulnerability registry
from .vulnerability_registry import (
    VulnerabilityRegistry,
    Vulnerability,
    ExploitType,
    MitigationStatus,
    VulnerabilitySeverity,
    create_vulnerability_registry,
)

# Pattern extractor
from .pattern_extractor import (
    PatternExtractor,
    Pattern,
    PatternType,
    PatternSeverity,
    ExtractionResult,
    create_pattern_extractor,
)

# Memory policy
from .memory_policy import (
    MemoryPolicy,
    DecayType,
    DecayConfig,
    DomainPolicy,
    create_memory_policy,
    create_strict_policy,
    create_permissive_policy,
)

# Memory query
from .memory_query import (
    MemoryQuery,
    MemoryContext,
    create_memory_query,
)


# Convenience factory for full memory system
def create_memory_system() -> dict:
    """Create a complete memory system with all components."""
    decision_memory = create_decision_memory()
    failure_memory = create_failure_memory()
    outcome_store = create_outcome_store()
    override_log = create_override_log()
    vulnerability_registry = create_vulnerability_registry()
    pattern_extractor = create_pattern_extractor()
    memory_policy = create_memory_policy()
    
    memory_query = create_memory_query(
        decision_memory=decision_memory,
        failure_memory=failure_memory,
        outcome_store=outcome_store,
        override_log=override_log,
        vulnerability_registry=vulnerability_registry,
        pattern_extractor=pattern_extractor,
        memory_policy=memory_policy,
    )
    
    return {
        "decision_memory": decision_memory,
        "failure_memory": failure_memory,
        "outcome_store": outcome_store,
        "override_log": override_log,
        "vulnerability_registry": vulnerability_registry,
        "pattern_extractor": pattern_extractor,
        "memory_policy": memory_policy,
        "query": memory_query,
    }


__all__ = [
    # Decision
    "DecisionMemory",
    "DecisionRecord",
    "DecisionOutcome",
    "ContextSnapshot",
    "ConfidenceSnapshot",
    "create_decision_memory",
    # Failure
    "FailureMemory",
    "FailureRecord",
    "FailureType",
    "ImpactLevel",
    "ResolutionStatus",
    "TriggeringCondition",
    "create_failure_memory",
    # Outcomes
    "ConfidenceOutcomeStore",
    "ConfidenceOutcome",
    "ObservedOutcome",
    "CalibrationBucket",
    "CalibrationReport",
    "create_outcome_store",
    # Override
    "OverrideLog",
    "OverrideRecord",
    "OverrideType",
    "OverrideSeverity",
    "create_override_log",
    # Vulnerability
    "VulnerabilityRegistry",
    "Vulnerability",
    "ExploitType",
    "MitigationStatus",
    "VulnerabilitySeverity",
    "create_vulnerability_registry",
    # Pattern
    "PatternExtractor",
    "Pattern",
    "PatternType",
    "PatternSeverity",
    "ExtractionResult",
    "create_pattern_extractor",
    # Policy
    "MemoryPolicy",
    "DecayType",
    "DecayConfig",
    "DomainPolicy",
    "create_memory_policy",
    "create_strict_policy",
    "create_permissive_policy",
    # Query
    "MemoryQuery",
    "MemoryContext",
    "create_memory_query",
    # System
    "create_memory_system",
]

__version__ = "1.0.0"
