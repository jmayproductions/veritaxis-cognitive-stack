# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Memory Package
# ═══════════════════════════════════════════════════════════════════════════════

"""
Memory Systems

This package provides memory backends for:
- Working memory (short-term, session-scoped)
- Episodic memory (event history)
- Semantic memory (knowledge, facts)
- Vector memory (embedding-based similarity search)

FLAGSHIP MODULE - MemoryCore:
- Comprehensive AI memory architecture
- 8 memory types (short/long/episodic/semantic/vector/task/agent/system)
- Intelligent routing and permissions
- Decay management and synchronization
"""

from .base_memory import BaseMemory, MemoryEntry, MemoryConfig, MemoryType
from .working_memory import WorkingMemory
from .vector_memory import VectorMemory

# MemoryCore - Flagship cognitive memory system
from .memory_core import (
    MemoryRouter,
    MemoryPermissions,
    MemoryDecay,
    MemorySync,
    MemoryType as CoreMemoryType,
    MemoryScope,
    MemoryPriority,
    MemoryEntry as CoreMemoryEntry,
    MemoryQuery,
    MemoryQueryResult,
)

__all__ = [
    # Legacy memory
    "BaseMemory",
    "MemoryEntry", 
    "MemoryConfig",
    "MemoryType",
    "WorkingMemory",
    "VectorMemory",
    
    # MemoryCore - Flagship
    "MemoryRouter",
    "MemoryPermissions",
    "MemoryDecay",
    "MemorySync",
    "CoreMemoryType",
    "MemoryScope",
    "MemoryPriority",
    "CoreMemoryEntry",
    "MemoryQuery",
    "MemoryQueryResult",
]
