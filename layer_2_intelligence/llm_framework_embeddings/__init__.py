"""
Embeddings Package - Vector Embeddings for Semantic Search and RAG.

This package provides embedding generation and management with support for:
- Multiple embedding models (sentence-transformers, OpenAI, Cohere)
- Semantic caching
- Batch processing
- Dimension reduction
"""

from .manager import (
    EmbeddingManager,
    EmbeddingModel,
    EmbeddingConfig,
    EmbeddingResult,
)

from .cache import (
    EmbeddingCache,
    SemanticCache,
)

__all__ = [
    "EmbeddingManager",
    "EmbeddingModel",
    "EmbeddingConfig",
    "EmbeddingResult",
    "EmbeddingCache",
    "SemanticCache",
]
