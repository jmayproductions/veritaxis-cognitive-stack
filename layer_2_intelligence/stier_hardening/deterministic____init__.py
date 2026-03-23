# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Deterministic Execution Package
# ═══════════════════════════════════════════════════════════════════════════════

"""
Deterministic Execution Layer

Enables:
- Replayable pipelines
- State snapshots
- Execution hashing
- Run signatures
"""

from .recorder import ExecutionRecorder, ExecutionEvent, EventType
from .replayer import ExecutionReplayer, ReplayResult, ReplayMode
from .snapshot import StateSnapshot, SnapshotStore
from .hashing import ExecutionHash, HashAlgorithm
from .signature import RunSignature, SignatureVerifier
from .pipeline import DeterministicPipeline, DeterministicConfig

__all__ = [
    "ExecutionRecorder",
    "ExecutionEvent",
    "EventType",
    "ExecutionReplayer",
    "ReplayResult",
    "ReplayMode",
    "StateSnapshot",
    "SnapshotStore",
    "ExecutionHash",
    "HashAlgorithm",
    "RunSignature",
    "SignatureVerifier",
    "DeterministicPipeline",
    "DeterministicConfig",
]
