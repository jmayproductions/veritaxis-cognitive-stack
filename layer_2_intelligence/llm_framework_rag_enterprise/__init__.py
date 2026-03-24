"""
RAG Enterprise - Enhanced RAG System

Integrated from rag_system - production-grade RAG with enterprise features.

Features:
  • Advanced document indexing
  • Semantic search & retrieval
  • Multi-modal RAG support
  • Context windowing
  • Query rewriting
  • Hybrid search (vector + keyword)
  • Answer synthesis
  • Source attribution

Components:
  • Document Ingestion - PDF, DOCX, TXT, HTML
  • Chunking Strategies - Fixed, semantic, recursive
  • Vector Storage - FAISS, ChromaDB, Pinecone
  • Retrieval - Top-k, MMR, similarity threshold
  • Reranking - Cross-encoder, LLM-based

Use Cases:
  • Enterprise knowledge bases
  • Document Q&A systems
  • Customer support bots
  • Research assistants
"""

__version__ = "1.0.0"

# Core RAG pipeline
try:
    from .rag_pipeline import RAGPipeline, RAGConfig
except ImportError:
    RAGPipeline = None

# Document processing
try:
    from .document_processor import DocumentProcessor, Document
except ImportError:
    DocumentProcessor = None

# Chunking
try:
    from .chunker import Chunker, ChunkingStrategy
except ImportError:
    Chunker = None

# Retrieval
try:
    from .retriever import Retriever, RetrievalConfig
except ImportError:
    Retriever = None

# Reranking
try:
    from .reranker import Reranker, RerankingStrategy
except ImportError:
    Reranker = None


def get_rag_pipeline(config=None):
    """Get a configured RAG pipeline."""
    if RAGPipeline is None:
        raise ImportError("RAGPipeline not available")
    return RAGPipeline(config or RAGConfig())


def get_retriever(config=None):
    """Get a retriever instance."""
    if Retriever is None:
        raise ImportError("Retriever not available")
    return Retriever(config or RetrievalConfig())


__all__ = [
    # Core
    "RAGPipeline",
    "RAGConfig",
    # Document Processing
    "DocumentProcessor",
    "Document",
    # Chunking
    "Chunker",
    "ChunkingStrategy",
    # Retrieval
    "Retriever",
    "RetrievalConfig",
    # Reranking
    "Reranker",
    "RerankingStrategy",
    # Factory functions
    "get_rag_pipeline",
    "get_retriever",
]
