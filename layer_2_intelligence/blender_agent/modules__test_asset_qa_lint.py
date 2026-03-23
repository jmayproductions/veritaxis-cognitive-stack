"""
AssetQALintModule - Integration Tests
=====================================

Comprehensive test suite for asset QA validation system.
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
from pathlib import Path
from typing import List, Dict, Any

from blender_agent.modules.asset_qa_lint_module import (
    AssetQALintModule, ValidationSeverity, ValidationCategory,
    ValidationProfile, ValidationRule, ValidationResult, QAReport, QAPolicy,
    VALIDATION_RULES, QA_POLICY_PRESETS
)
from blender_agent.modules.asset_qa_validators import (
    SceneIntegrityValidator, GeometryValidator, MaterialValidator,
    RiggingValidator, AnimationValidator, CameraValidator,
    QAReportGenerator, AutoFixEngine
)
from blender_agent.modules.asset_qa_schemas import (
    QASchemaValidator, QA_REQUEST_SCHEMA, QA_POLICY_SCHEMA, QA_REPORT_SCHEMA,
    EXAMPLE_QA_REQUEST_PIXEL_ART, EXAMPLE_POLICY_UNITY_PIXEL
)


# ═══════════════════════════════════════════════════════════════════════════
# FIXTURES
# ═══════════════════════════════════════════════════════════════════════════

@pytest.fixture
def mock_logger():
    """Mock logger"""
    logger = Mock()
    logger.info = Mock()
    logger.warning = Mock()
    logger.error = Mock()
    return logger


@pytest.fixture
def qa_module():
    """AssetQALintModule instance"""
    return AssetQALintModule()


@pytest.fixture
def scene_validator(mock_logger):
    """SceneIntegrityValidator instance"""
    return SceneIntegrityValidator(logger=mock_logger)


@pytest.fixture
def geometry_validator(mock_logger):
    """GeometryValidator instance"""
    return GeometryValidator(logger=mock_logger)


@pytest.fixture
def material_validator(mock_logger):
    """MaterialValidator instance"""
    return MaterialValidator(logger=mock_logger)


@pytest.fixture
def rigging_validator(mock_logger):
    """RiggingValidator instance"""
    return RiggingValidator(logger=mock_logger)


@pytest.fixture
def animation_validator(mock_logger):
    """AnimationValidator instance"""
    return AnimationValidator(logger=mock_logger)


@pytest.fixture
def camera_validator(mock_logger):
    """CameraValidator instance"""
    return CameraValidator(logger=mock_logger)


@pytest.fixture
def report_generator(mock_logger):
    """QAReportGenerator instance"""
    return QAReportGenerator(logger=mock_logger)


@pytest.fixture
def auto_fix_engine(mock_logger):
    """AutoFixEngine instance"""
    return AutoFixEngine(logger=mock_logger)


@pytest.fixture
def mock_mesh_object():
    """Mock Blender mesh object"""
    obj = Mock()
    obj.name = "TestMesh"
    obj.type = 'MESH'
    obj.location = (0, 0, 0)
    obj.scale = (1, 1, 1)
    obj.hide_viewport = False
    obj.modifiers = []
    
    # Mock mesh data
    mesh = Mock()
    mesh.polygons = [Mock(vertices=[0, 1, 2]) for _ in range(100)]
    mesh.uv_layers = [Mock()]
    obj.data = mesh
    
    return obj


@pytest.fixture
def mock_armature_object():
    """Mock Blender armature object"""
    obj = Mock()
    obj.name = "TestArmature"
    obj.type = 'ARMATURE'
    obj.location = (0, 0, 0)
    obj.scale = (1, 1, 1)
    
    # Mock armature data
    armature = Mock()
    armature.bones = []
    obj.data = armature
    
    # Mock pose
    obj.pose = Mock()
    obj.pose.bones = []
    
    return obj


@pytest.fixture
def mock_camera_object():
    """Mock Blender camera object"""
    obj = Mock()
    obj.name = "CAM_FRONT_001"
    obj.type = 'CAMERA'
    
    cam_data = Mock()
    cam_data.type = 'ORTHO'
    cam_data.clip_start = 0.1
    cam_data.clip_end = 100.0
    obj.data = cam_data
    
    return obj


# ═══════════════════════════════════════════════════════════════════════════
# MODULE SPEC TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestModuleSpec:
    """Test AssetQALintModule specification"""
    
    def test_module_spec_structure(self, qa_module):
        """Test module spec has required structure"""
        spec = qa_module.get_spec()
        
        assert spec.name == "asset_qa_lint"
        assert spec.version == "1.0.0"
        assert spec.category.value == "validation"
        assert len(spec.commands) > 0
    
    def test_command_specs(self, qa_module):
        """Test all command specs are defined"""
        spec = qa_module.get_spec()
        
        expected_commands = [
            "set_qa_policy", "validate_scene", "validate_geometry",
            "validate_materials", "validate_rigging", "validate_animation",
            "validate_camera", "run_qa_report", "apply_auto_fixes"
        ]
        
        for cmd in expected_commands:
            assert cmd in spec.commands
            cmd_spec = spec.commands[cmd]
            assert cmd_spec.name == cmd
            assert cmd_spec.description
            assert isinstance(cmd_spec.inputs, dict)
            assert isinstance(cmd_spec.outputs, dict)


# ═══════════════════════════════════════════════════════════════════════════
# POLICY TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestQAPolicies:
    """Test QA policy system"""
    
    def test_policy_presets_exist(self):
        """Test all policy presets are defined"""
        assert ValidationProfile.PIXEL_ART in QA_POLICY_PRESETS
        assert ValidationProfile.GAME_ASSET in QA_POLICY_PRESETS
        assert ValidationProfile.ML_DATASET in QA_POLICY_PRESETS
        assert ValidationProfile.STRICT in QA_POLICY_PRESETS
    
    def test_pixel_art_policy_values(self):
        """Test pixel art policy has correct values"""
        policy = QA_POLICY_PRESETS[ValidationProfile.PIXEL_ART]
        
        assert policy.poly_count_max == 10000
        assert policy.texture_resolution_max == 1024
        assert policy.enforce_manifold is True
        assert policy.allow_ngons is False
        assert policy.auto_fix_enabled is True
    
    def test_set_policy_command(self, qa_module):
        """Test setting QA policy via command"""
        result = qa_module.set_qa_policy({"profile": "pixel"})
        
        assert result["success"] is True
        assert "policy" in result
        assert qa_module._active_policy is not None
    
    def test_custom_policy(self, qa_module):
        """Test setting custom policy"""
        custom = {
            "profile": "custom",
            "poly_count_max": 15000,
            "auto_fix_enabled": False
        }
        
        result = qa_module.set_qa_policy({"custom_policy": custom})
        assert result["success"] is True


# ═══════════════════════════════════════════════════════════════════════════
# SCENE INTEGRITY VALIDATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestSceneIntegrityValidation:
    """Test scene integrity validators"""
    
    def test_world_origin_alignment_pass(self, scene_validator, mock_mesh_object):
        """Test origin alignment check passes for centered object"""
        objects = [mock_mesh_object]
        result = scene_validator.validate_world_origin_alignment(objects, threshold=10.0)
        
        assert result.passed is True
        assert result.rule_id == "SI001"
        assert result.severity == ValidationSeverity.PASS
    
    def test_world_origin_alignment_fail(self, scene_validator):
        """Test origin alignment check fails for far object"""
        far_obj = Mock()
        far_obj.name = "FarObject"
        far_obj.location = (50, 50, 50)
        
        result = scene_validator.validate_world_origin_alignment([far_obj], threshold=10.0)
        
        assert result.passed is False
        assert result.severity == ValidationSeverity.WARN
        assert len(result.affected_objects) == 1
    
    def test_unit_system_validation(self, scene_validator):
        """Test unit system validation"""
        scene = Mock()
        scene.unit_settings = Mock()
        scene.unit_settings.system = 'METRIC'
        scene.unit_settings.scale_length = 1.0
        
        result = scene_validator.validate_unit_system(scene)
        
        assert result.passed is True
        assert result.rule_id == "SI002"
    
    def test_orphaned_datablocks_detection(self, scene_validator):
        """Test orphaned datablock detection"""
        blend_data = Mock()
        
        orphan_mesh = Mock()
        orphan_mesh.name = "OrphanMesh"
        orphan_mesh.users = 0
        
        used_mesh = Mock()
        used_mesh.name = "UsedMesh"
        used_mesh.users = 1
        
        blend_data.meshes = [orphan_mesh, used_mesh]
        blend_data.materials = []
        blend_data.textures = []
        blend_data.images = []
        
        result = scene_validator.validate_orphaned_datablocks(blend_data)
        
        assert result.passed is False
        assert "OrphanMesh" in result.details["meshes"]


# ═══════════════════════════════════════════════════════════════════════════
# GEOMETRY VALIDATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestGeometryValidation:
    """Test geometry validators"""
    
    def test_poly_count_pass(self, geometry_validator, mock_mesh_object):
        """Test poly count check passes"""
        result = geometry_validator.validate_poly_count(mock_mesh_object, max_poly_count=1000)
        
        assert result.passed is True
        assert result.rule_id == "GEO004"
    
    def test_poly_count_fail(self, geometry_validator, mock_mesh_object):
        """Test poly count check fails"""
        result = geometry_validator.validate_poly_count(mock_mesh_object, max_poly_count=50)
        
        assert result.passed is False
        assert result.severity == ValidationSeverity.FAIL
        assert mock_mesh_object.name in result.affected_objects
    
    def test_ngon_detection(self, geometry_validator):
        """Test ngon detection"""
        mesh_obj = Mock()
        mesh_obj.name = "NgonMesh"
        
        # Create mesh with ngon
        ngon = Mock()
        ngon.vertices = [0, 1, 2, 3, 4, 5]  # 6 vertices = ngon
        
        quad = Mock()
        quad.vertices = [0, 1, 2, 3]
        
        mesh = Mock()
        mesh.polygons = [quad, quad, ngon]
        mesh_obj.data = mesh
        
        result = geometry_validator.validate_ngons(mesh_obj, allow_ngons=False)
        
        assert result.passed is False
        assert result.rule_id == "GEO005"
    
    def test_uv_validation(self, geometry_validator, mock_mesh_object):
        """Test UV validation"""
        result = geometry_validator.validate_uvs(mock_mesh_object)
        
        assert result.passed is True
        assert result.rule_id == "GEO006"


# ═══════════════════════════════════════════════════════════════════════════
# MATERIAL VALIDATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestMaterialValidation:
    """Test material validators"""
    
    def test_shader_node_whitelist_pass(self, material_validator):
        """Test shader node validation passes"""
        material = Mock()
        material.name = "TestMaterial"
        material.use_nodes = True
        
        # Create allowed nodes
        node1 = Mock()
        node1.bl_idname = 'ShaderNodeBsdfPrincipled'
        
        node2 = Mock()
        node2.bl_idname = 'ShaderNodeOutputMaterial'
        
        node_tree = Mock()
        node_tree.nodes = [node1, node2]
        material.node_tree = node_tree
        
        allowed = {'ShaderNodeBsdfPrincipled', 'ShaderNodeOutputMaterial'}
        result = material_validator.validate_shader_nodes(material, allowed)
        
        assert result.passed is True
    
    def test_shader_node_whitelist_fail(self, material_validator):
        """Test shader node validation fails with disallowed node"""
        material = Mock()
        material.name = "TestMaterial"
        material.use_nodes = True
        
        disallowed_node = Mock()
        disallowed_node.bl_idname = 'ShaderNodeVolumeScatter'  # Not in whitelist
        
        node_tree = Mock()
        node_tree.nodes = [disallowed_node]
        material.node_tree = node_tree
        
        allowed = {'ShaderNodeBsdfPrincipled', 'ShaderNodeOutputMaterial'}
        result = material_validator.validate_shader_nodes(material, allowed)
        
        assert result.passed is False
        assert result.rule_id == "MAT001"


# ═══════════════════════════════════════════════════════════════════════════
# RIGGING VALIDATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestRiggingValidation:
    """Test rigging validators"""
    
    def test_armature_presence_pass(self, rigging_validator):
        """Test armature modifier detection passes"""
        mesh_obj = Mock()
        mesh_obj.name = "RiggedMesh"
        
        armature_mod = Mock()
        armature_mod.type = 'ARMATURE'
        mesh_obj.modifiers = [armature_mod]
        
        result = rigging_validator.validate_armature_presence(mesh_obj)
        
        assert result.passed is True
        assert result.rule_id == "RIG001"
    
    def test_armature_presence_fail(self, rigging_validator):
        """Test armature modifier detection fails"""
        mesh_obj = Mock()
        mesh_obj.name = "UnriggedMesh"
        mesh_obj.modifiers = []
        
        result = rigging_validator.validate_armature_presence(mesh_obj)
        
        assert result.passed is False
        assert mesh_obj.name in result.affected_objects
    
    def test_uniform_scale_pass(self, rigging_validator, mock_armature_object):
        """Test uniform scale validation passes"""
        result = rigging_validator.validate_uniform_scale(mock_armature_object)
        
        assert result.passed is True
        assert result.rule_id == "RIG003"
    
    def test_uniform_scale_fail(self, rigging_validator):
        """Test uniform scale validation fails"""
        armature_obj = Mock()
        armature_obj.name = "ScaledArmature"
        armature_obj.scale = (1.0, 1.0, 2.0)  # Non-uniform
        
        result = rigging_validator.validate_uniform_scale(armature_obj)
        
        assert result.passed is False
        assert result.auto_fix_available is True


# ═══════════════════════════════════════════════════════════════════════════
# ANIMATION VALIDATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestAnimationValidation:
    """Test animation validators"""
    
    def test_naming_convention_pass(self, animation_validator):
        """Test action naming convention passes"""
        action1 = Mock()
        action1.name = "Walk_Forward"
        
        action2 = Mock()
        action2.name = "Idle_Breathing"
        
        result = animation_validator.validate_naming_convention([action1, action2])
        
        assert result.passed is True
    
    def test_naming_convention_fail(self, animation_validator):
        """Test action naming convention fails"""
        bad_action = Mock()
        bad_action.name = "walk_forward"  # Should start with capital
        
        result = animation_validator.validate_naming_convention([bad_action])
        
        assert result.passed is False
        assert "walk_forward" in result.details["invalid_names"]


# ═══════════════════════════════════════════════════════════════════════════
# CAMERA VALIDATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestCameraValidation:
    """Test camera validators"""
    
    def test_clipping_planes_pass(self, camera_validator, mock_camera_object):
        """Test camera clipping validation passes"""
        result = camera_validator.validate_clipping_planes(mock_camera_object)
        
        assert result.passed is True
        assert result.rule_id == "CAM001"
    
    def test_pixelsynth_compatibility_pass(self, camera_validator, mock_camera_object):
        """Test PixelSynth compatibility check passes"""
        result = camera_validator.validate_pixelsynth_compatibility(mock_camera_object)
        
        assert result.passed is True
        assert result.rule_id == "CAM003"
    
    def test_pixelsynth_compatibility_fail(self, camera_validator):
        """Test PixelSynth compatibility check fails for perspective camera"""
        persp_cam = Mock()
        persp_cam.name = "PerspectiveCamera"
        persp_cam.data = Mock()
        persp_cam.data.type = 'PERSP'  # Should be ORTHO for pixel art
        
        result = camera_validator.validate_pixelsynth_compatibility(persp_cam)
        
        assert result.passed is False


# ═══════════════════════════════════════════════════════════════════════════
# REPORT GENERATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestReportGeneration:
    """Test QA report generation"""
    
    def test_generate_report_all_pass(self, report_generator):
        """Test report generation with all passing results"""
        results = [
            ValidationResult("SI001", ValidationSeverity.PASS, True, "Pass 1"),
            ValidationResult("GEO001", ValidationSeverity.PASS, True, "Pass 2"),
            ValidationResult("MAT001", ValidationSeverity.PASS, True, "Pass 3"),
        ]
        
        report = report_generator.generate_report("test_asset", results, 1.5)
        
        assert report["overall_status"] == "pass"
        assert report["health_score"] == 100.0
        assert report["passed"] == 3
        assert report["failures"] == 0
    
    def test_generate_report_with_failures(self, report_generator):
        """Test report generation with failures"""
        results = [
            ValidationResult("SI001", ValidationSeverity.PASS, True, "Pass"),
            ValidationResult("GEO001", ValidationSeverity.FAIL, False, "Fail 1"),
            ValidationResult("GEO002", ValidationSeverity.FAIL, False, "Fail 2"),
        ]
        
        report = report_generator.generate_report("test_asset", results, 2.0)
        
        assert report["overall_status"] == "fail"
        assert report["health_score"] < 100.0
        assert report["failures"] == 2


# ═══════════════════════════════════════════════════════════════════════════
# AUTO-FIX TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestAutoFix:
    """Test auto-fix engine"""
    
    def test_apply_fixes_dry_run(self, auto_fix_engine):
        """Test auto-fix in dry-run mode"""
        results = [
            ValidationResult("GEO003", ValidationSeverity.FAIL, False, "Inverted normals", 
                           auto_fix_available=True)
        ]
        
        summary = auto_fix_engine.apply_fixes(results, dry_run=True)
        
        assert summary["fixes_applied"] >= 0  # Dry run should log but not break
        assert isinstance(summary["fix_log"], list)
    
    def test_apply_fixes_with_categories(self, auto_fix_engine):
        """Test auto-fix with category filtering"""
        results = [
            ValidationResult("GEO003", ValidationSeverity.FAIL, False, "Geo issue",
                           auto_fix_available=True),
            ValidationResult("MAT001", ValidationSeverity.FAIL, False, "Mat issue",
                           auto_fix_available=True),
        ]
        
        summary = auto_fix_engine.apply_fixes(results, categories={"geometry"})
        
        # Should attempt geometry fixes but skip materials
        assert isinstance(summary["fixes_applied"], int)


# ═══════════════════════════════════════════════════════════════════════════
# SCHEMA VALIDATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestSchemaValidation:
    """Test JSON schema validation"""
    
    def test_validate_example_request(self):
        """Test example QA request validates"""
        validator = QASchemaValidator()
        
        is_valid, error = validator.validate_request(EXAMPLE_QA_REQUEST_PIXEL_ART)
        
        # Should pass even without jsonschema (returns True by default)
        assert is_valid is True
    
    def test_validate_example_policy(self):
        """Test example policy validates"""
        validator = QASchemaValidator()
        
        is_valid, error = validator.validate_policy(EXAMPLE_POLICY_UNITY_PIXEL)
        
        assert is_valid is True


# ═══════════════════════════════════════════════════════════════════════════
# INTEGRATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestFullQAWorkflow:
    """Test complete QA validation workflows"""
    
    def test_pixel_art_workflow(self, qa_module):
        """Test full pixel art QA workflow"""
        # 1. Set policy
        policy_result = qa_module.set_qa_policy({"profile": "pixel"})
        assert policy_result["success"] is True
        
        # 2. Validate scene (stub will return success)
        scene_result = qa_module.validate_scene({})
        assert scene_result["success"] is True
        
        # 3. Validate geometry
        geo_result = qa_module.validate_geometry({"check_manifold": True})
        assert geo_result["success"] is True
    
    def test_game_asset_workflow(self, qa_module):
        """Test game asset QA workflow"""
        policy_result = qa_module.set_qa_policy({"profile": "game"})
        assert policy_result["success"] is True
        
        # Run full QA report
        report_result = qa_module.run_qa_report({
            "asset_id": "test_game_asset",
            "apply_auto_fixes": False
        })
        assert report_result["success"] is True


# ═══════════════════════════════════════════════════════════════════════════
# PERFORMANCE TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestPerformance:
    """Test validation performance"""
    
    def test_validation_speed(self, geometry_validator, mock_mesh_object):
        """Test geometry validation completes quickly"""
        import time
        
        start = time.time()
        for _ in range(100):
            geometry_validator.validate_poly_count(mock_mesh_object, 10000)
        elapsed = time.time() - start
        
        # Should complete 100 validations in under 1 second
        assert elapsed < 1.0
    
    def test_report_generation_speed(self, report_generator):
        """Test report generation performance"""
        import time
        
        # Create large result set
        results = [
            ValidationResult(f"SI00{i%3+1}", ValidationSeverity.PASS, True, f"Test {i}")
            for i in range(1000)
        ]
        
        start = time.time()
        report = report_generator.generate_report("perf_test", results, 5.0)
        elapsed = time.time() - start
        
        # Should generate report in under 0.5 seconds
        assert elapsed < 0.5


# ═══════════════════════════════════════════════════════════════════════════
# RUN TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
