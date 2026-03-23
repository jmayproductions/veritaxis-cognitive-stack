"""
Advanced RAG Adapter
====================

Provides lazy-loading adapter for advanced RAG retrieval strategies including:
- HyDE (Hypothetical Document Embeddings)
- Query Expansion
- Reciprocal Rank Fusion
- Re-ranking
- Hybrid Search (Dense + Sparse)
- Contextual Compression

Wraps llm_logic.advanced_rag module with S_TIER interfaces.
"""

from dataclasses import dataclass
from enum import Enum
from typing import List, Dict, Any, Optional
from .base import BaseAdapter, InitializationError


class RetrievalStrategy(Enum):
    """Available retrieval strategies."""
    DENSE_ONLY = "dense_only"  # Traditional vector search
    SPARSE_ONLY = "sparse_only"  # BM25/keyword search
    HYBRID = "hybrid"  # Dense + Sparse fusion
    HYDE = "hyde"  # Hypothetical Document Embeddings
    RERANK = "rerank"  # Retrieve then re-rank
    HYBRID_RERANK = "hybrid_rerank"  # Hybrid + re-rank (best quality)
    COMPRESSED = "compressed"  # With contextual compression


@dataclass
class RetrievalConfig:
    """Configuration for advanced RAG retrieval."""
    strategy: RetrievalStrategy = RetrievalStrategy.HYBRID_RERANK
    top_k: int = 10  # Initial retrieval count
    rerank_top_k: int = 5  # After re-ranking
    dense_weight: float = 0.7  # For hybrid fusion
    sparse_weight: float = 0.3
    enable_query_expansion: bool = True
    enable_compression: bool = True
    compression_threshold: float = 0.3  # Remove chunks below this relevance
    hyde_samples: int = 3  # Number of hypothetical docs
    timeout_seconds: float = 30.0
    use_cache: bool = True
    parallel_retrieval: bool = True


@dataclass
class RetrievalResult:
    """Result from advanced RAG retrieval."""
    query: str
    chunks: List[str]  # Retrieved text chunks
    scores: List[float]  # Relevance scores
    metadata: List[Dict[str, Any]]  # Chunk metadata
    strategy_used: RetrievalStrategy
    retrieval_time_ms: float
    total_candidates: int
    reranked: bool = False
    compressed: bool = False
    source_stores: List[str] = None
    
    def __post_init__(self):
        if self.source_stores is None:
            self.source_stores = []
    
    def get_top_k(self, k: int) -> List[Dict[str, Any]]:
        """Get top k results as list of dicts."""
        return [
            {
                "chunk": self.chunks[i],
                "score": self.scores[i],
                "metadata": self.metadata[i]
            }
            for i in range(min(k, len(self.chunks)))
        ]
    
    def get_combined_context(self, separator: str = "\n\n---\n\n") -> str:
        """Combine all chunks into single context string."""
        return separator.join(self.chunks)
    
    def filter_by_threshold(self, threshold: float) -> 'RetrievalResult':
        """Filter results below score threshold."""
        filtered = [
            (chunk, score, meta)
            for chunk, score, meta in zip(self.chunks, self.scores, self.metadata)
            if score >= threshold
        ]
        
        if not filtered:
            return self
        
        chunks, scores, metadata = zip(*filtered)
        
        return RetrievalResult(
            query=self.query,
            chunks=list(chunks),
            scores=list(scores),
            metadata=list(metadata),
            strategy_used=self.strategy_used,
            retrieval_time_ms=self.retrieval_time_ms,
            total_candidates=self.total_candidates,
            reranked=self.reranked,
            compressed=self.compressed,
            source_stores=self.source_stores
        )


class AdvancedRAGAdapter(BaseAdapter):
    """
    Adapter for advanced RAG retrieval strategies.
    
    Provides lazy-loading access to:
    - llm_logic.advanced_rag.core.AdvancedRAGRetriever (primary)
    - Fallback to S_TIER_LLM_CORE.rag.advanced if needed
    
    Example:
        ```python
        adapter = AdvancedRAGAdapter(
            retrieval_config=RetrievalConfig(
                strategy=RetrievalStrategy.HYBRID_RERANK,
                top_k=10
            )
        )
        
        # Retrieve with advanced strategies
        result = adapter.retrieve(
            query="What are the benefits of meditation?",
            vector_stores={"main": vector_store}
        )
        
        print(f"Strategy: {result.strategy_used}")
        print(f"Top chunk: {result.chunks[0]}")
        print(f"Relevance: {result.scores[0]:.3f}")
        
        # Get statistics
        stats = adapter.get_statistics()
        print(f"Cache hit rate: {stats['cache_hit_rate']:.1%}")
        ```
    """
    
    def __init__(self, retrieval_config: Optional[RetrievalConfig] = None, **kwargs):
        super().__init__(**kwargs)
        self.retrieval_config = retrieval_config or RetrievalConfig()
    
    def _get_module_name(self) -> str:
        """Primary module to load."""
        return "llm_logic.advanced_rag.core"
    
    def _load_implementation(self):
        """Load advanced RAG retriever implementation."""
        try:
            # Try llm_logic first (most feature-rich)
            from llm_logic.advanced_rag.core import AdvancedRAGRetriever
            
            # Initialize with config
            config_dict = self._convert_config_to_llm_logic()
            return AdvancedRAGRetriever(**config_dict)
            
        except ImportError:
            try:
                # Fallback to S_TIER implementation
                from S_TIER_LLM_CORE.rag.advanced import (
                    HyDEGenerator,
                    ReciprocalRankFusion,
                    QueryExpander
                )
                
                # Return dict of components
                return {
                    "hyde": HyDEGenerator(),
                    "fusion": ReciprocalRankFusion(),
                    "expander": QueryExpander()
                }
                
            except ImportError as e:
                raise ImportError(
                    "Advanced RAG not available. Install with: "
                    "pip install llm-logic OR ensure S_TIER_LLM_CORE.rag.advanced is available"
                ) from e
    
    def _convert_config_to_llm_logic(self) -> Dict[str, Any]:
        """Convert config to llm_logic format."""
        config = self.retrieval_config
        
        return {
            "default_strategy": config.strategy.value,
            "top_k": config.top_k,
            "rerank_top_k": config.rerank_top_k,
            "dense_weight": config.dense_weight,
            "sparse_weight": config.sparse_weight,
            "enable_query_expansion": config.enable_query_expansion,
            "enable_compression": config.enable_compression,
            "compression_threshold": config.compression_threshold,
            "hyde_samples": config.hyde_samples,
            "timeout_seconds": config.timeout_seconds,
            "use_cache": config.use_cache,
            "parallel_retrieval": config.parallel_retrieval
        }
    
    def retrieve(
        self,
        query: str,
        vector_stores: Optional[Dict[str, Any]] = None,
        config_override: Optional[RetrievalConfig] = None
    ) -> RetrievalResult:
        """
        Retrieve relevant chunks using advanced strategies.
        
        Args:
            query: User query to retrieve for
            vector_stores: Dict of vector store instances (optional)
            config_override: Override default config for this query
            
        Returns:
            RetrievalResult with chunks, scores, and metadata
        """
        impl = self._get_implementation()
        
        # Use override or default config
        config = config_override or self.retrieval_config
        
        if hasattr(impl, 'retrieve'):
            # llm_logic implementation
            result = impl.retrieve(query, config_override=config)
            
            return RetrievalResult(
                query=result.query,
                chunks=result.chunks,
                scores=result.scores,
                metadata=result.metadata,
                strategy_used=RetrievalStrategy(result.strategy_used.value),
                retrieval_time_ms=result.retrieval_time * 1000,
                total_candidates=result.total_candidates,
                reranked=result.reranked,
                compressed=result.compressed,
                source_stores=result.source_stores
            )
        else:
            # S_TIER fallback - basic implementation
            return self._fallback_retrieve(query, config)
    
    def _fallback_retrieve(
        self,
        query: str,
        config: RetrievalConfig
    ) -> RetrievalResult:
        """Fallback retrieval using S_TIER components."""
        impl = self._get_implementation()
        
        # Simple HyDE-based retrieval
        if config.strategy == RetrievalStrategy.HYDE:
            hyde_gen = impl.get("hyde")
            hyp_docs = hyde_gen.generate(query, num_samples=config.hyde_samples)
            
            # Simulate retrieval
            chunks = [doc.content for doc in hyp_docs]
            scores = [doc.confidence for doc in hyp_docs]
            metadata = [{"method": "hyde", "query": query} for _ in hyp_docs]
            
            return RetrievalResult(
                query=query,
                chunks=chunks,
                scores=scores,
                metadata=metadata,
                strategy_used=RetrievalStrategy.HYDE,
                retrieval_time_ms=0.0,
                total_candidates=len(hyp_docs),
                reranked=False,
                compressed=False
            )
        
        # Default: return empty result
        return RetrievalResult(
            query=query,
            chunks=[],
            scores=[],
            metadata=[],
            strategy_used=config.strategy,
            retrieval_time_ms=0.0,
            total_candidates=0,
            reranked=False,
            compressed=False
        )
    
    def expand_query(self, query: str, num_expansions: int = 3) -> List[str]:
        """
        Expand query with related terms and variants.
        
        Args:
            query: Original query
            num_expansions: Number of expansions to generate
            
        Returns:
            List of expanded query variants
        """
        impl = self._get_implementation()
        
        if hasattr(impl, 'query_expander'):
            expanded = impl.query_expander.expand(query)
            return expanded.variations[:num_expansions]
        elif isinstance(impl, dict) and "expander" in impl:
            expanded = impl["expander"].expand(query)
            return expanded.variations[:num_expansions]
        
        # Fallback: just return original
        return [query]
    
    def rerank_results(
        self,
        query: str,
        chunks: List[str],
        metadata: List[Dict[str, Any]],
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Re-rank retrieved chunks for better relevance.
        
        Args:
            query: Original query
            chunks: Retrieved text chunks
            metadata: Chunk metadata
            top_k: Number of top results to return
            
        Returns:
            List of re-ranked results with scores
        """
        impl = self._get_implementation()
        
        if hasattr(impl, 'reranker'):
            reranked = impl.reranker.rerank(
                query=query,
                chunks=chunks,
                metadata=metadata,
                top_k=top_k
            )
            return reranked
        
        # Fallback: return original order
        return [
            {"chunk": chunk, "score": 1.0 - (i / len(chunks)), "metadata": meta}
            for i, (chunk, meta) in enumerate(zip(chunks[:top_k], metadata[:top_k]))
        ]
    
    def compress_context(
        self,
        chunks: List[str],
        query: str,
        threshold: float = 0.3
    ) -> List[str]:
        """
        Remove irrelevant parts from chunks.
        
        Args:
            chunks: Text chunks to compress
            query: Query for relevance filtering
            threshold: Minimum relevance threshold
            
        Returns:
            List of compressed chunks
        """
        impl = self._get_implementation()
        
        if hasattr(impl, 'compressor'):
            compressed = impl.compressor.compress(
                chunks=chunks,
                query=query,
                threshold=threshold
            )
            return [c.compressed_text for c in compressed]
        
        # Fallback: return original chunks
        return chunks
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get retrieval statistics.
        
        Returns:
            Dict with cache hits, misses, latencies, etc.
        """
        impl = self._get_implementation()
        
        if hasattr(impl, 'get_stats'):
            return impl.get_stats()
        elif hasattr(impl, 'retrieval_stats'):
            return impl.retrieval_stats
        
        return {
            "cache_hits": 0,
            "cache_misses": 0,
            "total_queries": 0,
            "avg_retrieval_time_ms": 0.0,
            "cache_hit_rate": 0.0
        }
    
    def clear_cache(self):
        """Clear retrieval cache."""
        impl = self._get_implementation()
        
        if hasattr(impl, 'clear_cache'):
            impl.clear_cache()
