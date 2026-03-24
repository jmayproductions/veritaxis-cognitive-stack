# ═══════════════════════════════════════════════════════════════════════════════
# MaySkull - Video Memory Backend
# ═══════════════════════════════════════════════════════════════════════════════

"""
Video Memory Backend

Specialized memory storage for video content with temporal frame sequences.

Features:
- Temporal frame embeddings
- Scene segmentation and keyframe detection
- Motion analysis
- Video caption/description storage
- Multi-modal video understanding (visual + audio)
- Efficient temporal indexing

Storage:
- Embeddings: Per-frame or aggregated video embeddings
- Metadata: Resolution, duration, FPS, codec
- Keyframes: Important frames for quick preview
- Segments: Scene boundaries and transitions
- Associations: Synchronized audio, related clips

Example:
    video_memory = VideoMemory(config=config)
    
    # Store video with frame embeddings
    memory_id = video_memory.store_video(
        video_path="videos/tutorial.mp4",
        frame_embeddings=frame_embeddings,
        keyframes=[0, 150, 300],
        description="Python tutorial video",
        tags=["programming", "education"]
    )
    
    # Find videos by scene content
    results = video_memory.find_by_scene("indoor classroom")
    
    # Temporal search (find specific moment in videos)
    moments = video_memory.find_temporal_match(query_embedding)
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
from uuid import UUID, uuid4
from datetime import datetime, timedelta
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
# Video-Specific Metadata
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class VideoSegment:
    """Represents a temporal segment within a video."""
    
    start_frame: int
    end_frame: int
    start_time: float  # seconds
    end_time: float  # seconds
    segment_type: str  # scene, shot, action, dialogue
    description: Optional[str] = None
    embedding: Optional[ModalEmbedding] = None
    keyframe_index: Optional[int] = None


@dataclass
class VideoFeatures:
    """Features extracted from video content."""
    
    # Basic properties
    duration_seconds: float
    num_frames: int
    fps: float
    width: int
    height: int
    aspect_ratio: float
    codec: str
    file_size_bytes: Optional[int] = None
    
    # Content analysis
    num_scenes: int = 0
    scene_boundaries: List[int] = field(default_factory=list)  # Frame indices
    keyframes: List[int] = field(default_factory=list)  # Important frames
    
    # Motion analysis
    avg_motion: Optional[float] = None  # Average motion magnitude
    motion_peaks: List[int] = field(default_factory=list)  # Frames with high motion
    
    # Visual characteristics
    avg_brightness: Optional[float] = None
    avg_contrast: Optional[float] = None
    color_variance: Optional[float] = None
    
    # Audio sync
    has_audio: bool = False
    audio_memory_id: Optional[UUID] = None  # Link to synchronized audio
    
    # Content classification
    video_class: Optional[str] = None  # movie, tutorial, vlog, animation, etc.
    detected_activities: List[str] = field(default_factory=list)
    detected_objects: List[str] = field(default_factory=list)


@dataclass
class VideoMemoryMetadata(ModalityMetadata):
    """Extended metadata for video memories."""
    
    features: Optional[VideoFeatures] = None
    
    # Descriptions
    title: Optional[str] = None
    description: Optional[str] = None
    captions: Dict[float, str] = field(default_factory=dict)  # time → caption
    
    # Segmentation
    segments: List[VideoSegment] = field(default_factory=list)
    
    # Content tags
    tags: List[str] = field(default_factory=list)
    categories: List[str] = field(default_factory=list)
    
    # Production info
    recorded_date: Optional[datetime] = None
    camera_model: Optional[str] = None
    location: Optional[str] = None


# ═══════════════════════════════════════════════════════════════════════════════
# Video Memory Backend
# ═══════════════════════════════════════════════════════════════════════════════

class VideoMemory(ModalMemoryBackend):
    """
    Memory backend optimized for video content.
    
    Handles temporal frame sequences, scene segmentation, and motion analysis.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(modality=ModalityType.VIDEO)
        self.config = config or {}
        
        # Frame-level index (for temporal search)
        self.frame_embeddings: Dict[UUID, List[ModalEmbedding]] = {}
        
        # Scene index
        self.scene_index: Dict[str, Set[UUID]] = {}
        
        # Activity index
        self.activity_index: Dict[str, Set[UUID]] = {}
        
        # Object index (objects detected in video)
        self.object_index: Dict[str, Set[UUID]] = {}
        
        # Category index
        self.category_index: Dict[str, Set[UUID]] = {}
        
        # Temporal resolution (frames to skip for indexing)
        self.temporal_stride = self.config.get("temporal_stride", 10)
        
        logger.info("VideoMemory backend initialized")
    
    def store_video(
        self,
        video_reference: Any,
        embedding: ModalEmbedding,  # Aggregated video embedding
        frame_embeddings: Optional[List[ModalEmbedding]] = None,
        features: Optional[VideoFeatures] = None,
        segments: Optional[List[VideoSegment]] = None,
        title: Optional[str] = None,
        description: Optional[str] = None,
        metadata: Optional[VideoMemoryMetadata] = None,
        **kwargs
    ) -> UUID:
        """
        Store video with temporal frame embeddings and metadata.
        
        Args:
            video_reference: File path, URL, or video data
            embedding: Aggregated video embedding (e.g., mean of frames)
            frame_embeddings: Per-frame embeddings for temporal search
            features: Extracted video features
            segments: Scene segments
            title: Video title
            description: Video description
            metadata: Extended video metadata
            **kwargs: Additional ModalMemoryEntry fields
        
        Returns:
            UUID of stored video memory
        """
        memory_id = uuid4()
        
        # Create metadata if not provided
        if not metadata:
            metadata = VideoMemoryMetadata(
                modality_type=ModalityType.VIDEO,
                format=kwargs.get("format", "mp4"),
                size_bytes=kwargs.get("size_bytes", 0),
                features=features,
                title=title,
                description=description,
                segments=segments or [],
            )
        
        # Create memory entry
        entry = ModalMemoryEntry(
            memory_id=memory_id,
            modality=ModalityType.VIDEO,
            embedding=embedding,
            content_reference=video_reference,
            metadata=metadata,
            stored_at=datetime.now(),
            accessed_at=datetime.now(),
            **kwargs
        )
        
        # Store in parent backend
        stored_id = super().store(entry)
        
        # Store frame embeddings for temporal search
        if frame_embeddings:
            self.frame_embeddings[memory_id] = frame_embeddings
        
        # Index features
        if features:
            self._index_features(memory_id, features)
        
        # Index segments
        if segments:
            for segment in segments:
                if segment.description:
                    self._index_segment_description(memory_id, segment.description)
        
        # Index title/description
        if title:
            self._index_text(memory_id, title)
        if description:
            self._index_text(memory_id, description)
        
        return stored_id
    
    def _index_features(self, memory_id: UUID, features: VideoFeatures) -> None:
        """Index video features for filtering."""
        # Index video class
        if features.video_class:
            video_class = features.video_class.lower()
            if video_class not in self.category_index:
                self.category_index[video_class] = set()
            self.category_index[video_class].add(memory_id)
        
        # Index detected activities
        for activity in features.detected_activities:
            activity_lower = activity.lower()
            if activity_lower not in self.activity_index:
                self.activity_index[activity_lower] = set()
            self.activity_index[activity_lower].add(memory_id)
        
        # Index detected objects
        for obj in features.detected_objects:
            obj_lower = obj.lower()
            if obj_lower not in self.object_index:
                self.object_index[obj_lower] = set()
            self.object_index[obj_lower].add(memory_id)
    
    def _index_segment_description(self, memory_id: UUID, description: str) -> None:
        """Index segment descriptions for scene-based search."""
        # Extract scene keywords
        words = description.lower().split()
        for word in words:
            if len(word) > 3:  # Skip short words
                if word not in self.scene_index:
                    self.scene_index[word] = set()
                self.scene_index[word].add(memory_id)
    
    def _index_text(self, memory_id: UUID, text: str) -> None:
        """Index text for general search."""
        words = text.lower().split()
        for word in words:
            if len(word) > 3:
                if word not in self.scene_index:
                    self.scene_index[word] = set()
                self.scene_index[word].add(memory_id)
    
    def find_by_scene(
        self,
        scene_description: str,
        top_k: int = 10
    ) -> List[ModalMemoryEntry]:
        """
        Find videos containing scenes matching description.
        
        Args:
            scene_description: Text description of scene (e.g., "outdoor sunset")
            top_k: Number of results
        
        Returns:
            List of matching video memories
        """
        words = scene_description.lower().split()
        matching_ids: Dict[UUID, int] = {}  # ID → match count
        
        for word in words:
            if len(word) > 3 and word in self.scene_index:
                for video_id in self.scene_index[word]:
                    matching_ids[video_id] = matching_ids.get(video_id, 0) + 1
        
        # Sort by match count
        sorted_ids = sorted(
            matching_ids.keys(),
            key=lambda vid: matching_ids[vid],
            reverse=True
        )
        
        entries = [
            self.storage[vid] for vid in sorted_ids[:top_k]
            if vid in self.storage
        ]
        
        return entries
    
    def find_by_activity(
        self,
        activity: str,
        top_k: int = 10
    ) -> List[ModalMemoryEntry]:
        """Find videos with specific activities (running, cooking, etc.)."""
        activity_lower = activity.lower()
        
        if activity_lower not in self.activity_index:
            return []
        
        video_ids = self.activity_index[activity_lower]
        entries = [self.storage[vid] for vid in video_ids if vid in self.storage]
        
        # Sort by recency
        entries.sort(key=lambda e: e.stored_at, reverse=True)
        
        return entries[:top_k]
    
    def find_by_object(
        self,
        object_name: str,
        top_k: int = 10
    ) -> List[ModalMemoryEntry]:
        """Find videos containing specific objects."""
        object_lower = object_name.lower()
        
        if object_lower not in self.object_index:
            return []
        
        video_ids = self.object_index[object_lower]
        entries = [self.storage[vid] for vid in video_ids if vid in self.storage]
        
        # Sort by recency
        entries.sort(key=lambda e: e.stored_at, reverse=True)
        
        return entries[:top_k]
    
    def find_temporal_match(
        self,
        query_embedding: ModalEmbedding,
        top_k: int = 10,
        min_similarity: float = 0.7
    ) -> List[Tuple[UUID, int, float]]:
        """
        Find specific moments in videos matching query.
        
        Returns list of (video_id, frame_index, similarity) tuples.
        """
        matches = []
        
        for video_id, frame_embs in self.frame_embeddings.items():
            for frame_idx, frame_emb in enumerate(frame_embs):
                similarity = query_embedding.similarity(frame_emb)
                if similarity >= min_similarity:
                    matches.append((video_id, frame_idx, similarity))
        
        # Sort by similarity
        matches.sort(key=lambda x: x[2], reverse=True)
        
        return matches[:top_k]
    
    def get_keyframes(
        self,
        memory_id: UUID
    ) -> List[Tuple[int, ModalEmbedding]]:
        """
        Get keyframes for a video.
        
        Returns list of (frame_index, embedding) tuples.
        """
        entry = self.storage.get(memory_id)
        if not entry or not isinstance(entry.metadata, VideoMemoryMetadata):
            return []
        
        features = entry.metadata.features
        if not features or not features.keyframes:
            return []
        
        frame_embs = self.frame_embeddings.get(memory_id, [])
        if not frame_embs:
            return []
        
        keyframe_data = []
        for kf_idx in features.keyframes:
            if 0 <= kf_idx < len(frame_embs):
                keyframe_data.append((kf_idx, frame_embs[kf_idx]))
        
        return keyframe_data
    
    def get_segment(
        self,
        memory_id: UUID,
        segment_index: int
    ) -> Optional[VideoSegment]:
        """Get a specific segment from a video."""
        entry = self.storage.get(memory_id)
        if not entry or not isinstance(entry.metadata, VideoMemoryMetadata):
            return None
        
        segments = entry.metadata.segments
        if 0 <= segment_index < len(segments):
            return segments[segment_index]
        
        return None
    
    def find_similar_videos(
        self,
        query_embedding: ModalEmbedding,
        top_k: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Tuple[ModalMemoryEntry, float]]:
        """
        Find similar videos using aggregated embeddings.
        
        Args:
            query_embedding: Query video or scene embedding
            top_k: Number of results
            filters: Optional filters (duration, resolution, category)
        
        Returns:
            List of (entry, similarity_score) tuples
        """
        # Build query object
        query = ModalMemoryQuery(
            query_embedding=query_embedding,
            target_modalities=[ModalityType.VIDEO],
            top_k=top_k,
            similarity_threshold=0.0
        )
        
        # Get base results
        results = super().retrieve(query)
        
        # Apply video-specific filters
        if filters:
            filtered_results = []
            for entry, score in results:
                if not isinstance(entry.metadata, VideoMemoryMetadata):
                    continue
                
                features = entry.metadata.features
                if not features:
                    continue
                
                # Filter by duration
                if "min_duration" in filters:
                    if features.duration_seconds < filters["min_duration"]:
                        continue
                
                if "max_duration" in filters:
                    if features.duration_seconds > filters["max_duration"]:
                        continue
                
                # Filter by resolution
                if "min_width" in filters:
                    if features.width < filters["min_width"]:
                        continue
                
                if "min_height" in filters:
                    if features.height < filters["min_height"]:
                        continue
                
                # Filter by category
                if "category" in filters:
                    if features.video_class != filters["category"]:
                        continue
                
                # Filter by has_audio
                if "has_audio" in filters:
                    if features.has_audio != filters["has_audio"]:
                        continue
                
                filtered_results.append((entry, score))
            
            return filtered_results
        
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get video memory statistics."""
        stats = {
            "total_videos": len(self.storage),
            "indexed_scenes": len(self.scene_index),
            "indexed_activities": len(self.activity_index),
            "indexed_objects": len(self.object_index),
            "categories": len(self.category_index),
            "videos_with_frame_embeddings": len(self.frame_embeddings),
        }
        
        # Count total frames indexed
        total_frames = sum(
            len(frame_embs) for frame_embs in self.frame_embeddings.values()
        )
        stats["total_indexed_frames"] = total_frames
        
        # Average video duration
        durations = []
        for entry in self.storage.values():
            if isinstance(entry.metadata, VideoMemoryMetadata):
                features = entry.metadata.features
                if features:
                    durations.append(features.duration_seconds)
        
        if durations:
            stats["avg_duration_seconds"] = np.mean(durations)
            stats["total_duration_seconds"] = np.sum(durations)
            stats["total_duration_formatted"] = str(timedelta(seconds=int(np.sum(durations))))
        else:
            stats["avg_duration_seconds"] = 0.0
            stats["total_duration_seconds"] = 0.0
            stats["total_duration_formatted"] = "0:00:00"
        
        return stats
