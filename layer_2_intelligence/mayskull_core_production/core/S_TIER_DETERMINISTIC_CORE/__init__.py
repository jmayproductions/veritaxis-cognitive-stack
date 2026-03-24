# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE
# ═══════════════════════════════════════════════════════════════════════════════
# Git for Cognition + Docker for Reasoning + CI/CD for Intelligence
# ═══════════════════════════════════════════════════════════════════════════════

"""
S_TIER_DETERMINISTIC_CORE - The Definitive Deterministic Execution Framework

Every execution can be:
- Replayed with identical results
- Reconstructed from snapshots
- Audited with full trails
- Diffed against other executions
- Verified with cryptographic proofs
- Restored to any checkpoint
- Forked for experimentation
- Simulated before execution
- Rolled back on failure
"""

__version__ = "1.0.0"
__author__ = "S_TIER Framework Team"

# ═══════════════════════════════════════════════════════════════════════════════
# Safe imports with fallbacks for incomplete implementations
# ═══════════════════════════════════════════════════════════════════════════════

__all__ = ["__version__", "__author__"]

# Core primitives
try:
    from .core import (
        DeterministicEngine,
        ExecutionController,
        StateManager as CoreStateManager,
        SnapshotEngine as CoreSnapshotEngine,
        ReplayEngine as CoreReplayEngine,
        HashEngine,
        SignatureEngine,
        TimelineEngine,
        ForkEngine,
        RestoreEngine,
    )
    __all__.extend([
        "DeterministicEngine", "ExecutionController", "HashEngine",
        "SignatureEngine", "TimelineEngine", "ForkEngine", "RestoreEngine",
    ])
except ImportError:
    pass

# State management
try:
    from .state import (
        StateManager,
        StateType,
        StateEntry,
        StateValidator,
        StateDiff,
        StateTransaction,
        TransactionManager,
    )
    __all__.extend([
        "StateManager", "StateType", "StateEntry", "StateValidator",
        "StateDiff", "StateTransaction", "TransactionManager",
    ])
except ImportError:
    pass

# Execution engine
try:
    from .execution import (
        Executor,
        ExecutionContext,
        ExecutionResult,
        ExecutionTrace,
        TraceEntry,
        ExecutionValidator,
        ExecutionPipeline,
    )
    __all__.extend([
        "Executor", "ExecutionContext", "ExecutionResult",
        "ExecutionTrace", "TraceEntry", "ExecutionValidator", "ExecutionPipeline",
    ])
except ImportError:
    pass

# Snapshot system
try:
    from .snapshots import (
        SnapshotEngine,
        Snapshot,
        SnapshotStore,
        SnapshotDiff,
        SnapshotValidator,
        SnapshotExporter,
    )
    __all__.extend([
        "SnapshotEngine", "Snapshot", "SnapshotStore",
        "SnapshotDiff", "SnapshotValidator", "SnapshotExporter",
    ])
except ImportError:
    pass

# Replay system
try:
    from .replay import (
        ReplayEngine,
        ReplayResult,
        ReplayValidator,
        DivergenceDetector,
        Divergence,
        ReplayRecorder,
    )
    __all__.extend([
        "ReplayEngine", "ReplayResult", "ReplayValidator",
        "DivergenceDetector", "Divergence", "ReplayRecorder",
    ])
except ImportError:
    pass

# Determinism control
try:
    from .determinism import (
        RandomnessController,
        SeedManager,
        EntropyLimiter,
        NondeterminismDetector,
        DeterminismValidator,
        DeterminismLevel,
    )
    __all__.extend([
        "RandomnessController", "SeedManager", "EntropyLimiter",
        "NondeterminismDetector", "DeterminismValidator", "DeterminismLevel",
    ])
except ImportError:
    pass

# Fault tolerance
try:
    from .fault_tolerance import (
        CircuitBreaker,
        CircuitState,
        IsolationManager,
        IsolationLevel,
        FallbackEngine,
        FallbackChain,
        DegradationEngine,
        DegradationLevel,
        RecoveryEngine,
        RecoveryStrategy,
    )
    __all__.extend([
        "CircuitBreaker", "CircuitState", "IsolationManager", "IsolationLevel",
        "FallbackEngine", "FallbackChain", "DegradationEngine", "DegradationLevel",
        "RecoveryEngine", "RecoveryStrategy",
    ])
except ImportError:
    pass

# Reproducibility
try:
    from .reproducibility import (
        ReproducibilityEngine,
        ReproducibilityPackage,
        EnvironmentCapture,
        ConfigCapture,
        DependencyCapture,
        RuntimeCapture,
    )
    __all__.extend([
        "ReproducibilityEngine", "ReproducibilityPackage",
        "EnvironmentCapture", "ConfigCapture", "DependencyCapture", "RuntimeCapture",
    ])
except ImportError:
    pass

# Rollback system
try:
    from .rollback import (
        RollbackEngine,
        RollbackType,
        RollbackPolicy,
        RollbackValidator,
        RollbackExecutor,
    )
    __all__.extend([
        "RollbackEngine", "RollbackType", "RollbackPolicy",
        "RollbackValidator", "RollbackExecutor",
    ])
except ImportError:
    pass

# Hashing system
try:
    from .hashing import (
        ExecutionHasher,
        StateHasher,
        SnapshotHasher,
        PipelineHasher,
    )
    __all__.extend([
        "ExecutionHasher", "StateHasher", "SnapshotHasher", "PipelineHasher",
    ])
except ImportError:
    pass

# Auditing system
try:
    from .auditing import (
        AuditLogger,
        AuditEntry,
        AuditTrail,
        AuditValidator,
        AuditReport,
        ReportGenerator,
    )
    __all__.extend([
        "AuditLogger", "AuditEntry", "AuditTrail",
        "AuditValidator", "AuditReport", "ReportGenerator",
    ])
except ImportError:
    pass

# Integration bridges
try:
    from .integration import (
        CoreBridge,
        AgentBridge,
        MemoryBridge,
        RAGBridge,
        ToolBridge,
    )
    __all__.extend([
        "CoreBridge", "AgentBridge", "MemoryBridge", "RAGBridge", "ToolBridge",
    ])
except ImportError:
    pass
