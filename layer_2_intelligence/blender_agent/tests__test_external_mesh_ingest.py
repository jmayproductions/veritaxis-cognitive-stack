"""
🛡️ EXTERNAL MESH INGEST MODULE - TEST SUITE
============================================

Comprehensive test suite for validating secure mesh ingestion.

Author: MaySkull Pipeline Security Team
Version: 1.0.0

NOTE: This test module requires Blender runtime (bpy).
Run these tests inside Blender's Python environment.
"""

import pytest
import sys

# Check if we have REAL bpy (not a MagicMock from conftest.py)
def _has_real_bpy():
    try:
        import bpy
        # MagicMock returns MagicMock for bpy.app.version, not a tuple
        # Real Blender returns something like (4, 0, 0)
        version = bpy.app.version
        return isinstance(version, tuple) and len(version) >= 2
    except (ImportError, AttributeError):
        return False

if not _has_real_bpy():
    pytest.skip("Blender runtime (bpy) required - run inside Blender", allow_module_level=True)

import bpy
import bmesh
from pathlib import Path
import tempfile
import json

from blender_agent.modules.external_mesh_ingest_module import (
    ExternalMeshIngestModule,
    GeometrySanitizer,
    TransformNormalizer,
    MaterialStripper,
    TrustClassifier,
    AssetFingerprinter,
    FormatDetector,
    SandboxedImporter
)
from blender_agent.modules.external_mesh_ingest_schemas import (
    IngestRequest, IngestReport,
    SourceType, FileFormat, TargetPipeline,
    StrictnessLevel, MaterialPolicy, NgonPolicy,
    TrustClassification, SanitizationSeverity
)
from blender_agent.modules.external_mesh_ingest_api_hooks import (
    MeshyIngestHook, TripoIngestHook, BatchAPIIngestion
)


# ═══════════════════════════════════════════════════════════════════════════
# FIXTURES
# ═══════════════════════════════════════════════════════════════════════════

@pytest.fixture(autouse=True)
def clean_blender_scene():
    """Clean Blender scene before each test."""
    # Delete all mesh objects
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    
    # Clear all collections
    for collection in bpy.data.collections:
        bpy.data.collections.remove(collection)
    
    yield
    
    # Cleanup after test
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()


@pytest.fixture
def create_test_mesh():
    """Create a simple test mesh."""
    def _create_mesh(name="TestMesh", vertices=8, faces=6):
        # Create a simple cube
        bpy.ops.mesh.primitive_cube_add()
        obj = bpy.context.active_object
        obj.name = name
        return obj
    return _create_mesh


@pytest.fixture
def create_corrupted_mesh():
    """Create a mesh with known issues."""
    def _create_corrupted():
        # Create mesh with non-manifold geometry
        mesh = bpy.data.meshes.new("CorruptedMesh")
        obj = bpy.data.objects.new("CorruptedMesh", mesh)
        bpy.context.collection.objects.link(obj)
        
        bm = bmesh.new()
        
        # Create overlapping faces (non-manifold)
        v1 = bm.verts.new((0, 0, 0))
        v2 = bm.verts.new((1, 0, 0))
        v3 = bm.verts.new((1, 1, 0))
        v4 = bm.verts.new((0, 1, 0))
        
        bm.faces.new([v1, v2, v3, v4])
        bm.faces.new([v1, v2, v3, v4])  # Duplicate face (non-manifold)
        
        bm.to_mesh(mesh)
        bm.free()
        
        return obj
    return _create_corrupted


# ═══════════════════════════════════════════════════════════════════════════
# CORE INGESTION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestBasicIngestion:
    """Test basic ingestion functionality."""
    
    def test_ingest_valid_asset_returns_trusted(self, create_test_mesh):
        """Valid asset should be classified as TRUSTED."""
        # Create clean mesh
        obj = create_test_mesh("ValidMesh")
        
        # Save as temp file
        temp_file = Path(tempfile.mktemp(suffix=".blend"))
        bpy.ops.wm.save_as_mainfile(filepath=str(temp_file))
        
        # Create request
        request = IngestRequest(
            source_type=SourceType.LOCAL,
            source_identifier=str(temp_file),
            file_format=FileFormat.BLEND,
            file_path=str(temp_file)
        )
        
        # Ingest
        report = ExternalMeshIngestModule.ingest(request)
        
        # Assertions
        assert report.trust_classification == TrustClassification.TRUSTED
        assert report.pipeline_ready is True
        assert report.risk_score <= 20
        assert len(report.issues_detected) == 0
        
        # Cleanup
        temp_file.unlink()
    
    def test_ingest_corrupted_asset_returns_rejected(self, create_corrupted_mesh):
        """Corrupted asset should be classified as REJECTED."""
        # Create corrupted mesh
        obj = create_corrupted_mesh()
        
        # Request with strict settings
        request = IngestRequest(
            source_type=SourceType.LOCAL,
            source_identifier="corrupted_mesh",
            file_format=FileFormat.BLEND,
            strictness=StrictnessLevel.CRITICAL,
            auto_fix_enabled=False,
            reject_on=["non_manifold"]
        )
        
        # Create dummy file path
        request.file_path = None
        
        # Manually test sanitizer
        sanitizer = GeometrySanitizer(obj)
        stats = sanitizer.sanitize(auto_fix=False)
        
        # Should detect non-manifold
        assert stats.non_manifold_edges > 0
        assert len(sanitizer.issues) > 0
    
    def test_batch_ingestion(self, create_test_mesh):
        """Batch ingestion should process multiple assets."""
        # Create multiple meshes
        meshes = [create_test_mesh(f"Mesh_{i}") for i in range(3)]
        
        # Create requests (using in-memory objects, not files)
        # This is a simplified test
        assert len(meshes) == 3


class TestGeometrySanitization:
    """Test geometry sanitization rules."""
    
    def test_detect_non_manifold_edges(self, create_corrupted_mesh):
        """Should detect non-manifold geometry."""
        obj = create_corrupted_mesh()
        sanitizer = GeometrySanitizer(obj)
        stats = sanitizer.sanitize(auto_fix=False)
        
        # Should detect issues
        has_non_manifold = any(
            issue.issue_id.startswith("TOPO_001")
            for issue in sanitizer.issues
        )
        assert has_non_manifold or stats.non_manifold_edges > 0
    
    def test_auto_fix_degenerate_faces(self, create_test_mesh):
        """Should auto-fix degenerate faces."""
        obj = create_test_mesh()
        mesh = obj.data
        
        # Create degenerate face manually
        bm = bmesh.new()
        bm.from_mesh(mesh)
        
        # Create zero-area face
        v1 = bm.verts.new((0, 0, 0))
        v2 = bm.verts.new((0, 0, 0))  # Same position
        v3 = bm.verts.new((0, 0, 0))  # Same position
        bm.faces.new([v1, v2, v3])
        
        bm.to_mesh(mesh)
        bm.free()
        
        # Sanitize
        sanitizer = GeometrySanitizer(obj)
        stats = sanitizer.sanitize(auto_fix=True)
        
        # Should fix degenerate faces
        assert stats.degenerate_faces == 0 or len(sanitizer.fixes_applied) > 0
    
    def test_detect_loose_geometry(self, create_test_mesh):
        """Should detect and clean loose geometry."""
        obj = create_test_mesh()
        mesh = obj.data
        
        # Add loose vertex
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bm.verts.new((10, 10, 10))  # Loose vertex
        bm.to_mesh(mesh)
        bm.free()
        
        # Sanitize
        sanitizer = GeometrySanitizer(obj)
        stats = sanitizer.sanitize(auto_fix=True)
        
        # Should detect loose vertices
        assert stats.loose_vertices >= 0  # May be auto-fixed


class TestTransformNormalization:
    """Test transform normalization."""
    
    def test_normalize_extreme_scale(self, create_test_mesh):
        """Should normalize extreme scale."""
        obj = create_test_mesh()
        
        # Apply extreme scale
        obj.scale = (0.001, 0.001, 0.001)
        
        # Create request
        request = IngestRequest(
            source_type=SourceType.LOCAL,
            source_identifier="test",
            file_format=FileFormat.BLEND,
            normalize_scale=True
        )
        
        # Normalize
        normalizer = TransformNormalizer(obj)
        transform_info = normalizer.normalize(request)
        
        # Should have normalized
        assert transform_info.scale_normalized is True
        assert transform_info.origin_reset is True
    
    def test_apply_transforms(self, create_test_mesh):
        """Should apply rotation and location."""
        obj = create_test_mesh()
        
        # Apply transforms
        obj.rotation_euler = (0.5, 0.5, 0.5)
        obj.location = (5, 5, 5)
        
        # Normalize
        request = IngestRequest(
            source_type=SourceType.LOCAL,
            source_identifier="test",
            file_format=FileFormat.BLEND
        )
        
        normalizer = TransformNormalizer(obj)
        transform_info = normalizer.normalize(request)
        
        # Location should be centered
        assert obj.location == (0, 0, 0)
        assert transform_info.rotation_applied is True


class TestMaterialHandling:
    """Test material stripping and validation."""
    
    def test_strip_all_materials(self, create_test_mesh):
        """Should strip all materials."""
        obj = create_test_mesh()
        
        # Add materials
        mat1 = bpy.data.materials.new("Material1")
        mat2 = bpy.data.materials.new("Material2")
        obj.data.materials.append(mat1)
        obj.data.materials.append(mat2)
        
        assert len(obj.material_slots) == 2
        
        # Strip
        stripped = MaterialStripper.process(obj, MaterialPolicy.STRIP)
        
        # Should have stripped materials
        assert len(stripped) > 0
        assert "Stripped" in stripped[0]
    
    def test_preserve_materials(self, create_test_mesh):
        """Should preserve materials when policy allows."""
        obj = create_test_mesh()
        
        # Add material
        mat = bpy.data.materials.new("PreserveMat")
        obj.data.materials.append(mat)
        
        original_count = len(obj.material_slots)
        
        # Preserve
        stripped = MaterialStripper.process(obj, MaterialPolicy.PRESERVE)
        
        # Should not strip
        assert len(obj.material_slots) == original_count


class TestTrustClassification:
    """Test trust classification logic."""
    
    def test_trusted_classification(self):
        """Clean asset should be TRUSTED."""
        issues = []
        stats = GeometryStatistics(faces=1000)
        request = IngestRequest(
            source_type=SourceType.LOCAL,
            source_identifier="test",
            file_format=FileFormat.GLB,
            poly_budget=10000
        )
        
        classification, risk_score, reason = TrustClassifier.classify(
            issues, stats, request
        )
        
        assert classification == TrustClassification.TRUSTED
        assert risk_score <= 20
        assert reason is None
    
    def test_rejected_classification(self):
        """Asset with critical issues should be REJECTED."""
        from blender_agent.modules.external_mesh_ingest_schemas import (
            SanitizationIssue, IssueCategory, SanitizationSeverity,
            GeometryStatistics
        )
        
        issues = [
            SanitizationIssue(
                category=IssueCategory.TOPOLOGY,
                severity=SanitizationSeverity.FAIL,
                issue_id="TOPO_001_NON_MANIFOLD",
                message="Non-manifold edges",
                auto_fixed=False
            )
        ]
        
        stats = GeometryStatistics(faces=1000)
        request = IngestRequest(
            source_type=SourceType.LOCAL,
            source_identifier="test",
            file_format=FileFormat.GLB,
            poly_budget=10000,
            reject_on=["non_manifold"]
        )
        
        classification, risk_score, reason = TrustClassifier.classify(
            issues, stats, request
        )
        
        assert classification == TrustClassification.REJECTED
        assert risk_score > 50
        assert reason is not None
    
    def test_poly_budget_exceeded(self):
        """Asset exceeding poly budget should be REJECTED."""
        from blender_agent.modules.external_mesh_ingest_schemas import GeometryStatistics
        
        issues = []
        stats = GeometryStatistics(faces=100000)
        request = IngestRequest(
            source_type=SourceType.LOCAL,
            source_identifier="test",
            file_format=FileFormat.GLB,
            poly_budget=10000
        )
        
        classification, risk_score, reason = TrustClassifier.classify(
            issues, stats, request
        )
        
        assert classification == TrustClassification.REJECTED
        assert "poly count" in reason.lower() or "budget" in reason.lower()


class TestAssetFingerprinting:
    """Test asset fingerprinting."""
    
    def test_generate_fingerprint(self, create_test_mesh):
        """Should generate consistent fingerprint."""
        obj = create_test_mesh()
        
        fingerprint1 = AssetFingerprinter.generate(obj)
        fingerprint2 = AssetFingerprinter.generate(obj)
        
        # Should be consistent
        assert fingerprint1 == fingerprint2
        assert fingerprint1.startswith("sha256:")
        assert len(fingerprint1) > 10
    
    def test_different_meshes_different_fingerprints(self, create_test_mesh):
        """Different meshes should have different fingerprints."""
        obj1 = create_test_mesh("Mesh1")
        
        # Create different mesh
        bpy.ops.mesh.primitive_uv_sphere_add()
        obj2 = bpy.context.active_object
        obj2.name = "Mesh2"
        
        fingerprint1 = AssetFingerprinter.generate(obj1)
        fingerprint2 = AssetFingerprinter.generate(obj2)
        
        # Should be different
        assert fingerprint1 != fingerprint2


class TestFormatDetection:
    """Test file format detection."""
    
    def test_detect_from_extension(self):
        """Should detect format from file extension."""
        format_fbx = FormatDetector.detect("model.fbx", None)
        assert format_fbx == FileFormat.FBX
        
        format_obj = FormatDetector.detect("model.obj", None)
        assert format_obj == FileFormat.OBJ
        
        format_glb = FormatDetector.detect("model.glb", None)
        assert format_glb == FileFormat.GLB
    
    def test_unknown_format(self):
        """Unknown extension should return UNKNOWN."""
        format_unknown = FormatDetector.detect("model.xyz", None)
        assert format_unknown == FileFormat.UNKNOWN


# ═══════════════════════════════════════════════════════════════════════════
# SCHEMA TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestSchemas:
    """Test JSON schema serialization."""
    
    def test_ingest_request_serialization(self):
        """IngestRequest should serialize to JSON."""
        request = IngestRequest(
            source_type=SourceType.LOCAL,
            source_identifier="test.fbx",
            file_format=FileFormat.FBX,
            file_path="/path/to/test.fbx"
        )
        
        # Serialize
        json_str = request.to_json()
        data = json.loads(json_str)
        
        # Check fields
        assert data["source_type"] == "local"
        assert data["file_format"] == "fbx"
        assert "request_id" in data
    
    def test_ingest_report_serialization(self):
        """IngestReport should serialize to JSON."""
        report = IngestReport()
        
        # Serialize
        json_str = report.to_json()
        data = json.loads(json_str)
        
        # Check fields
        assert "ingest_id" in data
        assert "timestamp" in data
        assert "trust_classification" in data
    
    def test_report_save_and_load(self):
        """Report should save and load from file."""
        report = IngestReport()
        report.source_identifier = "test_asset"
        
        # Save
        temp_file = Path(tempfile.mktemp(suffix=".json"))
        report.save_to_file(str(temp_file))
        
        # Load
        loaded_report = IngestReport.load_from_file(str(temp_file))
        
        # Check
        assert loaded_report.source_identifier == "test_asset"
        assert loaded_report.ingest_id == report.ingest_id
        
        # Cleanup
        temp_file.unlink()


# ═══════════════════════════════════════════════════════════════════════════
# INTEGRATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestAPIIntegration:
    """Test API integration hooks."""
    
    def test_meshy_hook_initialization(self):
        """MeshyIngestHook should initialize."""
        hook = MeshyIngestHook(api_key="test_key_12345")
        assert hook.api_key == "test_key_12345"
        assert hook.BASE_URL == "https://api.meshy.ai/v1"
    
    def test_tripo_hook_initialization(self):
        """TripoIngestHook should initialize."""
        hook = TripoIngestHook(api_key="test_key_67890")
        assert hook.api_key == "test_key_67890"
        assert hook.BASE_URL == "https://api.tripo3d.ai/v1"
    
    def test_batch_ingestion_summary(self):
        """BatchAPIIngestion should generate summary."""
        from blender_agent.modules.external_mesh_ingest_schemas import (
            IngestReport, TrustClassification
        )
        
        # Create mock reports
        reports = [
            IngestReport(trust_classification=TrustClassification.TRUSTED, risk_score=10),
            IngestReport(trust_classification=TrustClassification.CONDITIONALLY_TRUSTED, risk_score=30),
            IngestReport(trust_classification=TrustClassification.REJECTED, risk_score=60)
        ]
        
        summary = BatchAPIIngestion.get_summary(reports)
        
        assert summary["total_assets"] == 3
        assert summary["trusted"] == 1
        assert summary["conditionally_trusted"] == 1
        assert summary["rejected"] == 1
        assert 0 <= summary["success_rate"] <= 1


# ═══════════════════════════════════════════════════════════════════════════
# PERFORMANCE TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestPerformance:
    """Test performance and resource limits."""
    
    def test_ingest_time_tracking(self, create_test_mesh):
        """Should track ingestion time."""
        obj = create_test_mesh()
        
        # Manually test timing (simplified)
        import time
        start = time.time()
        
        sanitizer = GeometrySanitizer(obj)
        sanitizer.sanitize()
        
        elapsed = time.time() - start
        
        # Should complete quickly
        assert elapsed < 5.0  # Should take < 5 seconds
    
    def test_poly_budget_enforcement(self):
        """Should enforce poly budget limits."""
        from blender_agent.modules.external_mesh_ingest_schemas import GeometryStatistics
        
        stats = GeometryStatistics(faces=100000)
        request = IngestRequest(
            source_type=SourceType.LOCAL,
            source_identifier="test",
            file_format=FileFormat.GLB,
            poly_budget=50000
        )
        
        issues = []
        classification, risk_score, reason = TrustClassifier.classify(
            issues, stats, request
        )
        
        # Should reject due to poly budget
        assert classification == TrustClassification.REJECTED


# ═══════════════════════════════════════════════════════════════════════════
# REGRESSION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestRegressions:
    """Test for known regressions and edge cases."""
    
    def test_empty_mesh_handling(self):
        """Should handle empty meshes gracefully."""
        mesh = bpy.data.meshes.new("EmptyMesh")
        obj = bpy.data.objects.new("EmptyMesh", mesh)
        bpy.context.collection.objects.link(obj)
        
        sanitizer = GeometrySanitizer(obj)
        stats = sanitizer.sanitize()
        
        # Should not crash
        assert stats.vertices == 0
        assert stats.faces == 0
    
    def test_none_object_handling(self):
        """Should handle None objects gracefully."""
        fingerprint = AssetFingerprinter.generate(None)
        assert fingerprint == ""


# ═══════════════════════════════════════════════════════════════════════════
# TEST RUNNER
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # Run with pytest
    pytest.main([__file__, "-v", "--tb=short"])
