"""
RAG Interfaces - Protocol Definitions
=======================================

Defines protocols (interfaces) for Retrieval-Augmented Generation (RAG) systems.

These protocols enable:
- Type-safe contracts for RAG component implementations
- Document retrieval and indexing
- Reranking and relevance scoring
- Complete RAG pipeline orchestration

Protocols defined:
1. IRetriever - Document/chunk retrieval
2. IIndexer - Document indexing and embedding
3. IReranker - Result reranking and filtering
4. IRAGPipeline - End-to-end RAG orchestration

Usage:
    from S_TIER_LLM_CORE.interfaces import IRetriever
    
    class MyRetriever:
        async def retrieve(self, query: str, top_k: int) -> List[RetrievedDocument]:
            # Implementation
            pass
    
    # Type checking ensures protocol compliance
    retriever: IRetriever = MyRetriever()
"""

from typing import Protocol, Dict, List, Any, Optional, Union, Callable, AsyncIterable
from dataclasses import dataclass
from enum import Enum
from datetime import datetime


# ═══════════════════════════════════════════════════════════════════════════
# Data Structures
# ═══════════════════════════════════════════════════════════════════════════

class IndexType(Enum):
    """Type of index"""
    DENSE_VECTOR = "dense_vector"          # Dense embeddings (FAISS, Pinecone)
    SPARSE_VECTOR = "sparse_vector"        # Sparse embeddings (BM25, SPLADE)
    HYBRID = "hybrid"                      # Combination of dense + sparse
    GRAPH = "graph"                        # Knowledge graph
    FULL_TEXT = "full_text"                # Traditional text search


class RerankingStrategy(Enum):
    """Reranking strategy"""
    CROSS_ENCODER = "cross_encoder"        # Cross-encoder model
    MMR = "mmr"                            # Maximal Marginal Relevance
    DIVERSITY = "diversity"                # Diversity-based
    RELEVANCE = "relevance"                # Pure relevance
    COMBINED = "combined"                  # Multiple strategies


class ChunkingStrategy(Enum):
    """Document chunking strategy"""
    FIXED_SIZE = "fixed_size"              # Fixed token/char count
    SENTENCE = "sentence"                  # Sentence boundaries
    PARAGRAPH = "paragraph"                # Paragraph boundaries
    SEMANTIC = "semantic"                  # Semantic similarity
    RECURSIVE = "recursive"                # Recursive splitting
    MARKDOWN = "markdown"                  # Markdown structure


@dataclass
class DocumentChunk:
    """Single chunk of a document"""
    chunk_id: str
    document_id: str
    content: str
    metadata: Dict[str, Any]
    start_char: int
    end_char: int
    embedding: Optional[List[float]] = None


@dataclass
class RetrievedDocument:
    """Document retrieved by retriever"""
    document_id: str
    content: str
    score: float
    metadata: Dict[str, Any]
    chunk_id: Optional[str] = None
    highlights: Optional[List[str]] = None


@dataclass
class IndexedDocument:
    """Document stored in index"""
    document_id: str
    content: str
    chunks: List[DocumentChunk]
    metadata: Dict[str, Any]
    indexed_at: datetime
    embeddings_computed: bool


@dataclass
class RerankResult:
    """Result from reranking"""
    document_id: str
    content: str
    original_score: float
    rerank_score: float
    final_score: float
    metadata: Dict[str, Any]


@dataclass
class RAGContext:
    """Context assembled for RAG generation"""
    query: str
    retrieved_documents: List[RetrievedDocument]
    reranked_documents: List[RerankResult]
    context_text: str
    metadata: Dict[str, Any]


@dataclass
class RAGResult:
    """Complete RAG pipeline result"""
    query: str
    answer: str
    context: RAGContext
    sources: List[str]
    confidence: float
    metrics: Dict[str, Any]
    timestamp: datetime


# ═══════════════════════════════════════════════════════════════════════════
# Retriever Interface
# ═══════════════════════════════════════════════════════════════════════════

class IRetriever(Protocol):
    """
    Protocol for document retrieval.
    
    Retrieves relevant documents/chunks based on queries.
    Supports vector similarity, keyword search, and hybrid approaches.
    """
    
    async def retrieve(
        self,
        query: str,
        top_k: int = 10,
        filters: Optional[Dict[str, Any]] = None,
        min_score: float = 0.0,
    ) -> List[RetrievedDocument]:
        """
        Retrieve relevant documents.
        
        Args:
            query: Search query
            top_k: Number of documents to retrieve
            filters: Metadata filters (e.g., {"source": "wiki", "year": 2024})
            min_score: Minimum relevance score
        
        Returns:
            List of retrieved documents with scores
        """
        ...
    
    async def retrieve_by_ids(
        self,
        document_ids: List[str],
    ) -> List[RetrievedDocument]:
        """
        Retrieve specific documents by ID.
        
        Args:
            document_ids: Document IDs to retrieve
        
        Returns:
            List of documents
        """
        ...
    
    async def retrieve_similar(
        self,
        document_id: str,
        top_k: int = 5,
    ) -> List[RetrievedDocument]:
        """
        Find similar documents to a given document.
        
        Args:
            document_id: Reference document
            top_k: Number of similar documents
        
        Returns:
            Similar documents
        """
        ...
    
    def get_index_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the index.
        
        Returns:
            Index statistics (doc count, size, etc.)
        """
        ...
    
    async def hybrid_retrieve(
        self,
        query: str,
        top_k: int = 10,
        dense_weight: float = 0.7,
        sparse_weight: float = 0.3,
    ) -> List[RetrievedDocument]:
        """
        Hybrid retrieval combining dense and sparse methods.
        
        Args:
            query: Search query
            top_k: Number of results
            dense_weight: Weight for dense retrieval
            sparse_weight: Weight for sparse retrieval
        
        Returns:
            Hybrid retrieval results
        """
        ...


# ═══════════════════════════════════════════════════════════════════════════
# Indexer Interface
# ═══════════════════════════════════════════════════════════════════════════

class IIndexer(Protocol):
    """
    Protocol for document indexing.
    
    Handles document ingestion, chunking, embedding, and index building.
    """
    
    async def add_documents(
        self,
        documents: List[Dict[str, Any]],
        chunking_strategy: ChunkingStrategy = ChunkingStrategy.FIXED_SIZE,
        chunk_size: int = 512,
        chunk_overlap: int = 50,
    ) -> List[str]:
        """
        Add documents to index.
        
        Args:
            documents: Documents to add (each with 'content' and optional metadata)
            chunking_strategy: How to chunk documents
            chunk_size: Size of chunks (tokens or chars)
            chunk_overlap: Overlap between chunks
        
        Returns:
            List of document IDs
        """
        ...
    
    async def update_document(
        self,
        document_id: str,
        content: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """
        Update an existing document.
        
        Args:
            document_id: Document to update
            content: New content (if updating)
            metadata: New metadata (merged with existing)
        
        Returns:
            True if updated successfully
        """
        ...
    
    async def delete_documents(
        self,
        document_ids: List[str],
    ) -> int:
        """
        Delete documents from index.
        
        Args:
            document_ids: Documents to delete
        
        Returns:
            Number of documents deleted
        """
        ...
    
    async def rebuild_index(
        self,
        force: bool = False,
    ) -> Dict[str, Any]:
        """
        Rebuild the entire index.
        
        Args:
            force: Force rebuild even if index is healthy
        
        Returns:
            Rebuild statistics
        """
        ...
    
    async def compute_embeddings(
        self,
        document_ids: Optional[List[str]] = None,
    ) -> int:
        """
        Compute/recompute embeddings for documents.
        
        Args:
            document_ids: Specific documents (all if None)
        
        Returns:
            Number of embeddings computed
        """
        ...
    
    def get_document(
        self,
        document_id: str,
    ) -> Optional[IndexedDocument]:
        """
        Get indexed document by ID.
        
        Args:
            document_id: Document identifier
        
        Returns:
            Indexed document or None
        """
        ...
    
    def get_index_type(self) -> IndexType:
        """
        Get the type of index.
        
        Returns:
            Index type
        """
        ...


# ═══════════════════════════════════════════════════════════════════════════
# Reranker Interface
# ═══════════════════════════════════════════════════════════════════════════

class IReranker(Protocol):
    """
    Protocol for result reranking.
    
    Reranks retrieved documents for better relevance and diversity.
    """
    
    async def rerank(
        self,
        query: str,
        documents: List[RetrievedDocument],
        top_k: Optional[int] = None,
        strategy: RerankingStrategy = RerankingStrategy.RELEVANCE,
    ) -> List[RerankResult]:
        """
        Rerank retrieved documents.
        
        Args:
            query: Original query
            documents: Documents to rerank
            top_k: Number to return (all if None)
            strategy: Reranking strategy
        
        Returns:
            Reranked results
        """
        ...
    
    async def compute_relevance(
        self,
        query: str,
        document: str,
    ) -> float:
        """
        Compute relevance score for query-document pair.
        
        Args:
            query: Query string
            document: Document string
        
        Returns:
            Relevance score (0.0 to 1.0)
        """
        ...
    
    async def diversify(
        self,
        documents: List[RetrievedDocument],
        lambda_param: float = 0.5,
        top_k: int = 10,
    ) -> List[RerankResult]:
        """
        Apply MMR-based diversity to results.
        
        Args:
            documents: Documents to diversify
            lambda_param: Trade-off between relevance and diversity
            top_k: Number of diverse results
        
        Returns:
            Diversified results
        """
        ...
    
    async def filter_by_threshold(
        self,
        documents: List[RetrievedDocument],
        min_score: float = 0.5,
    ) -> List[RetrievedDocument]:
        """
        Filter documents by score threshold.
        
        Args:
            documents: Documents to filter
            min_score: Minimum score to keep
        
        Returns:
            Filtered documents
        """
        ...
    
    def get_reranking_model_info(self) -> Dict[str, Any]:
        """
        Get information about reranking model.
        
        Returns:
            Model information (name, type, parameters)
        """
        ...


# ═══════════════════════════════════════════════════════════════════════════
# RAG Pipeline Interface
# ═══════════════════════════════════════════════════════════════════════════

class IRAGPipeline(Protocol):
    """
    Protocol for end-to-end RAG pipeline.
    
    Orchestrates retrieval, reranking, context assembly, and generation.
    """
    
    async def query(
        self,
        query: str,
        top_k: int = 5,
        rerank: bool = True,
        filters: Optional[Dict[str, Any]] = None,
    ) -> RAGResult:
        """
        Execute complete RAG query.
        
        Args:
            query: User query
            top_k: Number of context documents
            rerank: Whether to rerank results
            filters: Metadata filters
        
        Returns:
            Complete RAG result with answer
        """
        ...
    
    async def retrieve_context(
        self,
        query: str,
        top_k: int = 10,
        rerank: bool = True,
    ) -> RAGContext:
        """
        Retrieve and assemble context without generation.
        
        Args:
            query: Query string
            top_k: Number of documents
            rerank: Whether to rerank
        
        Returns:
            Assembled context
        """
        ...
    
    async def generate_with_context(
        self,
        query: str,
        context: RAGContext,
        system_prompt: Optional[str] = None,
    ) -> str:
        """
        Generate answer using provided context.
        
        Args:
            query: User query
            context: Pre-assembled context
            system_prompt: Optional system prompt override
        
        Returns:
            Generated answer
        """
        ...
    
    async def stream_query(
        self,
        query: str,
        top_k: int = 5,
        rerank: bool = True,
    ) -> AsyncIterable[str]:
        """
        Stream RAG response.
        
        Args:
            query: User query
            top_k: Number of context documents
            rerank: Whether to rerank
        
        Yields:
            Generated tokens
        """
        ...
    
    def set_retriever(
        self,
        retriever: Any,  # IRetriever
    ) -> None:
        """
        Set the retriever component.
        
        Args:
            retriever: Retriever instance
        """
        ...
    
    def set_reranker(
        self,
        reranker: Any,  # IReranker
    ) -> None:
        """
        Set the reranker component.
        
        Args:
            reranker: Reranker instance
        """
        ...
    
    def get_pipeline_config(self) -> Dict[str, Any]:
        """
        Get pipeline configuration.
        
        Returns:
            Configuration dictionary
        """
        ...
    
    async def evaluate(
        self,
        test_queries: List[Dict[str, Any]],
        metrics: List[str] = ["accuracy", "relevance"],
    ) -> Dict[str, float]:
        """
        Evaluate pipeline on test queries.
        
        Args:
            test_queries: List of {"query": str, "expected_answer": str, "relevant_docs": List[str]}
            metrics: Metrics to compute
        
        Returns:
            Evaluation metrics
        """
        ...


# Import for streaming support
from typing import AsyncIterable


__all__ = [
    # Enums
    "IndexType",
    "RerankingStrategy",
    "ChunkingStrategy",
    # Data structures
    "DocumentChunk",
    "RetrievedDocument",
    "IndexedDocument",
    "RerankResult",
    "RAGContext",
    "RAGResult",
    # Protocols
    "IRetriever",
    "IIndexer",
    "IReranker",
    "IRAGPipeline",
]
