"""
Core retrieval orchestrator for advanced RAG strategies.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Callable
from enum import Enum
import time
from datetime import datetime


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
class SearchConfig:
    """Configuration for retrieval operations."""
    strategy: RetrievalStrategy = RetrievalStrategy.HYBRID_RERANK
    top_k: int = 10  # Initial retrieval
    rerank_top_k: int = 5  # After re-ranking
    dense_weight: float = 0.7  # For hybrid fusion
    sparse_weight: float = 0.3
    enable_query_expansion: bool = True
    enable_compression: bool = True
    compression_threshold: float = 0.3  # Remove chunks below this relevance
    hyde_samples: int = 3  # Number of hypothetical docs
    timeout_seconds: float = 30.0
    
    # Vector store configs
    vector_store_type: str = "chromadb"  # chromadb, faiss, mongodb
    collection_name: str = "default"
    
    # Performance
    use_cache: bool = True
    parallel_retrieval: bool = True


@dataclass
class RetrievalResult:
    """Result from retrieval operation."""
    query: str
    chunks: List[Dict[str, Any]]
    scores: List[float]
    metadata: List[Dict[str, Any]]
    strategy_used: RetrievalStrategy
    
    # Performance metrics
    retrieval_time: float
    total_candidates: int
    reranked: bool = False
    compressed: bool = False
    
    # Provenance
    source_stores: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)
    
    def get_top_k(self, k: int) -> List[Dict[str, Any]]:
        """Get top k results."""
        return [
            {
                "chunk": self.chunks[i],
                "score": self.scores[i],
                "metadata": self.metadata[i]
            }
            for i in range(min(k, len(self.chunks)))
        ]
    
    def get_combined_context(self, separator: str = "\n\n---\n\n") -> str:
        """Combine all chunks into single context."""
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
            retrieval_time=self.retrieval_time,
            total_candidates=self.total_candidates,
            reranked=self.reranked,
            compressed=True,
            source_stores=self.source_stores,
            timestamp=self.timestamp
        )


class AdvancedRAGRetriever:
    """
    Main orchestrator for advanced RAG retrieval strategies.
    
    Coordinates hybrid search, re-ranking, query expansion, HyDE,
    and contextual compression to achieve optimal retrieval quality.
    """
    
    def __init__(
        self,
        config: Optional[SearchConfig] = None,
        vector_stores: Optional[Dict[str, Any]] = None
    ):
        self.config = config or SearchConfig()
        self.vector_stores = vector_stores or {}
        
        # Lazy-loaded components
        self._hybrid_engine = None
        self._reranker = None
        self._query_expander = None
        self._hyde_generator = None
        self._compressor = None
        self._fuser = None
        
        # Performance tracking
        self.retrieval_stats = {
            "total_queries": 0,
            "avg_retrieval_time": 0.0,
            "strategy_counts": {},
            "cache_hits": 0
        }
        
        # Simple cache
        self._cache = {} if self.config.use_cache else None
    
    @property
    def hybrid_engine(self):
        """Lazy load hybrid search engine."""
        if self._hybrid_engine is None:
            from .hybrid_search import HybridSearchEngine
            self._hybrid_engine = HybridSearchEngine(
                vector_stores=self.vector_stores,
                dense_weight=self.config.dense_weight,
                sparse_weight=self.config.sparse_weight
            )
        return self._hybrid_engine
    
    @property
    def reranker(self):
        """Lazy load re-ranker."""
        if self._reranker is None:
            from .reranking import CrossEncoderReranker
            self._reranker = CrossEncoderReranker()
        return self._reranker
    
    @property
    def query_expander(self):
        """Lazy load query expander."""
        if self._query_expander is None:
            from .query_expansion import QueryExpander
            self._query_expander = QueryExpander()
        return self._query_expander
    
    @property
    def hyde_generator(self):
        """Lazy load HyDE generator."""
        if self._hyde_generator is None:
            from .hyde import HyDEGenerator
            self._hyde_generator = HyDEGenerator()
        return self._hyde_generator
    
    @property
    def compressor(self):
        """Lazy load contextual compressor."""
        if self._compressor is None:
            from .contextual_compression import ContextualCompressor
            self._compressor = ContextualCompressor()
        return self._compressor
    
    @property
    def fuser(self):
        """Lazy load result fuser."""
        if self._fuser is None:
            from .fusion import ReciprocalRankFusion
            self._fuser = ReciprocalRankFusion()
        return self._fuser
    
    def retrieve(
        self,
        query: str,
        config_override: Optional[SearchConfig] = None
    ) -> RetrievalResult:
        """
        Main retrieval method - routes to appropriate strategy.
        
        Args:
            query: User query
            config_override: Override default config for this query
            
        Returns:
            RetrievalResult with chunks, scores, and metadata
        """
        config = config_override or self.config
        start_time = time.time()
        
        # Check cache
        if self._cache is not None:
            cache_key = f"{query}:{config.strategy.value}:{config.top_k}"
            if cache_key in self._cache:
                self.retrieval_stats["cache_hits"] += 1
                return self._cache[cache_key]
        
        # Query expansion (optional)
        processed_query = query
        if config.enable_query_expansion:
            expanded = self.query_expander.expand(query)
            processed_query = expanded.combined_query
        
        # Route to strategy
        strategy_map = {
            RetrievalStrategy.DENSE_ONLY: self._dense_retrieval,
            RetrievalStrategy.SPARSE_ONLY: self._sparse_retrieval,
            RetrievalStrategy.HYBRID: self._hybrid_retrieval,
            RetrievalStrategy.HYDE: self._hyde_retrieval,
            RetrievalStrategy.RERANK: self._rerank_retrieval,
            RetrievalStrategy.HYBRID_RERANK: self._hybrid_rerank_retrieval,
            RetrievalStrategy.COMPRESSED: self._compressed_retrieval,
        }
        
        retrieval_fn = strategy_map.get(config.strategy, self._hybrid_rerank_retrieval)
        result = retrieval_fn(processed_query, config)
        
        # Add timing
        result.retrieval_time = time.time() - start_time
        
        # Update stats
        self._update_stats(result)
        
        # Cache result
        if self._cache is not None:
            self._cache[cache_key] = result
        
        return result
    
    def _dense_retrieval(self, query: str, config: SearchConfig) -> RetrievalResult:
        """Pure vector similarity search."""
        results = self.hybrid_engine.dense_search(query, top_k=config.top_k)
        
        return RetrievalResult(
            query=query,
            chunks=[r["chunk"] for r in results],
            scores=[r["score"] for r in results],
            metadata=[r["metadata"] for r in results],
            strategy_used=RetrievalStrategy.DENSE_ONLY,
            retrieval_time=0.0,
            total_candidates=len(results),
            source_stores=list(self.vector_stores.keys())
        )
    
    def _sparse_retrieval(self, query: str, config: SearchConfig) -> RetrievalResult:
        """BM25 keyword search."""
        results = self.hybrid_engine.sparse_search(query, top_k=config.top_k)
        
        return RetrievalResult(
            query=query,
            chunks=[r["chunk"] for r in results],
            scores=[r["score"] for r in results],
            metadata=[r["metadata"] for r in results],
            strategy_used=RetrievalStrategy.SPARSE_ONLY,
            retrieval_time=0.0,
            total_candidates=len(results),
            source_stores=list(self.vector_stores.keys())
        )
    
    def _hybrid_retrieval(self, query: str, config: SearchConfig) -> RetrievalResult:
        """Dense + Sparse fusion."""
        results = self.hybrid_engine.hybrid_search(
            query,
            top_k=config.top_k,
            dense_weight=config.dense_weight,
            sparse_weight=config.sparse_weight
        )
        
        return RetrievalResult(
            query=query,
            chunks=[r["chunk"] for r in results],
            scores=[r["score"] for r in results],
            metadata=[r["metadata"] for r in results],
            strategy_used=RetrievalStrategy.HYBRID,
            retrieval_time=0.0,
            total_candidates=len(results),
            source_stores=list(self.vector_stores.keys())
        )
    
    def _hyde_retrieval(self, query: str, config: SearchConfig) -> RetrievalResult:
        """Hypothetical Document Embeddings."""
        # Generate hypothetical documents
        hyp_docs = self.hyde_generator.generate(query, num_samples=config.hyde_samples)
        
        # Search with each hypothetical doc
        all_results = []
        for doc in hyp_docs:
            results = self.hybrid_engine.dense_search(doc.content, top_k=config.top_k)
            all_results.extend(results)
        
        # Fuse results
        fused = self.fuser.fuse(all_results, top_k=config.top_k)
        
        return RetrievalResult(
            query=query,
            chunks=[r["chunk"] for r in fused],
            scores=[r["score"] for r in fused],
            metadata=[r["metadata"] for r in fused],
            strategy_used=RetrievalStrategy.HYDE,
            retrieval_time=0.0,
            total_candidates=len(all_results),
            source_stores=list(self.vector_stores.keys())
        )
    
    def _rerank_retrieval(self, query: str, config: SearchConfig) -> RetrievalResult:
        """Dense search + re-ranking."""
        # Initial retrieval (get more candidates)
        initial_results = self.hybrid_engine.dense_search(
            query,
            top_k=config.top_k * 2  # Over-retrieve
        )
        
        # Re-rank
        reranked = self.reranker.rerank(
            query=query,
            chunks=[r["chunk"] for r in initial_results],
            metadata=[r["metadata"] for r in initial_results],
            top_k=config.rerank_top_k
        )
        
        return RetrievalResult(
            query=query,
            chunks=[r["chunk"] for r in reranked],
            scores=[r["score"] for r in reranked],
            metadata=[r["metadata"] for r in reranked],
            strategy_used=RetrievalStrategy.RERANK,
            retrieval_time=0.0,
            total_candidates=len(initial_results),
            reranked=True,
            source_stores=list(self.vector_stores.keys())
        )
    
    def _hybrid_rerank_retrieval(self, query: str, config: SearchConfig) -> RetrievalResult:
        """Hybrid search + re-ranking (best quality)."""
        # Hybrid retrieval (over-retrieve)
        initial_results = self.hybrid_engine.hybrid_search(
            query,
            top_k=config.top_k * 2,
            dense_weight=config.dense_weight,
            sparse_weight=config.sparse_weight
        )
        
        # Re-rank
        reranked = self.reranker.rerank(
            query=query,
            chunks=[r["chunk"] for r in initial_results],
            metadata=[r["metadata"] for r in initial_results],
            top_k=config.rerank_top_k
        )
        
        return RetrievalResult(
            query=query,
            chunks=[r["chunk"] for r in reranked],
            scores=[r["score"] for r in reranked],
            metadata=[r["metadata"] for r in reranked],
            strategy_used=RetrievalStrategy.HYBRID_RERANK,
            retrieval_time=0.0,
            total_candidates=len(initial_results),
            reranked=True,
            source_stores=list(self.vector_stores.keys())
        )
    
    def _compressed_retrieval(self, query: str, config: SearchConfig) -> RetrievalResult:
        """Hybrid + rerank + compression."""
        # Get initial results
        result = self._hybrid_rerank_retrieval(query, config)
        
        # Compress
        if config.enable_compression:
            compressed = self.compressor.compress(
                query=query,
                chunks=result.chunks,
                metadata=result.metadata,
                threshold=config.compression_threshold
            )
            
            result.chunks = [c["chunk"] for c in compressed]
            result.scores = [c["relevance"] for c in compressed]
            result.metadata = [c["metadata"] for c in compressed]
            result.compressed = True
        
        return result
    
    def _update_stats(self, result: RetrievalResult):
        """Update performance statistics."""
        self.retrieval_stats["total_queries"] += 1
        
        # Running average
        n = self.retrieval_stats["total_queries"]
        old_avg = self.retrieval_stats["avg_retrieval_time"]
        self.retrieval_stats["avg_retrieval_time"] = (
            (old_avg * (n - 1) + result.retrieval_time) / n
        )
        
        # Strategy counts
        strategy = result.strategy_used.value
        self.retrieval_stats["strategy_counts"][strategy] = (
            self.retrieval_stats["strategy_counts"].get(strategy, 0) + 1
        )
    
    def get_stats(self) -> Dict[str, Any]:
        """Get retrieval statistics."""
        return {
            **self.retrieval_stats,
            "cache_size": len(self._cache) if self._cache else 0,
            "cache_hit_rate": (
                self.retrieval_stats["cache_hits"] / self.retrieval_stats["total_queries"]
                if self.retrieval_stats["total_queries"] > 0 else 0.0
            )
        }
    
    def clear_cache(self):
        """Clear retrieval cache."""
        if self._cache is not None:
            self._cache.clear()
