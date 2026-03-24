"""
Vision-Based Search

Image similarity search using visual features and embeddings.
Supports content-based image retrieval (CBIR).
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple
from enum import Enum

from mayskull.cognition.multimodal import ContentType
from mayskull.rag.multimodal.modal_indexer import MultimodalIndexer
from mayskull.rag.multimodal.modal_retriever import ModalRetriever, RetrievalConfig, RetrievalResult, RetrievalMode


class VisualFeature(Enum):
    """Types of visual features."""
    COLOR_HISTOGRAM = "color_histogram"
    EDGE_FEATURES = "edge_features"
    TEXTURE = "texture"
    SHAPE = "shape"
    SEMANTIC_EMBEDDING = "semantic_embedding"


@dataclass
class ImageQuery:
    """Image search query."""
    embedding: List[float]
    visual_features: Optional[Dict[VisualFeature, List[float]]] = None
    color_palette: Optional[List[str]] = None
    scene_tags: Optional[List[str]] = None
    object_tags: Optional[List[str]] = None
    min_width: Optional[int] = None
    min_height: Optional[int] = None


@dataclass
class VisualSearchResult(RetrievalResult):
    """Visual search result with additional info."""
    visual_similarity: float
    color_match: float
    scene_match: float
    object_overlap: List[str]


class VisionSearch:
    """
    Vision-based image search.
    
    Provides content-based image retrieval:
    - Find similar images by visual features
    - Search by color palette
    - Filter by scene/objects
    - Combine text + image queries
    
    Example:
        vision_search = VisionSearch(indexer, retriever)
        
        # Find similar images
        results = vision_search.search_by_image(
            query_embedding=image_embedding,
            visual_features={"color_histogram": color_hist},
            top_k=10
        )
        
        # Search by description
        results = vision_search.search_by_text(
            text_embedding=text_embedding,
            text="sunset over ocean",
            top_k=5
        )
        
        # Filter by scene
        results = vision_search.search_by_scene(
            scene_tags=["outdoor", "beach"],
            top_k=10
        )
    """
    
    def __init__(
        self,
        indexer: MultimodalIndexer,
        retriever: ModalRetriever
    ):
        """
        Initialize vision search.
        
        Args:
            indexer: Multimodal indexer
            retriever: Modal retriever
        """
        self.indexer = indexer
        self.retriever = retriever
        self._search_stats = {
            "total_searches": 0,
            "by_query_type": {},
            "avg_results": 0
        }
    
    def search_by_image(
        self,
        query_embedding: List[float],
        visual_features: Optional[Dict[str, List[float]]] = None,
        color_palette: Optional[List[str]] = None,
        top_k: int = 10,
        include_similar_scenes: bool = True
    ) -> List[VisualSearchResult]:
        """
        Search for similar images.
        
        Args:
            query_embedding: Query image embedding
            visual_features: Optional visual features
            color_palette: Optional color palette
            top_k: Number of results
            include_similar_scenes: Include scene-similar images
        
        Returns:
            List of visual search results
        """
        self._search_stats["total_searches"] += 1
        self._search_stats["by_query_type"]["image"] = \
            self._search_stats["by_query_type"].get("image", 0) + 1
        
        # Retrieve similar images
        config = RetrievalConfig(top_k=top_k * 2)  # Get more for filtering
        results = self.retriever.retrieve(
            query_embedding=query_embedding,
            query_type=ContentType.IMAGE,
            target_types=[ContentType.IMAGE],
            config=config
        )
        
        # Enhance with visual analysis
        enhanced_results = []
        for result in results:
            entry = self.indexer.get_document(result.doc_id)
            if not entry:
                continue
            
            # Compute visual similarity
            visual_sim = self._compute_visual_similarity(
                visual_features or {},
                entry.feature_vectors
            )
            
            # Compute color match
            color_match = self._compute_color_match(
                color_palette or [],
                entry.metadata.custom.get("dominant_colors", [])
            )
            
            # Compute scene match
            scene_match = 0.0
            if include_similar_scenes:
                scene_match = self._compute_scene_match(
                    entry.metadata.custom.get("scene_tags", []),
                    entry.metadata.custom.get("scene_tags", [])
                )
            
            # Combined score
            combined_score = (
                0.5 * result.similarity_score +
                0.3 * visual_sim +
                0.2 * color_match
            )
            
            enhanced_results.append((
                result,
                combined_score,
                visual_sim,
                color_match,
                scene_match
            ))
        
        # Sort by combined score
        enhanced_results.sort(key=lambda x: x[1], reverse=True)
        enhanced_results = enhanced_results[:top_k]
        
        # Create visual search results
        visual_results = []
        for rank, (result, combined, visual, color, scene) in enumerate(enhanced_results, 1):
            visual_results.append(VisualSearchResult(
                doc_id=result.doc_id,
                content_type=result.content_type,
                similarity_score=combined,
                rank=rank,
                metadata=result.metadata,
                matched_keywords=result.matched_keywords,
                retrieval_mode=result.retrieval_mode,
                visual_similarity=visual,
                color_match=color,
                scene_match=scene,
                object_overlap=[]
            ))
        
        self._search_stats["avg_results"] = len(visual_results)
        
        return visual_results
    
    def search_by_text(
        self,
        text_embedding: List[float],
        text: str,
        top_k: int = 10
    ) -> List[VisualSearchResult]:
        """
        Search images using text description.
        
        Args:
            text_embedding: Text query embedding
            text: Text description
            top_k: Number of results
        
        Returns:
            List of visual search results
        """
        self._search_stats["total_searches"] += 1
        self._search_stats["by_query_type"]["text"] = \
            self._search_stats["by_query_type"].get("text", 0) + 1
        
        # Extract keywords
        keywords = [word.lower() for word in text.split() if len(word) > 3]
        
        # Cross-modal retrieval
        config = RetrievalConfig(top_k=top_k)
        results = self.retriever.retrieve(
            query_embedding=text_embedding,
            query_type=ContentType.TEXT,
            query_keywords=keywords,
            target_types=[ContentType.IMAGE],
            config=config
        )
        
        # Convert to visual results
        visual_results = []
        for result in results:
            visual_results.append(VisualSearchResult(
                doc_id=result.doc_id,
                content_type=result.content_type,
                similarity_score=result.similarity_score,
                rank=result.rank,
                metadata=result.metadata,
                matched_keywords=result.matched_keywords,
                retrieval_mode=result.retrieval_mode,
                visual_similarity=0.0,
                color_match=0.0,
                scene_match=0.0,
                object_overlap=result.matched_keywords
            ))
        
        return visual_results
    
    def search_by_scene(
        self,
        scene_tags: List[str],
        top_k: int = 10
    ) -> List[VisualSearchResult]:
        """
        Search images by scene tags.
        
        Args:
            scene_tags: Scene tags to search
            top_k: Number of results
        
        Returns:
            List of visual search results
        """
        self._search_stats["total_searches"] += 1
        self._search_stats["by_query_type"]["scene"] = \
            self._search_stats["by_query_type"].get("scene", 0) + 1
        
        # Search by tags
        scene_set = set(tag.lower() for tag in scene_tags)
        all_results = self.indexer.search_by_tags(scene_set)
        
        # Filter images only
        image_results = [r for r in all_results if r.content_type == ContentType.IMAGE]
        
        # Compute scene match scores
        scored_results = []
        for entry in image_results:
            entry_scenes = set(
                tag.lower() for tag in entry.metadata.custom.get("scene_tags", [])
            )
            match_score = len(scene_set & entry_scenes) / len(scene_set) if scene_set else 0
            scored_results.append((entry, match_score))
        
        # Sort by score
        scored_results.sort(key=lambda x: x[1], reverse=True)
        scored_results = scored_results[:top_k]
        
        # Create visual results
        visual_results = []
        for rank, (entry, score) in enumerate(scored_results, 1):
            matched_scenes = list(
                set(tag.lower() for tag in entry.metadata.custom.get("scene_tags", [])) & scene_set
            )
            visual_results.append(VisualSearchResult(
                doc_id=entry.doc_id,
                content_type=entry.content_type,
                similarity_score=score,
                rank=rank,
                metadata=entry.metadata.custom,
                matched_keywords=matched_scenes,
                retrieval_mode=RetrievalMode.UNIMODAL,
                visual_similarity=0.0,
                color_match=0.0,
                scene_match=score,
                object_overlap=matched_scenes
            ))
        
        return visual_results
    
    def search_by_objects(
        self,
        object_tags: List[str],
        top_k: int = 10
    ) -> List[VisualSearchResult]:
        """
        Search images by detected objects.
        
        Args:
            object_tags: Object tags to search
            top_k: Number of results
        
        Returns:
            List of visual search results
        """
        self._search_stats["total_searches"] += 1
        self._search_stats["by_query_type"]["objects"] = \
            self._search_stats["by_query_type"].get("objects", 0) + 1
        
        # Search by tags
        object_set = set(tag.lower() for tag in object_tags)
        all_results = self.indexer.search_by_tags(object_set)
        
        # Filter images only
        image_results = [r for r in all_results if r.content_type == ContentType.IMAGE]
        
        # Compute object match scores
        scored_results = []
        for entry in image_results:
            entry_objects = set(
                tag.lower() for tag in entry.metadata.custom.get("detected_objects", [])
            )
            overlap = object_set & entry_objects
            match_score = len(overlap) / len(object_set) if object_set else 0
            scored_results.append((entry, match_score, list(overlap)))
        
        # Sort by score
        scored_results.sort(key=lambda x: x[1], reverse=True)
        scored_results = scored_results[:top_k]
        
        # Create visual results
        visual_results = []
        for rank, (entry, score, overlap) in enumerate(scored_results, 1):
            visual_results.append(VisualSearchResult(
                doc_id=entry.doc_id,
                content_type=entry.content_type,
                similarity_score=score,
                rank=rank,
                metadata=entry.metadata.custom,
                matched_keywords=overlap,
                retrieval_mode=RetrievalMode.UNIMODAL,
                visual_similarity=0.0,
                color_match=0.0,
                scene_match=0.0,
                object_overlap=overlap
            ))
        
        return visual_results
    
    def search_by_color(
        self,
        color_palette: List[str],
        top_k: int = 10
    ) -> List[VisualSearchResult]:
        """
        Search images by color palette.
        
        Args:
            color_palette: Colors to search (hex or names)
            top_k: Number of results
        
        Returns:
            List of visual search results
        """
        self._search_stats["total_searches"] += 1
        self._search_stats["by_query_type"]["color"] = \
            self._search_stats["by_query_type"].get("color", 0) + 1
        
        # Get all images
        all_images = self.indexer.search_by_content_type(ContentType.IMAGE, limit=1000)
        
        # Compute color match scores
        scored_results = []
        for entry in all_images:
            entry_colors = entry.metadata.custom.get("dominant_colors", [])
            match_score = self._compute_color_match(color_palette, entry_colors)
            if match_score > 0.3:  # Threshold
                scored_results.append((entry, match_score))
        
        # Sort by score
        scored_results.sort(key=lambda x: x[1], reverse=True)
        scored_results = scored_results[:top_k]
        
        # Create visual results
        visual_results = []
        for rank, (entry, score) in enumerate(scored_results, 1):
            visual_results.append(VisualSearchResult(
                doc_id=entry.doc_id,
                content_type=entry.content_type,
                similarity_score=score,
                rank=rank,
                metadata=entry.metadata.custom,
                matched_keywords=[],
                retrieval_mode=RetrievalMode.UNIMODAL,
                visual_similarity=0.0,
                color_match=score,
                scene_match=0.0,
                object_overlap=[]
            ))
        
        return visual_results
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get search statistics.
        
        Returns:
            Statistics dictionary
        """
        return self._search_stats.copy()
    
    def _compute_visual_similarity(
        self,
        features1: Dict[str, List[float]],
        features2: Dict[str, List[float]]
    ) -> float:
        """Compute visual feature similarity."""
        if not features1 or not features2:
            return 0.0
        
        common_features = set(features1.keys()) & set(features2.keys())
        if not common_features:
            return 0.0
        
        similarities = []
        for feature_name in common_features:
            vec1 = features1[feature_name]
            vec2 = features2[feature_name]
            sim = self.retriever._cosine_similarity(vec1, vec2)
            similarities.append(sim)
        
        return sum(similarities) / len(similarities)
    
    def _compute_color_match(
        self,
        colors1: List[str],
        colors2: List[str]
    ) -> float:
        """Compute color palette match."""
        if not colors1 or not colors2:
            return 0.0
        
        set1 = set(c.lower() for c in colors1)
        set2 = set(c.lower() for c in colors2)
        
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        return intersection / union if union > 0 else 0.0
    
    def _compute_scene_match(
        self,
        scenes1: List[str],
        scenes2: List[str]
    ) -> float:
        """Compute scene tag match."""
        if not scenes1 or not scenes2:
            return 0.0
        
        set1 = set(s.lower() for s in scenes1)
        set2 = set(s.lower() for s in scenes2)
        
        intersection = len(set1 & set2)
        
        return intersection / len(set1) if set1 else 0.0
