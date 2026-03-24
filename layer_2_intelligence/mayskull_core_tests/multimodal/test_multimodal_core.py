"""
Tests for MaySkull Multimodal Core

Comprehensive tests for multimodal processing, fusion, and validation.
"""

import pytest
import numpy as np
from uuid import uuid4
from PIL import Image
import io

from mayskull.multimodal import (
    ModalityType,
    ModalityCapability,
    ModalProcessingMode,
    MultimodalInput,
    ModalityMetadata,
    ProcessedModal,
    ModalEmbedding,
    ModalFusionResult,
    CrossModalAssociation,
    ModalityConfig,
    ModalProcessor,
    ProcessorRegistry,
    ImageProcessor,
    AudioProcessor,
    VideoProcessor,
    ModalFusionEngine,
    FusionStrategy,
    ModalValidator,
    ValidationResult,
)


class TestModalityType:
    """Test modality type system"""
    
    def test_primary_modalities(self):
        """Test primary modality detection"""
        assert ModalityType.TEXT.is_primary()
        assert ModalityType.IMAGE.is_primary()
        assert ModalityType.AUDIO.is_primary()
        assert ModalityType.VIDEO.is_primary()
        assert not ModalityType.HYBRID.is_primary()
    
    def test_composite_modalities(self):
        """Test composite modality detection"""
        assert ModalityType.HYBRID.is_composite()
        assert ModalityType.MULTIMODAL.is_composite()
        assert not ModalityType.TEXT.is_composite()
    
    def test_visual_modalities(self):
        """Test visual modality detection"""
        assert ModalityType.IMAGE.is_visual()
        assert ModalityType.VIDEO.is_visual()
        assert not ModalityType.AUDIO.is_visual()
    
    def test_temporal_modalities(self):
        """Test temporal modality detection"""
        assert ModalityType.AUDIO.is_temporal()
        assert ModalityType.VIDEO.is_temporal()
        assert not ModalityType.IMAGE.is_temporal()


class TestSchemas:
    """Test multimodal schemas"""
    
    def test_multimodal_input_creation(self):
        """Test creating multimodal input"""
        input = MultimodalInput(
            primary_modality=ModalityType.TEXT
        )
        
        assert input.input_id is not None
        assert input.primary_modality == ModalityType.TEXT
        assert not input.is_multimodal()
    
    def test_adding_modalities(self):
        """Test adding modalities to input"""
        input = MultimodalInput()
        
        input.add_modality(
            ModalityType.TEXT,
            "Hello world",
            ModalityMetadata(
                modality_type=ModalityType.TEXT,
                format="txt",
                size_bytes=11
            )
        )
        
        assert input.has_modality(ModalityType.TEXT)
        assert input.get_modality(ModalityType.TEXT) == "Hello world"
        assert len(input.get_modality_types()) == 1
    
    def test_modal_embedding_similarity(self):
        """Test embedding similarity computation"""
        vec1 = np.random.randn(512)
        vec2 = np.random.randn(512)
        
        emb1 = ModalEmbedding(
            modality_type=ModalityType.TEXT,
            vector=vec1,
            dimension=512
        )
        
        emb2 = ModalEmbedding(
            modality_type=ModalityType.TEXT,
            vector=vec2,
            dimension=512
        )
        
        similarity = emb1.similarity(emb2)
        assert -1.0 <= similarity <= 1.0
    
    def test_embedding_normalization(self):
        """Test embedding normalization"""
        vec = np.array([3.0, 4.0])
        emb = ModalEmbedding(
            modality_type=ModalityType.TEXT,
            vector=vec,
            dimension=2,
            normalized=False
        )
        
        emb.normalize()
        assert emb.normalized
        assert np.allclose(np.linalg.norm(emb.vector), 1.0)


class TestProcessorRegistry:
    """Test processor registry"""
    
    def test_registry_registration(self):
        """Test registering processors"""
        registry = ProcessorRegistry()
        
        registry.register(ModalityType.IMAGE, ImageProcessor)
        
        assert registry.is_registered(ModalityType.IMAGE)
        assert ModalityType.IMAGE in registry.get_supported_modalities()
    
    def test_get_processor(self):
        """Test getting processor instance"""
        registry = ProcessorRegistry()
        registry.register(ModalityType.IMAGE, ImageProcessor)
        
        config = ModalityConfig(enable_gpu=False)
        processor = registry.get_processor(ModalityType.IMAGE, config)
        
        assert processor is not None
        assert isinstance(processor, ImageProcessor)


class TestImageProcessor:
    """Test image processor"""
    
    @pytest.fixture
    def image_processor(self):
        """Create image processor"""
        config = ModalityConfig(enable_gpu=False)
        processor = ImageProcessor(config=config)
        processor.initialize()
        return processor
    
    @pytest.fixture
    def sample_image(self):
        """Create sample image"""
        img = Image.new('RGB', (224, 224), color='red')
        return img
    
    def test_initialization(self, image_processor):
        """Test processor initialization"""
        assert image_processor._initialized
    
    def test_can_process_image(self, image_processor, sample_image):
        """Test image detection"""
        assert image_processor.can_process(sample_image)
    
    def test_process_image(self, image_processor, sample_image):
        """Test image processing"""
        result = image_processor.process(
            sample_image,
            input_id=uuid4()
        )
        
        assert isinstance(result, ProcessedModal)
        assert result.modality_type == ModalityType.IMAGE
        assert result.is_successful()
        assert result.embedding is not None
    
    def test_image_embedding(self, image_processor, sample_image):
        """Test image embedding generation"""
        embedding = image_processor.embed(sample_image)
        
        assert embedding is not None
        assert embedding.modality_type == ModalityType.IMAGE
        assert embedding.dimension > 0
    
    def test_feature_extraction(self, image_processor, sample_image):
        """Test image feature extraction"""
        features = image_processor.extract_features(sample_image)
        
        assert 'width' in features
        assert 'height' in features
        assert features['width'] == 224
        assert features['height'] == 224


class TestAudioProcessor:
    """Test audio processor"""
    
    @pytest.fixture
    def audio_processor(self):
        """Create audio processor"""
        config = ModalityConfig()
        processor = AudioProcessor(config=config)
        processor.initialize()
        return processor
    
    @pytest.fixture
    def sample_audio(self):
        """Create sample audio"""
        duration = 1.0  # 1 second
        sample_rate = 16000
        samples = int(duration * sample_rate)
        audio = np.sin(2 * np.pi * 440 * np.linspace(0, duration, samples))
        return audio.astype(np.float32)
    
    def test_initialization(self, audio_processor):
        """Test processor initialization"""
        assert audio_processor._initialized
    
    def test_can_process_audio(self, audio_processor, sample_audio):
        """Test audio detection"""
        assert audio_processor.can_process(sample_audio)
    
    def test_process_audio(self, audio_processor, sample_audio):
        """Test audio processing"""
        result = audio_processor.process(
            sample_audio,
            input_id=uuid4()
        )
        
        assert isinstance(result, ProcessedModal)
        assert result.modality_type == ModalityType.AUDIO
        assert result.embedding is not None
    
    def test_audio_embedding(self, audio_processor, sample_audio):
        """Test audio embedding generation"""
        embedding = audio_processor.embed(sample_audio)
        
        assert embedding is not None
        assert embedding.modality_type == ModalityType.AUDIO
        assert embedding.dimension > 0


class TestModalFusion:
    """Test modal fusion engine"""
    
    @pytest.fixture
    def fusion_engine(self):
        """Create fusion engine"""
        config = ModalityConfig()
        engine = ModalFusionEngine(config=config)
        engine.initialize()
        return engine
    
    @pytest.fixture
    def sample_embeddings(self):
        """Create sample embeddings"""
        text_emb = ModalEmbedding(
            modality_type=ModalityType.TEXT,
            vector=np.random.randn(512),
            dimension=512
        )
        
        image_emb = ModalEmbedding(
            modality_type=ModalityType.IMAGE,
            vector=np.random.randn(512),
            dimension=512
        )
        
        return {
            ModalityType.TEXT: text_emb,
            ModalityType.IMAGE: image_emb
        }
    
    def test_weighted_average_fusion(self, fusion_engine, sample_embeddings):
        """Test weighted average fusion"""
        processed = {
            modality: ProcessedModal(
                modality_type=modality,
                embedding=emb
            )
            for modality, emb in sample_embeddings.items()
        }
        
        result = fusion_engine.fuse(
            processed,
            input_id=uuid4(),
            strategy=FusionStrategy.WEIGHTED_AVERAGE
        )
        
        assert result.is_successful()
        assert result.fused_embedding is not None
        assert result.fused_embedding.modality_type == ModalityType.MULTIMODAL
    
    def test_attention_fusion(self, fusion_engine, sample_embeddings):
        """Test attention-based fusion"""
        processed = {
            modality: ProcessedModal(
                modality_type=modality,
                embedding=emb
            )
            for modality, emb in sample_embeddings.items()
        }
        
        result = fusion_engine.fuse(
            processed,
            input_id=uuid4(),
            strategy=FusionStrategy.ATTENTION
        )
        
        assert result.is_successful()
        assert result.fused_embedding is not None
    
    def test_cross_modal_associations(self, fusion_engine, sample_embeddings):
        """Test cross-modal association discovery"""
        processed = {
            modality: ProcessedModal(
                modality_type=modality,
                embedding=emb
            )
            for modality, emb in sample_embeddings.items()
        }
        
        result = fusion_engine.fuse(
            processed,
            input_id=uuid4()
        )
        
        # Associations may or may not be found depending on similarity
        assert isinstance(result.associations, list)


class TestModalValidator:
    """Test modal validator"""
    
    @pytest.fixture
    def validator(self):
        """Create validator"""
        return ModalValidator(strict=False)
    
    def test_validate_empty_input(self, validator):
        """Test validation of empty input"""
        input = MultimodalInput()
        result = validator.validate(input)
        
        assert not result.is_valid
        assert result.has_errors()
    
    def test_validate_text_input(self, validator):
        """Test validation of text input"""
        input = MultimodalInput()
        input.add_modality(
            ModalityType.TEXT,
            "Hello world",
            ModalityMetadata(
                modality_type=ModalityType.TEXT,
                format="txt",
                size_bytes=11
            )
        )
        
        result = validator.validate(input)
        
        assert result.is_valid or not result.has_errors()
    
    def test_validate_oversized_input(self, validator):
        """Test validation of oversized input"""
        validator.max_size_bytes = 100  # Set very low limit
        
        input = MultimodalInput()
        input.add_modality(
            ModalityType.TEXT,
            "x" * 200,  # 200 bytes
            ModalityMetadata(
                modality_type=ModalityType.TEXT,
                format="txt",
                size_bytes=200
            )
        )
        
        result = validator.validate(input)
        
        assert not result.is_valid
        assert result.has_errors()
    
    def test_validate_dangerous_format(self, validator):
        """Test validation rejects dangerous formats"""
        input = MultimodalInput()
        input.add_modality(
            ModalityType.TEXT,
            "malicious code",
            ModalityMetadata(
                modality_type=ModalityType.TEXT,
                format="exe",  # Dangerous
                size_bytes=15
            )
        )
        
        result = validator.validate(input)
        
        assert not result.is_valid
        assert any(
            'dangerous' in issue.message.lower()
            for issue in result.issues
        )


class TestEndToEnd:
    """End-to-end multimodal tests"""
    
    def test_complete_multimodal_pipeline(self):
        """Test complete pipeline from input to fusion"""
        # Create multimodal input
        input = MultimodalInput(primary_modality=ModalityType.TEXT)
        
        # Add text
        input.add_modality(
            ModalityType.TEXT,
            "A red square",
            ModalityMetadata(
                modality_type=ModalityType.TEXT,
                format="txt",
                size_bytes=12
            )
        )
        
        # Add image
        img = Image.new('RGB', (100, 100), color='red')
        input.add_modality(
            ModalityType.IMAGE,
            img,
            ModalityMetadata(
                modality_type=ModalityType.IMAGE,
                format="png",
                size_bytes=10000
            )
        )
        
        # Validate
        validator = ModalValidator()
        validation = validator.validate(input)
        assert validation.is_valid or not validation.has_errors()
        
        # Process each modality
        config = ModalityConfig(enable_gpu=False)
        
        # Note: These will use dummy embeddings without CLIP/whisper
        image_processor = ImageProcessor(config=config)
        image_processor.initialize()
        
        processed = {}
        
        # Process image
        if input.has_modality(ModalityType.IMAGE):
            result = image_processor.process(
                input.get_modality(ModalityType.IMAGE),
                input.input_id
            )
            if result.is_successful():
                processed[ModalityType.IMAGE] = result
        
        # Fuse if multiple modalities processed
        if len(processed) > 0:
            fusion_engine = ModalFusionEngine(config=config)
            fusion_engine.initialize()
            
            # Even with one modality, fusion should work
            fusion_result = fusion_engine.fuse(
                processed,
                input.input_id
            )
            
            assert fusion_result is not None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
