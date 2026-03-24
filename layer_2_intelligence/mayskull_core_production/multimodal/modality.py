"""
MaySkull Modality Type System

Defines the taxonomy of modalities supported by the multimodal system.
"""

from enum import Enum, auto
from typing import Set, List
from dataclasses import dataclass


class ModalityType(Enum):
    """Core modality types supported by MaySkull"""
    
    # Primary modalities
    TEXT = "text"
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"
    
    # Composite modalities
    HYBRID = "hybrid"  # Multiple modalities in single input
    MULTIMODAL = "multimodal"  # Cross-modal fusion required
    
    # Special modalities
    STRUCTURED = "structured"  # Tables, graphs, diagrams
    CODE = "code"  # Source code (treated specially)
    DOCUMENT = "document"  # PDF, DOCX with mixed content
    
    # Sensor modalities (future expansion)
    SENSOR = "sensor"  # IoT sensor data
    BIOMETRIC = "biometric"  # Health/biometric data
    
    # Unknown/fallback
    UNKNOWN = "unknown"
    
    def is_primary(self) -> bool:
        """Check if this is a primary modality"""
        return self in {
            ModalityType.TEXT,
            ModalityType.IMAGE,
            ModalityType.AUDIO,
            ModalityType.VIDEO
        }
    
    def is_composite(self) -> bool:
        """Check if this is a composite modality"""
        return self in {
            ModalityType.HYBRID,
            ModalityType.MULTIMODAL,
            ModalityType.DOCUMENT
        }
    
    def is_visual(self) -> bool:
        """Check if this modality has visual component"""
        return self in {
            ModalityType.IMAGE,
            ModalityType.VIDEO,
            ModalityType.STRUCTURED,
            ModalityType.DOCUMENT
        }
    
    def is_temporal(self) -> bool:
        """Check if this modality has temporal dimension"""
        return self in {
            ModalityType.AUDIO,
            ModalityType.VIDEO,
            ModalityType.SENSOR
        }


class ModalityCapability(Enum):
    """Capabilities that processors can provide for modalities"""
    
    # Input capabilities
    INGEST = auto()  # Can accept input
    VALIDATE = auto()  # Can validate format
    NORMALIZE = auto()  # Can normalize to standard format
    
    # Processing capabilities
    EMBED = auto()  # Can generate embeddings
    EXTRACT_FEATURES = auto()  # Can extract features
    DETECT_OBJECTS = auto()  # Can detect objects (vision)
    TRANSCRIBE = auto()  # Can transcribe (audio/video)
    OCR = auto()  # Can extract text (vision)
    SEGMENT = auto()  # Can segment content
    
    # Analysis capabilities
    CLASSIFY = auto()  # Can classify content
    ANALYZE_SENTIMENT = auto()  # Can analyze sentiment
    DETECT_ANOMALIES = auto()  # Can detect anomalies
    MEASURE_QUALITY = auto()  # Can measure quality
    
    # Transformation capabilities
    RESIZE = auto()  # Can resize (image/video)
    COMPRESS = auto()  # Can compress
    CONVERT_FORMAT = auto()  # Can convert formats
    GENERATE_SUMMARY = auto()  # Can generate summary
    
    # Cross-modal capabilities
    FUSE = auto()  # Can fuse with other modalities
    TRANSLATE = auto()  # Can translate to other modality
    ALIGN = auto()  # Can align with other modality
    
    # Output capabilities
    GENERATE = auto()  # Can generate new content
    RECONSTRUCT = auto()  # Can reconstruct from embeddings
    RENDER = auto()  # Can render output


class ModalProcessingMode(Enum):
    """Processing modes for multimodal inputs"""
    
    # Sequential processing
    SEQUENTIAL = "sequential"  # Process modalities one by one
    
    # Parallel processing
    PARALLEL = "parallel"  # Process modalities simultaneously
    
    # Fusion modes
    EARLY_FUSION = "early_fusion"  # Fuse before processing
    LATE_FUSION = "late_fusion"  # Fuse after processing
    HYBRID_FUSION = "hybrid_fusion"  # Fuse at multiple stages
    
    # Selective processing
    SELECTIVE = "selective"  # Process only relevant modalities
    ADAPTIVE = "adaptive"  # Adapt based on content
    
    # Streaming
    STREAMING = "streaming"  # Process as stream
    BATCH = "batch"  # Process in batches


@dataclass
class ModalityProfile:
    """Profile describing modality characteristics and requirements"""
    
    modality_type: ModalityType
    required_capabilities: Set[ModalityCapability]
    optional_capabilities: Set[ModalityCapability]
    preferred_mode: ModalProcessingMode
    max_size_bytes: int = 100 * 1024 * 1024  # 100MB default
    supported_formats: List[str] = None
    requires_gpu: bool = False
    requires_network: bool = False
    
    def __post_init__(self):
        if self.supported_formats is None:
            self.supported_formats = []
    
    def can_process_with(self, capabilities: Set[ModalityCapability]) -> bool:
        """Check if given capabilities are sufficient"""
        return self.required_capabilities.issubset(capabilities)
    
    def is_format_supported(self, format: str) -> bool:
        """Check if format is supported"""
        if not self.supported_formats:
            return True  # No restrictions
        return format.lower() in [f.lower() for f in self.supported_formats]


# Standard modality profiles
STANDARD_PROFILES = {
    ModalityType.TEXT: ModalityProfile(
        modality_type=ModalityType.TEXT,
        required_capabilities={
            ModalityCapability.INGEST,
            ModalityCapability.VALIDATE,
            ModalityCapability.EMBED
        },
        optional_capabilities={
            ModalityCapability.CLASSIFY,
            ModalityCapability.ANALYZE_SENTIMENT,
            ModalityCapability.GENERATE_SUMMARY
        },
        preferred_mode=ModalProcessingMode.SEQUENTIAL,
        max_size_bytes=10 * 1024 * 1024,  # 10MB
        supported_formats=['txt', 'utf-8', 'ascii'],
        requires_gpu=False
    ),
    
    ModalityType.IMAGE: ModalityProfile(
        modality_type=ModalityType.IMAGE,
        required_capabilities={
            ModalityCapability.INGEST,
            ModalityCapability.VALIDATE,
            ModalityCapability.EMBED,
            ModalityCapability.RESIZE
        },
        optional_capabilities={
            ModalityCapability.DETECT_OBJECTS,
            ModalityCapability.OCR,
            ModalityCapability.CLASSIFY,
            ModalityCapability.SEGMENT
        },
        preferred_mode=ModalProcessingMode.PARALLEL,
        max_size_bytes=50 * 1024 * 1024,  # 50MB
        supported_formats=['jpg', 'jpeg', 'png', 'webp', 'bmp'],
        requires_gpu=True  # For CLIP/vision models
    ),
    
    ModalityType.AUDIO: ModalityProfile(
        modality_type=ModalityType.AUDIO,
        required_capabilities={
            ModalityCapability.INGEST,
            ModalityCapability.VALIDATE,
            ModalityCapability.EMBED
        },
        optional_capabilities={
            ModalityCapability.TRANSCRIBE,
            ModalityCapability.ANALYZE_SENTIMENT,
            ModalityCapability.SEGMENT,
            ModalityCapability.COMPRESS
        },
        preferred_mode=ModalProcessingMode.STREAMING,
        max_size_bytes=100 * 1024 * 1024,  # 100MB
        supported_formats=['wav', 'mp3', 'ogg', 'flac', 'm4a'],
        requires_gpu=False
    ),
    
    ModalityType.VIDEO: ModalityProfile(
        modality_type=ModalityType.VIDEO,
        required_capabilities={
            ModalityCapability.INGEST,
            ModalityCapability.VALIDATE,
            ModalityCapability.SEGMENT
        },
        optional_capabilities={
            ModalityCapability.DETECT_OBJECTS,
            ModalityCapability.TRANSCRIBE,
            ModalityCapability.GENERATE_SUMMARY,
            ModalityCapability.COMPRESS
        },
        preferred_mode=ModalProcessingMode.BATCH,
        max_size_bytes=500 * 1024 * 1024,  # 500MB
        supported_formats=['mp4', 'avi', 'mov', 'mkv', 'webm'],
        requires_gpu=True
    ),
}


def get_profile(modality: ModalityType) -> ModalityProfile:
    """Get standard profile for a modality type"""
    return STANDARD_PROFILES.get(modality, ModalityProfile(
        modality_type=modality,
        required_capabilities={ModalityCapability.INGEST},
        optional_capabilities=set(),
        preferred_mode=ModalProcessingMode.SEQUENTIAL
    ))
