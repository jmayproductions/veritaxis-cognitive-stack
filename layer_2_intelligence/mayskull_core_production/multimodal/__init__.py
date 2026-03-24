"""
MaySkull Multimodal Core v1.0.0

Enterprise-grade multimodal processing for vision, audio, video, and text.
Provides modal fusion, cross-modal reasoning, and unified multimodal memory.

Key Features:
- Multiple modality types (IMAGE, AUDIO, VIDEO, TEXT, HYBRID)
- CLIP-based image embeddings
- Audio processing with librosa
- Video frame extraction and analysis
- Cross-modal attention fusion
- Modality-aware routing
- Unified multimodal schemas

Components:
- ModalityType: Enum for modality classification
- MultimodalInput: Unified input schema
- ModalProcessor: Base processor interface
- ImageProcessor: Vision processing with CLIP
- AudioProcessor: Audio analysis
- VideoProcessor: Video frame extraction
- ModalFusion: Cross-modal attention fusion
- ModalValidator: Input validation
"""

from .modality import ModalityType, ModalityCapability, ModalProcessingMode
from .schemas import (
    MultimodalInput,
    ModalityMetadata,
    ProcessedModal,
    ModalEmbedding,
    ModalFusionResult,
    CrossModalAssociation,
    ModalityConfig
)
from .modal_processor import ModalProcessor, ProcessorRegistry
from .image_processor import ImageProcessor
from .audio_processor import AudioProcessor
from .video_processor import VideoProcessor
from .modal_fusion import ModalFusionEngine, FusionStrategy
from .modal_validator import ModalValidator, ValidationResult

__all__ = [
    # Enums
    'ModalityType',
    'ModalityCapability',
    'ModalProcessingMode',
    
    # Schemas
    'MultimodalInput',
    'ModalityMetadata',
    'ProcessedModal',
    'ModalEmbedding',
    'ModalFusionResult',
    'CrossModalAssociation',
    'ModalityConfig',
    
    # Processors
    'ModalProcessor',
    'ProcessorRegistry',
    'ImageProcessor',
    'AudioProcessor',
    'VideoProcessor',
    
    # Fusion
    'ModalFusionEngine',
    'FusionStrategy',
    
    # Validation
    'ModalValidator',
    'ValidationResult',
]

__version__ = "1.0.0"
