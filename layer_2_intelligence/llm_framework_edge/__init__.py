"""
Edge AI Runtime Module
======================

Lightweight, offline-capable LLM runtime for edge deployments.

Components:
- EdgeRuntime: Core runtime for local inference
- SyncManager: Deferred sync with conflict resolution
- LocalModelManager: Quantized model management
- OfflineRAGStore: Local vector store with sync
- ConnectivityMonitor: Network state tracking
- ReconciliationEngine: Robust edge-cloud reconciliation
"""

from edge.runtime import EdgeRuntime, EdgeRuntimeConfig, EdgeMode
from edge.sync_manager import (
    SyncManager,
    SyncConfig,
    SyncOperation,
    SyncState,
    ConflictResolution,
)
from edge.local_model import LocalModelManager, ModelProfile, QuantizationLevel
from edge.offline_rag import OfflineRAGStore, RAGSyncStatus
from edge.connectivity import ConnectivityMonitor, ConnectivityState
from edge.conflict_resolver import ConflictResolver, ConflictStrategy
from edge.operation_queue import OperationQueue, QueuedOperation
from edge.reconciliation import (
    ReconciliationEngine,
    ReconciliationConfig,
    ReconciliationResult,
    ReconciliationOutcome,
    VectorClock,
    SyncEnvelope,
    ReplayProtector,
    SecurityValidator,
    MemoryMerger,
    MemoryMergeType,
    MemoryMergeResult,
)

__all__ = [
    # Runtime
    "EdgeRuntime",
    "EdgeRuntimeConfig",
    "EdgeMode",
    # Sync
    "SyncManager",
    "SyncConfig",
    "SyncOperation",
    "SyncState",
    "ConflictResolution",
    # Models
    "LocalModelManager",
    "ModelProfile",
    "QuantizationLevel",
    # RAG
    "OfflineRAGStore",
    "RAGSyncStatus",
    # Connectivity
    "ConnectivityMonitor",
    "ConnectivityState",
    # Conflicts
    "ConflictResolver",
    "ConflictStrategy",
    # Queue
    "OperationQueue",
    "QueuedOperation",
    # Reconciliation
    "ReconciliationEngine",
    "ReconciliationConfig",
    "ReconciliationResult",
    "ReconciliationOutcome",
    "VectorClock",
    "SyncEnvelope",
    "ReplayProtector",
    "SecurityValidator",
    "MemoryMerger",
    "MemoryMergeType",
    "MemoryMergeResult",
]
