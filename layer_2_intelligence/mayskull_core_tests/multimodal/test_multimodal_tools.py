"""
Tests for Multimodal Tools

Tests vision, audio, video tools and modality conversion.
"""

import pytest
from mayskull.tools.multimodal import (
    # Vision
    VisionTools,
    ImageFormat,
    DetectionConfidence,
    
    # Audio
    AudioTools,
    AudioFormat,
    AudioQuality,
    SpeakerGender,
    
    # Video
    VideoTools,
    VideoFormat,
    FrameType,
    
    # Conversion
    ModalityConverter,
    ConversionConfig
)
from mayskull.cognition.multimodal import ContentType, ConversionStrategy


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def vision_tools():
    """Create vision tools instance."""
    return VisionTools()


@pytest.fixture
def audio_tools():
    """Create audio tools instance."""
    return AudioTools()


@pytest.fixture
def video_tools():
    """Create video tools instance."""
    return VideoTools()


@pytest.fixture
def converter():
    """Create modality converter."""
    return ModalityConverter()


@pytest.fixture
def sample_image():
    """Create sample image bytes."""
    return b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00'


@pytest.fixture
def sample_audio():
    """Create sample audio bytes."""
    return b'RIFF\x00\x00\x00\x00WAVEfmt \x00\x00\x00\x00'


@pytest.fixture
def sample_video():
    """Create sample video bytes."""
    return b'\x00\x00\x00\x20ftypmp42'


# ============================================================================
# VISION TOOLS TESTS
# ============================================================================

def test_vision_extract_text(vision_tools, sample_image):
    """Test OCR text extraction."""
    result = vision_tools.extract_text(sample_image)
    
    assert result.text is not None
    assert 0 <= result.confidence <= 1
    assert result.language == "en"
    assert len(result.bounding_boxes) >= 0


def test_vision_detect_objects(vision_tools, sample_image):
    """Test object detection."""
    objects = vision_tools.detect_objects(sample_image)
    
    assert isinstance(objects, list)
    for obj in objects:
        assert obj.label is not None
        assert 0 <= obj.confidence <= 1
        assert obj.bounding_box.area > 0
        assert obj.confidence_level in DetectionConfidence


def test_vision_classify_scene(vision_tools, sample_image):
    """Test scene classification."""
    scenes = vision_tools.classify_scene(sample_image, top_k=3)
    
    assert isinstance(scenes, list)
    assert len(scenes) <= 3
    for scene, confidence in scenes:
        assert isinstance(scene, str)
        assert 0 <= confidence <= 1


def test_vision_analyze_colors(vision_tools, sample_image):
    """Test color analysis."""
    colors = vision_tools.analyze_colors(sample_image, num_colors=5)
    
    assert isinstance(colors, list)
    assert len(colors) <= 5
    for color, percentage in colors:
        assert isinstance(color, str)
        assert 0 <= percentage <= 1


def test_vision_analyze_image(vision_tools, sample_image):
    """Test complete image analysis."""
    analysis = vision_tools.analyze_image(sample_image)
    
    assert analysis.dimensions[0] > 0 and analysis.dimensions[1] > 0
    assert 0 <= analysis.quality_score <= 1
    assert analysis.scene is not None
    assert isinstance(analysis.colors, list)
    assert isinstance(analysis.objects, list)


def test_vision_generate_caption(vision_tools, sample_image):
    """Test caption generation."""
    caption = vision_tools.generate_caption(sample_image, max_length=100)
    
    assert isinstance(caption, str)
    assert len(caption) <= 100


def test_vision_compare_images(vision_tools, sample_image):
    """Test image comparison."""
    comparison = vision_tools.compare_images(sample_image, sample_image)
    
    assert "similarity_score" in comparison
    assert 0 <= comparison["similarity_score"] <= 1
    assert "object_overlap" in comparison
    assert "color_overlap" in comparison
    assert "scene_match" in comparison


def test_vision_base64_encoding(vision_tools, sample_image):
    """Test base64 encoding/decoding."""
    encoded = vision_tools.encode_base64(sample_image)
    decoded = vision_tools.decode_base64(encoded)
    
    assert isinstance(encoded, str)
    assert decoded == sample_image


def test_vision_statistics(vision_tools, sample_image):
    """Test statistics tracking."""
    vision_tools.extract_text(sample_image)
    vision_tools.detect_objects(sample_image)
    vision_tools.analyze_image(sample_image)
    
    stats = vision_tools.get_statistics()
    
    assert stats["ocr"] >= 1
    assert stats["detection"] >= 1
    assert stats["analysis"] >= 1


# ============================================================================
# AUDIO TOOLS TESTS
# ============================================================================

def test_audio_transcribe(audio_tools, sample_audio):
    """Test audio transcription."""
    result = audio_tools.transcribe(sample_audio)
    
    assert result.text is not None
    assert 0 <= result.confidence <= 1
    assert result.language is not None
    assert result.duration >= 0
    assert len(result.segments) >= 0


def test_audio_synthesize(audio_tools):
    """Test text-to-speech."""
    audio = audio_tools.synthesize("Hello world", voice="en-US-Neural")
    
    assert isinstance(audio, bytes)
    assert len(audio) > 0


def test_audio_detect_speakers(audio_tools, sample_audio):
    """Test speaker detection."""
    speakers = audio_tools.detect_speakers(sample_audio)
    
    assert isinstance(speakers, list)
    for speaker in speakers:
        assert speaker.speaker_id is not None
        assert speaker.gender in SpeakerGender
        assert 0 <= speaker.confidence <= 1
        assert speaker.speaking_time >= 0


def test_audio_classify(audio_tools, sample_audio):
    """Test audio classification."""
    classifications = audio_tools.classify_audio(sample_audio, top_k=3)
    
    assert isinstance(classifications, list)
    assert len(classifications) <= 3
    for classification, confidence in classifications:
        assert isinstance(classification, str)
        assert 0 <= confidence <= 1


def test_audio_analyze_sentiment(audio_tools, sample_audio):
    """Test sentiment analysis."""
    sentiment = audio_tools.analyze_sentiment(sample_audio)
    
    assert "overall" in sentiment
    assert "confidence" in sentiment
    assert "emotions" in sentiment
    assert -1 <= sentiment["valence"] <= 1
    assert 0 <= sentiment["arousal"] <= 1


def test_audio_assess_quality(audio_tools, sample_audio):
    """Test quality assessment."""
    quality = audio_tools.assess_quality(sample_audio)
    
    assert quality["overall_quality"] in AudioQuality
    assert quality["snr_db"] > 0
    assert quality["bitrate_kbps"] > 0
    assert quality["sample_rate_hz"] > 0


def test_audio_analyze_audio(audio_tools, sample_audio):
    """Test complete audio analysis."""
    analysis = audio_tools.analyze_audio(sample_audio)
    
    assert analysis.duration >= 0
    assert analysis.quality in AudioQuality
    assert analysis.classification is not None
    assert analysis.language is not None


def test_audio_extract_features(audio_tools, sample_audio):
    """Test feature extraction."""
    features = audio_tools.extract_audio_features(sample_audio)
    
    assert "mfccs" in features
    assert "spectral_centroid" in features
    assert "tempo_bpm" in features


def test_audio_split_by_silence(audio_tools, sample_audio):
    """Test silence detection."""
    segments = audio_tools.split_by_silence(sample_audio)
    
    assert isinstance(segments, list)
    for start, end in segments:
        assert start < end


def test_audio_statistics(audio_tools, sample_audio):
    """Test statistics tracking."""
    audio_tools.transcribe(sample_audio)
    audio_tools.synthesize("test")
    audio_tools.analyze_audio(sample_audio)
    
    stats = audio_tools.get_statistics()
    
    assert stats["transcriptions"] >= 1
    assert stats["syntheses"] >= 1
    assert stats["analyses"] >= 1


# ============================================================================
# VIDEO TOOLS TESTS
# ============================================================================

def test_video_get_metadata(video_tools, sample_video):
    """Test metadata extraction."""
    metadata = video_tools.get_metadata(sample_video)
    
    assert metadata.duration > 0
    assert metadata.fps > 0
    assert metadata.width > 0
    assert metadata.height > 0
    assert metadata.total_frames > 0
    assert metadata.aspect_ratio > 0


def test_video_extract_frames(video_tools, sample_video):
    """Test frame extraction."""
    frames = video_tools.extract_frames(sample_video, fps=1, max_frames=5)
    
    assert isinstance(frames, list)
    assert len(frames) <= 5
    for frame in frames:
        assert frame.frame_number >= 0
        assert frame.timestamp >= 0
        assert frame.frame_type in FrameType


def test_video_extract_keyframes(video_tools, sample_video):
    """Test keyframe extraction."""
    keyframes = video_tools.extract_keyframes(sample_video, max_keyframes=5)
    
    assert isinstance(keyframes, list)
    assert len(keyframes) <= 5
    for frame in keyframes:
        assert frame.is_keyframe
        assert frame.frame_type == FrameType.I_FRAME


def test_video_detect_scenes(video_tools, sample_video):
    """Test scene detection."""
    scenes = video_tools.detect_scenes(sample_video)
    
    assert isinstance(scenes, list)
    for scene in scenes:
        assert scene.frame_number >= 0
        assert scene.timestamp >= 0
        assert 0 <= scene.confidence <= 1


def test_video_segment_video(video_tools, sample_video):
    """Test video segmentation."""
    segments = video_tools.segment_video(sample_video)
    
    assert isinstance(segments, list)
    for segment in segments:
        assert segment.start_frame <= segment.end_frame
        assert segment.start_time <= segment.end_time
        assert segment.duration >= 0


def test_video_detect_objects(video_tools, sample_video):
    """Test object detection in video."""
    objects = video_tools.detect_objects(sample_video)
    
    assert isinstance(objects, dict)
    for label, detections in objects.items():
        assert isinstance(label, str)
        assert isinstance(detections, list)


def test_video_detect_activities(video_tools, sample_video):
    """Test activity detection."""
    activities = video_tools.detect_activities(sample_video, top_k=5)
    
    assert isinstance(activities, list)
    assert len(activities) <= 5
    for activity, confidence, start, end in activities:
        assert isinstance(activity, str)
        assert 0 <= confidence <= 1
        assert start < end


def test_video_generate_summary(video_tools, sample_video):
    """Test summary generation."""
    summary = video_tools.generate_summary(sample_video, max_length=200)
    
    assert isinstance(summary, str)
    assert len(summary) <= 200


def test_video_analyze_video(video_tools, sample_video):
    """Test complete video analysis."""
    analysis = video_tools.analyze_video(sample_video)
    
    assert analysis.metadata.duration > 0
    assert isinstance(analysis.scenes, list)
    assert isinstance(analysis.keyframes, list)
    assert isinstance(analysis.objects, list)
    assert isinstance(analysis.activities, list)
    assert analysis.summary is not None


def test_video_create_thumbnail(video_tools, sample_video):
    """Test thumbnail creation."""
    thumbnail = video_tools.create_thumbnail(sample_video, width=320, height=180)
    
    assert isinstance(thumbnail, bytes)


def test_video_statistics(video_tools, sample_video):
    """Test statistics tracking."""
    video_tools.extract_frames(sample_video, max_frames=1)
    video_tools.detect_scenes(sample_video)
    video_tools.analyze_video(sample_video)
    
    stats = video_tools.get_statistics()
    
    assert stats["extractions"] >= 1
    assert stats["scene_detections"] >= 1
    assert stats["analyses"] >= 1


# ============================================================================
# MODALITY CONVERSION TESTS
# ============================================================================

def test_converter_image_to_text_ocr(converter, sample_image):
    """Test image to text with OCR strategy."""
    result = converter.image_to_text(sample_image, ConversionStrategy.EXTRACT_TEXT)
    
    assert isinstance(result.text, str)
    assert 0 <= result.quality_score <= 1
    assert result.metadata["strategy"] == "ocr"


def test_converter_image_to_text_describe(converter, sample_image):
    """Test image to text with description strategy."""
    result = converter.image_to_text(sample_image, ConversionStrategy.DESCRIBE)
    
    assert isinstance(result.text, str)
    assert result.metadata["strategy"] == "description"


def test_converter_audio_to_text(converter, sample_audio):
    """Test audio to text conversion."""
    result = converter.audio_to_text(sample_audio, ConversionStrategy.EXTRACT_TEXT)
    
    assert isinstance(result.text, str)
    assert 0 <= result.quality_score <= 1
    assert result.metadata["strategy"] == "transcription"


def test_converter_video_to_text_summary(converter, sample_video):
    """Test video to text with summary strategy."""
    result = converter.video_to_text(sample_video, ConversionStrategy.SUMMARIZE)
    
    assert isinstance(result.text, str)
    assert result.metadata["strategy"] == "summary"


def test_converter_video_to_text_describe(converter, sample_video):
    """Test video to text with description strategy."""
    result = converter.video_to_text(sample_video, ConversionStrategy.DESCRIBE)
    
    assert isinstance(result.text, str)
    assert result.metadata["strategy"] == "description"


def test_converter_generic_convert(converter, sample_image):
    """Test generic convert method."""
    result = converter.convert(
        sample_image,
        ContentType.IMAGE,
        ConversionConfig(strategy=ConversionStrategy.DESCRIBE)
    )
    
    assert isinstance(result.text, str)
    assert 0 <= result.quality_score <= 1


def test_converter_batch_convert(converter, sample_image, sample_audio):
    """Test batch conversion."""
    items = [
        (sample_image, ContentType.IMAGE),
        (sample_audio, ContentType.AUDIO)
    ]
    
    results = converter.batch_convert(items)
    
    assert len(results) == 2
    for result in results:
        assert isinstance(result.text, str)
        assert 0 <= result.quality_score <= 1


def test_converter_statistics(converter, sample_image, sample_audio, sample_video):
    """Test conversion statistics."""
    converter.image_to_text(sample_image)
    converter.audio_to_text(sample_audio)
    converter.video_to_text(sample_video)
    
    stats = converter.get_statistics()
    
    assert stats["total_conversions"] == 3
    assert stats["by_type"]["image_conversions"] == 1
    assert stats["by_type"]["audio_conversions"] == 1
    assert stats["by_type"]["video_conversions"] == 1


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

def test_end_to_end_image_workflow(vision_tools, converter, sample_image):
    """Test complete image processing workflow."""
    # Analyze
    analysis = vision_tools.analyze_image(sample_image)
    assert analysis.objects is not None
    
    # Convert
    result = converter.image_to_text(sample_image)
    assert len(result.text) > 0


def test_end_to_end_audio_workflow(audio_tools, converter, sample_audio):
    """Test complete audio processing workflow."""
    # Analyze
    analysis = audio_tools.analyze_audio(sample_audio)
    assert analysis.transcription is not None
    
    # Convert
    result = converter.audio_to_text(sample_audio)
    assert len(result.text) > 0


def test_end_to_end_video_workflow(video_tools, converter, sample_video):
    """Test complete video processing workflow."""
    # Analyze
    analysis = video_tools.analyze_video(sample_video)
    assert analysis.metadata.duration > 0
    
    # Convert
    result = converter.video_to_text(sample_video)
    assert len(result.text) > 0


def test_multimodal_batch_processing(converter, sample_image, sample_audio, sample_video):
    """Test batch processing multiple modalities."""
    items = [
        (sample_image, ContentType.IMAGE),
        (sample_audio, ContentType.AUDIO),
        (sample_video, ContentType.VIDEO)
    ]
    
    results = converter.batch_convert(items)
    
    assert len(results) == 3
    assert all(isinstance(r.text, str) for r in results)
    assert all(r.quality_score > 0 for r in results)
