"""
PixelSynth Integration Tests
=============================

Production-grade tests for PixelSynthCaptureModule.

Test Categories:
• Pipeline Configuration Tests
• Camera Rig Tests
• Loop Validation Tests
• Frame Capture Tests
• Sprite Sheet Tests
• Full Dataset Tests
• Failure Recovery Tests
"""

import pytest
from pathlib import Path
import json
import tempfile
import shutil
from unittest.mock import Mock, patch, MagicMock

# Import module components
from blender_agent.modules.pixel_synth_capture_module import (
    PixelSynthCaptureModule,
    CameraRigPreset,
    BackgroundMode,
    PixelPipelineConfig,
    CameraTransform,
)

from blender_agent.modules.pixel_synth_components import (
    FrameLocker,
    PixelValidator,
    FrameCaptureEngine,
    SpriteSheetCompositor,
    MetadataGenerator,
    FailureRecoverySystem,
)

from blender_agent.modules.pixel_synth_schemas import (
    SchemaValidator,
    EXAMPLE_PIPELINE_CONFIG,
    EXAMPLE_DATASET_REQUEST,
)


# ═══════════════════════════════════════════════════════════════════════════
# FIXTURES
# ═══════════════════════════════════════════════════════════════════════════

@pytest.fixture
def temp_output_dir():
    """Create temporary output directory"""
    temp_dir = Path(tempfile.mkdtemp())
    yield temp_dir
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def mock_logger():
    """Mock logger"""
    logger = Mock()
    logger.info = Mock()
    logger.warning = Mock()
    logger.error = Mock()
    logger.debug = Mock()
    return logger


@pytest.fixture
def module_instance(mock_logger):
    """Create PixelSynthCaptureModule instance"""
    module = PixelSynthCaptureModule()
    module.logger = mock_logger
    return module


# ═══════════════════════════════════════════════════════════════════════════
# SCHEMA VALIDATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestSchemaValidation:
    """Test JSON schema validation"""
    
    def test_valid_pipeline_config(self):
        """Test valid pipeline configuration"""
        is_valid, error = SchemaValidator.validate_pipeline_config(EXAMPLE_PIPELINE_CONFIG)
        assert is_valid is True
        assert error is None
    
    def test_invalid_pipeline_config_missing_resolution(self):
        """Test invalid pipeline config (missing required field)"""
        invalid_config = {"pixel_scale": 2}
        is_valid, error = SchemaValidator.validate_pipeline_config(invalid_config)
        assert is_valid is False
        assert error is not None
    
    def test_invalid_pipeline_config_out_of_range(self):
        """Test invalid pipeline config (out of range value)"""
        invalid_config = {
            "resolution_x": 256,
            "resolution_y": 256,
            "pixel_scale": 999  # Max is 16
        }
        is_valid, error = SchemaValidator.validate_pipeline_config(invalid_config)
        assert is_valid is False
    
    def test_valid_dataset_request(self):
        """Test valid dataset generation request"""
        is_valid, error = SchemaValidator.validate_dataset_request(EXAMPLE_DATASET_REQUEST)
        assert is_valid is True
        assert error is None
    
    def test_invalid_dataset_request_empty_animations(self):
        """Test invalid dataset request (empty animations)"""
        invalid_request = {**EXAMPLE_DATASET_REQUEST, "animations": []}
        is_valid, error = SchemaValidator.validate_dataset_request(invalid_request)
        assert is_valid is False


# ═══════════════════════════════════════════════════════════════════════════
# FRAME LOCKER TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestFrameLocker:
    """Test FrameLocker component"""
    
    def test_snap_to_pixel_grid(self):
        """Test pixel grid snapping"""
        locker = FrameLocker((256, 256), pixel_scale=1)
        
        assert locker.snap_to_pixel_grid(1.4) == 1.0
        assert locker.snap_to_pixel_grid(1.6) == 2.0
        assert locker.snap_to_pixel_grid(5.5) == 6.0
    
    def test_lock_camera(self):
        """Test camera locking"""
        locker = FrameLocker((256, 256))
        
        # Mock camera object
        mock_camera = Mock()
        mock_camera.location = Mock()
        mock_camera.location.__iter__ = lambda self: iter([0.0, -10.0, 5.0])
        mock_camera.rotation_euler = Mock()
        mock_camera.rotation_euler.__iter__ = lambda self: iter([1.5708, 0.0, 0.0])
        mock_camera.rotation_quaternion = Mock()
        mock_camera.rotation_quaternion.__iter__ = lambda self: iter([1.0, 0.0, 0.0, 0.0])
        mock_camera.matrix_world = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
        mock_camera.data = Mock()
        mock_camera.data.type = 'ORTHO'
        mock_camera.data.ortho_scale = 10.0
        
        locked_data = locker.lock_camera(mock_camera, "test_cam")
        
        assert "location" in locked_data
        assert "rotation_euler" in locked_data
        assert "matrix_world" in locked_data
        assert mock_camera.lock_location == (True, True, True)


# ═══════════════════════════════════════════════════════════════════════════
# PIXEL VALIDATOR TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestPixelValidator:
    """Test PixelValidator component"""
    
    def test_count_unique_colors(self, temp_output_dir):
        """Test unique color counting"""
        validator = PixelValidator(strict_mode=True)
        
        # Create test image with known colors
        from PIL import Image
        import numpy as np
        
        img_array = np.zeros((16, 16, 3), dtype=np.uint8)
        img_array[0:8, 0:8] = [255, 0, 0]  # Red
        img_array[0:8, 8:16] = [0, 255, 0]  # Green
        img_array[8:16, 0:8] = [0, 0, 255]  # Blue
        img_array[8:16, 8:16] = [255, 255, 255]  # White
        
        unique_colors = validator._count_unique_colors(img_array)
        assert len(unique_colors) == 4
    
    def test_validate_valid_image(self, temp_output_dir):
        """Test validation of valid pixel-art image"""
        from PIL import Image
        
        validator = PixelValidator(strict_mode=False)
        
        # Create valid pixel-art image
        img = Image.new('RGB', (64, 64), color=(255, 0, 0))
        test_path = temp_output_dir / "test_valid.png"
        img.save(test_path)
        
        result = validator.validate_image(test_path, (64, 64))
        
        assert result['valid'] is True
        assert len(result['errors']) == 0
    
    def test_validate_wrong_resolution(self, temp_output_dir):
        """Test validation failure for wrong resolution"""
        from PIL import Image
        
        validator = PixelValidator(strict_mode=False)
        
        # Create image with wrong resolution
        img = Image.new('RGB', (64, 64), color=(255, 0, 0))
        test_path = temp_output_dir / "test_wrong_res.png"
        img.save(test_path)
        
        result = validator.validate_image(test_path, (128, 128))  # Expect 128x128, got 64x64
        
        assert result['valid'] is False
        assert len(result['errors']) > 0


# ═══════════════════════════════════════════════════════════════════════════
# SPRITE SHEET COMPOSITOR TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestSpriteSheetCompositor:
    """Test SpriteSheetCompositor component"""
    
    def test_compose_simple_sheet(self, temp_output_dir, mock_logger):
        """Test simple sprite sheet composition"""
        from PIL import Image
        
        compositor = SpriteSheetCompositor(mock_logger)
        
        # Create test frames
        frame_paths = []
        for i in range(8):
            img = Image.new('RGBA', (32, 32), color=(255, 0, 0, 255))
            frame_path = temp_output_dir / f"frame_{i:04d}.png"
            img.save(frame_path)
            frame_paths.append(frame_path)
        
        output_path = temp_output_dir / "sprite_sheet.png"
        
        result = compositor.compose_sheet(
            frame_paths=frame_paths,
            output_path=output_path,
            columns=4,
            frame_width=32,
            frame_height=32,
            padding=0
        )
        
        assert result['success'] is True
        assert output_path.exists()
        assert result['dimensions'] == (128, 64)  # 4x2 grid of 32x32
        assert result['frame_count'] == 8
    
    def test_compose_sheet_with_padding(self, temp_output_dir, mock_logger):
        """Test sprite sheet with padding"""
        from PIL import Image
        
        compositor = SpriteSheetCompositor(mock_logger)
        
        # Create test frames
        frame_paths = []
        for i in range(4):
            img = Image.new('RGBA', (16, 16), color=(0, 255, 0, 255))
            frame_path = temp_output_dir / f"frame_{i:04d}.png"
            img.save(frame_path)
            frame_paths.append(frame_path)
        
        output_path = temp_output_dir / "sprite_sheet_padded.png"
        
        result = compositor.compose_sheet(
            frame_paths=frame_paths,
            output_path=output_path,
            columns=2,
            frame_width=16,
            frame_height=16,
            padding=2
        )
        
        assert result['success'] is True
        # Width = 2*16 + 1*2 = 34 (2 frames + 1 padding gap)
        # Height = 2*16 + 1*2 = 34 (2 rows + 1 padding gap)
        assert result['dimensions'] == (34, 34)
    
    def test_export_gif(self, temp_output_dir, mock_logger):
        """Test GIF export"""
        from PIL import Image
        
        compositor = SpriteSheetCompositor(mock_logger)
        
        # Create test frames
        frame_paths = []
        for i in range(4):
            img = Image.new('RGB', (32, 32), color=(i*60, 0, 0))
            frame_path = temp_output_dir / f"frame_{i:04d}.png"
            img.save(frame_path)
            frame_paths.append(frame_path)
        
        output_path = temp_output_dir / "animation.gif"
        
        result = compositor.export_gif(
            frame_paths=frame_paths,
            output_path=output_path,
            frame_duration_ms=100,
            loop=True
        )
        
        assert result['success'] is True
        assert output_path.exists()
        assert result['frame_count'] == 4


# ═══════════════════════════════════════════════════════════════════════════
# METADATA GENERATOR TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestMetadataGenerator:
    """Test MetadataGenerator component"""
    
    def test_generate_metadata_minimal(self, temp_output_dir):
        """Test metadata generation (minimal verbosity)"""
        generator = MetadataGenerator(verbosity="minimal")
        
        dataset_info = {
            "asset_id": "test_asset",
            "animation": "idle",
            "camera_rig": "eight_direction"
        }
        
        frame_metadata = [
            {
                "frame_index": 0,
                "camera_name": "cam_0",
                "output_path": "frame_0000.png",
                "content_hash": "a" * 64
            }
        ]
        
        output_path = temp_output_dir / "metadata.json"
        
        result = generator.generate_metadata(
            output_path=output_path,
            dataset_info=dataset_info,
            frame_metadata=frame_metadata
        )
        
        assert result['success'] is True
        assert output_path.exists()
        
        # Verify JSON structure
        with open(output_path, 'r') as f:
            metadata = json.load(f)
        
        assert metadata['version'] == "1.0"
        assert 'generated_at' in metadata
        assert metadata['dataset'] == dataset_info
        assert len(metadata['frames']) == 1
    
    def test_generate_metadata_full(self, temp_output_dir):
        """Test metadata generation (full verbosity)"""
        generator = MetadataGenerator(verbosity="full")
        
        dataset_info = {"asset_id": "test_asset"}
        frame_metadata = [{"frame_index": 0, "content_hash": "a" * 64}]
        pipeline_config = {"resolution_x": 256, "resolution_y": 256}
        
        output_path = temp_output_dir / "metadata_full.json"
        
        result = generator.generate_metadata(
            output_path=output_path,
            dataset_info=dataset_info,
            frame_metadata=frame_metadata,
            pipeline_config=pipeline_config
        )
        
        assert result['success'] is True
        
        with open(output_path, 'r') as f:
            metadata = json.load(f)
        
        assert 'pipeline_config' in metadata
        assert 'integrity' in metadata
        assert metadata['integrity']['frame_count'] == 1


# ═══════════════════════════════════════════════════════════════════════════
# FAILURE RECOVERY TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestFailureRecovery:
    """Test FailureRecoverySystem component"""
    
    def test_checkpoint_creation(self, mock_logger):
        """Test checkpoint creation"""
        recovery = FailureRecoverySystem(mock_logger)
        
        state = {"step": "pipeline_config", "config": {"resolution": 256}}
        checkpoint_id = recovery.create_checkpoint("pipeline_configured", state)
        
        assert checkpoint_id.startswith("ckpt_")
        assert len(recovery.checkpoints) == 1
        assert recovery.checkpoints[0]['label'] == "pipeline_configured"
    
    def test_rollback_to_checkpoint(self, mock_logger):
        """Test rollback to checkpoint"""
        recovery = FailureRecoverySystem(mock_logger)
        
        ckpt1 = recovery.create_checkpoint("step1", {"data": "a"})
        ckpt2 = recovery.create_checkpoint("step2", {"data": "b"})
        
        success = recovery.rollback_to_checkpoint(ckpt1)
        assert success is True
    
    def test_partial_output_cleanup(self, temp_output_dir, mock_logger):
        """Test partial output cleanup"""
        recovery = FailureRecoverySystem(mock_logger)
        
        # Create test files
        test_file1 = temp_output_dir / "partial1.png"
        test_file2 = temp_output_dir / "partial2.png"
        test_file1.write_text("test")
        test_file2.write_text("test")
        
        recovery.register_partial_output(test_file1)
        recovery.register_partial_output(test_file2)
        
        assert test_file1.exists()
        assert test_file2.exists()
        
        recovery.cleanup_partial_outputs()
        
        assert not test_file1.exists()
        assert not test_file2.exists()
    
    def test_diagnostic_report(self, mock_logger):
        """Test diagnostic report generation"""
        recovery = FailureRecoverySystem(mock_logger)
        
        recovery.create_checkpoint("step1", {})
        recovery.create_checkpoint("step2", {})
        
        error = ValueError("Test error")
        context = {"operation": "render_frame", "camera": "cam_0"}
        
        report = recovery.generate_diagnostic_report(error, context)
        
        assert report['error_type'] == "ValueError"
        assert report['error_message'] == "Test error"
        assert report['context'] == context
        assert len(report['checkpoints']) == 2


# ═══════════════════════════════════════════════════════════════════════════
# MODULE INTEGRATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestModuleIntegration:
    """Integration tests for PixelSynthCaptureModule"""
    
    def test_module_spec(self, module_instance):
        """Test module specification"""
        spec = module_instance.get_spec()
        
        assert spec.name == "pixel_synth_capture"
        assert spec.version == "1.0.0"
        assert "configure_pixel_pipeline" in spec.commands
        assert "build_camera_rig" in spec.commands
        assert "validate_animation_loop" in spec.commands
        assert "capture_sprite_sheet" in spec.commands
        assert "generate_pixel_dataset" in spec.commands
    
    def test_camera_rig_presets_defined(self):
        """Test that all camera rig presets are defined"""
        from blender_agent.modules.pixel_synth_capture_module import CAMERA_RIG_DEFINITIONS
        
        assert CameraRigPreset.SIDE_SCROLLER_LR in CAMERA_RIG_DEFINITIONS
        assert CameraRigPreset.TOP_DOWN in CAMERA_RIG_DEFINITIONS
        assert CameraRigPreset.ISOMETRIC_TRUE in CAMERA_RIG_DEFINITIONS
        assert CameraRigPreset.EIGHT_DIRECTION in CAMERA_RIG_DEFINITIONS
        assert CameraRigPreset.SIXTEEN_DIRECTION in CAMERA_RIG_DEFINITIONS
        assert CameraRigPreset.ORBITAL_TURNTABLE in CAMERA_RIG_DEFINITIONS
    
    def test_camera_rig_transform_count(self):
        """Test camera rig preset transform counts"""
        from blender_agent.modules.pixel_synth_capture_module import CAMERA_RIG_DEFINITIONS
        
        assert len(CAMERA_RIG_DEFINITIONS[CameraRigPreset.SIDE_SCROLLER_LR]['cameras']) == 2
        assert len(CAMERA_RIG_DEFINITIONS[CameraRigPreset.TOP_DOWN]['cameras']) == 1
        assert len(CAMERA_RIG_DEFINITIONS[CameraRigPreset.EIGHT_DIRECTION]['cameras']) == 8
        assert len(CAMERA_RIG_DEFINITIONS[CameraRigPreset.SIXTEEN_DIRECTION]['cameras']) == 16


# ═══════════════════════════════════════════════════════════════════════════
# PERFORMANCE TESTS (Optional)
# ═══════════════════════════════════════════════════════════════════════════

class TestPerformance:
    """Performance benchmarks"""
    
    def test_schema_validation_performance(self):
        """Test schema validation performance"""
        import time
        
        iterations = 1000
        start = time.time()
        
        for _ in range(iterations):
            SchemaValidator.validate_pipeline_config(EXAMPLE_PIPELINE_CONFIG)
        
        elapsed = time.time() - start
        avg_time = (elapsed / iterations) * 1000  # ms
        
        # Should be under 1ms per validation
        assert avg_time < 1.0, f"Validation too slow: {avg_time:.3f}ms per call"
    
    def test_sprite_sheet_composition_performance(self, temp_output_dir, mock_logger):
        """Test sprite sheet composition performance"""
        from PIL import Image
        import time
        
        compositor = SpriteSheetCompositor(mock_logger)
        
        # Create 64 test frames
        frame_paths = []
        for i in range(64):
            img = Image.new('RGBA', (64, 64), color=(255, 0, 0, 255))
            frame_path = temp_output_dir / f"perf_frame_{i:04d}.png"
            img.save(frame_path)
            frame_paths.append(frame_path)
        
        output_path = temp_output_dir / "perf_sprite_sheet.png"
        
        start = time.time()
        result = compositor.compose_sheet(
            frame_paths=frame_paths,
            output_path=output_path,
            columns=8,
            frame_width=64,
            frame_height=64,
            padding=0
        )
        elapsed = time.time() - start
        
        assert result['success'] is True
        # Should complete in under 1 second for 64 frames
        assert elapsed < 1.0, f"Composition too slow: {elapsed:.3f}s"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
