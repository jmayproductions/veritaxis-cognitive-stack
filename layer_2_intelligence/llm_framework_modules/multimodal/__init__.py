"""
Multimodal Processing Module

Unified interface for image, video, audio, PDF, and document processing.
Provides vision encoders, document processors, and multimodal RAG capabilities.

Components:
- vision_encoders: CLIP and BLIP vision-text encoders
- pdf_processor: PDF text, table, and image extraction
- multimodal_rag: Unified retrieval across all modalities
- audio_integration: Connect audio module to multimodal RAG
- video_integration: Video frame processing and indexing
- document_processors: DOCX, XLSX, PPTX support
- fusion_strategies: Advanced cross-modal fusion
"""

from .vision_encoders import VisionEncoder, CLIPVisionEncoder, BLIPVisionEncoder
from .pdf_processor import PDFProcessor
from .multimodal_rag import MultimodalRAG
from .audio_integration import AudioMultimodalAdapter
from .video_integration import VideoProcessor, VideoMultimodalAdapter
from .document_processors import (
    DocumentFormatProcessor,
    DOCXProcessor,
    XLSXProcessor,
    PPTXProcessor
)
from .fusion_strategies import (
    MultimodalFusionEngine,
    FusionStrategy,
    EarlyFusion,
    LateFusion
)

__all__ = [
    # Vision
    'VisionEncoder',
    'CLIPVisionEncoder', 
    'BLIPVisionEncoder',
    # Documents
    'PDFProcessor',
    'DocumentFormatProcessor',
    'DOCXProcessor',
    'XLSXProcessor',
    'PPTXProcessor',
    # RAG
    'MultimodalRAG',
    # Integrations
    'AudioMultimodalAdapter',
    'VideoProcessor',
    'VideoMultimodalAdapter',
    # Fusion
    'MultimodalFusionEngine',
    'FusionStrategy',
    'EarlyFusion',
    'LateFusion'
]

