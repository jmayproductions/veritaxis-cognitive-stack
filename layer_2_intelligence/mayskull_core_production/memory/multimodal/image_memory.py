# ═══════════════════════════════════════════════════════════════════════════════
# MaySkull - Image Memory Backend
# ═══════════════════════════════════════════════════════════════════════════════

"""
Image Memory Backend

Specialized memory storage for visual content with CLIP embeddings.

Features:
- CLIP-based vector similarity search
- Visual feature indexing (color, objects, scenes)
- Efficient nearest-neighbor retrieval
- Support for image clustering and organization
- Visual memory consolidation (merge similar images)

Storage:
- Embeddings: 512D CLIP vectors
- Metadata: Image dimensions, format, source
- Features: Dominant colors, detected objects, scene classification
- Associations: Text captions, related images

Example:
    image_memory = ImageMemory(config=config)
    
    # Store image with CLIP embedding
    memory_id = image_memory.store_image(
        image_path="photos/sunset.jpg",
        embedding=clip_embedding,
        caption="Beautiful sunset over mountains",
        detected_objects=["mountain", "sky", "clouds"]
    )
    
    # Visual similarity search
    similar = image_memory.find_similar(
        query_embedding=text_embedding,
        top_k=5
    )
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
from uuid import UUID, uuid4
from datetime import datetime
import numpy as np
import logging

from mayskull.multimodal.modality import ModalityType
from mayskull.multimodal.schemas import ModalEmbedding, ModalityMetadata
from .modal_memory_router import (
    ModalMemoryBackend,
    ModalMemoryEntry,
    ModalMemoryQuery,
)

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# Image-Specific Metadata
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class ImageFeatures:
    """Visual features extracted from images."""
    
    # Basic properties
    width: int
    height: int
    aspect_ratio: float
    format: str
    file_size_bytes: Optional[int] = None
    
    # Color analysis
    dominant_colors: List[Tuple[int, int, int]] = field(default_factory=list)
    color_palette: List[str] = field(default_factory=list)  # Hex colors
    is_grayscale: bool = False
    
    # Content detection
    detected_objects: List[str] = field(default_factory=list)
    detected_faces: int = 0
    scene_classification: Optional[str] = None  # indoor, outdoor, nature, urban
    
    # Quality metrics
    sharpness_score: Optional[float] = None
    brightness: Optional[float] = None
    contrast: Optional[float] = None
    
    # Text content
    ocr_text: Optional[str] = None
    has_text: bool = False


@dataclass
class ImageMemoryMetadata(ModalityMetadata):
    """Extended metadata for image memories."""
    
    features: Optional[ImageFeatures] = None
    caption: Optional[str] = None
    alt_text: Optional[str] = None
    
    # Geolocation
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    location_name: Optional[str] = None
    
    # Camera/capture info
    camera_model: Optional[str] = None
    capture_date: Optional[datetime] = None
    exposure_settings: Optional[Dict[str, Any]] = None


# ═══════════════════════════════════════════════════════════════════════════════
# Image Memory Backend
# ═══════════════════════════════════════════════════════════════════════════════

class ImageMemory(ModalMemoryBackend):
    """
    Memory backend optimized for visual content.
    
    Uses CLIP embeddings for semantic image search.
    Supports visual features, object detection, and scene understanding.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(modality=ModalityType.IMAGE)
        self.config = config or {}
        
        # Visual feature index (for filtering by detected objects/scenes)
        self.object_index: Dict[str, Set[UUID]] = {}
        self.scene_index: Dict[str, Set[UUID]] = {}
        self.color_index: Dict[str, Set[UUID]] = {}  # Dominant color → image IDs
        
        # Clustering (group visually similar images)
        self.clusters: Dict[int, List[UUID]] = {}
        self.clustering_enabled = self.config.get("enable_clustering", False)
        
        logger.info("ImageMemory backend initialized")
    
    def store_image(
        self,
        image_reference: Any,
        embedding: ModalEmbedding,
        features: Optional[ImageFeatures] = None,
        caption: Optional[str] = None,
        metadata: Optional[ImageMemoryMetadata] = None,
        **kwargs
    ) -> UUID:
        """
        Store an image with visual features and embedding.
        
        Args:
            image_reference: File path, URL, or PIL Image
            embedding: CLIP embedding vector
            features: Extracted visual features
            caption: Text description/caption
            metadata: Extended image metadata
            **kwargs: Additional ModalMemoryEntry fields
        
        Returns:
            UUID of stored image memory
        """
        memory_id = uuid4()
        
        # Create metadata if not provided
        if not metadata:
            metadata = ImageMemoryMetadata(
                modality_type=ModalityType.IMAGE,
                format=kwargs.get("format", "unknown"),
                size_bytes=kwargs.get("size_bytes", 0),
                features=features,
                caption=caption,
            )
        
        # Create memory entry
        entry = ModalMemoryEntry(
            memory_id=memory_id,
            modality=ModalityType.IMAGE,
            embedding=embedding,
            content_reference=image_reference,
            metadata=metadata,
            stored_at=datetime.now(),
            accessed_at=datetime.now(),
            **kwargs
        )
        
        # Store in parent backend
        stored_id = super().store(entry)
        
        # Index visual features
        if features:
            self._index_features(memory_id, features)
        
        # Add to clustering if enabled
        if self.clustering_enabled:
            self._add_to_cluster(entry)
        
        return stored_id
    
    def _index_features(self, memory_id: UUID, features: ImageFeatures) -> None:
        """Index visual features for fast filtering."""
        # Index detected objects
        for obj in features.detected_objects:
            obj_lower = obj.lower()
            if obj_lower not in self.object_index:
                self.object_index[obj_lower] = set()
            self.object_index[obj_lower].add(memory_id)
        
        # Index scene type
        if features.scene_classification:
            scene = features.scene_classification.lower()
            if scene not in self.scene_index:
                self.scene_index[scene] = set()
            self.scene_index[scene].add(memory_id)
        
        # Index dominant colors
        for color_rgb in features.dominant_colors[:3]:  # Top 3 colors
            color_name = self._rgb_to_color_name(color_rgb)
            if color_name not in self.color_index:
                self.color_index[color_name] = set()
            self.color_index[color_name].add(memory_id)
    
    def _rgb_to_color_name(self, rgb: Tuple[int, int, int]) -> str:
        """Convert RGB to approximate color name."""
        r, g, b = rgb
        
        # Simple color categorization
        if r > 200 and g < 100 and b < 100:
            return "red"
        elif r < 100 and g > 200 and b < 100:
            return "green"
        elif r < 100 and g < 100 and b > 200:
            return "blue"
        elif r > 200 and g > 200 and b < 100:
            return "yellow"
        elif r > 200 and g < 100 and b > 200:
            return "purple"
        elif r < 100 and g > 200 and b > 200:
            return "cyan"
        elif r > 200 and g > 200 and b > 200:
            return "white"
        elif r < 50 and g < 50 and b < 50:
            return "black"
        else:
            return "gray"
    
    def _add_to_cluster(self, entry: ModalMemoryEntry) -> None:
        """Add image to visual similarity cluster."""
        # Find most similar existing cluster
        best_cluster = None
        best_similarity = 0.0
        
        for cluster_id, member_ids in self.clusters.items():
            if not member_ids:
                continue
            
            # Compute similarity to cluster centroid
            member = self.storage.get(list(member_ids)[0])
            if member:
                similarity = entry.embedding.similarity(member.embedding)
                if similarity > best_similarity:
                    best_similarity = similarity
                    best_cluster = cluster_id
        
        # Add to cluster if similar enough, otherwise create new cluster
        if best_similarity > 0.8 and best_cluster is not None:
            self.clusters[best_cluster].append(entry.memory_id)
        else:
            new_cluster_id = len(self.clusters)
            self.clusters[new_cluster_id] = [entry.memory_id]
    
    def find_by_objects(
        self,
        objects: List[str],
        top_k: int = 10
    ) -> List[ModalMemoryEntry]:
        """Find images containing specific objects."""
        matching_ids: Set[UUID] = set()
        
        for obj in objects:
            obj_lower = obj.lower()
            if obj_lower in self.object_index:
                matching_ids.update(self.object_index[obj_lower])
        
        # Get entries
        entries = [self.storage[mid] for mid in matching_ids if mid in self.storage]
        
        # Sort by recency
        entries.sort(key=lambda e: e.stored_at, reverse=True)
        
        return entries[:top_k]
    
    def find_by_scene(
        self,
        scene_type: str,
        top_k: int = 10
    ) -> List[ModalMemoryEntry]:
        """Find images of a specific scene type (indoor, outdoor, nature, urban)."""
        scene_lower = scene_type.lower()
        
        if scene_lower not in self.scene_index:
            return []
        
        matching_ids = self.scene_index[scene_lower]
        entries = [self.storage[mid] for mid in matching_ids if mid in self.storage]
        
        # Sort by recency
        entries.sort(key=lambda e: e.stored_at, reverse=True)
        
        return entries[:top_k]
    
    def find_by_color(
        self,
        color: str,
        top_k: int = 10
    ) -> List[ModalMemoryEntry]:
        """Find images with dominant color."""
        color_lower = color.lower()
        
        if color_lower not in self.color_index:
            return []
        
        matching_ids = self.color_index[color_lower]
        entries = [self.storage[mid] for mid in matching_ids if mid in self.storage]
        
        # Sort by recency
        entries.sort(key=lambda e: e.stored_at, reverse=True)
        
        return entries[:top_k]
    
    def find_similar_images(
        self,
        query_embedding: ModalEmbedding,
        top_k: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Tuple[ModalMemoryEntry, float]]:
        """
        Find visually similar images using CLIP embeddings.
        
        Args:
            query_embedding: Query vector (from image or text)
            top_k: Number of results
            filters: Optional filters (objects, scene, colors)
        
        Returns:
            List of (entry, similarity_score) tuples
        """
        # Build query object
        query = ModalMemoryQuery(
            query_embedding=query_embedding,
            target_modalities=[ModalityType.IMAGE],
            top_k=top_k,
            similarity_threshold=0.0
        )
        
        # Get base results
        results = super().retrieve(query)
        
        # Apply visual filters if provided
        if filters:
            filtered_results = []
            for entry, score in results:
                if not isinstance(entry.metadata, ImageMemoryMetadata):
                    continue
                
                features = entry.metadata.features
                if not features:
                    continue
                
                # Filter by objects
                if "objects" in filters:
                    required_objects = set(filters["objects"])
                    detected = set(obj.lower() for obj in features.detected_objects)
                    if not required_objects.intersection(detected):
                        continue
                
                # Filter by scene
                if "scene" in filters:
                    if features.scene_classification != filters["scene"]:
                        continue
                
                # Filter by colors
                if "colors" in filters:
                    required_colors = set(filters["colors"])
                    image_colors = set(
                        self._rgb_to_color_name(rgb)
                        for rgb in features.dominant_colors
                    )
                    if not required_colors.intersection(image_colors):
                        continue
                
                filtered_results.append((entry, score))
            
            return filtered_results
        
        return results
    
    def get_cluster(self, cluster_id: int) -> List[ModalMemoryEntry]:
        """Get all images in a visual similarity cluster."""
        if cluster_id not in self.clusters:
            return []
        
        member_ids = self.clusters[cluster_id]
        return [self.storage[mid] for mid in member_ids if mid in self.storage]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get image memory statistics."""
        stats = {
            "total_images": len(self.storage),
            "indexed_objects": len(self.object_index),
            "indexed_scenes": len(self.scene_index),
            "indexed_colors": len(self.color_index),
            "clusters": len(self.clusters) if self.clustering_enabled else 0,
        }
        
        # Count images with features
        images_with_features = sum(
            1 for entry in self.storage.values()
            if isinstance(entry.metadata, ImageMemoryMetadata)
            and entry.metadata.features is not None
        )
        stats["images_with_features"] = images_with_features
        
        return stats
