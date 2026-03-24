"""
Retriever - Document Retrieval for RAG.

Orchestrates retrieval from vector stores with:
- Multi-source retrieval
- Hybrid search (semantic + keyword)
- Result reranking
- Metadata filtering
- Retrieval caching

Extracted from: llm_logic/retrieval_augmentation.py, llm_logic/adaptive_retrieval.py
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, List, Optional

import numpy as np

logger = logging.getLogger(__name__)


class RetrievalMode(Enum):
    """Retrieval mode options."""
    
    SEMANTIC = "semantic"          # Pure vector similarity
    KEYWORD = "keyword"            # Keyword/BM25 search
    HYBRID = "hybrid"              # Combined semantic + keyword
    MULTI_QUERY = "multi_query"    # Multiple query reformulations


@dataclass
class RetrievalConfig:
    """Configuration for retrieval."""
    
    mode: RetrievalMode = RetrievalMode.SEMANTIC
    top_k: int = 10
    
    # Filtering
    score_threshold: float = 0.0
    metadata_filter: Optional[Dict[str, Any]] = None
    
    # Hybrid search
    semantic_weight: float = 0.7
    keyword_weight: float = 0.3
    
    # Reranking
    enable_reranking: bool = False
    rerank_top_k: int = 5
    
    # Multi-query
    num_query_variations: int = 3
    
    # Caching
    enable_cache: bool = True
    cache_ttl: int = 3600


@dataclass
class RetrievalResult:
    """Result from retrieval operation."""
    
    content: str
    score: float
    rank: int
    
    # Source information
    source: Optional[str] = None
    chunk_index: Optional[int] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Document ID
    doc_id: Optional[str] = None


class Retriever:
    """
    Document retriever for RAG pipelines.
    
    Orchestrates retrieval from one or more vector stores,
    supporting multiple retrieval strategies and result processing.
    
    Example:
        retriever = Retriever(
            vector_store=store,
            embedding_manager=embeddings,
            config=RetrievalConfig(mode=RetrievalMode.HYBRID),
        )
        
        results = await retriever.retrieve("What is machine learning?")
        
        for result in results:
            print(f"[{result.score:.3f}] {result.content[:100]}...")
    """
    
    def __init__(
        self,
        vector_store: Any,  # VectorStore
        embedding_manager: Any,  # EmbeddingManager
        config: Optional[RetrievalConfig] = None,
        reranker: Optional[Callable] = None,
    ):
        self.vector_store = vector_store
        self.embedding_manager = embedding_manager
        self.config = config or RetrievalConfig()
        self.reranker = reranker
        
        # Cache
        self._cache: Dict[str, List[RetrievalResult]] = {}
        
        logger.info(f"Retriever initialized (mode: {self.config.mode.value})")
    
    async def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        filter: Optional[Dict[str, Any]] = None,
        **kwargs,
    ) -> List[RetrievalResult]:
        """
        Retrieve relevant documents for a query.
        
        Args:
            query: Search query
            top_k: Number of results to return
            filter: Metadata filter
            **kwargs: Additional options
        
        Returns:
            List of RetrievalResult objects
        """
        top_k = top_k or self.config.top_k
        filter = filter or self.config.metadata_filter
        
        # Check cache
        cache_key = f"{query}:{top_k}:{filter}"
        if self.config.enable_cache and cache_key in self._cache:
            logger.debug("Retrieval cache hit")
            return self._cache[cache_key]
        
        # Retrieve based on mode
        if self.config.mode == RetrievalMode.SEMANTIC:
            results = await self._semantic_retrieve(query, top_k, filter)
        elif self.config.mode == RetrievalMode.KEYWORD:
            results = await self._keyword_retrieve(query, top_k, filter)
        elif self.config.mode == RetrievalMode.HYBRID:
            results = await self._hybrid_retrieve(query, top_k, filter)
        elif self.config.mode == RetrievalMode.MULTI_QUERY:
            results = await self._multi_query_retrieve(query, top_k, filter)
        else:
            results = await self._semantic_retrieve(query, top_k, filter)
        
        # Apply score threshold
        if self.config.score_threshold > 0:
            results = [r for r in results if r.score >= self.config.score_threshold]
        
        # Rerank if enabled
        if self.config.enable_reranking and self.reranker:
            results = await self._rerank(query, results)
            results = results[:self.config.rerank_top_k]
        
        # Assign final ranks
        for i, result in enumerate(results):
            result.rank = i
        
        # Cache results
        if self.config.enable_cache:
            self._cache[cache_key] = results
        
        logger.debug(f"Retrieved {len(results)} results for query: {query[:50]}...")
        return results
    
    async def _semantic_retrieve(
        self,
        query: str,
        top_k: int,
        filter: Optional[Dict[str, Any]],
    ) -> List[RetrievalResult]:
        """Pure semantic/vector retrieval."""
        # Generate query embedding
        result = await self.embedding_manager.embed(query)
        query_embedding = result.embeddings[0]
        
        # Search vector store
        search_results = await self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k,
            filter=filter,
        )
        
        # Convert to RetrievalResult
        return [
            RetrievalResult(
                content=r.document.content,
                score=r.score,
                rank=r.rank,
                source=r.document.source,
                chunk_index=r.document.chunk_index,
                metadata=r.document.metadata,
                doc_id=r.document.id,
            )
            for r in search_results
        ]
    
    async def _keyword_retrieve(
        self,
        query: str,
        top_k: int,
        filter: Optional[Dict[str, Any]],
    ) -> List[RetrievalResult]:
        """
        Keyword-based retrieval using BM25 or similar.
        
        Falls back to semantic if keyword search not available.
        """
        # Check if vector store supports keyword search
        if hasattr(self.vector_store, 'keyword_search'):
            results = await self.vector_store.keyword_search(
                query=query,
                top_k=top_k,
                filter=filter,
            )
            return [
                RetrievalResult(
                    content=r.document.content,
                    score=r.score,
                    rank=r.rank,
                    source=r.document.source,
                    metadata=r.document.metadata,
                    doc_id=r.document.id,
                )
                for r in results
            ]
        
        # Fall back to semantic
        logger.warning("Keyword search not available, using semantic search")
        return await self._semantic_retrieve(query, top_k, filter)
    
    async def _hybrid_retrieve(
        self,
        query: str,
        top_k: int,
        filter: Optional[Dict[str, Any]],
    ) -> List[RetrievalResult]:
        """
        Hybrid retrieval combining semantic and keyword search.
        
        Uses reciprocal rank fusion to combine results.
        """
        # Get more results from each method
        extended_k = top_k * 2
        
        # Run both searches in parallel
        semantic_task = self._semantic_retrieve(query, extended_k, filter)
        keyword_task = self._keyword_retrieve(query, extended_k, filter)
        
        semantic_results, keyword_results = await asyncio.gather(
            semantic_task, keyword_task
        )
        
        # Combine using reciprocal rank fusion
        combined = self._reciprocal_rank_fusion(
            [semantic_results, keyword_results],
            weights=[self.config.semantic_weight, self.config.keyword_weight],
        )
        
        return combined[:top_k]
    
    async def _multi_query_retrieve(
        self,
        query: str,
        top_k: int,
        filter: Optional[Dict[str, Any]],
    ) -> List[RetrievalResult]:
        """
        Multi-query retrieval with query reformulation.
        
        Generates multiple variations of the query and combines results.
        """
        # Generate query variations
        variations = self._generate_query_variations(query)
        
        # Run retrieval for all variations in parallel
        tasks = [
            self._semantic_retrieve(q, top_k, filter)
            for q in variations
        ]
        
        all_results = await asyncio.gather(*tasks)
        
        # Combine using reciprocal rank fusion
        weights = [1.0] * len(all_results)
        weights[0] = 2.0  # Weight original query higher
        
        combined = self._reciprocal_rank_fusion(all_results, weights)
        
        return combined[:top_k]
    
    def _generate_query_variations(self, query: str) -> List[str]:
        """Generate query variations for multi-query retrieval."""
        variations = [query]  # Original query first
        
        # Simple variations (in production, use LLM for better variations)
        # Variation 1: Question form
        if not query.endswith('?'):
            variations.append(f"What is {query}?")
        
        # Variation 2: Expanded form
        variations.append(f"Explain {query} in detail")
        
        # Variation 3: Alternative phrasing
        words = query.split()
        if len(words) > 2:
            variations.append(' '.join(words[1:] + words[:1]))
        
        return variations[:self.config.num_query_variations + 1]
    
    def _reciprocal_rank_fusion(
        self,
        result_lists: List[List[RetrievalResult]],
        weights: List[float],
        k: int = 60,
    ) -> List[RetrievalResult]:
        """
        Combine multiple result lists using reciprocal rank fusion.
        
        RRF formula: score(d) = sum(w_i / (k + rank_i(d)))
        """
        # Collect all unique documents
        doc_scores: Dict[str, float] = {}
        doc_results: Dict[str, RetrievalResult] = {}
        
        for results, weight in zip(result_lists, weights):
            for rank, result in enumerate(results):
                doc_key = result.doc_id or result.content[:100]
                
                # RRF score contribution
                rrf_score = weight / (k + rank)
                doc_scores[doc_key] = doc_scores.get(doc_key, 0) + rrf_score
                
                # Keep best result object
                if doc_key not in doc_results or result.score > doc_results[doc_key].score:
                    doc_results[doc_key] = result
        
        # Sort by combined score
        sorted_docs = sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Build final results
        final_results = []
        for doc_key, score in sorted_docs:
            result = doc_results[doc_key]
            result.score = score
            final_results.append(result)
        
        return final_results
    
    async def _rerank(
        self,
        query: str,
        results: List[RetrievalResult],
    ) -> List[RetrievalResult]:
        """Rerank results using reranker."""
        if not self.reranker:
            return results
        
        try:
            reranked = await self.reranker(
                query=query,
                documents=[r.content for r in results],
            )
            
            # Apply reranked scores
            for result, new_score in zip(results, reranked):
                result.score = new_score
            
            # Sort by new scores
            results.sort(key=lambda r: r.score, reverse=True)
            
        except Exception as e:
            logger.warning(f"Reranking failed: {e}")
        
        return results
    
    def clear_cache(self) -> None:
        """Clear retrieval cache."""
        self._cache.clear()
        logger.info("Retrieval cache cleared")


class MultiSourceRetriever:
    """
    Retrieve from multiple vector stores.
    
    Useful when documents are split across different collections
    or when combining internal and external knowledge.
    """
    
    def __init__(
        self,
        retrievers: Dict[str, Retriever],
        weights: Optional[Dict[str, float]] = None,
    ):
        self.retrievers = retrievers
        self.weights = weights or {name: 1.0 for name in retrievers}
    
    async def retrieve(
        self,
        query: str,
        top_k: int = 10,
        sources: Optional[List[str]] = None,
        **kwargs,
    ) -> List[RetrievalResult]:
        """
        Retrieve from multiple sources.
        
        Args:
            query: Search query
            top_k: Total results to return
            sources: Specific sources to query (None = all)
            **kwargs: Additional options
        
        Returns:
            Combined and ranked results
        """
        # Select retrievers
        if sources:
            selected = {n: r for n, r in self.retrievers.items() if n in sources}
        else:
            selected = self.retrievers
        
        # Run retrieval in parallel
        tasks = {
            name: retriever.retrieve(query, top_k=top_k, **kwargs)
            for name, retriever in selected.items()
        }
        
        results_by_source = {}
        for name, task in tasks.items():
            results_by_source[name] = await task
        
        # Combine results
        all_results = []
        weights = []
        
        for name, results in results_by_source.items():
            # Tag results with source
            for r in results:
                r.metadata["retrieval_source"] = name
            all_results.append(results)
            weights.append(self.weights.get(name, 1.0))
        
        # Use RRF to combine
        combined = Retriever._reciprocal_rank_fusion(
            None, all_results, weights
        )
        
        return combined[:top_k]


__all__ = [
    "Retriever",
    "MultiSourceRetriever",
    "RetrievalResult",
    "RetrievalConfig",
    "RetrievalMode",
]
