# ═══════════════════════════════════════════════════════════════════════════════
# MaySkull - Multimodal Retrieval Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Multimodal Retrieval Engine

Advanced multimodal memory retrieval with cross-modal search.

Features:
- Cross-modal retrieval (text query → images, images → text, etc.)
- Hybrid search combining multiple modalities
- Re-ranking with cross-modal associations
- Temporal-aware retrieval
- Faceted search with modality filters
- Query expansion using associations

Search Modes:
- Single-modal: Search within one modality
- Cross-modal: Query in one modality, retrieve in another
- Multimodal: Fuse multiple query modalities
- Hybrid: Combine keyword + semantic + visual search

Example:
    retriever = MultimodalRetriever(router=memory_router)
    
    # Text → Image search
    results = retriever.retrieve(
        query_text="sunset over mountains",
        target_modalities=[ModalityType.IMAGE],
        top_k=10
    )
    
    # Image → Similar images
    results = retriever.retrieve(
        query_embedding=image_embedding,
        target_modalities=[ModalityType.IMAGE],
        top_k=5
    )
    
    # Multimodal fusion search
    results = retriever.multimodal_search(
        text_query="cooking tutorial",
        image_query=recipe_image,
        target_modalities=[ModalityType.VIDEO],
        fusion_weight={"text": 0.6, "image": 0.4}
    )
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
from uuid import UUID
from datetime import datetime
from enum import Enum
import numpy as np
import logging

from mayskull.multimodal.modality import ModalityType
from mayskull.multimodal.schemas import ModalEmbedding
from .modal_memory_router import (
    ModalMemoryRouter,
    ModalMemoryQuery,
    ModalMemoryResult,
    ModalMemoryEntry,
)
from .modal_associations import CrossModalAssociator

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# Retrieval Configuration
# ═══════════════════════════════════════════════════════════════════════════════

class SearchMode(Enum):
    """Search execution mode."""
    SINGLE_MODAL = "single_modal"  # Search within one modality
    CROSS_MODAL = "cross_modal"  # Query in one, retrieve in another
    MULTIMODAL = "multimodal"  # Fused multimodal query
    HYBRID = "hybrid"  # Combine semantic + keyword + filters


class RerankingStrategy(Enum):
    """Strategy for re-ranking initial results."""
    NONE = "none"
    ASSOCIATION_BOOST = "association_boost"  # Boost associated memories
    TEMPORAL_RECENCY = "temporal_recency"  # Boost recent memories
    DIVERSITY = "diversity"  # Maximize result diversity
    COMBINED = "combined"  # Combine multiple strategies


@dataclass
class RetrievalConfig:
    """Configuration for multimodal retrieval."""
    
    # Search parameters
    search_mode: SearchMode = SearchMode.SINGLE_MODAL
    top_k: int = 10
    similarity_threshold: float = 0.5
    
    # Reranking
    reranking_strategy: RerankingStrategy = RerankingStrategy.ASSOCIATION_BOOST
    reranking_weight: float = 0.3
    
    # Cross-modal settings
    enable_cross_modal: bool = True
    cross_modal_weight: float = 0.3
    max_cross_modal_hops: int = 2  # Follow association chains
    
    # Temporal settings
    enable_temporal_boost: bool = True
    recency_weight: float = 0.2
    
    # Diversity
    enable_diversity: bool = False
    diversity_penalty: float = 0.1  # Penalty for similar results
    
    # Query expansion
    enable_query_expansion: bool = False
    expansion_weight: float = 0.2


@dataclass
class RetrievalResult:
    """Enhanced retrieval result with explanation."""
    
    entries: List[ModalMemoryEntry]
    scores: List[float]
    total_results: int
    query_time_ms: float
    
    # Explanation
    score_breakdown: List[Dict[str, float]] = field(default_factory=list)
    cross_modal_paths: List[List[UUID]] = field(default_factory=list)
    
    # Metadata
    search_mode: Optional[SearchMode] = None
    reranked: bool = False


# ═══════════════════════════════════════════════════════════════════════════════
# Multimodal Retriever
# ═══════════════════════════════════════════════════════════════════════════════

class MultimodalRetriever:
    """
    Advanced multimodal retrieval engine.
    
    Supports cross-modal search, query fusion, and intelligent re-ranking.
    """
    
    def __init__(
        self,
        router: ModalMemoryRouter,
        associator: Optional[CrossModalAssociator] = None,
        config: Optional[RetrievalConfig] = None
    ):
        self.router = router
        self.associator = associator
        self.config = config or RetrievalConfig()
        
        logger.info("MultimodalRetriever initialized")
    
    def retrieve(
        self,
        query_embedding: Optional[ModalEmbedding] = None,
        query_text: Optional[str] = None,
        query_modality: Optional[ModalityType] = None,
        target_modalities: Optional[List[ModalityType]] = None,
        top_k: Optional[int] = None,
        filters: Optional[Dict[str, Any]] = None,
        config: Optional[RetrievalConfig] = None,
    ) -> RetrievalResult:
        """
        Retrieve multimodal memories matching query.
        
        Args:
            query_embedding: Query embedding vector
            query_text: Text query (alternative to embedding)
            query_modality: Modality of query
            target_modalities: Modalities to search
            top_k: Number of results
            filters: Additional filters
            config: Retrieval configuration
        
        Returns:
            RetrievalResult with ranked entries
        """
        start_time = datetime.now()
        config = config or self.config
        top_k = top_k or config.top_k
        
        # Build query
        query = ModalMemoryQuery(
            query_embedding=query_embedding,
            query_text=query_text,
            query_modality=query_modality,
            target_modalities=target_modalities or [],
            top_k=top_k * 2,  # Retrieve more for reranking
            similarity_threshold=config.similarity_threshold,
            include_associations=config.enable_cross_modal,
        )
        
        # Execute search
        base_result = self.router.retrieve(query)
        
        # Rerank if configured
        if config.reranking_strategy != RerankingStrategy.NONE:
            entries, scores = self._rerank(
                base_result.entries,
                base_result.relevance_scores,
                query_embedding,
                config
            )
        else:
            entries = base_result.entries
            scores = base_result.relevance_scores
        
        # Limit to top_k
        entries = entries[:top_k]
        scores = scores[:top_k]
        
        query_time = (datetime.now() - start_time).total_seconds() * 1000
        
        result = RetrievalResult(
            entries=entries,
            scores=scores,
            total_results=base_result.total_results,
            query_time_ms=query_time,
            search_mode=config.search_mode,
            reranked=(config.reranking_strategy != RerankingStrategy.NONE),
        )
        
        logger.debug(
            f"Retrieved {len(entries)} results in {query_time:.2f}ms "
            f"(mode: {config.search_mode.value})"
        )
        
        return result
    
    def _rerank(
        self,
        entries: List[ModalMemoryEntry],
        base_scores: List[float],
        query_embedding: Optional[ModalEmbedding],
        config: RetrievalConfig
    ) -> Tuple[List[ModalMemoryEntry], List[float]]:
        """
        Rerank results using configured strategy.
        
        Returns reordered (entries, scores).
        """
        if not entries:
            return entries, base_scores
        
        # Compute reranking scores
        rerank_scores = []
        
        for i, entry in enumerate(entries):
            base_score = base_scores[i] if i < len(base_scores) else 0.0
            
            # Association boost
            assoc_score = 0.0
            if (config.reranking_strategy in [
                RerankingStrategy.ASSOCIATION_BOOST,
                RerankingStrategy.COMBINED
            ] and self.associator):
                associations = self.associator.get_associations(entry.memory_id)
                assoc_score = min(len(associations) / 10, 1.0)  # Normalize
            
            # Temporal recency
            recency_score = 0.0
            if (config.reranking_strategy in [
                RerankingStrategy.TEMPORAL_RECENCY,
                RerankingStrategy.COMBINED
            ] and config.enable_temporal_boost):
                age_seconds = (datetime.now() - entry.stored_at).total_seconds()
                recency_score = np.exp(-age_seconds / 86400)  # 1-day half-life
            
            # Diversity penalty (if duplicate or too similar to previous)
            diversity_penalty = 0.0
            if config.enable_diversity and i > 0:
                for prev_entry in entries[:i]:
                    similarity = entry.embedding.similarity(prev_entry.embedding)
                    if similarity > 0.9:  # Very similar
                        diversity_penalty += config.diversity_penalty
            
            # Combined score
            if config.reranking_strategy == RerankingStrategy.COMBINED:
                final_score = (
                    0.6 * base_score +
                    0.2 * assoc_score +
                    0.2 * recency_score -
                    diversity_penalty
                )
            elif config.reranking_strategy == RerankingStrategy.ASSOCIATION_BOOST:
                final_score = (
                    (1 - config.reranking_weight) * base_score +
                    config.reranking_weight * assoc_score
                )
            elif config.reranking_strategy == RerankingStrategy.TEMPORAL_RECENCY:
                final_score = (
                    (1 - config.recency_weight) * base_score +
                    config.recency_weight * recency_score
                )
            elif config.reranking_strategy == RerankingStrategy.DIVERSITY:
                final_score = base_score - diversity_penalty
            else:
                final_score = base_score
            
            rerank_scores.append(final_score)
        
        # Sort by reranked scores
        sorted_pairs = sorted(
            zip(entries, rerank_scores),
            key=lambda x: x[1],
            reverse=True
        )
        
        reranked_entries = [p[0] for p in sorted_pairs]
        reranked_scores = [p[1] for p in sorted_pairs]
        
        return reranked_entries, reranked_scores
    
    def multimodal_search(
        self,
        queries: Dict[ModalityType, Any],  # modality → query data
        target_modalities: List[ModalityType],
        fusion_weights: Optional[Dict[ModalityType, float]] = None,
        top_k: int = 10,
    ) -> RetrievalResult:
        """
        Search using multiple query modalities fused together.
        
        Example:
            results = retriever.multimodal_search(
                queries={
                    ModalityType.TEXT: "sunset beach",
                    ModalityType.IMAGE: beach_image_embedding
                },
                target_modalities=[ModalityType.IMAGE],
                fusion_weights={
                    ModalityType.TEXT: 0.6,
                    ModalityType.IMAGE: 0.4
                }
            )
        """
        start_time = datetime.now()
        
        # Execute search for each query modality
        all_results: Dict[ModalityType, ModalMemoryResult] = {}
        
        for modality, query_data in queries.items():
            # Determine if query_data is embedding or needs processing
            if isinstance(query_data, ModalEmbedding):
                query_embedding = query_data
            else:
                # Assume it's raw data that needs embedding
                # (would need processor integration here)
                continue
            
            query = ModalMemoryQuery(
                query_embedding=query_embedding,
                query_modality=modality,
                target_modalities=target_modalities,
                top_k=top_k * 2,
            )
            
            result = self.router.retrieve(query)
            all_results[modality] = result
        
        # Fuse results
        fusion_weights = fusion_weights or {
            mod: 1.0 / len(queries) for mod in queries.keys()
        }
        
        # Aggregate scores
        memory_scores: Dict[UUID, float] = {}
        memory_entries: Dict[UUID, ModalMemoryEntry] = {}
        
        for modality, result in all_results.items():
            weight = fusion_weights.get(modality, 1.0)
            
            for entry, score in zip(result.entries, result.relevance_scores):
                memory_id = entry.memory_id
                
                if memory_id not in memory_scores:
                    memory_scores[memory_id] = 0.0
                    memory_entries[memory_id] = entry
                
                memory_scores[memory_id] += weight * score
        
        # Sort by fused score
        sorted_items = sorted(
            memory_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        top_items = sorted_items[:top_k]
        entries = [memory_entries[mid] for mid, _ in top_items]
        scores = [score for _, score in top_items]
        
        query_time = (datetime.now() - start_time).total_seconds() * 1000
        
        result = RetrievalResult(
            entries=entries,
            scores=scores,
            total_results=len(memory_scores),
            query_time_ms=query_time,
            search_mode=SearchMode.MULTIMODAL,
            reranked=False,
        )
        
        logger.info(
            f"Multimodal search with {len(queries)} query modalities: "
            f"{len(entries)} results in {query_time:.2f}ms"
        )
        
        return result
    
    def cross_modal_search(
        self,
        query_embedding: ModalEmbedding,
        query_modality: ModalityType,
        target_modality: ModalityType,
        top_k: int = 10,
        max_hops: int = 2,
    ) -> RetrievalResult:
        """
        Cross-modal search via association chains.
        
        Example: Text query → find images via text-image associations
        
        Args:
            query_embedding: Query embedding
            query_modality: Modality of query
            target_modality: Target modality to retrieve
            top_k: Number of results
            max_hops: Maximum association hops
        """
        start_time = datetime.now()
        
        if not self.associator:
            logger.warning("Cross-modal search requires associator")
            return RetrievalResult(
                entries=[],
                scores=[],
                total_results=0,
                query_time_ms=0.0,
                search_mode=SearchMode.CROSS_MODAL,
            )
        
        # Step 1: Find memories in query modality
        query = ModalMemoryQuery(
            query_embedding=query_embedding,
            query_modality=query_modality,
            target_modalities=[query_modality],
            top_k=top_k * 2,
        )
        
        initial_result = self.router.retrieve(query)
        
        # Step 2: Follow associations to target modality
        target_entries: Dict[UUID, Tuple[ModalMemoryEntry, float]] = {}
        
        for entry, score in zip(initial_result.entries, initial_result.relevance_scores):
            # Get associations to target modality
            associations = self.associator.get_associations(
                entry.memory_id,
                target_modality=target_modality
            )
            
            for assoc in associations[:5]:  # Top 5 associations per source
                target_id = assoc.target_id
                target_entry = self.router.get(target_id)
                
                if target_entry:
                    # Compute combined score (query match * association strength)
                    combined_score = score * assoc.strength
                    
                    if target_id not in target_entries:
                        target_entries[target_id] = (target_entry, combined_score)
                    else:
                        # Keep highest score
                        _, existing_score = target_entries[target_id]
                        if combined_score > existing_score:
                            target_entries[target_id] = (target_entry, combined_score)
        
        # Sort by score
        sorted_items = sorted(
            target_entries.values(),
            key=lambda x: x[1],
            reverse=True
        )
        
        top_items = sorted_items[:top_k]
        entries = [item[0] for item in top_items]
        scores = [item[1] for item in top_items]
        
        query_time = (datetime.now() - start_time).total_seconds() * 1000
        
        result = RetrievalResult(
            entries=entries,
            scores=scores,
            total_results=len(target_entries),
            query_time_ms=query_time,
            search_mode=SearchMode.CROSS_MODAL,
            reranked=False,
        )
        
        logger.info(
            f"Cross-modal search {query_modality.value} → {target_modality.value}: "
            f"{len(entries)} results in {query_time:.2f}ms"
        )
        
        return result
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get retrieval statistics."""
        return {
            "router_stats": self.router.get_statistics(),
            "associator_stats": (
                self.associator.get_statistics()
                if self.associator else {}
            ),
            "config": {
                "search_mode": self.config.search_mode.value,
                "top_k": self.config.top_k,
                "reranking": self.config.reranking_strategy.value,
                "cross_modal_enabled": self.config.enable_cross_modal,
            }
        }
