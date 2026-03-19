"""
Tests for Multimodal RAG (Phase 3.5)

Tests multimodal indexing, cross-modal retrieval, vision search, audio search, and hybrid search.
"""

import pytest
from datetime import datetime
from mayskull.cognition.multimodal import ContentType
from mayskull.rag.multimodal import (
    MultimodalIndexer,
    ModalRetriever,
    VisionSearch,
    AudioSearch,
    HybridSearch,
    IndexType,
    RetrievalConfig,
    SimilarityMetric,
    RetrievalMode,
    FusionStrategy
)


# ============================================================================
# INDEXER TESTS
# ============================================================================

def test_indexer_initialization():
    """Test indexer initialization."""
    indexer = MultimodalIndexer(embedding_dim=768)
    
    assert indexer.embedding_dim == 768
    assert len(indexer._indices) == 0
    assert indexer._created_at is not None


def test_index_text_document():
    """Test indexing text document."""
    indexer = MultimodalIndexer()
    
    content = b"Machine learning is awesome"
    embedding = [0.1] * 768
    
    doc_id = indexer.index_document(
        content=content,
        content_type=ContentType.TEXT,
        embedding=embedding,
        title="ML Article",
        tags={"ai", "ml"},
        keywords={"machine", "learning"},
        metadata={"author": "John"}
    )
    
    assert doc_id is not None
    assert len(doc_id) == 16
    
    # Verify document indexed
    entry = indexer.get_document(doc_id)
    assert entry is not None
    assert entry.content_type == ContentType.TEXT
    assert entry.metadata.title == "ML Article"
    assert "ai" in entry.metadata.tags
    assert "machine" in entry.keywords
    assert IndexType.KEYWORD in entry.index_types


def test_index_image_document():
    """Test indexing image document."""
    indexer = MultimodalIndexer()
    
    content = b"\x89PNG\r\n\x1a\n" + b"fake_image_data"
    embedding = [0.2] * 768
    
    doc_id = indexer.index_document(
        content=content,
        content_type=ContentType.IMAGE,
        embedding=embedding,
        metadata={
            "scene_tags": ["outdoor", "beach"],
            "detected_objects": ["person", "umbrella"],
            "dominant_colors": ["#4287f5", "#ffffff"]
        }
    )
    
    assert doc_id is not None
    
    entry = indexer.get_document(doc_id)
    assert entry.content_type == ContentType.IMAGE
    assert IndexType.VISUAL in entry.index_types
    assert "outdoor" in entry.metadata.custom.get("scene_tags", [])


def test_index_audio_document():
    """Test indexing audio document."""
    indexer = MultimodalIndexer()
    
    content = b"RIFF" + b"fake_audio_data"
    embedding = [0.3] * 768
    
    doc_id = indexer.index_document(
        content=content,
        content_type=ContentType.AUDIO,
        embedding=embedding,
        metadata={
            "transcription": "Hello world",
            "duration_seconds": 5.2,
            "speakers": [{"speaker_id": "S1", "gender": "male"}],
            "sentiment": {"overall": "positive", "confidence": 0.85}
        }
    )
    
    assert doc_id is not None
    
    entry = indexer.get_document(doc_id)
    assert entry.content_type == ContentType.AUDIO
    assert IndexType.TEMPORAL in entry.index_types


def test_index_batch():
    """Test batch indexing."""
    indexer = MultimodalIndexer()
    
    documents = [
        (b"doc1", ContentType.TEXT, [0.1] * 768, {"title": "Doc 1"}),
        (b"doc2", ContentType.TEXT, [0.2] * 768, {"title": "Doc 2"}),
        (b"doc3", ContentType.IMAGE, [0.3] * 768, {"scene": "indoor"})
    ]
    
    doc_ids = indexer.index_batch(documents)
    
    assert len(doc_ids) == 3
    assert all(doc_id is not None for doc_id in doc_ids)


def test_search_by_content_type():
    """Test searching by content type."""
    indexer = MultimodalIndexer()
    
    # Index multiple documents
    indexer.index_document(b"text1", ContentType.TEXT, [0.1] * 768)
    indexer.index_document(b"image1", ContentType.IMAGE, [0.2] * 768)
    indexer.index_document(b"text2", ContentType.TEXT, [0.3] * 768)
    
    # Search for text documents
    text_docs = indexer.search_by_content_type(ContentType.TEXT)
    assert len(text_docs) == 2
    
    # Search for images
    image_docs = indexer.search_by_content_type(ContentType.IMAGE)
    assert len(image_docs) == 1


def test_search_by_keywords():
    """Test keyword search."""
    indexer = MultimodalIndexer()
    
    indexer.index_document(
        b"doc1",
        ContentType.TEXT,
        [0.1] * 768,
        keywords={"python", "programming"}
    )
    indexer.index_document(
        b"doc2",
        ContentType.TEXT,
        [0.2] * 768,
        keywords={"python", "data"}
    )
    indexer.index_document(
        b"doc3",
        ContentType.TEXT,
        [0.3] * 768,
        keywords={"java", "programming"}
    )
    
    # Search for "python"
    results = indexer.search_by_keywords({"python"})
    assert len(results) == 2
    
    # Search for "python" AND "data"
    results = indexer.search_by_keywords({"python", "data"}, require_all=True)
    assert len(results) == 1


def test_search_by_tags():
    """Test tag search."""
    indexer = MultimodalIndexer()
    
    indexer.index_document(
        b"doc1",
        ContentType.IMAGE,
        [0.1] * 768,
        tags={"outdoor", "beach"}
    )
    indexer.index_document(
        b"doc2",
        ContentType.IMAGE,
        [0.2] * 768,
        tags={"outdoor", "mountain"}
    )
    
    results = indexer.search_by_tags({"outdoor"})
    assert len(results) == 2
    
    results = indexer.search_by_tags({"beach"})
    assert len(results) == 1


def test_delete_document():
    """Test document deletion."""
    indexer = MultimodalIndexer()
    
    doc_id = indexer.index_document(
        b"doc1",
        ContentType.TEXT,
        [0.1] * 768,
        keywords={"test"}
    )
    
    assert indexer.get_document(doc_id) is not None
    
    deleted = indexer.delete_document(doc_id)
    assert deleted is True
    assert indexer.get_document(doc_id) is None
    
    # Try deleting again
    deleted = indexer.delete_document(doc_id)
    assert deleted is False


def test_get_statistics():
    """Test index statistics."""
    indexer = MultimodalIndexer()
    
    indexer.index_document(b"text1", ContentType.TEXT, [0.1] * 768)
    indexer.index_document(b"image1", ContentType.IMAGE, [0.2] * 768)
    indexer.index_document(b"audio1", ContentType.AUDIO, [0.3] * 768)
    
    stats = indexer.get_statistics()
    
    assert stats.total_documents == 3
    assert stats.by_content_type[ContentType.TEXT] == 1
    assert stats.by_content_type[ContentType.IMAGE] == 1
    assert stats.by_content_type[ContentType.AUDIO] == 1
    assert stats.index_size_mb > 0


# ============================================================================
# RETRIEVER TESTS
# ============================================================================

def test_retriever_initialization():
    """Test retriever initialization."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    
    assert retriever.indexer is indexer
    assert retriever._retrieval_stats["total_queries"] == 0


def test_unimodal_retrieval():
    """Test retrieval within same modality."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    
    # Index documents with similar embeddings
    indexer.index_document(b"doc1", ContentType.TEXT, [1.0, 0.0, 0.0])
    indexer.index_document(b"doc2", ContentType.TEXT, [0.9, 0.1, 0.0])
    indexer.index_document(b"doc3", ContentType.TEXT, [0.0, 1.0, 0.0])
    
    # Query with similar embedding
    results = retriever.retrieve(
        query_embedding=[1.0, 0.0, 0.0],
        query_type=ContentType.TEXT,
        target_types=[ContentType.TEXT],
        config=RetrievalConfig(top_k=2)
    )
    
    assert len(results) <= 2
    assert all(r.content_type == ContentType.TEXT for r in results)
    assert all(r.retrieval_mode == RetrievalMode.UNIMODAL for r in results)
    assert results[0].similarity_score >= results[-1].similarity_score


def test_cross_modal_retrieval():
    """Test retrieval across modalities."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    
    # Index text and images
    indexer.index_document(b"text1", ContentType.TEXT, [1.0, 0.0])
    indexer.index_document(b"image1", ContentType.IMAGE, [0.9, 0.1])
    indexer.index_document(b"image2", ContentType.IMAGE, [0.0, 1.0])
    
    # Text query → Find images
    results = retriever.retrieve(
        query_embedding=[1.0, 0.0],
        query_type=ContentType.TEXT,
        target_types=[ContentType.IMAGE],
        config=RetrievalConfig(top_k=2)
    )
    
    assert len(results) <= 2
    assert all(r.content_type == ContentType.IMAGE for r in results)
    assert all(r.retrieval_mode == RetrievalMode.CROSS_MODAL for r in results)


def test_keyword_boosting():
    """Test keyword boosting in retrieval."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    
    # Index documents with keywords
    indexer.index_document(
        b"doc1",
        ContentType.TEXT,
        [0.5, 0.5],
        keywords={"machine", "learning"}
    )
    indexer.index_document(
        b"doc2",
        ContentType.TEXT,
        [0.5, 0.5],
        keywords={"deep", "learning"}
    )
    
    # Query with keyword boost
    config = RetrievalConfig(boost_keywords=True, keyword_boost=0.5)
    results = retriever.retrieve(
        query_embedding=[0.5, 0.5],
        query_keywords=["machine", "learning"],
        target_types=[ContentType.TEXT],
        config=config
    )
    
    assert len(results) > 0
    assert len(results[0].matched_keywords) > 0


def test_retrieve_similar():
    """Test finding similar documents."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    
    # Index documents
    doc_id1 = indexer.index_document(b"doc1", ContentType.TEXT, [1.0, 0.0])
    indexer.index_document(b"doc2", ContentType.TEXT, [0.9, 0.1])
    indexer.index_document(b"doc3", ContentType.TEXT, [0.0, 1.0])
    
    # Find similar to doc1
    results = retriever.retrieve_similar(doc_id1, top_k=2)
    
    assert len(results) <= 2
    assert all(r.doc_id != doc_id1 for r in results)  # Excludes self


def test_multimodal_fusion():
    """Test multimodal query fusion."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    
    # Index documents
    indexer.index_document(b"doc1", ContentType.IMAGE, [1.0, 0.0])
    indexer.index_document(b"doc2", ContentType.IMAGE, [0.5, 0.5])
    indexer.index_document(b"doc3", ContentType.IMAGE, [0.0, 1.0])
    
    # Multi-query fusion
    queries = [
        ([1.0, 0.0], ContentType.TEXT, 0.7),
        ([0.0, 1.0], ContentType.TEXT, 0.3)
    ]
    
    results = retriever.retrieve_multimodal(
        queries=queries,
        target_types=[ContentType.IMAGE],
        top_k=3
    )
    
    assert len(results) <= 3
    assert all(r.retrieval_mode == RetrievalMode.MULTIMODAL for r in results)


# ============================================================================
# VISION SEARCH TESTS
# ============================================================================

def test_vision_search_initialization():
    """Test vision search initialization."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    vision = VisionSearch(indexer, retriever)
    
    assert vision.indexer is indexer
    assert vision.retriever is retriever


def test_search_by_image():
    """Test image similarity search."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    vision = VisionSearch(indexer, retriever)
    
    # Index images
    indexer.index_document(
        b"image1",
        ContentType.IMAGE,
        [1.0, 0.0],
        metadata={"dominant_colors": ["#ff0000", "#00ff00"]}
    )
    indexer.index_document(
        b"image2",
        ContentType.IMAGE,
        [0.9, 0.1],
        metadata={"dominant_colors": ["#ff0000", "#0000ff"]}
    )
    
    # Search by image
    results = vision.search_by_image(
        query_embedding=[1.0, 0.0],
        color_palette=["#ff0000"],
        top_k=2
    )
    
    assert len(results) <= 2
    assert all(r.content_type == ContentType.IMAGE for r in results)
    assert all(hasattr(r, "color_match") for r in results)


def test_search_by_text():
    """Test text to image search."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    vision = VisionSearch(indexer, retriever)
    
    # Index images
    indexer.index_document(
        b"image1",
        ContentType.IMAGE,
        [1.0, 0.0],
        keywords={"sunset", "beach"}
    )
    
    # Search by text
    results = vision.search_by_text(
        text_embedding=[1.0, 0.0],
        text="sunset beach",
        top_k=5
    )
    
    assert len(results) <= 5
    assert all(r.content_type == ContentType.IMAGE for r in results)


def test_search_by_scene():
    """Test scene-based search."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    vision = VisionSearch(indexer, retriever)
    
    # Index images with scene tags
    indexer.index_document(
        b"image1",
        ContentType.IMAGE,
        [1.0, 0.0],
        tags={"outdoor", "beach"},
        metadata={"scene_tags": ["outdoor", "beach"]}
    )
    indexer.index_document(
        b"image2",
        ContentType.IMAGE,
        [0.0, 1.0],
        tags={"indoor", "office"},
        metadata={"scene_tags": ["indoor", "office"]}
    )
    
    # Search by scene
    results = vision.search_by_scene(
        scene_tags=["outdoor", "beach"],
        top_k=5
    )
    
    assert len(results) >= 1
    assert results[0].scene_match > 0


def test_search_by_objects():
    """Test object-based search."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    vision = VisionSearch(indexer, retriever)
    
    # Index images with objects
    indexer.index_document(
        b"image1",
        ContentType.IMAGE,
        [1.0, 0.0],
        tags={"person", "dog"},
        metadata={"detected_objects": ["person", "dog"]}
    )
    
    # Search by objects
    results = vision.search_by_objects(
        object_tags=["person", "dog"],
        top_k=5
    )
    
    assert len(results) >= 1
    assert len(results[0].object_overlap) > 0


def test_search_by_color():
    """Test color-based search."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    vision = VisionSearch(indexer, retriever)
    
    # Index images with colors
    indexer.index_document(
        b"image1",
        ContentType.IMAGE,
        [1.0, 0.0],
        metadata={"dominant_colors": ["#ff0000", "#00ff00"]}
    )
    
    # Search by color
    results = vision.search_by_color(
        color_palette=["#ff0000"],
        top_k=5
    )
    
    assert all(r.content_type == ContentType.IMAGE for r in results)


# ============================================================================
# AUDIO SEARCH TESTS
# ============================================================================

def test_audio_search_initialization():
    """Test audio search initialization."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    audio = AudioSearch(indexer, retriever)
    
    assert audio.indexer is indexer
    assert audio.retriever is retriever


def test_search_by_transcription():
    """Test transcription-based search."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    audio = AudioSearch(indexer, retriever)
    
    # Index audio with transcription
    indexer.index_document(
        b"audio1",
        ContentType.AUDIO,
        [1.0, 0.0],
        keywords={"machine", "learning"},
        metadata={
            "transcription": "This is about machine learning",
            "duration_seconds": 10.5
        }
    )
    
    # Search by transcription
    results = audio.search_by_transcription(
        text_embedding=[1.0, 0.0],
        query_text="machine learning",
        top_k=5
    )
    
    assert len(results) <= 5
    assert all(r.content_type == ContentType.AUDIO for r in results)
    assert all(hasattr(r, "transcription_match") for r in results)


def test_search_by_speaker():
    """Test speaker-based search."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    audio = AudioSearch(indexer, retriever)
    
    # Index audio with speaker info
    indexer.index_document(
        b"audio1",
        ContentType.AUDIO,
        [1.0, 0.0],
        metadata={
            "speakers": [
                {"speaker_id": "S1", "gender": "male", "age_range": "30-40"}
            ],
            "duration_seconds": 5.0
        }
    )
    
    # Search by speaker
    results = audio.search_by_speaker(
        speaker_id="S1",
        speaker_gender="male",
        top_k=5
    )
    
    assert len(results) >= 1
    assert results[0].speaker_match > 0


def test_search_by_sentiment():
    """Test sentiment-based search."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    audio = AudioSearch(indexer, retriever)
    
    # Index audio with sentiment
    indexer.index_document(
        b"audio1",
        ContentType.AUDIO,
        [1.0, 0.0],
        metadata={
            "sentiment": {"overall": "positive", "confidence": 0.85},
            "duration_seconds": 3.0
        }
    )
    
    # Search by sentiment
    results = audio.search_by_sentiment(
        sentiment="positive",
        min_score=0.7,
        top_k=5
    )
    
    assert len(results) >= 1
    assert results[0].sentiment_match >= 0.7


def test_search_by_duration():
    """Test duration-based search."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    audio = AudioSearch(indexer, retriever)
    
    # Index audio files
    indexer.index_document(
        b"audio1",
        ContentType.AUDIO,
        [1.0, 0.0],
        metadata={"duration_seconds": 5.0}
    )
    indexer.index_document(
        b"audio2",
        ContentType.AUDIO,
        [0.0, 1.0],
        metadata={"duration_seconds": 15.0}
    )
    
    # Search by duration
    results = audio.search_by_duration(
        min_duration=4.0,
        max_duration=10.0,
        top_k=5
    )
    
    assert len(results) >= 1
    assert all(r.duration_seconds >= 4.0 for r in results)
    assert all(r.duration_seconds <= 10.0 for r in results)


# ============================================================================
# HYBRID SEARCH TESTS
# ============================================================================

def test_hybrid_search_initialization():
    """Test hybrid search initialization."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    hybrid = HybridSearch(indexer, retriever)
    
    assert hybrid.indexer is indexer
    assert hybrid.retriever is retriever
    assert hybrid.vision_search is not None
    assert hybrid.audio_search is not None


def test_search_text_image():
    """Test text + image hybrid search."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    hybrid = HybridSearch(indexer, retriever)
    
    # Index images
    indexer.index_document(b"image1", ContentType.IMAGE, [1.0, 0.0])
    indexer.index_document(b"image2", ContentType.IMAGE, [0.0, 1.0])
    
    # Search with text + image
    results = hybrid.search_text_image(
        text="red car",
        text_embedding=[1.0, 0.0],
        image_embedding=[0.9, 0.1],
        top_k=5
    )
    
    assert len(results) <= 5
    assert all(hasattr(r, "fused_score") for r in results)


def test_search_text_audio():
    """Test text + audio hybrid search."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    hybrid = HybridSearch(indexer, retriever)
    
    # Index audio
    indexer.index_document(b"audio1", ContentType.AUDIO, [1.0, 0.0])
    indexer.index_document(b"audio2", ContentType.AUDIO, [0.0, 1.0])
    
    # Search with text + audio
    results = hybrid.search_text_audio(
        text="conversation",
        text_embedding=[1.0, 0.0],
        audio_embedding=[0.9, 0.1],
        top_k=5
    )
    
    assert len(results) <= 5


def test_multimodal_fusion_strategies():
    """Test different fusion strategies."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    hybrid = HybridSearch(indexer, retriever)
    
    # Index documents
    indexer.index_document(b"doc1", ContentType.IMAGE, [1.0, 0.0])
    indexer.index_document(b"doc2", ContentType.IMAGE, [0.5, 0.5])
    
    queries = [
        ([1.0, 0.0], ContentType.TEXT, 0.6),
        ([0.0, 1.0], ContentType.TEXT, 0.4)
    ]
    
    # Test weighted sum
    results1 = hybrid.search_multimodal_fusion(
        queries=queries,
        fusion_strategy=FusionStrategy.WEIGHTED_SUM,
        top_k=5
    )
    assert len(results1) <= 5
    
    # Test reciprocal rank
    results2 = hybrid.search_multimodal_fusion(
        queries=queries,
        fusion_strategy=FusionStrategy.RECIPROCAL_RANK,
        top_k=5
    )
    assert len(results2) <= 5


def test_search_with_filters():
    """Test search with metadata filters."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    hybrid = HybridSearch(indexer, retriever)
    
    # Index documents with metadata
    indexer.index_document(
        b"doc1",
        ContentType.TEXT,
        [1.0, 0.0],
        metadata={"author": "Alice", "year": 2024}
    )
    indexer.index_document(
        b"doc2",
        ContentType.TEXT,
        [0.9, 0.1],
        metadata={"author": "Bob", "year": 2024}
    )
    
    # Search with filters
    results = hybrid.search_with_filters(
        query_embedding=[1.0, 0.0],
        query_type=ContentType.TEXT,
        filters={"author": "Alice"},
        top_k=5
    )
    
    assert len(results) >= 1
    assert results[0].metadata["author"] == "Alice"


def test_search_similar_to_collection():
    """Test finding documents similar to a collection."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    hybrid = HybridSearch(indexer, retriever)
    
    # Index documents
    doc_id1 = indexer.index_document(b"doc1", ContentType.TEXT, [1.0, 0.0])
    doc_id2 = indexer.index_document(b"doc2", ContentType.TEXT, [0.9, 0.1])
    indexer.index_document(b"doc3", ContentType.TEXT, [0.8, 0.2])
    indexer.index_document(b"doc4", ContentType.TEXT, [0.0, 1.0])
    
    # Find similar to collection
    results = hybrid.search_similar_to_collection(
        doc_ids=[doc_id1, doc_id2],
        top_k=2
    )
    
    assert len(results) <= 2
    assert all(r.doc_id not in [doc_id1, doc_id2] for r in results)


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

def test_end_to_end_multimodal_workflow():
    """Test complete multimodal RAG workflow."""
    # Create components
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    vision = VisionSearch(indexer, retriever)
    hybrid = HybridSearch(indexer, retriever)
    
    # Index multimodal documents
    text_id = indexer.index_document(
        b"Machine learning article",
        ContentType.TEXT,
        [1.0, 0.0, 0.0],
        keywords={"machine", "learning"}
    )
    
    image_id = indexer.index_document(
        b"Image of neural network",
        ContentType.IMAGE,
        [0.9, 0.1, 0.0],
        tags={"ai", "diagram"},
        metadata={"scene_tags": ["diagram", "technical"]}
    )
    
    audio_id = indexer.index_document(
        b"Audio lecture",
        ContentType.AUDIO,
        [0.8, 0.2, 0.0],
        metadata={
            "transcription": "Today we discuss machine learning",
            "duration_seconds": 60.0
        }
    )
    
    # Cross-modal retrieval (text → image)
    results = retriever.retrieve(
        query_embedding=[1.0, 0.0, 0.0],
        query_type=ContentType.TEXT,
        target_types=[ContentType.IMAGE],
        config=RetrievalConfig(top_k=5)
    )
    assert len(results) >= 1
    
    # Vision search
    vision_results = vision.search_by_scene(
        scene_tags=["diagram"],
        top_k=5
    )
    assert len(vision_results) >= 1
    
    # Hybrid search
    hybrid_results = hybrid.search_hybrid(
        text_query=("machine learning", [1.0, 0.0, 0.0]),
        target_types=[ContentType.TEXT, ContentType.IMAGE, ContentType.AUDIO],
        top_k=5
    )
    assert len(hybrid_results) >= 1
    
    # Check statistics
    stats = indexer.get_statistics()
    assert stats.total_documents == 3


def test_statistics():
    """Test statistics collection."""
    indexer = MultimodalIndexer()
    retriever = ModalRetriever(indexer)
    vision = VisionSearch(indexer, retriever)
    audio = AudioSearch(indexer, retriever)
    hybrid = HybridSearch(indexer, retriever)
    
    # Index and search
    indexer.index_document(b"doc1", ContentType.TEXT, [1.0, 0.0])
    indexer.index_document(b"image1", ContentType.IMAGE, [0.0, 1.0])
    
    retriever.retrieve([1.0, 0.0], config=RetrievalConfig(top_k=5))
    
    # Get statistics
    indexer_stats = indexer.get_statistics()
    assert indexer_stats.total_documents == 2
    
    retriever_stats = retriever.get_statistics()
    assert retriever_stats["total_queries"] == 1
    
    hybrid_stats = hybrid.get_statistics()
    assert "vision_stats" in hybrid_stats
    assert "audio_stats" in hybrid_stats


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
