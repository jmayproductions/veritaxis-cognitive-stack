"""
Hybrid Multimodal Search

Combines multiple query modalities and search strategies for optimal retrieval.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple
from enum import Enum

from mayskull.cognition.multimodal import ContentType
from mayskull.rag.multimodal.modal_indexer import MultimodalIndexer
from mayskull.rag.multimodal.modal_retriever import ModalRetriever, RetrievalMode
from mayskull.rag.multimodal.vision_search import VisionSearch, VisualSearchResult
from mayskull.rag.multimodal.audio_search import AudioSearch, AudioSearchResult


class FusionStrategy(Enum):
    """Result fusion strategies."""
    WEIGHTED_SUM = "weighted_sum"
    MAX_SCORE = "max_score"
    RECIPROCAL_RANK = "reciprocal_rank"
    BORDA_COUNT = "borda_count"


@dataclass
class HybridQuery:
    """Hybrid multimodal query."""
    text_query: Optional[Tuple[str, List[float]]] = None
    image_query: Optional[Tuple[bytes, List[float]]] = None
    audio_query: Optional[Tuple[bytes, List[float]]] = None
    video_query: Optional[Tuple[bytes, List[float]]] = None
    weights: Optional[Dict[ContentType, float]] = None
    target_types: Optional[List[ContentType]] = None


@dataclass
class HybridResult:
    """Hybrid search result."""
    doc_id: str
    content_type: ContentType
    fused_score: float
    rank: int
    component_scores: Dict[str, float]
    metadata: Dict[str, Any]
    matched_keywords: List[str]


class HybridSearch:
    """
    Hybrid multimodal search.
    
    Combines multiple query modalities:
    - Text + Image queries
    - Text + Audio queries
    - Multiple simultaneous queries
    - Weighted fusion of results
    
    Example:
        hybrid_search = HybridSearch(indexer, retriever)
        
        # Text + Image query
        results = hybrid_search.search_hybrid(
            text_query=("red sports car", text_embedding),
            image_query=(image_bytes, image_embedding),
            weights={ContentType.TEXT: 0.6, ContentType.IMAGE: 0.4},
            target_types=[ContentType.IMAGE],
            top_k=10
        )
        
        # Multi-modal with fusion
        results = hybrid_search.search_multimodal(
            queries=[
                (text_embedding, ContentType.TEXT, 0.5),
                (image_embedding, ContentType.IMAGE, 0.3),
                (audio_embedding, ContentType.AUDIO, 0.2)
            ],
            top_k=10
        )
    """
    
    def __init__(
        self,
        indexer: MultimodalIndexer,
        retriever: ModalRetriever
    ):
        """
        Initialize hybrid search.
        
        Args:
            indexer: Multimodal indexer
            retriever: Modal retriever
        """
        self.indexer = indexer
        self.retriever = retriever
        self.vision_search = VisionSearch(indexer, retriever)
        self.audio_search = AudioSearch(indexer, retriever)
        self._search_stats = {
            "total_searches": 0,
            "by_fusion_strategy": {},
            "avg_components": 0
        }
    
    def search_hybrid(
        self,
        text_query: Optional[Tuple[str, List[float]]] = None,
        image_query: Optional[Tuple[bytes, List[float]]] = None,
        audio_query: Optional[Tuple[bytes, List[float]]] = None,
        weights: Optional[Dict[ContentType, float]] = None,
        target_types: Optional[List[ContentType]] = None,
        top_k: int = 10,
        fusion_strategy: FusionStrategy = FusionStrategy.WEIGHTED_SUM
    ) -> List[HybridResult]:
        """
        Hybrid multimodal search.
        
        Args:
            text_query: Optional (text, embedding) tuple
            image_query: Optional (image_bytes, embedding) tuple
            audio_query: Optional (audio_bytes, embedding) tuple
            weights: Optional weights per modality
            target_types: Target content types
            top_k: Number of results
            fusion_strategy: Result fusion strategy
        
        Returns:
            List of fused hybrid results
        """
        self._search_stats["total_searches"] += 1
        self._search_stats["by_fusion_strategy"][fusion_strategy] = \
            self._search_stats["by_fusion_strategy"].get(fusion_strategy, 0) + 1
        
        # Build query components
        query_components = []
        
        if text_query:
            query_components.append((
                text_query[1],
                ContentType.TEXT,
                weights.get(ContentType.TEXT, 1.0) if weights else 1.0
            ))
        
        if image_query:
            query_components.append((
                image_query[1],
                ContentType.IMAGE,
                weights.get(ContentType.IMAGE, 1.0) if weights else 1.0
            ))
        
        if audio_query:
            query_components.append((
                audio_query[1],
                ContentType.AUDIO,
                weights.get(ContentType.AUDIO, 1.0) if weights else 1.0
            ))
        
        if not query_components:
            return []
        
        self._search_stats["avg_components"] = len(query_components)
        
        # Retrieve using multimodal fusion
        retrieval_results = self.retriever.retrieve_multimodal(
            queries=query_components,
            target_types=target_types,
            top_k=top_k
        )
        
        # Apply fusion strategy
        if fusion_strategy != FusionStrategy.WEIGHTED_SUM:
            retrieval_results = self._apply_fusion_strategy(
                retrieval_results,
                query_components,
                fusion_strategy
            )
        
        # Convert to hybrid results
        hybrid_results = []
        for result in retrieval_results:
            hybrid_results.append(HybridResult(
                doc_id=result.doc_id,
                content_type=result.content_type,
                fused_score=result.similarity_score,
                rank=result.rank,
                component_scores={"fused": result.similarity_score},
                metadata=result.metadata,
                matched_keywords=result.matched_keywords
            ))
        
        return hybrid_results
    
    def search_text_image(
        self,
        text: str,
        text_embedding: List[float],
        image_embedding: Optional[List[float]] = None,
        text_weight: float = 0.6,
        image_weight: float = 0.4,
        top_k: int = 10
    ) -> List[HybridResult]:
        """
        Search with text and optional image query.
        
        Args:
            text: Text query
            text_embedding: Text embedding
            image_embedding: Optional image embedding
            text_weight: Weight for text query
            image_weight: Weight for image query
            top_k: Number of results
        
        Returns:
            List of hybrid results
        """
        weights = {ContentType.TEXT: text_weight}
        
        query_args = {"text_query": (text, text_embedding)}
        
        if image_embedding:
            weights[ContentType.IMAGE] = image_weight
            query_args["image_query"] = (b"", image_embedding)
        
        return self.search_hybrid(
            **query_args,
            weights=weights,
            target_types=[ContentType.IMAGE, ContentType.VIDEO],
            top_k=top_k
        )
    
    def search_text_audio(
        self,
        text: str,
        text_embedding: List[float],
        audio_embedding: Optional[List[float]] = None,
        text_weight: float = 0.7,
        audio_weight: float = 0.3,
        top_k: int = 10
    ) -> List[HybridResult]:
        """
        Search with text and optional audio query.
        
        Args:
            text: Text query
            text_embedding: Text embedding
            audio_embedding: Optional audio embedding
            text_weight: Weight for text query
            audio_weight: Weight for audio query
            top_k: Number of results
        
        Returns:
            List of hybrid results
        """
        weights = {ContentType.TEXT: text_weight}
        
        query_args = {"text_query": (text, text_embedding)}
        
        if audio_embedding:
            weights[ContentType.AUDIO] = audio_weight
            query_args["audio_query"] = (b"", audio_embedding)
        
        return self.search_hybrid(
            **query_args,
            weights=weights,
            target_types=[ContentType.AUDIO, ContentType.VIDEO],
            top_k=top_k
        )
    
    def search_multimodal_fusion(
        self,
        queries: List[Tuple[List[float], ContentType, float]],
        target_types: Optional[List[ContentType]] = None,
        top_k: int = 10,
        fusion_strategy: FusionStrategy = FusionStrategy.WEIGHTED_SUM
    ) -> List[HybridResult]:
        """
        Search with multiple modalities using fusion.
        
        Args:
            queries: List of (embedding, content_type, weight) tuples
            target_types: Target content types
            top_k: Number of results
            fusion_strategy: Fusion strategy
        
        Returns:
            List of fused hybrid results
        """
        self._search_stats["total_searches"] += 1
        self._search_stats["by_fusion_strategy"][fusion_strategy] = \
            self._search_stats["by_fusion_strategy"].get(fusion_strategy, 0) + 1
        
        # Retrieve using multimodal fusion
        retrieval_results = self.retriever.retrieve_multimodal(
            queries=queries,
            target_types=target_types,
            top_k=top_k
        )
        
        # Apply fusion strategy
        if fusion_strategy != FusionStrategy.WEIGHTED_SUM:
            retrieval_results = self._apply_fusion_strategy(
                retrieval_results,
                queries,
                fusion_strategy
            )
        
        # Convert to hybrid results
        hybrid_results = []
        for result in retrieval_results:
            hybrid_results.append(HybridResult(
                doc_id=result.doc_id,
                content_type=result.content_type,
                fused_score=result.similarity_score,
                rank=result.rank,
                component_scores={"fused": result.similarity_score},
                metadata=result.metadata,
                matched_keywords=result.matched_keywords
            ))
        
        return hybrid_results
    
    def search_with_filters(
        self,
        query_embedding: List[float],
        query_type: ContentType,
        filters: Dict[str, Any],
        top_k: int = 10
    ) -> List[HybridResult]:
        """
        Search with metadata filters.
        
        Args:
            query_embedding: Query embedding
            query_type: Query content type
            filters: Metadata filters (key-value pairs)
            top_k: Number of results
        
        Returns:
            List of filtered hybrid results
        """
        # First retrieve without filters (get more candidates)
        from mayskull.rag.multimodal.modal_retriever import RetrievalConfig
        
        config = RetrievalConfig(top_k=top_k * 5)
        retrieval_results = self.retriever.retrieve(
            query_embedding=query_embedding,
            query_type=query_type,
            config=config
        )
        
        # Apply filters
        filtered_results = []
        for result in retrieval_results:
            entry = self.indexer.get_document(result.doc_id)
            if not entry:
                continue
            
            # Check all filters
            matches = True
            for key, value in filters.items():
                if key not in entry.metadata.custom:
                    matches = False
                    break
                
                if entry.metadata.custom[key] != value:
                    matches = False
                    break
            
            if matches:
                filtered_results.append(result)
        
        # Take top-k
        filtered_results = filtered_results[:top_k]
        
        # Convert to hybrid results
        hybrid_results = []
        for rank, result in enumerate(filtered_results, 1):
            hybrid_results.append(HybridResult(
                doc_id=result.doc_id,
                content_type=result.content_type,
                fused_score=result.similarity_score,
                rank=rank,
                component_scores={"similarity": result.similarity_score},
                metadata=result.metadata,
                matched_keywords=result.matched_keywords
            ))
        
        return hybrid_results
    
    def search_similar_to_collection(
        self,
        doc_ids: List[str],
        target_types: Optional[List[ContentType]] = None,
        top_k: int = 10
    ) -> List[HybridResult]:
        """
        Find documents similar to a collection.
        
        Args:
            doc_ids: Collection of document IDs
            target_types: Target content types
            top_k: Number of results
        
        Returns:
            List of similar documents
        """
        if not doc_ids:
            return []
        
        # Get embeddings for all documents
        query_components = []
        for doc_id in doc_ids:
            entry = self.indexer.get_document(doc_id)
            if entry:
                query_components.append((
                    entry.embedding,
                    entry.content_type,
                    1.0 / len(doc_ids)  # Equal weight
                ))
        
        if not query_components:
            return []
        
        # Retrieve similar
        retrieval_results = self.retriever.retrieve_multimodal(
            queries=query_components,
            target_types=target_types,
            top_k=top_k + len(doc_ids)  # Extra to filter out self
        )
        
        # Filter out source documents
        doc_id_set = set(doc_ids)
        filtered = [r for r in retrieval_results if r.doc_id not in doc_id_set][:top_k]
        
        # Convert to hybrid results
        hybrid_results = []
        for result in filtered:
            hybrid_results.append(HybridResult(
                doc_id=result.doc_id,
                content_type=result.content_type,
                fused_score=result.similarity_score,
                rank=result.rank,
                component_scores={"collection_similarity": result.similarity_score},
                metadata=result.metadata,
                matched_keywords=result.matched_keywords
            ))
        
        return hybrid_results
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get search statistics.
        
        Returns:
            Statistics dictionary
        """
        stats = self._search_stats.copy()
        stats["vision_stats"] = self.vision_search.get_statistics()
        stats["audio_stats"] = self.audio_search.get_statistics()
        return stats
    
    def _apply_fusion_strategy(
        self,
        results: List,
        queries: List,
        strategy: FusionStrategy
    ) -> List:
        """Apply fusion strategy to results."""
        if strategy == FusionStrategy.MAX_SCORE:
            return self._max_score_fusion(results)
        elif strategy == FusionStrategy.RECIPROCAL_RANK:
            return self._reciprocal_rank_fusion(results, queries)
        elif strategy == FusionStrategy.BORDA_COUNT:
            return self._borda_count_fusion(results, queries)
        
        return results
    
    def _max_score_fusion(self, results: List) -> List:
        """Use maximum score across queries."""
        # Already have max scores from multimodal retrieval
        return results
    
    def _reciprocal_rank_fusion(self, results: List, queries: List) -> List:
        """Use reciprocal rank fusion."""
        # RRF: score = sum(1 / (k + rank))
        k = 60  # Standard RRF constant
        
        rrf_scores = {}
        for result in results:
            rrf_scores[result.doc_id] = 1.0 / (k + result.rank)
        
        # Re-sort by RRF scores
        sorted_results = sorted(
            results,
            key=lambda r: rrf_scores[r.doc_id],
            reverse=True
        )
        
        # Update scores and ranks
        for rank, result in enumerate(sorted_results, 1):
            result.rank = rank
            result.similarity_score = rrf_scores[result.doc_id]
        
        return sorted_results
    
    def _borda_count_fusion(self, results: List, queries: List) -> List:
        """Use Borda count fusion."""
        # Borda: score = sum(n - rank)
        n = len(results)
        
        borda_scores = {}
        for result in results:
            borda_scores[result.doc_id] = n - result.rank + 1
        
        # Re-sort by Borda scores
        sorted_results = sorted(
            results,
            key=lambda r: borda_scores[r.doc_id],
            reverse=True
        )
        
        # Update scores and ranks
        for rank, result in enumerate(sorted_results, 1):
            result.rank = rank
            result.similarity_score = borda_scores[result.doc_id] / n
        
        return sorted_results
