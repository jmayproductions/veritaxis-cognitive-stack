# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Retriever
# ═══════════════════════════════════════════════════════════════════════════════
# Semantic retrieval for RAG systems.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set

from ..core import (
    BaseModule,
    ExecutionContext,
    Result,
    Ok,
    Err,
    CoreException,
)
from .indexer import Chunk


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class RetrievalResult:
    """Result from retrieval."""
    chunk: Chunk
    score: float
    match_type: str = "semantic"


@dataclass
class RetrievalConfig:
    """Configuration for retrieval."""
    top_k: int = 5
    min_score: float = 0.5
    rerank: bool = False
    hybrid_search: bool = False
    hybrid_alpha: float = 0.5  # Balance between semantic and keyword


# ═══════════════════════════════════════════════════════════════════════════════
# RETRIEVER
# ═══════════════════════════════════════════════════════════════════════════════

class Retriever(BaseModule[str, List[RetrievalResult]]):
    """
    Semantic retriever for RAG.
    
    Features:
    - Vector similarity search
    - Keyword search fallback
    - Hybrid search
    - Re-ranking
    
    Example:
        retriever = Retriever(embedder=embed_func)
        retriever.add_chunks(chunks)
        
        async with retriever.lifecycle() as r:
            results = await r.search("What is machine learning?")
    """
    
    MODULE_NAME: ClassVar[str] = "Retriever"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"rag", "retrieval"}
    
    def __init__(
        self,
        embedder: Optional[Callable[[str], Any]] = None,
        reranker: Optional[Callable[[str, List[Chunk]], List[tuple]]] = None,
        config: Optional[RetrievalConfig] = None,
        **kwargs,
    ):
        """
        Initialize the retriever.
        
        Args:
            embedder: Function to generate embeddings
            reranker: Optional reranking function
            config: Retrieval configuration
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._embedder = embedder
        self._reranker = reranker
        self._config = config or RetrievalConfig()
        self._chunks: List[Chunk] = []
        self._vectors: List[List[float]] = []
    
    def set_embedder(self, embedder: Callable[[str], Any]) -> None:
        """Set the embedding function."""
        self._embedder = embedder
    
    def add_chunk(self, chunk: Chunk) -> None:
        """Add a chunk to the index."""
        self._chunks.append(chunk)
        if chunk.embedding:
            self._vectors.append(chunk.embedding)
        else:
            self._vectors.append([])
    
    def add_chunks(self, chunks: List[Chunk]) -> None:
        """Add multiple chunks."""
        for chunk in chunks:
            self.add_chunk(chunk)
    
    def clear(self) -> None:
        """Clear all chunks."""
        self._chunks.clear()
        self._vectors.clear()
    
    async def search(
        self,
        query: str,
        config: Optional[RetrievalConfig] = None,
    ) -> Result[List[RetrievalResult], Exception]:
        """
        Search for relevant chunks.
        
        Args:
            query: Search query
            config: Optional override config
            
        Returns:
            Result containing retrieval results or error
        """
        cfg = config or self._config
        
        try:
            if cfg.hybrid_search:
                return await self._hybrid_search(query, cfg)
            else:
                return await self._semantic_search(query, cfg)
                
        except Exception as e:
            return Err(CoreException(f"Retrieval failed: {e}", cause=e))
    
    async def _semantic_search(
        self,
        query: str,
        config: RetrievalConfig,
    ) -> Result[List[RetrievalResult], Exception]:
        """Perform semantic search."""
        if not self._embedder:
            return Err(CoreException("No embedder configured"))
        
        if not self._chunks:
            return Ok([])
        
        # Get query embedding
        import asyncio
        
        result = self._embedder(query)
        if asyncio.iscoroutine(result):
            query_embedding = await result
        else:
            query_embedding = result
        
        # Normalize query vector
        query_vec = self._normalize(query_embedding)
        
        # Score all chunks
        scored = []
        for i, chunk in enumerate(self._chunks):
            if i < len(self._vectors) and self._vectors[i]:
                chunk_vec = self._normalize(self._vectors[i])
                score = self._cosine_similarity(query_vec, chunk_vec)
                
                if score >= config.min_score:
                    scored.append((chunk, score))
        
        # Sort and limit
        scored.sort(key=lambda x: x[1], reverse=True)
        top_results = scored[:config.top_k]
        
        # Rerank if configured
        if config.rerank and self._reranker and top_results:
            top_results = await self._rerank(query, top_results)
        
        # Build results
        results = [
            RetrievalResult(
                chunk=chunk,
                score=score,
                match_type="semantic",
            )
            for chunk, score in top_results
        ]
        
        return Ok(results)
    
    async def _hybrid_search(
        self,
        query: str,
        config: RetrievalConfig,
    ) -> Result[List[RetrievalResult], Exception]:
        """Perform hybrid semantic + keyword search."""
        # Get semantic results
        semantic_result = await self._semantic_search(query, config)
        if semantic_result.is_err():
            return semantic_result
        
        semantic_results = semantic_result.value
        
        # Get keyword results
        keyword_results = self._keyword_search(query, config)
        
        # Combine with alpha weighting
        chunk_scores: Dict[str, tuple] = {}
        
        for result in semantic_results:
            chunk_id = result.chunk.id
            chunk_scores[chunk_id] = (
                result.chunk,
                result.score * config.hybrid_alpha,
                "semantic",
            )
        
        for chunk, score in keyword_results:
            chunk_id = chunk.id
            if chunk_id in chunk_scores:
                existing_chunk, existing_score, _ = chunk_scores[chunk_id]
                chunk_scores[chunk_id] = (
                    existing_chunk,
                    existing_score + score * (1 - config.hybrid_alpha),
                    "hybrid",
                )
            else:
                chunk_scores[chunk_id] = (
                    chunk,
                    score * (1 - config.hybrid_alpha),
                    "keyword",
                )
        
        # Sort and limit
        sorted_results = sorted(
            chunk_scores.values(),
            key=lambda x: x[1],
            reverse=True,
        )[:config.top_k]
        
        results = [
            RetrievalResult(
                chunk=chunk,
                score=score,
                match_type=match_type,
            )
            for chunk, score, match_type in sorted_results
        ]
        
        return Ok(results)
    
    def _keyword_search(
        self,
        query: str,
        config: RetrievalConfig,
    ) -> List[tuple]:
        """Perform keyword search."""
        query_words = set(query.lower().split())
        results = []
        
        for chunk in self._chunks:
            content_words = set(chunk.content.lower().split())
            overlap = len(query_words & content_words)
            
            if overlap > 0:
                score = overlap / max(len(query_words), 1)
                if score >= config.min_score:
                    results.append((chunk, score))
        
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:config.top_k * 2]  # Get more for hybrid merging
    
    async def _rerank(
        self,
        query: str,
        results: List[tuple],
    ) -> List[tuple]:
        """Rerank results."""
        if not self._reranker:
            return results
        
        chunks = [chunk for chunk, _ in results]
        
        import asyncio
        
        result = self._reranker(query, chunks)
        if asyncio.iscoroutine(result):
            reranked = await result
        else:
            reranked = result
        
        return reranked
    
    def _normalize(self, vec: List[float]) -> List[float]:
        """Normalize vector to unit length."""
        norm = math.sqrt(sum(x * x for x in vec))
        if norm == 0:
            return vec
        return [x / norm for x in vec]
    
    def _cosine_similarity(self, a: List[float], b: List[float]) -> float:
        """Calculate cosine similarity."""
        if len(a) != len(b) or len(a) == 0:
            return 0.0
        return sum(x * y for x, y in zip(a, b))
    
    async def _execute(
        self,
        input: str,
        context: ExecutionContext,
    ) -> Result[List[RetrievalResult], Exception]:
        """Execute via BaseModule interface."""
        return await self.search(input)
