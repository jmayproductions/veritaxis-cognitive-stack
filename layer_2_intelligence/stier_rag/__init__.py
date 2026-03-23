# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - RAG Package
# ═══════════════════════════════════════════════════════════════════════════════

"""
Retrieval-Augmented Generation Systems

This package provides:
- Document indexing and chunking
- Semantic retrieval
- Context synthesis
- RAG pipelines
- Advanced retrieval strategies (HyDE, RRF, query expansion, etc.)
"""

from .indexer import DocumentIndexer, Document, Chunk
from .retriever import Retriever, RetrievalConfig, RetrievalResult
from .rag_pipeline import RAGPipeline, RAGConfig

# Advanced RAG strategies
from .advanced import (
    # HyDE
    HyDEGenerator,
    HypotheticalDocument,
    HyDEConfig,
    HyDEMode,
    # Fusion
    ReciprocalRankFusion,
    FusionConfig,
    FusionMethod,
    # Query Expansion
    QueryExpander,
    ExpandedQuery,
    ExpansionStrategy,
    # Multi-Query
    MultiQueryRetriever,
    QueryVariation,
    # Compression
    ContextualCompressor,
    CompressedChunk,
    CompressionStrategy,
    # Caching
    SemanticCache,
    CacheEntry,
    CacheStrategy,
)

__all__ = [
    # Core RAG
    "DocumentIndexer",
    "Document",
    "Chunk",
    "Retriever",
    "RetrievalConfig",
    "RetrievalResult",
    "RAGPipeline",
    "RAGConfig",
    # Advanced RAG
    "HyDEGenerator",
    "HypotheticalDocument",
    "HyDEConfig",
    "HyDEMode",
    "ReciprocalRankFusion",
    "FusionConfig",
    "FusionMethod",
    "QueryExpander",
    "ExpandedQuery",
    "ExpansionStrategy",
    "MultiQueryRetriever",
    "QueryVariation",
    "ContextualCompressor",
    "CompressedChunk",
    "CompressionStrategy",
    "SemanticCache",
    "CacheEntry",
    "CacheStrategy",
]
