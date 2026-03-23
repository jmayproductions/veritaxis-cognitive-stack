# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Hardening Package
# ═══════════════════════════════════════════════════════════════════════════════

"""
System Hardening Layer

This package provides production reliability infrastructure:
- Deterministic execution (replayable pipelines, hashing, signatures)
- State persistence (cross-session memory, cold-start restoration)
- Fault isolation (sandboxing for agents, tools, memory, plugins)
- Failure containment (circuit breakers, fallback routing, degraded mode)
"""

# Deterministic Execution
from .deterministic import (
    ExecutionRecorder,
    ExecutionReplayer,
    StateSnapshot,
    ExecutionHash,
    RunSignature,
    DeterministicPipeline,
)

# State Persistence
from .persistence import (
    StatePersistenceEngine,
    SessionState,
    ColdStartRestorer,
    CognitionCheckpoint,
)

# Fault Isolation
from .isolation import (
    Sandbox,
    SandboxPolicy,
    AgentSandbox,
    ToolSandbox,
    MemorySandbox,
    PluginSandbox,
    IsolationViolation,
)

# Failure Containment
from .containment import (
    CircuitBreaker,
    CircuitState,
    FallbackRouter,
    DegradedModeExecutor,
    PartialPipelineSurvivor,
)

# Failure-First Architecture
from .failure_first import (
    # Taxonomy
    FailureClass,
    Severity,
    BlastRadius,
    Detectability,
    TaxonomyEntry,
    FailureTaxonomy,
    DEFAULT_TAXONOMY,
    # Detection
    FailureDetector,
    FailureSignal,
    DetectionResult,
    SignalType,
    # Recovery
    RecoveryStrategy,
    RecoveryAction,
    RecoveryEngine,
    # Escalation
    EscalationPolicy,
    EscalationTrigger,
    EscalationResult,
    # Contracts
    FailureContract,
    ContractViolation,
)

__all__ = [
    # Deterministic
    "ExecutionRecorder",
    "ExecutionReplayer",
    "StateSnapshot",
    "ExecutionHash",
    "RunSignature",
    "DeterministicPipeline",
    # Persistence
    "StatePersistenceEngine",
    "SessionState",
    "ColdStartRestorer",
    "CognitionCheckpoint",
    # Isolation
    "Sandbox",
    "SandboxPolicy",
    "AgentSandbox",
    "ToolSandbox",
    "MemorySandbox",
    "PluginSandbox",
    "IsolationViolation",
    # Containment
    "CircuitBreaker",
    "CircuitState",
    "FallbackRouter",
    "DegradedModeExecutor",
    "PartialPipelineSurvivor",
    # Failure-First
    "FailureClass",
    "Severity",
    "BlastRadius",
    "Detectability",
    "TaxonomyEntry",
    "FailureTaxonomy",
    "DEFAULT_TAXONOMY",
    "FailureDetector",
    "FailureSignal",
    "DetectionResult",
    "SignalType",
    "RecoveryStrategy",
    "RecoveryAction",
    "RecoveryEngine",
    "EscalationPolicy",
    "EscalationTrigger",
    "EscalationResult",
    "FailureContract",
    "ContractViolation",
]
