"""
Cross-Modal Retrieval Engine

Retrieves documents across modalities using embeddings and similarity.
Supports text → image, image → text, audio → text, etc.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple
from enum import Enum
import math

from mayskull.cognition.multimodal import ContentType
from mayskull.rag.multimodal.modal_indexer import MultimodalIndexer, IndexEntry


class SimilarityMetric(Enum):
    """Similarity computation metrics."""
    COSINE = "cosine"
    EUCLIDEAN = "euclidean"
    DOT_PRODUCT = "dot_product"


class RetrievalMode(Enum):
    """Retrieval modes."""
    UNIMODAL = "unimodal"        # Same modality
    CROSS_MODAL = "cross_modal"   # Different modality
    MULTIMODAL = "multimodal"     # Multiple modalities


@dataclass
class RetrievalResult:
    """Result from retrieval."""
    doc_id: str
    content_type: ContentType
    similarity_score: float
    rank: int
    metadata: Dict[str, Any]
    matched_keywords: List[str]
    retrieval_mode: RetrievalMode


@dataclass
class RetrievalConfig:
    """Configuration for retrieval."""
    metric: SimilarityMetric = SimilarityMetric.COSINE
    top_k: int = 10
    min_similarity: float = 0.5
    enable_reranking: bool = True
    boost_keywords: bool = True
    keyword_boost: float = 0.1
    filter_content_types: Optional[List[ContentType]] = None


class ModalRetriever:
    """
    Cross-modal retrieval engine.
    
    Retrieves documents across modalities using embeddings:
    - Text → Image: Find images matching text description
    - Image → Text: Find documents describing image
    - Audio → Text: Find transcripts matching audio
    - Video → All: Find related content
    
    Example:
        retriever = ModalRetriever(indexer)
        
        # Text query → Find images
        results = retriever.retrieve(
            query_embedding=text_embedding,
            target_types=[ContentType.IMAGE],
            top_k=5
        )
        
        # Image query → Find similar images
        results = retriever.retrieve(
            query_embedding=image_embedding,
            target_types=[ContentType.IMAGE],
            top_k=10
        )
        
        # Cross-modal with keywords
        results = retriever.retrieve(
            query_embedding=text_embedding,
            query_keywords={"dog", "playing", "outdoor"},
            target_types=[ContentType.IMAGE, ContentType.VIDEO]
        )
    """
    
    def __init__(self, indexer: MultimodalIndexer):
        """
        Initialize retriever.
        
        Args:
            indexer: Multimodal indexer to search
        """
        self.indexer = indexer
        self._retrieval_stats = {
            "total_queries": 0,
            "by_mode": {},
            "avg_similarity": 0.0
        }
    
    def retrieve(
        self,
        query_embedding: List[float],
        query_type: Optional[ContentType] = None,
        query_keywords: Optional[List[str]] = None,
        target_types: Optional[List[ContentType]] = None,
        config: Optional[RetrievalConfig] = None
    ) -> List[RetrievalResult]:
        """
        Retrieve documents matching query.
        
        Args:
            query_embedding: Query embedding vector
            query_type: Type of query content
            query_keywords: Optional keywords for boosting
            target_types: Target content types to search
            config: Retrieval configuration
        
        Returns:
            List of retrieval results
        """
        config = config or RetrievalConfig()
        self._retrieval_stats["total_queries"] += 1
        
        # Determine retrieval mode
        mode = self._determine_mode(query_type, target_types)
        self._retrieval_stats["by_mode"][mode] = self._retrieval_stats["by_mode"].get(mode, 0) + 1
        
        # Get candidate documents
        candidates = self._get_candidates(target_types)
        
        if not candidates:
            return []
        
        # Compute similarities
        results = []
        for entry in candidates:
            similarity = self._compute_similarity(
                query_embedding,
                entry.embedding,
                config.metric
            )
            
            # Apply keyword boosting
            matched_keywords = []
            if config.boost_keywords and query_keywords:
                keyword_set = set(kw.lower() for kw in query_keywords)
                matched_keywords = list(entry.keywords & keyword_set)
                if matched_keywords:
                    similarity += config.keyword_boost * len(matched_keywords)
            
            # Filter by minimum similarity
            if similarity >= config.min_similarity:
                results.append((entry, similarity, matched_keywords))
        
        # Sort by similarity
        results.sort(key=lambda x: x[1], reverse=True)
        
        # Take top-k
        results = results[:config.top_k]
        
        # Rerank if enabled
        if config.enable_reranking and len(results) > 1:
            results = self._rerank(results, query_embedding)
        
        # Create retrieval results
        retrieval_results = []
        for rank, (entry, similarity, matched_kw) in enumerate(results, 1):
            retrieval_results.append(RetrievalResult(
                doc_id=entry.doc_id,
                content_type=entry.content_type,
                similarity_score=similarity,
                rank=rank,
                metadata=entry.metadata.custom,
                matched_keywords=matched_kw,
                retrieval_mode=mode
            ))
        
        # Update stats
        if retrieval_results:
            avg_sim = sum(r.similarity_score for r in retrieval_results) / len(retrieval_results)
            self._retrieval_stats["avg_similarity"] = avg_sim
        
        return retrieval_results
    
    def retrieve_similar(
        self,
        doc_id: str,
        top_k: int = 10,
        same_type_only: bool = False
    ) -> List[RetrievalResult]:
        """
        Find documents similar to given document.
        
        Args:
            doc_id: Document ID
            top_k: Number of results
            same_type_only: Only return same content type
        
        Returns:
            List of similar documents
        """
        # Get source document
        entry = self.indexer.get_document(doc_id)
        if not entry:
            return []
        
        # Determine target types
        target_types = [entry.content_type] if same_type_only else None
        
        # Retrieve similar
        config = RetrievalConfig(top_k=top_k + 1)  # +1 to exclude self
        results = self.retrieve(
            query_embedding=entry.embedding,
            query_type=entry.content_type,
            target_types=target_types,
            config=config
        )
        
        # Filter out self
        return [r for r in results if r.doc_id != doc_id][:top_k]
    
    def retrieve_by_example(
        self,
        example_content: bytes,
        example_embedding: List[float],
        example_type: ContentType,
        target_types: Optional[List[ContentType]] = None,
        top_k: int = 10
    ) -> List[RetrievalResult]:
        """
        Retrieve by example (query-by-example).
        
        Args:
            example_content: Example content bytes
            example_embedding: Example embedding
            example_type: Example content type
            target_types: Target types to search
            top_k: Number of results
        
        Returns:
            List of retrieval results
        """
        config = RetrievalConfig(top_k=top_k)
        return self.retrieve(
            query_embedding=example_embedding,
            query_type=example_type,
            target_types=target_types,
            config=config
        )
    
    def retrieve_multimodal(
        self,
        queries: List[Tuple[List[float], ContentType, float]],
        target_types: Optional[List[ContentType]] = None,
        top_k: int = 10
    ) -> List[RetrievalResult]:
        """
        Retrieve using multiple query modalities with fusion.
        
        Args:
            queries: List of (embedding, content_type, weight) tuples
            target_types: Target types to search
            top_k: Number of results
        
        Returns:
            Fused retrieval results
        """
        if not queries:
            return []
        
        # Retrieve for each query
        all_results = []
        for query_emb, query_type, weight in queries:
            config = RetrievalConfig(top_k=top_k * 2)  # Get more for fusion
            results = self.retrieve(
                query_embedding=query_emb,
                query_type=query_type,
                target_types=target_types,
                config=config
            )
            all_results.append((results, weight))
        
        # Fuse results using weighted scoring
        fused_scores = {}
        for results, weight in all_results:
            for result in results:
                doc_id = result.doc_id
                weighted_score = result.similarity_score * weight
                if doc_id in fused_scores:
                    fused_scores[doc_id] = (
                        fused_scores[doc_id][0] + weighted_score,
                        fused_scores[doc_id][1]
                    )
                else:
                    fused_scores[doc_id] = (weighted_score, result)
        
        # Sort by fused scores
        sorted_items = sorted(
            fused_scores.items(),
            key=lambda x: x[1][0],
            reverse=True
        )[:top_k]
        
        # Create fused results
        fused_results = []
        for rank, (doc_id, (score, result)) in enumerate(sorted_items, 1):
            fused_results.append(RetrievalResult(
                doc_id=doc_id,
                content_type=result.content_type,
                similarity_score=score,
                rank=rank,
                metadata=result.metadata,
                matched_keywords=result.matched_keywords,
                retrieval_mode=RetrievalMode.MULTIMODAL
            ))
        
        return fused_results
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get retrieval statistics.
        
        Returns:
            Statistics dictionary
        """
        return self._retrieval_stats.copy()
    
    def _determine_mode(
        self,
        query_type: Optional[ContentType],
        target_types: Optional[List[ContentType]]
    ) -> RetrievalMode:
        """Determine retrieval mode."""
        if not query_type or not target_types:
            return RetrievalMode.MULTIMODAL
        
        if len(target_types) > 1:
            return RetrievalMode.MULTIMODAL
        
        if query_type == target_types[0]:
            return RetrievalMode.UNIMODAL
        
        return RetrievalMode.CROSS_MODAL
    
    def _get_candidates(
        self,
        target_types: Optional[List[ContentType]]
    ) -> List[IndexEntry]:
        """Get candidate documents."""
        if not target_types:
            # Search all types
            return list(self.indexer._indices.values())
        
        candidates = []
        for content_type in target_types:
            candidates.extend(
                self.indexer.search_by_content_type(content_type, limit=1000)
            )
        
        return candidates
    
    def _compute_similarity(
        self,
        vec1: List[float],
        vec2: List[float],
        metric: SimilarityMetric
    ) -> float:
        """Compute similarity between vectors."""
        if metric == SimilarityMetric.COSINE:
            return self._cosine_similarity(vec1, vec2)
        elif metric == SimilarityMetric.EUCLIDEAN:
            return self._euclidean_similarity(vec1, vec2)
        elif metric == SimilarityMetric.DOT_PRODUCT:
            return self._dot_product(vec1, vec2)
        return 0.0
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Compute cosine similarity."""
        if len(vec1) != len(vec2):
            return 0.0
        
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = math.sqrt(sum(a * a for a in vec1))
        norm2 = math.sqrt(sum(b * b for b in vec2))
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def _euclidean_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Compute Euclidean similarity (inverted distance)."""
        if len(vec1) != len(vec2):
            return 0.0
        
        distance = math.sqrt(sum((a - b) ** 2 for a, b in zip(vec1, vec2)))
        return 1.0 / (1.0 + distance)
    
    def _dot_product(self, vec1: List[float], vec2: List[float]) -> float:
        """Compute dot product."""
        if len(vec1) != len(vec2):
            return 0.0
        
        return sum(a * b for a, b in zip(vec1, vec2))
    
    def _rerank(
        self,
        results: List[Tuple[IndexEntry, float, List[str]]],
        query_embedding: List[float]
    ) -> List[Tuple[IndexEntry, float, List[str]]]:
        """
        Rerank results using additional signals.
        
        Uses diversity-aware reranking to avoid redundancy.
        """
        if len(results) <= 1:
            return results
        
        reranked = []
        remaining = results.copy()
        
        # Take top result
        reranked.append(remaining.pop(0))
        
        # Iteratively select diverse results
        while remaining and len(reranked) < len(results):
            best_idx = 0
            best_score = -float('inf')
            
            for idx, (entry, sim, kw) in enumerate(remaining):
                # Compute diversity score (dissimilarity to already selected)
                diversity = sum(
                    1.0 - self._cosine_similarity(entry.embedding, r[0].embedding)
                    for r in reranked
                ) / len(reranked)
                
                # Combined score (70% similarity, 30% diversity)
                combined = 0.7 * sim + 0.3 * diversity
                
                if combined > best_score:
                    best_score = combined
                    best_idx = idx
            
            reranked.append(remaining.pop(best_idx))
        
        return reranked
