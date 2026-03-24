# ═══════════════════════════════════════════════════════════════════════════════
# MaySkull - Multimodal Memory Module
# ═══════════════════════════════════════════════════════════════════════════════

"""
Multimodal Memory System

Cross-modal memory storage and retrieval for vision, audio, video, and text.

This module extends MaySkull's memory capabilities with:
- Modality-specific memory backends (Image, Audio, Video)
- Cross-modal associations and relationships
- Multimodal similarity search and retrieval
- Temporal video memory with frame-level indexing
- Speech transcription and acoustic feature storage

Architecture:
    ModalMemoryRouter (central coordinator)
        ├── ImageMemory (CLIP embeddings, visual features)
        ├── AudioMemory (acoustic features, transcriptions)
        ├── VideoMemory (temporal frames, scene segmentation)
        └── TextMemory (existing MemoryCore)
    
    CrossModalAssociator (relationship manager)
        └── Discovers and tracks associations between modalities
    
    MultimodalRetriever (advanced search)
        └── Cross-modal retrieval, query fusion, reranking

Example - Basic Usage:
    from mayskull.memory.multimodal import (
        ModalMemoryRouter,
        ImageMemory,
        AudioMemory,
        VideoMemory,
    )
    
    # Initialize router
    router = ModalMemoryRouter()
    
    # Register backends
    router.register_backend(ModalityType.IMAGE, ImageMemory())
    router.register_backend(ModalityType.AUDIO, AudioMemory())
    router.register_backend(ModalityType.VIDEO, VideoMemory())
    
    # Store image
    image_id = router.store(
        modality=ModalityType.IMAGE,
        content=image_data,
        embedding=clip_embedding,
        metadata=image_metadata
    )
    
    # Retrieve similar images
    results = router.retrieve(
        query=ModalMemoryQuery(
            query_embedding=text_embedding,
            target_modalities=[ModalityType.IMAGE],
            top_k=10
        )
    )

Example - Advanced Cross-Modal Search:
    from mayskull.memory.multimodal import (
        MultimodalRetriever,
        CrossModalAssociator,
    )
    
    # Setup
    associator = CrossModalAssociator(memory_router=router)
    retriever = MultimodalRetriever(
        router=router,
        associator=associator
    )
    
    # Text → Image search
    results = retriever.cross_modal_search(
        query_embedding=text_embedding,
        query_modality=ModalityType.TEXT,
        target_modality=ModalityType.IMAGE,
        top_k=5
    )
    
    # Multimodal fusion search
    results = retriever.multimodal_search(
        queries={
            ModalityType.TEXT: text_embedding,
            ModalityType.IMAGE: image_embedding
        },
        target_modalities=[ModalityType.VIDEO],
        fusion_weights={
            ModalityType.TEXT: 0.6,
            ModalityType.IMAGE: 0.4
        }
    )

Integration with MaySkull Core:
    - Works with mayskull.multimodal processors (ImageProcessor, AudioProcessor, etc.)
    - Integrates with mayskull.memory.MemoryCore for text memory
    - Supports mayskull.rag for multimodal RAG pipelines
    - Compatible with mayskull.agents for multimodal agent workflows
"""

# Core routing and backends
from .modal_memory_router import (
    ModalMemoryRouter,
    ModalMemoryBackend,
    ModalMemoryEntry,
    ModalMemoryQuery,
    ModalMemoryResult,
)

# Modality-specific backends
from .image_memory import (
    ImageMemory,
    ImageFeatures,
    ImageMemoryMetadata,
)

from .audio_memory import (
    AudioMemory,
    AudioFeatures,
    AudioMemoryMetadata,
)

from .video_memory import (
    VideoMemory,
    VideoFeatures,
    VideoMemoryMetadata,
    VideoSegment,
)

# Cross-modal associations
from .modal_associations import (
    CrossModalAssociator,
    Association,
    AssociationType,
)

# Advanced retrieval
from .retrieval import (
    MultimodalRetriever,
    RetrievalConfig,
    RetrievalResult,
    SearchMode,
    RerankingStrategy,
)

__all__ = [
    # Core router
    "ModalMemoryRouter",
    "ModalMemoryBackend",
    "ModalMemoryEntry",
    "ModalMemoryQuery",
    "ModalMemoryResult",
    
    # Image memory
    "ImageMemory",
    "ImageFeatures",
    "ImageMemoryMetadata",
    
    # Audio memory
    "AudioMemory",
    "AudioFeatures",
    "AudioMemoryMetadata",
    
    # Video memory
    "VideoMemory",
    "VideoFeatures",
    "VideoMemoryMetadata",
    "VideoSegment",
    
    # Associations
    "CrossModalAssociator",
    "Association",
    "AssociationType",
    
    # Retrieval
    "MultimodalRetriever",
    "RetrievalConfig",
    "RetrievalResult",
    "SearchMode",
    "RerankingStrategy",
]
