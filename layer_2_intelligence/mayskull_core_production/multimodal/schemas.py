"""
MaySkull Multimodal Schemas

Data structures for multimodal processing, fusion, and memory.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Union, Tuple
from uuid import UUID, uuid4
from enum import Enum

import numpy as np

from .modality import ModalityType, ModalProcessingMode


@dataclass
class ModalityMetadata:
    """Metadata about a specific modality input"""
    
    modality_type: ModalityType
    format: str  # File format (jpg, mp3, mp4, txt, etc.)
    size_bytes: int
    dimensions: Optional[Tuple[int, ...]] = None  # (width, height) for images, (duration,) for audio
    duration_seconds: Optional[float] = None  # For temporal modalities
    sample_rate: Optional[int] = None  # For audio
    fps: Optional[float] = None  # For video
    channels: Optional[int] = None  # Audio channels or image channels
    bit_depth: Optional[int] = None
    encoding: Optional[str] = None
    mime_type: Optional[str] = None
    checksum: Optional[str] = None  # SHA256 hash
    source_uri: Optional[str] = None
    captured_at: Optional[datetime] = None
    custom_metadata: Dict[str, Any] = field(default_factory=dict)
    
    def is_valid(self) -> bool:
        """Basic validation"""
        return (
            self.modality_type is not None and
            self.size_bytes > 0 and
            bool(self.format)
        )


@dataclass
class MultimodalInput:
    """
    Unified input container for multimodal data.
    
    Can represent:
    - Single modality (text, image, audio, video)
    - Multiple modalities (text + image, audio + video)
    - Composite documents (PDF with images and text)
    """
    
    input_id: UUID = field(default_factory=uuid4)
    primary_modality: ModalityType = ModalityType.TEXT
    modalities: Dict[ModalityType, Any] = field(default_factory=dict)
    metadata: Dict[ModalityType, ModalityMetadata] = field(default_factory=dict)
    processing_mode: ModalProcessingMode = ModalProcessingMode.ADAPTIVE
    timestamp: datetime = field(default_factory=datetime.utcnow)
    context: Dict[str, Any] = field(default_factory=dict)
    
    def add_modality(
        self,
        modality_type: ModalityType,
        data: Any,
        metadata: Optional[ModalityMetadata] = None
    ):
        """Add a modality to this input"""
        self.modalities[modality_type] = data
        if metadata:
            self.metadata[modality_type] = metadata
    
    def get_modality(self, modality_type: ModalityType) -> Optional[Any]:
        """Get data for a specific modality"""
        return self.modalities.get(modality_type)
    
    def has_modality(self, modality_type: ModalityType) -> bool:
        """Check if this input contains a specific modality"""
        return modality_type in self.modalities
    
    def get_modality_types(self) -> List[ModalityType]:
        """Get list of all modalities present"""
        return list(self.modalities.keys())
    
    def is_multimodal(self) -> bool:
        """Check if this input contains multiple modalities"""
        return len(self.modalities) > 1
    
    def total_size_bytes(self) -> int:
        """Calculate total size across all modalities"""
        return sum(
            meta.size_bytes
            for meta in self.metadata.values()
        )


@dataclass
class ModalEmbedding:
    """Embedding vector for a specific modality"""
    
    embedding_id: UUID = field(default_factory=uuid4)
    modality_type: ModalityType = ModalityType.TEXT
    vector: np.ndarray = field(default_factory=lambda: np.array([]))
    dimension: int = 0
    model_name: str = "unknown"
    model_version: str = "1.0"
    normalized: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    def __post_init__(self):
        if self.dimension == 0 and len(self.vector) > 0:
            self.dimension = len(self.vector)
    
    def normalize(self) -> 'ModalEmbedding':
        """Normalize embedding to unit length"""
        if not self.normalized and len(self.vector) > 0:
            norm = np.linalg.norm(self.vector)
            if norm > 0:
                self.vector = self.vector / norm
                self.normalized = True
        return self
    
    def similarity(self, other: 'ModalEmbedding') -> float:
        """Compute cosine similarity with another embedding"""
        if self.dimension != other.dimension:
            raise ValueError(f"Dimension mismatch: {self.dimension} vs {other.dimension}")
        
        # Ensure both are normalized
        v1 = self.vector / np.linalg.norm(self.vector) if not self.normalized else self.vector
        v2 = other.vector / np.linalg.norm(other.vector) if not other.normalized else other.vector
        
        return float(np.dot(v1, v2))


@dataclass
class ProcessedModal:
    """Result of processing a single modality"""
    
    process_id: UUID = field(default_factory=uuid4)
    input_id: UUID = field(default_factory=uuid4)
    modality_type: ModalityType = ModalityType.TEXT
    
    # Core outputs
    embedding: Optional[ModalEmbedding] = None
    features: Dict[str, Any] = field(default_factory=dict)
    extracted_text: Optional[str] = None  # OCR, transcription, etc.
    
    # Analysis results
    classifications: List[Dict[str, Any]] = field(default_factory=list)
    detected_objects: List[Dict[str, Any]] = field(default_factory=list)
    segments: List[Dict[str, Any]] = field(default_factory=list)
    
    # Processing metadata
    processor_name: str = "unknown"
    processor_version: str = "1.0"
    processing_time_ms: float = 0.0
    gpu_used: bool = False
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    processed_at: datetime = field(default_factory=datetime.utcnow)
    
    def is_successful(self) -> bool:
        """Check if processing was successful"""
        return len(self.errors) == 0 and self.embedding is not None
    
    def has_text_extraction(self) -> bool:
        """Check if text was extracted"""
        return self.extracted_text is not None and len(self.extracted_text) > 0


@dataclass
class CrossModalAssociation:
    """Association between different modalities"""
    
    association_id: UUID = field(default_factory=uuid4)
    source_modality: ModalityType = ModalityType.TEXT
    target_modality: ModalityType = ModalityType.IMAGE
    source_id: UUID = field(default_factory=uuid4)
    target_id: UUID = field(default_factory=uuid4)
    
    # Association strength and type
    similarity_score: float = 0.0
    association_type: str = "semantic"  # semantic, temporal, spatial, causal
    confidence: float = 0.0
    
    # Relationship metadata
    alignment_score: Optional[float] = None  # For temporal/spatial alignment
    shared_concepts: List[str] = field(default_factory=list)
    explanation: Optional[str] = None
    
    created_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def is_strong_association(self, threshold: float = 0.7) -> bool:
        """Check if this is a strong association"""
        return self.similarity_score >= threshold


@dataclass
class ModalFusionResult:
    """Result of fusing multiple modalities"""
    
    fusion_id: UUID = field(default_factory=uuid4)
    input_id: UUID = field(default_factory=uuid4)
    
    # Input modalities
    source_modalities: List[ModalityType] = field(default_factory=list)
    source_embeddings: Dict[ModalityType, ModalEmbedding] = field(default_factory=dict)
    
    # Fusion outputs
    fused_embedding: Optional[ModalEmbedding] = None
    fusion_weights: Dict[ModalityType, float] = field(default_factory=dict)
    attention_scores: Optional[np.ndarray] = None
    
    # Cross-modal analysis
    associations: List[CrossModalAssociation] = field(default_factory=list)
    alignment_quality: float = 0.0
    
    # Fusion metadata
    fusion_strategy: str = "attention"  # attention, concatenation, weighted_average, etc.
    fusion_model: str = "unknown"
    processing_time_ms: float = 0.0
    
    fused_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def is_successful(self) -> bool:
        """Check if fusion was successful"""
        return self.fused_embedding is not None
    
    def get_dominant_modality(self) -> Optional[ModalityType]:
        """Get the modality with highest fusion weight"""
        if not self.fusion_weights:
            return None
        return max(self.fusion_weights.items(), key=lambda x: x[1])[0]


@dataclass
class ModalityConfig:
    """Configuration for modality processing"""
    
    # Processing settings
    enable_gpu: bool = True
    max_batch_size: int = 32
    processing_timeout_seconds: float = 30.0
    
    # Model settings
    embedding_model: str = "clip-vit-base-patch32"  # For images
    audio_model: str = "whisper-base"  # For audio transcription
    text_model: str = "sentence-transformers"  # For text embeddings
    
    # Image settings
    image_max_size: Tuple[int, int] = (1024, 1024)
    image_quality: int = 95
    normalize_images: bool = True
    
    # Audio settings
    audio_sample_rate: int = 16000
    audio_max_duration_seconds: float = 30.0
    
    # Video settings
    video_fps: int = 1  # Extract 1 frame per second
    video_max_frames: int = 100
    
    # Fusion settings
    fusion_strategy: str = "attention"
    enable_cross_modal_associations: bool = True
    association_threshold: float = 0.7
    
    # Performance settings
    cache_embeddings: bool = True
    parallel_processing: bool = True
    max_workers: int = 4
    
    # Validation settings
    validate_inputs: bool = True
    strict_validation: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'enable_gpu': self.enable_gpu,
            'max_batch_size': self.max_batch_size,
            'processing_timeout_seconds': self.processing_timeout_seconds,
            'embedding_model': self.embedding_model,
            'audio_model': self.audio_model,
            'text_model': self.text_model,
            'image_max_size': self.image_max_size,
            'image_quality': self.image_quality,
            'normalize_images': self.normalize_images,
            'audio_sample_rate': self.audio_sample_rate,
            'audio_max_duration_seconds': self.audio_max_duration_seconds,
            'video_fps': self.video_fps,
            'video_max_frames': self.video_max_frames,
            'fusion_strategy': self.fusion_strategy,
            'enable_cross_modal_associations': self.enable_cross_modal_associations,
            'association_threshold': self.association_threshold,
            'cache_embeddings': self.cache_embeddings,
            'parallel_processing': self.parallel_processing,
            'max_workers': self.max_workers,
            'validate_inputs': self.validate_inputs,
            'strict_validation': self.strict_validation,
        }
