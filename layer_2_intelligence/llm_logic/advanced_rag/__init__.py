"""
Module 110: Advanced RAG Retrieval
==================================

Advanced retrieval strategies for RAG systems including:
- Hybrid search (dense + sparse)
- Re-ranking with cross-encoders
- Query expansion and rewriting
- Hypothetical Document Embeddings (HyDE)
- Contextual compression
- Reciprocal Rank Fusion

Author: Veritaxis AI
Date: November 2025
Version: 1.0.0
"""

from .core import (
    AdvancedRAGRetriever,
    RetrievalStrategy,
    RetrievalResult,
    SearchConfig
)

from .hybrid_search import (
    HybridSearchEngine,
    DenseRetriever,
    SparseRetriever,
    FusionMethod
)

from .reranking import (
    Reranker,
    CrossEncoderReranker,
    RerankerConfig,
    RerankedResult
)

from .query_expansion import (
    QueryExpander,
    ExpansionStrategy,
    ExpandedQuery,
    QueryRewriter
)

from .hyde import (
    HyDEGenerator,
    HypotheticalDocument,
    HyDEConfig
)

from .contextual_compression import (
    ContextualCompressor,
    CompressionStrategy,
    CompressedChunk
)

from .fusion import (
    ResultFuser,
    ReciprocalRankFusion,
    FusionConfig
)

__all__ = [
    # Core
    "AdvancedRAGRetriever",
    "RetrievalStrategy",
    "RetrievalResult",
    "SearchConfig",
    
    # Hybrid Search
    "HybridSearchEngine",
    "DenseRetriever",
    "SparseRetriever",
    "FusionMethod",
    
    # Re-ranking
    "Reranker",
    "CrossEncoderReranker",
    "RerankerConfig",
    "RerankedResult",
    
    # Query Expansion
    "QueryExpander",
    "ExpansionStrategy",
    "ExpandedQuery",
    "QueryRewriter",
    
    # HyDE
    "HyDEGenerator",
    "HypotheticalDocument",
    "HyDEConfig",
    
    # Contextual Compression
    "ContextualCompressor",
    "CompressionStrategy",
    "CompressedChunk",
    
    # Fusion
    "ResultFuser",
    "ReciprocalRankFusion",
    "FusionConfig",
]

__version__ = "1.0.0"
