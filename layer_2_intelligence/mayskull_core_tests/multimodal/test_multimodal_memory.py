# ═══════════════════════════════════════════════════════════════════════════════
# MaySkull - Multimodal Memory Tests
# ═══════════════════════════════════════════════════════════════════════════════

"""
Comprehensive tests for multimodal memory system.

Tests:
- ModalMemoryRouter routing and storage
- ImageMemory visual feature indexing
- AudioMemory transcription and acoustic features
- VideoMemory temporal frame sequences
- CrossModalAssociator relationship tracking
- MultimodalRetriever cross-modal search
"""

import pytest
import numpy as np
from uuid import uuid4
from datetime import datetime

from mayskull.multimodal.modality import ModalityType
from mayskull.multimodal.schemas import ModalEmbedding, ModalityMetadata

from mayskull.memory.multimodal import (
    ModalMemoryRouter,
    ModalMemoryBackend,
    ModalMemoryQuery,
    ImageMemory,
    ImageFeatures,
    AudioMemory,
    AudioFeatures,
    VideoMemory,
    VideoFeatures,
    VideoSegment,
    CrossModalAssociator,
    AssociationType,
    MultimodalRetriever,
    RetrievalConfig,
    SearchMode,
    RerankingStrategy,
)


# ═══════════════════════════════════════════════════════════════════════════════
# Test Fixtures
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.fixture
def sample_embeddings():
    """Generate sample embeddings for testing."""
    def create_embedding(seed: int = 0) -> ModalEmbedding:
        np.random.seed(seed)
        vector = np.random.randn(512).astype(np.float32)
        vector = vector / np.linalg.norm(vector)  # Normalize
        return ModalEmbedding(
            vector=vector,
            dimension=512,
            model_name="test-model",
            normalized=True
        )
    return create_embedding


@pytest.fixture
def sample_metadata():
    """Generate sample metadata for testing."""
    def create_metadata(modality: ModalityType, source: str = "test") -> ModalityMetadata:
        return ModalityMetadata(
            modality_type=modality,
            format="jpg" if modality == ModalityType.IMAGE else "wav" if modality == ModalityType.AUDIO else "mp4" if modality == ModalityType.VIDEO else "txt",
            size_bytes=1024,
            source_uri=f"{source}://test_file"
        )
    return create_metadata


@pytest.fixture
def memory_router():
    """Create configured memory router."""
    router = ModalMemoryRouter()
    
    # Register backends
    router.register_backend(ModalityType.IMAGE, ImageMemory())
    router.register_backend(ModalityType.AUDIO, AudioMemory())
    router.register_backend(ModalityType.VIDEO, VideoMemory())
    
    return router


@pytest.fixture
def associator(memory_router):
    """Create cross-modal associator."""
    return CrossModalAssociator(memory_router=memory_router)


@pytest.fixture
def retriever(memory_router, associator):
    """Create multimodal retriever."""
    return MultimodalRetriever(
        router=memory_router,
        associator=associator
    )


# ═══════════════════════════════════════════════════════════════════════════════
# ModalMemoryRouter Tests
# ═══════════════════════════════════════════════════════════════════════════════

def test_router_initialization(memory_router):
    """Test router initializes correctly."""
    assert memory_router is not None
    assert len(memory_router.backends) == 3
    assert ModalityType.IMAGE in memory_router.backends
    assert ModalityType.AUDIO in memory_router.backends
    assert ModalityType.VIDEO in memory_router.backends


def test_router_store_retrieve(memory_router, sample_embeddings, sample_metadata):
    """Test storing and retrieving from router."""
    # Store image
    embedding = sample_embeddings(42)
    metadata = sample_metadata(ModalityType.IMAGE)
    
    memory_id = memory_router.store(
        modality=ModalityType.IMAGE,
        content="test_image.jpg",
        embedding=embedding,
        metadata=metadata
    )
    
    assert memory_id is not None
    
    # Retrieve
    entry = memory_router.get(memory_id)
    assert entry is not None
    assert entry.modality == ModalityType.IMAGE
    assert entry.content_reference == "test_image.jpg"


def test_router_retrieve_by_similarity(memory_router, sample_embeddings, sample_metadata):
    """Test similarity-based retrieval."""
    # Store multiple images
    stored_ids = []
    for i in range(5):
        memory_id = memory_router.store(
            modality=ModalityType.IMAGE,
            content=f"image_{i}.jpg",
            embedding=sample_embeddings(i),
            metadata=sample_metadata(ModalityType.IMAGE)
        )
        stored_ids.append(memory_id)
    
    # Query with similar embedding
    query_embedding = sample_embeddings(0)  # Similar to first image
    
    query = ModalMemoryQuery(
        query_embedding=query_embedding,
        target_modalities=[ModalityType.IMAGE],
        top_k=3
    )
    
    result = memory_router.retrieve(query)
    
    assert len(result.entries) > 0
    assert result.entries[0].memory_id == stored_ids[0]  # Most similar


def test_router_cross_modal_association(memory_router, sample_embeddings, sample_metadata):
    """Test cross-modal association tracking."""
    # Store image and text
    image_id = memory_router.store(
        modality=ModalityType.IMAGE,
        content="photo.jpg",
        embedding=sample_embeddings(10),
        metadata=sample_metadata(ModalityType.IMAGE)
    )
    
    audio_id = memory_router.store(
        modality=ModalityType.AUDIO,
        content="audio.wav",
        embedding=sample_embeddings(20),
        metadata=sample_metadata(ModalityType.AUDIO)
    )
    
    # Create association
    success = memory_router.associate(image_id, audio_id, strength=0.8)
    assert success
    
    # Verify association exists
    image_entry = memory_router.get(image_id)
    assert audio_id in image_entry.associated_memories


# ═══════════════════════════════════════════════════════════════════════════════
# ImageMemory Tests
# ═══════════════════════════════════════════════════════════════════════════════

def test_image_memory_store(sample_embeddings):
    """Test image memory storage."""
    image_memory = ImageMemory()
    
    features = ImageFeatures(
        width=1920,
        height=1080,
        aspect_ratio=16/9,
        format="JPEG",
        detected_objects=["cat", "sofa"],
        scene_classification="indoor"
    )
    
    memory_id = image_memory.store_image(
        image_reference="cat_sofa.jpg",
        embedding=sample_embeddings(100),
        features=features,
        caption="A cat on a sofa"
    )
    
    assert memory_id is not None
    assert image_memory.count() == 1


def test_image_memory_find_by_objects(sample_embeddings):
    """Test finding images by detected objects."""
    image_memory = ImageMemory()
    
    # Store images with different objects
    for i, objects in enumerate([
        ["cat", "sofa"],
        ["dog", "park"],
        ["cat", "window"]
    ]):
        features = ImageFeatures(
            width=1920,
            height=1080,
            aspect_ratio=16/9,
            format="JPEG",
            detected_objects=objects
        )
        
        image_memory.store_image(
            image_reference=f"image_{i}.jpg",
            embedding=sample_embeddings(200 + i),
            features=features
        )
    
    # Find images with "cat"
    results = image_memory.find_by_objects(["cat"], top_k=10)
    assert len(results) == 2


def test_image_memory_find_by_scene(sample_embeddings):
    """Test finding images by scene type."""
    image_memory = ImageMemory()
    
    for i, scene in enumerate(["indoor", "outdoor", "indoor"]):
        features = ImageFeatures(
            width=1920,
            height=1080,
            aspect_ratio=16/9,
            format="JPEG",
            scene_classification=scene
        )
        
        image_memory.store_image(
            image_reference=f"image_{i}.jpg",
            embedding=sample_embeddings(300 + i),
            features=features
        )
    
    # Find indoor scenes
    results = image_memory.find_by_scene("indoor", top_k=10)
    assert len(results) == 2


# ═══════════════════════════════════════════════════════════════════════════════
# AudioMemory Tests
# ═══════════════════════════════════════════════════════════════════════════════

def test_audio_memory_store(sample_embeddings):
    """Test audio memory storage."""
    audio_memory = AudioMemory()
    
    features = AudioFeatures(
        duration_seconds=30.5,
        sample_rate=16000,
        channels=1,
        format="WAV",
        is_speech=True,
        audio_class="speech"
    )
    
    memory_id = audio_memory.store_audio(
        audio_reference="interview.wav",
        embedding=sample_embeddings(400),
        features=features,
        transcription="Hello, how are you today?",
        language="en"
    )
    
    assert memory_id is not None
    assert audio_memory.count() == 1


def test_audio_memory_find_by_text(sample_embeddings):
    """Test finding audio by transcription text."""
    audio_memory = AudioMemory(config={"enable_transcription_search": True})
    
    # Store audio clips with transcriptions
    transcriptions = [
        "The weather is beautiful today",
        "I love programming in Python",
        "The weather forecast looks good"
    ]
    
    for i, transcript in enumerate(transcriptions):
        features = AudioFeatures(
            duration_seconds=10.0,
            sample_rate=16000,
            channels=1,
            format="WAV",
            is_speech=True
        )
        
        audio_memory.store_audio(
            audio_reference=f"audio_{i}.wav",
            embedding=sample_embeddings(500 + i),
            features=features,
            transcription=transcript,
            language="en"
        )
    
    # Search for "weather"
    results = audio_memory.find_by_text("weather", top_k=10)
    assert len(results) == 2


def test_audio_memory_find_by_speaker(sample_embeddings):
    """Test finding audio by speaker."""
    audio_memory = AudioMemory()
    
    for i, speaker in enumerate(["speaker_001", "speaker_002", "speaker_001"]):
        features = AudioFeatures(
            duration_seconds=10.0,
            sample_rate=16000,
            channels=1,
            format="WAV"
        )
        
        audio_memory.store_audio(
            audio_reference=f"audio_{i}.wav",
            embedding=sample_embeddings(600 + i),
            features=features,
            speaker_id=speaker
        )
    
    # Find audio from speaker_001
    results = audio_memory.find_by_speaker("speaker_001", top_k=10)
    assert len(results) == 2


# ═══════════════════════════════════════════════════════════════════════════════
# VideoMemory Tests
# ═══════════════════════════════════════════════════════════════════════════════

def test_video_memory_store(sample_embeddings):
    """Test video memory storage."""
    video_memory = VideoMemory()
    
    features = VideoFeatures(
        duration_seconds=120.0,
        num_frames=3600,
        fps=30.0,
        width=1920,
        height=1080,
        aspect_ratio=16/9,
        codec="H.264",
        video_class="tutorial"
    )
    
    segments = [
        VideoSegment(
            start_frame=0,
            end_frame=900,
            start_time=0.0,
            end_time=30.0,
            segment_type="intro",
            description="Introduction scene"
        ),
        VideoSegment(
            start_frame=900,
            end_frame=2700,
            start_time=30.0,
            end_time=90.0,
            segment_type="main",
            description="Main content"
        )
    ]
    
    memory_id = video_memory.store_video(
        video_reference="tutorial.mp4",
        embedding=sample_embeddings(700),
        features=features,
        segments=segments,
        title="Python Tutorial"
    )
    
    assert memory_id is not None
    assert video_memory.count() == 1


def test_video_memory_find_by_scene(sample_embeddings):
    """Test finding videos by scene description."""
    video_memory = VideoMemory()
    
    videos = [
        ("beach_sunset.mp4", "Beautiful sunset at the beach"),
        ("city_tour.mp4", "Tour of the city downtown"),
        ("beach_day.mp4", "Fun day at the beach")
    ]
    
    for i, (filename, description) in enumerate(videos):
        features = VideoFeatures(
            duration_seconds=60.0,
            num_frames=1800,
            fps=30.0,
            width=1920,
            height=1080,
            aspect_ratio=16/9,
            codec="H.264"
        )
        
        video_memory.store_video(
            video_reference=filename,
            embedding=sample_embeddings(800 + i),
            features=features,
            description=description
        )
    
    # Search for "beach"
    results = video_memory.find_by_scene("beach", top_k=10)
    assert len(results) == 2


def test_video_memory_temporal_search(sample_embeddings):
    """Test temporal frame-level search."""
    video_memory = VideoMemory()
    
    # Create frame embeddings
    frame_embeddings = [sample_embeddings(900 + i) for i in range(10)]
    
    features = VideoFeatures(
        duration_seconds=10.0,
        num_frames=300,
        fps=30.0,
        width=1920,
        height=1080,
        aspect_ratio=16/9,
        codec="H.264",
        keyframes=[0, 150, 299]
    )
    
    memory_id = video_memory.store_video(
        video_reference="video.mp4",
        embedding=sample_embeddings(950),
        frame_embeddings=frame_embeddings,
        features=features
    )
    
    # Search for specific frame
    query_embedding = sample_embeddings(900)  # Same as first frame
    matches = video_memory.find_temporal_match(
        query_embedding=query_embedding,
        top_k=5,
        min_similarity=0.5
    )
    
    assert len(matches) > 0
    assert matches[0][0] == memory_id  # Found in correct video


# ═══════════════════════════════════════════════════════════════════════════════
# CrossModalAssociator Tests
# ═══════════════════════════════════════════════════════════════════════════════

def test_associator_create_association(associator, memory_router, sample_embeddings, sample_metadata):
    """Test creating explicit associations."""
    # Store two memories
    image_id = memory_router.store(
        modality=ModalityType.IMAGE,
        content="photo.jpg",
        embedding=sample_embeddings(1000),
        metadata=sample_metadata(ModalityType.IMAGE)
    )
    
    audio_id = memory_router.store(
        modality=ModalityType.AUDIO,
        content="audio.wav",
        embedding=sample_embeddings(1001),
        metadata=sample_metadata(ModalityType.AUDIO)
    )
    
    # Create association
    assoc_id = associator.create_association(
        source_id=image_id,
        target_id=audio_id,
        association_type=AssociationType.IMAGE_AUDIO_DESCRIPTION,
        strength=0.9
    )
    
    assert assoc_id is not None
    
    # Verify association exists
    associations = associator.get_associations(image_id)
    assert len(associations) > 0
    assert associations[0].target_id == audio_id


def test_associator_discover_associations(associator, memory_router, sample_embeddings, sample_metadata):
    """Test automatic association discovery."""
    # Store similar memories
    base_embedding = sample_embeddings(2000)
    
    image_id = memory_router.store(
        modality=ModalityType.IMAGE,
        content="photo.jpg",
        embedding=base_embedding,
        metadata=sample_metadata(ModalityType.IMAGE)
    )
    
    # Store audio with similar embedding
    audio_embedding = ModalEmbedding(
        vector=base_embedding.vector + np.random.randn(512).astype(np.float32) * 0.1,
        dimension=512,
        model_name="test-model"
    )
    audio_embedding.normalize()
    
    audio_id = memory_router.store(
        modality=ModalityType.AUDIO,
        content="audio.wav",
        embedding=audio_embedding,
        metadata=sample_metadata(ModalityType.AUDIO)
    )
    
    # Discover associations
    discovered = associator.discover_associations(
        source_id=image_id,
        target_modalities=[ModalityType.AUDIO],
        threshold=0.5,
        top_k=5
    )
    
    assert len(discovered) > 0


def test_associator_get_associated_memories(associator, memory_router, sample_embeddings, sample_metadata):
    """Test retrieving associated memory IDs."""
    # Store and associate memories
    image_id = memory_router.store(
        modality=ModalityType.IMAGE,
        content="photo.jpg",
        embedding=sample_embeddings(3000),
        metadata=sample_metadata(ModalityType.IMAGE)
    )
    
    audio_ids = []
    for i in range(3):
        audio_id = memory_router.store(
            modality=ModalityType.AUDIO,
            content=f"audio_{i}.wav",
            embedding=sample_embeddings(3001 + i),
            metadata=sample_metadata(ModalityType.AUDIO)
        )
        audio_ids.append(audio_id)
        
        associator.create_association(
            source_id=image_id,
            target_id=audio_id,
            association_type=AssociationType.IMAGE_AUDIO_DESCRIPTION,
            strength=0.8
        )
    
    # Get associated memories
    associated = associator.get_associated_memories(
        memory_id=image_id,
        target_modality=ModalityType.AUDIO
    )
    
    assert len(associated) == 3
    assert all(aid in audio_ids for aid in associated)


# ═══════════════════════════════════════════════════════════════════════════════
# MultimodalRetriever Tests
# ═══════════════════════════════════════════════════════════════════════════════

def test_retriever_basic_search(retriever, memory_router, sample_embeddings, sample_metadata):
    """Test basic retrieval."""
    # Store memories
    for i in range(5):
        memory_router.store(
            modality=ModalityType.IMAGE,
            content=f"image_{i}.jpg",
            embedding=sample_embeddings(4000 + i),
            metadata=sample_metadata(ModalityType.IMAGE)
        )
    
    # Retrieve
    query_embedding = sample_embeddings(4000)
    result = retriever.retrieve(
        query_embedding=query_embedding,
        target_modalities=[ModalityType.IMAGE],
        top_k=3
    )
    
    assert len(result.entries) > 0  # At least some results
    assert result.total_results >= 1


def test_retriever_cross_modal_search(retriever, memory_router, associator, sample_embeddings, sample_metadata):
    """Test cross-modal retrieval."""
    # Store image
    image_id = memory_router.store(
        modality=ModalityType.IMAGE,
        content="sunset.jpg",
        embedding=sample_embeddings(5000),
        metadata=sample_metadata(ModalityType.IMAGE)
    )
    
    # Store associated audio
    audio_id = memory_router.store(
        modality=ModalityType.AUDIO,
        content="description.wav",
        embedding=sample_embeddings(5001),
        metadata=sample_metadata(ModalityType.AUDIO)
    )
    
    # Create association
    associator.create_association(
        source_id=image_id,
        target_id=audio_id,
        association_type=AssociationType.IMAGE_AUDIO_DESCRIPTION,
        strength=0.9
    )
    
    # Cross-modal search: Image query → Audio results
    result = retriever.cross_modal_search(
        query_embedding=sample_embeddings(5000),
        query_modality=ModalityType.IMAGE,
        target_modality=ModalityType.AUDIO,
        top_k=5
    )
    
    assert result.search_mode == SearchMode.CROSS_MODAL
    # Should find associated audio if threshold is reasonable


def test_retriever_with_reranking(retriever, memory_router, sample_embeddings, sample_metadata):
    """Test retrieval with reranking."""
    # Store memories
    for i in range(10):
        memory_router.store(
            modality=ModalityType.IMAGE,
            content=f"image_{i}.jpg",
            embedding=sample_embeddings(6000 + i),
            metadata=sample_metadata(ModalityType.IMAGE),
            importance_score=i / 10  # Varying importance
        )
    
    # Retrieve with reranking
    config = RetrievalConfig(
        reranking_strategy=RerankingStrategy.COMBINED,
        top_k=5,
        similarity_threshold=0.0  # Lower threshold to get more results
    )
    
    result = retriever.retrieve(
        query_embedding=sample_embeddings(6000),
        target_modalities=[ModalityType.IMAGE],
        config=config
    )
    
    assert result.reranked
    assert len(result.entries) > 0  # At least some results


# ═══════════════════════════════════════════════════════════════════════════════
# Integration Tests
# ═══════════════════════════════════════════════════════════════════════════════

def test_end_to_end_multimodal_workflow(
    memory_router,
    associator,
    retriever,
    sample_embeddings,
    sample_metadata
):
    """Test complete multimodal workflow."""
    # 1. Store image
    image_id = memory_router.store(
        modality=ModalityType.IMAGE,
        content="vacation_photo.jpg",
        embedding=sample_embeddings(7000),
        metadata=sample_metadata(ModalityType.IMAGE, "camera")
    )
    
    # 2. Store audio description
    audio_id = memory_router.store(
        modality=ModalityType.AUDIO,
        content="description.wav",
        embedding=sample_embeddings(7001),
        metadata=sample_metadata(ModalityType.AUDIO, "microphone")
    )
    
    # 3. Store video
    video_id = memory_router.store(
        modality=ModalityType.VIDEO,
        content="vacation_video.mp4",
        embedding=sample_embeddings(7002),
        metadata=sample_metadata(ModalityType.VIDEO, "camera")
    )
    
    # 4. Create associations
    associator.create_association(
        image_id, audio_id,
        AssociationType.IMAGE_AUDIO_DESCRIPTION,
        0.9
    )
    
    associator.create_association(
        video_id, audio_id,
        AssociationType.VIDEO_AUDIO,
        0.95
    )
    
    # 5. Retrieve with associations
    result = retriever.retrieve(
        query_embedding=sample_embeddings(7000),
        target_modalities=[ModalityType.IMAGE, ModalityType.VIDEO],
        top_k=5
    )
    
    assert len(result.entries) > 0
    
    # 6. Get statistics
    stats = memory_router.get_statistics()
    assert stats["total_stores"] >= 3
    
    assoc_stats = associator.get_statistics()
    assert assoc_stats["total_associations"] >= 2


def test_multimodal_statistics(memory_router, associator):
    """Test statistics gathering."""
    router_stats = memory_router.get_statistics()
    assert "total_stores" in router_stats
    assert "backends" in router_stats
    
    assoc_stats = associator.get_statistics()
    assert "total_associations" in assoc_stats
    assert "by_type" in assoc_stats
