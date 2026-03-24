"""
Re-ranking retrieved results with cross-encoder models for improved relevance.
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum


class RerankerType(Enum):
    """Available re-ranker types."""
    CROSS_ENCODER = "cross_encoder"  # Bi-encoder for query-doc pairs
    LLM_BASED = "llm_based"  # Use LLM for relevance scoring
    LEARNED = "learned"  # Learned ranking model
    HEURISTIC = "heuristic"  # Rule-based scoring


@dataclass
class RerankerConfig:
    """Configuration for re-ranking."""
    reranker_type: RerankerType = RerankerType.CROSS_ENCODER
    model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"  # Default model
    batch_size: int = 32
    max_length: int = 512
    normalize_scores: bool = True
    score_threshold: float = 0.0  # Filter below this score


@dataclass
class RerankedResult:
    """Single re-ranked result."""
    chunk: str
    score: float  # Re-ranker score
    original_score: float  # Original retrieval score
    metadata: Dict[str, Any]
    rank: int
    score_delta: float  # Change from original score


class Reranker:
    """Base re-ranker interface."""
    
    def rerank(
        self,
        query: str,
        chunks: List[str],
        metadata: Optional[List[Dict[str, Any]]] = None,
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Re-rank chunks by relevance to query.
        
        Args:
            query: Search query
            chunks: Retrieved chunks to re-rank
            metadata: Associated metadata
            top_k: Number of results to return
            
        Returns:
            Re-ranked results with scores
        """
        raise NotImplementedError


class CrossEncoderReranker(Reranker):
    """
    Cross-encoder based re-ranker.
    
    Uses bi-encoder architecture to score query-document pairs directly.
    More accurate than separate embeddings but slower.
    """
    
    def __init__(self, config: Optional[RerankerConfig] = None):
        self.config = config or RerankerConfig()
        self._model = None
    
    @property
    def model(self):
        """Lazy load cross-encoder model."""
        if self._model is None:
            self._model = self._load_model()
        return self._model
    
    def _load_model(self):
        """
        Load cross-encoder model.
        
        Note: This is a placeholder. In production, you'd use:
        - sentence-transformers CrossEncoder
        - Custom fine-tuned model
        - API-based re-ranker (Cohere, etc.)
        """
        # Placeholder for model loading
        # from sentence_transformers import CrossEncoder
        # return CrossEncoder(self.config.model_name)
        return None
    
    def _score_pairs(
        self,
        query: str,
        chunks: List[str]
    ) -> List[float]:
        """
        Score query-chunk pairs using cross-encoder model.
        
        Args:
            query: Search query
            chunks: Document chunks
            
        Returns:
            Relevance scores (0-1)
        """
        if self.model is None:
            # Fallback to heuristics when no model
            return self._heuristic_scores(query, chunks)
        
        try:
            # Create query-chunk pairs
            pairs = [[query, chunk] for chunk in chunks]
            
            # Score with cross-encoder model
            # Model outputs logits or probabilities
            scores = self.model.predict(pairs, batch_size=self.config.batch_size)
            
            # Convert to list if needed
            if hasattr(scores, 'tolist'):
                scores = scores.tolist()
            
            # Apply sigmoid if scores are logits (outside 0-1 range)
            if any(abs(s) > 1.0 for s in scores):
                import math
                scores = [1.0 / (1.0 + math.exp(-s)) for s in scores]
            
        except Exception as e:
            logger.warning(f"Cross-encoder scoring failed: {e}, using heuristics")
            scores = self._heuristic_scores(query, chunks)
        
        # Normalize if requested
        if self.config.normalize_scores and scores:
            max_score = max(scores)
            min_score = min(scores)
            score_range = max_score - min_score
            
            if score_range > 0:
                scores = [
                    (s - min_score) / score_range
                    for s in scores
                ]
        
        return scores
    
    def _heuristic_scores(self, query: str, chunks: List[str]) -> List[float]:
        """
        Fallback heuristic scoring based on:
        - Term overlap
        - Chunk length
        - Query term positions
        """
        query_terms = set(query.lower().split())
        scores = []
        
        for chunk in chunks:
            chunk_lower = chunk.lower()
            chunk_terms = set(chunk_lower.split())
            
            # Term overlap ratio
            overlap = len(query_terms.intersection(chunk_terms))
            overlap_score = overlap / len(query_terms) if query_terms else 0.0
            
            # Position bonus (earlier matches are better)
            position_score = 0.0
            for term in query_terms:
                if term in chunk_lower:
                    # Find first occurrence
                    pos = chunk_lower.index(term)
                    # Normalize by chunk length
                    position_score += (1.0 - pos / len(chunk_lower))
            position_score /= len(query_terms) if query_terms else 1.0
            
            # Length penalty (very short or very long chunks)
            length_score = 1.0
            if len(chunk) < 50:
                length_score = len(chunk) / 50.0
            elif len(chunk) > 1000:
                length_score = 1000.0 / len(chunk)
            
            # Combined score
            score = (overlap_score * 0.5 + position_score * 0.3 + length_score * 0.2)
            scores.append(score)
        
        return scores
    
    def rerank(
        self,
        query: str,
        chunks: List[str],
        metadata: Optional[List[Dict[str, Any]]] = None,
        top_k: Optional[int] = None,
        original_scores: Optional[List[float]] = None
    ) -> List[RerankedResult]:
        """
        Re-rank chunks by relevance.
        
        Args:
            query: Search query
            chunks: Retrieved chunks
            metadata: Associated metadata
            top_k: Number of results
            original_scores: Original retrieval scores
            
        Returns:
            Re-ranked results
        """
        if not chunks:
            return []
        
        # Get reranker scores
        rerank_scores = self._score_pairs(query, chunks)
        
        # Build results
        results = []
        for i, (chunk, score) in enumerate(zip(chunks, rerank_scores)):
            orig_score = original_scores[i] if original_scores else 0.0
            meta = metadata[i] if metadata else {}
            
            # Filter by threshold
            if score < self.config.score_threshold:
                continue
            
            results.append(RerankedResult(
                chunk=chunk,
                score=score,
                original_score=orig_score,
                metadata=meta,
                rank=0,  # Will be set after sorting
                score_delta=score - orig_score
            ))
        
        # Sort by reranker score
        results.sort(key=lambda x: x.score, reverse=True)
        
        # Set ranks
        for rank, result in enumerate(results, start=1):
            result.rank = rank
        
        # Limit results
        if top_k:
            results = results[:top_k]
        
        return results


class LLMReranker(Reranker):
    """
    LLM-based re-ranker.
    
    Uses an LLM to score relevance of query-document pairs.
    More flexible but slower and more expensive.
    """
    
    def __init__(
        self,
        config: Optional[RerankerConfig] = None,
        llm_provider = None
    ):
        """
        Initialize LLM reranker.
        
        Args:
            config: Reranker configuration
            llm_provider: LLM provider instance
        """
        self.config = config or RerankerConfig(reranker_type=RerankerType.LLM_BASED)
        self.llm_provider = llm_provider
    
    def _score_with_llm(
        self,
        query: str,
        chunk: str
    ) -> float:
        """
        Score a query-chunk pair with LLM.
        
        Returns:
            Relevance score (0-1)
        """
        if self.llm_provider is None:
            # Fallback to heuristic
            return self._heuristic_score(query, chunk)
        
        prompt = f"""Rate the relevance of the following document to the query on a scale of 0-10.

Query: {query}

Document: {chunk}

Respond with only a number between 0 and 10."""
        
        try:
            # Use LLM to score (placeholder)
            # response = self.llm_provider.complete(prompt)
            # score = float(response.content.strip()) / 10.0
            score = self._heuristic_score(query, chunk)
            return max(0.0, min(1.0, score))
        except Exception:
            return self._heuristic_score(query, chunk)
    
    def _heuristic_score(self, query: str, chunk: str) -> float:
        """Fallback heuristic scoring."""
        query_terms = set(query.lower().split())
        chunk_terms = set(chunk.lower().split())
        
        if not query_terms:
            return 0.0
        
        overlap = len(query_terms.intersection(chunk_terms))
        return overlap / len(query_terms)
    
    def rerank(
        self,
        query: str,
        chunks: List[str],
        metadata: Optional[List[Dict[str, Any]]] = None,
        top_k: Optional[int] = None,
        original_scores: Optional[List[float]] = None
    ) -> List[RerankedResult]:
        """Re-rank using LLM."""
        if not chunks:
            return []
        
        results = []
        
        for i, chunk in enumerate(chunks):
            score = self._score_with_llm(query, chunk)
            orig_score = original_scores[i] if original_scores else 0.0
            meta = metadata[i] if metadata else {}
            
            if score < self.config.score_threshold:
                continue
            
            results.append(RerankedResult(
                chunk=chunk,
                score=score,
                original_score=orig_score,
                metadata=meta,
                rank=0,
                score_delta=score - orig_score
            ))
        
        # Sort and rank
        results.sort(key=lambda x: x.score, reverse=True)
        for rank, result in enumerate(results, start=1):
            result.rank = rank
        
        if top_k:
            results = results[:top_k]
        
        return results


def create_reranker(
    reranker_type: str = "cross_encoder",
    config: Optional[RerankerConfig] = None,
    **kwargs
) -> Reranker:
    """
    Factory function to create reranker.
    
    Args:
        reranker_type: Type of reranker ("cross_encoder", "llm", etc.)
        config: Reranker configuration
        **kwargs: Additional arguments
        
    Returns:
        Reranker instance
    """
    if reranker_type == "cross_encoder":
        return CrossEncoderReranker(config)
    elif reranker_type == "llm" or reranker_type == "llm_based":
        return LLMReranker(config, llm_provider=kwargs.get('llm_provider'))
    else:
        raise ValueError(f"Unknown reranker type: {reranker_type}")
            
            # Term overlap score
            overlap = len(query_terms & chunk_terms)
            overlap_score = overlap / len(query_terms) if query_terms else 0.0
            
            # Position score (earlier matches = higher score)
            position_score = 0.0
            for term in query_terms:
                if term in chunk_lower:
                    pos = chunk_lower.index(term)
                    # Inverse position score (earlier = higher)
                    position_score += 1.0 / (1 + pos / 100)
            
            position_score /= len(query_terms) if query_terms else 1.0
            
            # Length penalty (very long or very short chunks penalized)
            optimal_length = 200
            length = len(chunk.split())
            length_score = 1.0 - abs(length - optimal_length) / optimal_length
            length_score = max(0.0, length_score)
            
            # Combine scores
            final_score = (
                overlap_score * 0.5 +
                position_score * 0.3 +
                length_score * 0.2
            )
            
            scores.append(final_score)
        
        return scores
    
    def rerank(
        self,
        query: str,
        chunks: List[str],
        metadata: Optional[List[Dict[str, Any]]] = None,
        original_scores: Optional[List[float]] = None,
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Re-rank chunks using cross-encoder.
        
        Args:
            query: Search query
            chunks: Chunks to re-rank
            metadata: Chunk metadata
            original_scores: Original retrieval scores
            top_k: Number of results to return
            
        Returns:
            Re-ranked results
        """
        if not chunks:
            return []
        
        # Score all pairs
        scores = self._score_pairs(query, chunks)
        
        # Create results
        metadata = metadata or [{} for _ in chunks]
        original_scores = original_scores or [0.0] * len(chunks)
        
        results = []
        for i, (chunk, score) in enumerate(zip(chunks, scores)):
            # Filter by threshold
            if score < self.config.score_threshold:
                continue
            
            results.append({
                "chunk": chunk,
                "score": score,
                "original_score": original_scores[i],
                "metadata": metadata[i],
                "score_delta": score - original_scores[i]
            })
        
        # Sort by re-ranker score
        results.sort(key=lambda x: x["score"], reverse=True)
        
        # Add ranks
        for rank, r in enumerate(results):
            r["rank"] = rank
        
        # Limit to top_k
        if top_k:
            results = results[:top_k]
        
        return results
    
    def batch_rerank(
        self,
        queries: List[str],
        chunks_list: List[List[str]],
        top_k: Optional[int] = None
    ) -> List[List[Dict[str, Any]]]:
        """Re-rank multiple query-chunk sets."""
        return [
            self.rerank(query, chunks, top_k=top_k)
            for query, chunks in zip(queries, chunks_list)
        ]


class LLMBasedReranker(Reranker):
    """
    Use LLM to score relevance.
    Slower but potentially more accurate for complex queries.
    """
    
    def __init__(self, llm_scorer: Optional[Any] = None):
        self.llm_scorer = llm_scorer
    
    def rerank(
        self,
        query: str,
        chunks: List[str],
        metadata: Optional[List[Dict[str, Any]]] = None,
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Re-rank using LLM."""
        if self.llm_scorer is None:
            # Fallback to heuristic
            cross_encoder = CrossEncoderReranker()
            return cross_encoder.rerank(query, chunks, metadata, top_k=top_k)
        
        # Score with LLM (placeholder)
        scores = []
        for chunk in chunks:
            # Prompt LLM to score relevance
            prompt = f"""
On a scale of 0 to 1, how relevant is this text to the query?

Query: {query}

Text: {chunk[:500]}

Score (0-1):"""
            
            # Get score from LLM (placeholder)
            score = 0.5  # Placeholder
            scores.append(score)
        
        # Format results
        metadata = metadata or [{} for _ in chunks]
        results = [
            {
                "chunk": chunk,
                "score": score,
                "metadata": meta,
                "rank": i
            }
            for i, (chunk, score, meta) in enumerate(zip(chunks, scores, metadata))
        ]
        
        # Sort and limit
        results.sort(key=lambda x: x["score"], reverse=True)
        
        if top_k:
            results = results[:top_k]
        
        return results
