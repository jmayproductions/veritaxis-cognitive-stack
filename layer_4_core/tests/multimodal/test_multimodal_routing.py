"""
Tests for Multimodal Routing

Tests modality classification, capability matching, routing, and fallback.
"""

import pytest
from mayskull.cognition.multimodal import (
    # Classifier
    ModalityClassifier,
    ClassificationResult,
    ContentType,
    ModalityFeatures,
    
    # Capability Matching
    CapabilityMatcher,
    ProviderProfile,
    ProviderCapability,
    CapabilityRequirement,
    
    # Router
    ModalRouter,
    RoutingConfig,
    RoutingStrategy,
    
    # Fallback
    ModalFallback,
    ConversionStrategy
)


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def classifier():
    """Create modality classifier."""
    return ModalityClassifier()


@pytest.fixture
def matcher():
    """Create capability matcher."""
    return CapabilityMatcher()


@pytest.fixture
def router():
    """Create modal router."""
    return ModalRouter()


@pytest.fixture
def fallback():
    """Create modal fallback."""
    return ModalFallback()


@pytest.fixture
def sample_image_bytes():
    """Create sample image bytes (JPEG)."""
    # JPEG magic bytes + minimal header
    return b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00'


@pytest.fixture
def sample_png_bytes():
    """Create sample PNG bytes."""
    return b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'


# ============================================================================
# MODALITY CLASSIFIER TESTS
# ============================================================================

def test_classifier_text(classifier):
    """Test text classification."""
    result = classifier.classify("This is a simple text message.")
    
    assert result.primary_modality.content_type == ContentType.TEXT
    assert ModalityFeatures.NATURAL_LANGUAGE in result.primary_modality.features
    assert not result.is_multimodal
    assert not result.requires_vision
    assert not result.requires_audio


def test_classifier_code(classifier):
    """Test code classification."""
    code = """
def calculate_sum(a, b):
    return a + b

class MyClass:
    def __init__(self):
        self.value = 0
"""
    
    result = classifier.classify(code)
    
    assert result.primary_modality.content_type == ContentType.CODE
    assert ModalityFeatures.CODE in result.primary_modality.features


def test_classifier_image(classifier, sample_image_bytes):
    """Test image classification."""
    result = classifier.classify(sample_image_bytes, mime_type="image/jpeg")
    
    assert result.primary_modality.content_type == ContentType.IMAGE
    assert ModalityFeatures.STATIC_IMAGE in result.primary_modality.features
    assert result.requires_vision
    assert not result.requires_audio


def test_classifier_batch(classifier, sample_image_bytes):
    """Test batch classification."""
    items = [
        ("What is in this image?", None),
        (sample_image_bytes, "image/jpeg")
    ]
    
    result = classifier.classify_batch(items)
    
    assert result.is_multimodal
    assert len(result.all_modalities) == 2
    assert result.requires_vision


def test_classifier_json(classifier):
    """Test structured data classification."""
    json_str = '{"name": "test", "value": 123}'
    
    result = classifier.classify(json_str)
    
    assert result.primary_modality.content_type == ContentType.TEXT
    assert ModalityFeatures.STRUCTURED_DATA in result.primary_modality.features


def test_classifier_magic_bytes(classifier, sample_png_bytes):
    """Test MIME detection from magic bytes."""
    result = classifier.classify(sample_png_bytes)
    
    assert result.primary_modality.content_type == ContentType.IMAGE
    assert result.primary_modality.mime_type == "image/png"


# ============================================================================
# CAPABILITY MATCHER TESTS
# ============================================================================

def test_matcher_register_provider(matcher):
    """Test provider registration."""
    profile = ProviderProfile(
        provider_id="test-provider",
        name="Test Provider",
        capabilities={ProviderCapability.TEXT_GENERATION},
        supported_modalities={ContentType.TEXT},
        max_tokens=4096,
        supports_streaming=True,
        supports_function_calling=False,
        cost_per_1k_tokens=0.001,
        metadata={}
    )
    
    matcher.register_provider(profile)
    retrieved = matcher.get_provider("test-provider")
    
    assert retrieved is not None
    assert retrieved.name == "Test Provider"
    assert retrieved.supports(ProviderCapability.TEXT_GENERATION)


def test_matcher_list_providers(matcher):
    """Test listing providers."""
    providers = matcher.list_providers()
    
    # Should have default providers
    assert len(providers) > 0
    
    # Filter by capability
    vision_providers = matcher.list_providers(
        capability=ProviderCapability.IMAGE_UNDERSTANDING
    )
    assert len(vision_providers) > 0
    
    # Filter by modality
    image_providers = matcher.list_providers(modality=ContentType.IMAGE)
    assert len(image_providers) > 0


def test_matcher_find_matching(matcher):
    """Test finding matching providers."""
    requirement = CapabilityRequirement(
        required_capabilities={ProviderCapability.TEXT_GENERATION},
        required_modalities={ContentType.TEXT},
        optional_capabilities=set(),
        min_max_tokens=2000,
        prefer_streaming=False,
        prefer_function_calling=False
    )
    
    matches = matcher.find_matching_providers(requirement, min_score=0.5)
    
    assert len(matches) > 0
    assert all(isinstance(score, float) for _, score in matches)
    assert all(0 <= score <= 1 for _, score in matches)


def test_matcher_vision_requirement(matcher):
    """Test vision capability matching."""
    requirement = CapabilityRequirement(
        required_capabilities={
            ProviderCapability.TEXT_GENERATION,
            ProviderCapability.IMAGE_UNDERSTANDING
        },
        required_modalities={ContentType.TEXT, ContentType.IMAGE},
        optional_capabilities=set(),
        min_max_tokens=2000,
        prefer_streaming=False,
        prefer_function_calling=False
    )
    
    matches = matcher.find_matching_providers(requirement)
    
    assert len(matches) > 0
    for provider, _ in matches:
        assert provider.supports(ProviderCapability.IMAGE_UNDERSTANDING)


def test_matcher_best_match(matcher):
    """Test getting best match."""
    requirement = CapabilityRequirement(
        required_capabilities={ProviderCapability.TEXT_GENERATION},
        required_modalities={ContentType.TEXT},
        optional_capabilities={ProviderCapability.STREAMING},
        min_max_tokens=2000,
        prefer_streaming=True,
        prefer_function_calling=False
    )
    
    best = matcher.get_best_match(requirement)
    
    assert best is not None
    assert best.supports(ProviderCapability.TEXT_GENERATION)


def test_matcher_create_requirement(matcher):
    """Test creating requirement from modalities."""
    requirement = matcher.create_requirement_from_modalities(
        modalities={ContentType.TEXT, ContentType.IMAGE},
        features={ModalityFeatures.NATURAL_LANGUAGE, ModalityFeatures.STATIC_IMAGE},
        min_tokens=4000,
        prefer_streaming=True
    )
    
    assert ProviderCapability.TEXT_GENERATION in requirement.required_capabilities
    assert ProviderCapability.IMAGE_UNDERSTANDING in requirement.required_capabilities
    assert ContentType.TEXT in requirement.required_modalities
    assert ContentType.IMAGE in requirement.required_modalities


# ============================================================================
# MODAL ROUTER TESTS
# ============================================================================

def test_router_text_only(router):
    """Test routing text-only request."""
    decision = router.route("Explain quantum physics")
    
    assert decision.selected_provider is not None
    assert decision.classification.primary_modality.content_type == ContentType.TEXT
    assert decision.match_score > 0
    assert not decision.requires_fallback


def test_router_with_image(router, sample_image_bytes):
    """Test routing request with image."""
    decision = router.route(
        content=[("What's in this image?", None), (sample_image_bytes, "image/jpeg")],
        config=RoutingConfig(strategy=RoutingStrategy.BEST_MATCH)
    )
    
    assert decision.selected_provider is not None
    assert decision.selected_provider.supports(ProviderCapability.IMAGE_UNDERSTANDING)
    assert decision.classification.requires_vision
    assert decision.match_score > 0


def test_router_strategy_lowest_cost(router):
    """Test lowest cost routing strategy."""
    decision = router.route(
        content="Simple question",
        config=RoutingConfig(
            strategy=RoutingStrategy.LOWEST_COST,
            max_cost_per_1k=0.01
        )
    )
    
    assert decision.selected_provider is not None
    assert decision.selected_provider.cost_per_1k_tokens <= 0.01


def test_router_strategy_balanced(router):
    """Test balanced routing strategy."""
    decision = router.route(
        content="Test message",
        config=RoutingConfig(strategy=RoutingStrategy.BALANCED)
    )
    
    assert decision.selected_provider is not None
    assert "balanced" in decision.reasoning.lower() or "balancing" in decision.reasoning.lower()


def test_router_fallback_options(router, sample_image_bytes):
    """Test fallback options."""
    decision = router.route(
        content=[("Question", None), (sample_image_bytes, "image/jpeg")]
    )
    
    assert len(decision.fallback_options) > 0


def test_router_statistics(router):
    """Test routing statistics."""
    # Route a few requests
    router.route("Test 1")
    router.route("Test 2")
    router.route("Test 3")
    
    stats = router.get_statistics()
    
    assert stats["total_routes"] == 3
    assert "provider_usage" in stats
    assert "provider_distribution" in stats


# ============================================================================
# MODAL FALLBACK TESTS
# ============================================================================

def test_fallback_no_conversion_needed(fallback, classifier):
    """Test fallback when no conversion needed."""
    classification = classifier.classify("Simple text")
    
    plan = fallback.create_plan(
        classification=classification,
        supported_modalities={ContentType.TEXT}
    )
    
    assert len(plan.conversions) == 0
    assert plan.estimated_quality == 1.0
    assert plan.is_acceptable


def test_fallback_image_to_text(fallback, classifier, sample_image_bytes):
    """Test image to text fallback."""
    classification = classifier.classify(sample_image_bytes, mime_type="image/jpeg")
    
    plan = fallback.create_plan(
        classification=classification,
        supported_modalities={ContentType.TEXT}
    )
    
    assert len(plan.conversions) == 1
    assert plan.conversions[0].original_modality.content_type == ContentType.IMAGE
    assert plan.conversions[0].strategy == ConversionStrategy.DESCRIBE
    assert plan.has_information_loss


def test_fallback_execute_plan(fallback, classifier, sample_image_bytes):
    """Test executing fallback plan."""
    classification = classifier.classify(sample_image_bytes, mime_type="image/jpeg")
    
    plan = fallback.create_plan(
        classification=classification,
        supported_modalities={ContentType.TEXT}
    )
    
    content_map = {ContentType.IMAGE: sample_image_bytes}
    result = fallback.execute_plan(plan, content_map)
    
    assert isinstance(result, str)
    assert len(result) > 0
    assert "image" in result.lower()


def test_fallback_multimodal(fallback, classifier, sample_image_bytes):
    """Test fallback for multimodal content."""
    classification = classifier.classify_batch([
        ("What is shown?", None),
        (sample_image_bytes, "image/jpeg")
    ])
    
    plan = fallback.create_plan(
        classification=classification,
        supported_modalities={ContentType.TEXT}
    )
    
    # Should convert image but keep text
    assert len(plan.conversions) == 1
    assert plan.conversions[0].original_modality.content_type == ContentType.IMAGE


def test_fallback_audio_speech(fallback):
    """Test audio with speech fallback."""
    from mayskull.cognition.multimodal import ModalityInfo
    
    modality_info = ModalityInfo(
        content_type=ContentType.AUDIO,
        mime_type="audio/mpeg",
        features={ModalityFeatures.SPEECH},
        confidence=0.9,
        metadata={"duration": "10s"}
    )
    
    # Use EXTRACT_TEXT as preferred strategy (which matches automatic choice for speech)
    conversion = fallback._plan_conversion(modality_info, ConversionStrategy.EXTRACT_TEXT)
    
    assert conversion.strategy == ConversionStrategy.EXTRACT_TEXT
    assert conversion.quality_score > 0.7  # Speech-to-text is high quality


def test_fallback_statistics(fallback, classifier, sample_image_bytes):
    """Test fallback statistics."""
    classification = classifier.classify(sample_image_bytes, mime_type="image/jpeg")
    
    plan = fallback.create_plan(
        classification=classification,
        supported_modalities={ContentType.TEXT}
    )
    
    content_map = {ContentType.IMAGE: sample_image_bytes}
    fallback.execute_plan(plan, content_map)
    
    stats = fallback.get_statistics()
    
    assert stats["total_conversions"] > 0
    assert "conversion_types" in stats


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

def test_end_to_end_text_routing(router):
    """Test end-to-end text routing."""
    decision = router.route("What is the capital of France?")
    
    assert decision.selected_provider is not None
    assert decision.classification.primary_modality.content_type == ContentType.TEXT
    assert not decision.requires_fallback


def test_end_to_end_vision_routing(router, sample_image_bytes):
    """Test end-to-end vision routing."""
    decision = router.route(
        content=[("Describe this image", None), (sample_image_bytes, "image/jpeg")]
    )
    
    assert decision.selected_provider is not None
    assert decision.selected_provider.supports(ProviderCapability.IMAGE_UNDERSTANDING)


def test_end_to_end_with_fallback(router, fallback, sample_image_bytes):
    """Test end-to-end routing with fallback execution."""
    # Route to text-only model (force fallback scenario)
    decision = router.route(
        content=sample_image_bytes,
        mime_type="image/jpeg",
        config=RoutingConfig(
            strategy=RoutingStrategy.LOWEST_COST,
            max_cost_per_1k=0.002  # Force text-only model
        )
    )
    
    # Create and execute fallback plan
    plan = fallback.create_plan(
        classification=decision.classification,
        supported_modalities=decision.selected_provider.supported_modalities
    )
    
    if plan.conversions:
        content_map = {ContentType.IMAGE: sample_image_bytes}
        converted = fallback.execute_plan(plan, content_map)
        assert isinstance(converted, str)


def test_provider_capability_coverage(matcher):
    """Test that we have good provider coverage."""
    # Text-only
    text_providers = matcher.list_providers(modality=ContentType.TEXT)
    assert len(text_providers) > 0
    
    # Vision
    vision_providers = matcher.list_providers(
        capability=ProviderCapability.IMAGE_UNDERSTANDING
    )
    assert len(vision_providers) > 0
    
    # Audio
    audio_providers = matcher.list_providers(
        capability=ProviderCapability.AUDIO_TRANSCRIPTION
    )
    assert len(audio_providers) > 0
    
    # Video
    video_providers = matcher.list_providers(
        capability=ProviderCapability.VIDEO_UNDERSTANDING
    )
    assert len(video_providers) > 0
