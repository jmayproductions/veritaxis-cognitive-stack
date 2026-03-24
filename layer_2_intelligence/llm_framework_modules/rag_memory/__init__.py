"""
Module 106: RAG Memory Stack

Multi-granular memory system with persistent hybrid storage.
Implements short-term, episodic, and long-term memory layers with FAISS vector search.

Architecture:
- Three-layer memory: STM (1hr) → Episodic (24hr) → LTM (permanent)
- Hybrid storage: FAISS vectors + JSON metadata
- TTL-based expiration and consolidation
- Importance-driven memory promotion
- Access frequency tracking
"""

from core.intelligence.llm_logic.rag_memory.core import (
    RAGMemoryModule,
    MemoryEntry,
    Episode,
    MemoryLayer,
    MemoryImportance,
    ConsolidationStatus,
)

from core.intelligence.llm_logic.rag_memory.vector_store import (
    FAISSVectorStore,
    HybridMemoryStore,
    VectorStoreConfig,
)

__all__ = [
    # Core
    "RAGMemoryModule",
    "MemoryEntry",
    "Episode",
    "MemoryLayer",
    "MemoryImportance",
    "ConsolidationStatus",
    
    # Vector Store
    "FAISSVectorStore",
    "HybridMemoryStore",
    "VectorStoreConfig",
]
