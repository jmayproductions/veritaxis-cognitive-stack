"""
Multimodal RAG - Retrieval Augmented Generation with Multimodal Support

This module provides multimodal document indexing and cross-modal retrieval:
- Index documents by modality (text, image, audio, video)
- Cross-modal retrieval (text → image, image → text, etc.)
- Vision-based image search
- Audio content search
- Hybrid multimodal queries

Example:
    from mayskull.rag.multimodal import (
        MultimodalIndexer,
        ModalRetriever,
        VisionSearch,
        AudioSearch,
        HybridSearch
    )
    
    # Create indexer
    indexer = MultimodalIndexer()
    
    # Index documents
    doc_id = indexer.index_document(
        content=image_bytes,
        content_type=ContentType.IMAGE,
        embedding=image_embedding,
        metadata={"scene": "outdoor", "objects": ["tree", "sky"]}
    )
    
    # Create retriever
    retriever = ModalRetriever(indexer)
    
    # Cross-modal retrieval (text → image)
    results = retriever.retrieve(
        query_embedding=text_embedding,
        query_type=ContentType.TEXT,
        target_types=[ContentType.IMAGE],
        top_k=5
    )
    
    # Vision search
    vision_search = VisionSearch(indexer, retriever)
    results = vision_search.search_by_image(
        query_embedding=image_embedding,
        top_k=10
    )
    
    # Audio search
    audio_search = AudioSearch(indexer, retriever)
    results = audio_search.search_by_transcription(
        text_embedding=text_embedding,
        query_text="machine learning discussion",
        top_k=5
    )
    
    # Hybrid search (text + image)
    hybrid_search = HybridSearch(indexer, retriever)
    results = hybrid_search.search_text_image(
        text="red sports car",
        text_embedding=text_embedding,
        image_embedding=image_embedding,
        top_k=10
    )
"""

from mayskull.rag.multimodal.modal_indexer import (
    MultimodalIndexer,
    IndexEntry,
    IndexStats,
    IndexType,
    DocumentMetadata
)

from mayskull.rag.multimodal.modal_retriever import (
    ModalRetriever,
    RetrievalResult,
    RetrievalConfig,
    RetrievalMode,
    SimilarityMetric
)

from mayskull.rag.multimodal.vision_search import (
    VisionSearch,
    VisualSearchResult,
    VisualFeature,
    ImageQuery
)

from mayskull.rag.multimodal.audio_search import (
    AudioSearch,
    AudioSearchResult,
    AudioQueryType
)

from mayskull.rag.multimodal.hybrid_search import (
    HybridSearch,
    HybridResult,
    HybridQuery,
    FusionStrategy
)


__all__ = [
    # Indexer
    "MultimodalIndexer",
    "IndexEntry",
    "IndexStats",
    "IndexType",
    "DocumentMetadata",
    
    # Retriever
    "ModalRetriever",
    "RetrievalResult",
    "RetrievalConfig",
    "RetrievalMode",
    "SimilarityMetric",
    
    # Vision Search
    "VisionSearch",
    "VisualSearchResult",
    "VisualFeature",
    "ImageQuery",
    
    # Audio Search
    "AudioSearch",
    "AudioSearchResult",
    "AudioQueryType",
    
    # Hybrid Search
    "HybridSearch",
    "HybridResult",
    "HybridQuery",
    "FusionStrategy",
]
