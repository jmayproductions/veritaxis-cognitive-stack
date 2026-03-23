"""
Advanced RAG Retrieval Strategies
==================================

This module provides advanced retrieval strategies for RAG systems:

- **HyDE (Hypothetical Document Embeddings)**: Generate hypothetical documents and search for similar real docs
- **Reciprocal Rank Fusion (RRF)**: Combine multiple retrieval results without score normalization
- **Query Expansion**: Expand queries with synonyms, related terms, and variants
- **Multi-Query Retrieval**: Generate query variations for improved recall
- **Contextual Compression**: Remove irrelevant information from retrieved chunks
- **Semantic Caching**: Cache embeddings and results for faster retrieval

Architecture:
    All components follow S_TIER protocol-based design and integrate with the
    confidence system for quality tracking.
"""

from .hyde import (
    HyDEGenerator,
    HypotheticalDocument,
    HyDEConfig,
    HyDEMode,
)

from .fusion import (
    ReciprocalRankFusion,
    FusionConfig,
    FusionMethod,
)

from .query_expansion import (
    QueryExpander,
    ExpandedQuery,
    ExpansionStrategy,
)

from .multi_query import (
    MultiQueryRetriever,
    QueryVariation,
)

from .compression import (
    ContextualCompressor,
    CompressedChunk,
    CompressionStrategy,
)

from .caching import (
    SemanticCache,
    CacheEntry,
    CacheStrategy,
)

__all__ = [
    # HyDE
    "HyDEGenerator",
    "HypotheticalDocument",
    "HyDEConfig",
    "HyDEMode",
    # Fusion
    "ReciprocalRankFusion",
    "FusionConfig",
    "FusionMethod",
    # Query Expansion
    "QueryExpander",
    "ExpandedQuery",
    "ExpansionStrategy",
    # Multi-Query
    "MultiQueryRetriever",
    "QueryVariation",
    # Compression
    "ContextualCompressor",
    "CompressedChunk",
    "CompressionStrategy",
    # Caching
    "SemanticCache",
    "CacheEntry",
    "CacheStrategy",
]
