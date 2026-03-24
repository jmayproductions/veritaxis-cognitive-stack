"""
RAG Package - Retrieval-Augmented Generation Pipeline.

This package provides a complete RAG implementation with:
- Document chunking and preprocessing
- Semantic retrieval
- Context-aware generation
- Citation tracking
- Hybrid search (semantic + keyword)

Components:
- chunker: Document chunking strategies
- retriever: Retrieval orchestration
- pipeline: End-to-end RAG pipeline
- reranker: Result reranking
"""

from .chunker import (
    TextChunker,
    ChunkingStrategy,
    Chunk,
)

from .retriever import (
    Retriever,
    RetrievalResult,
    RetrievalConfig,
)

from .pipeline import (
    RAGPipeline,
    RAGConfig,
    RAGResponse,
)

__all__ = [
    "TextChunker",
    "ChunkingStrategy",
    "Chunk",
    "Retriever",
    "RetrievalResult",
    "RetrievalConfig",
    "RAGPipeline",
    "RAGConfig",
    "RAGResponse",
]
