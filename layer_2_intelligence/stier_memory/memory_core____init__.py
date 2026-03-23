#!/usr/bin/env python3
"""
MemoryCore - AI Memory Architecture
===================================

Comprehensive cognitive memory system for persistent AI intelligence.

This module provides 8 types of memory:
- Short-term: Volatile, session-scoped, TTL-based
- Long-term: Persistent, indexed, encrypted
- Episodic: Event-based, timeline-ordered
- Semantic: Concept-based, knowledge graphs
- Vector: Embedding-based, similarity search
- Task: Per-task execution context
- Agent: Per-agent isolated memory
- System: Platform-level configuration

Quick Start:
-----------
```python
from S_TIER_LLM_CORE.memory.memory_core import MemoryRouter

# Initialize router
router = MemoryRouter()
await router.start()

# Store short-term memory
entry = await router.store(
    content="User prefers dark mode",
    memory_type=MemoryType.SHORT_TERM,
    scope=MemoryScope.SESSION,
    session_id="session-123"
)

# Store long-term memory
entry = await router.store(
    content={"user_preferences": {"theme": "dark"}},
    memory_type=MemoryType.LONG_TERM,
    priority=MemoryPriority.HIGH,
    tags=["preferences"]
)

# Vector similarity search
results = await router.vector.similarity_search(
    query_embedding=[0.1, 0.2, ...],
    top_k=10
)

# Episodic event
await router.episodic.store_event(
    event_type="user_interaction",
    description="User asked about pricing",
    actors=["user-123"],
    data={"query": "What are your plans?"}
)
```

Components:
----------
- MemoryRouter: Intelligent routing to appropriate memory types
- MemoryPermissions: Access control and governance
- MemoryDecay: Lifecycle management and pruning
- MemorySync: Multi-instance synchronization
- MemoryIndex: Fast retrieval indexing
- MemoryStore: Unified persistence layer
"""

# Core schemas
from .schemas import (
    # Enums
    MemoryType,
    MemoryScope,
    MemoryPriority,
    DecayStrategy,
    IndexType,
    StorageBackend,
    PermissionLevel,
    SyncStrategy,
    
    # Data structures
    MemoryMetadata,
    MemoryEntry,
    MemoryQuery,
    MemoryQueryResult,
    MemoryPermission,
    MemoryDecayConfig,
    MemoryStatistics,
    MemoryStats,
    MemoryBusMessage,
    MemoryOperation,
    MemoryConsolidation,
    MemoryIndexEntry,
    MemorySyncState,
    
    # Episodic
    EpisodicEvent,
    
    # Semantic
    SemanticConcept,
    SemanticRelation,
)

# Memory types
from .short_term import ShortTermMemory
from .long_term import LongTermMemory
from .episodic import EpisodicMemory
from .semantic import SemanticMemory
from .vector import VectorMemory
from .task_memory import TaskMemory
from .agent_memory import AgentMemory
from .system_memory import SystemMemory

# Core components
from .memory_router import MemoryRouter
from .memory_permissions import MemoryPermissions
from .memory_decay import MemoryDecay
from .memory_sync import MemorySync
from .memory_index import MemoryIndex
from .memory_store import MemoryStore

# NEW: Advanced memory components
from .memory_bus import MemoryBus
from .working_memory import WorkingMemory
from .procedural import ProceduralMemory
from .consolidation import ConsolidationEngine
from .reinforcement import ReinforcementEngine
from .privacy import PrivacyEngine
from .lineage import MemoryLineageTracker
from .lifecycle import MemoryLifecycleManager

__all__ = [
    # Enums
    "MemoryType",
    "MemoryScope",
    "MemoryPriority",
    "DecayStrategy",
    "IndexType",
    "StorageBackend",
    "PermissionLevel",
    "SyncStrategy",
    
    # Structures
    "MemoryMetadata",
    "MemoryEntry",
    "MemoryQuery",
    "MemoryQueryResult",
    "MemoryPermission",
    "MemoryDecayConfig",
    "MemoryStatistics",
    "MemoryOperation",
    "MemoryConsolidation",
    "MemoryIndexEntry",
    "MemorySyncState",
    "EpisodicEvent",
    "SemanticConcept",
    "SemanticRelation",
    
    # Memory types
    "ShortTermMemory",
    "LongTermMemory",
    "EpisodicMemory",
    "SemanticMemory",
    "VectorMemory",
    "TaskMemory",
    "AgentMemory",
    "SystemMemory",
    "WorkingMemory",
    "ProceduralMemory",
    
    # Core components
    "MemoryRouter",
    "MemoryPermissions",
    "MemoryDecay",
    "MemorySync",
    "MemoryIndex",
    "MemoryStore",
    
    # Advanced components
    "MemoryBus",
    "ConsolidationEngine",
    "ReinforcementEngine",
    "PrivacyEngine",
    "MemoryLineageTracker",
    "MemoryLifecycleManager",
]

__version__ = "1.1.0"
