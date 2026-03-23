"""
Test Suite: Pose Library + Ground Truth System
===============================================

Comprehensive tests for the PoseLibraryModule and GroundTruthEmitter.
Tests validation, serialization, determinism, and integration.
"""

import pytest
import json
import hashlib
import math
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, Any

# Import modules under test
from blender_agent.modules.pose_library_module import (
    PoseLibraryModule,
    PoseLibrary,
    PoseDefinition,
    BoneTransform,
    PhasedMotion,
    PhasedMotionPhase,
    SkeletonDefinition,
    BoneHierarchyEntry,
    PoseCategory,
    SemanticType,
    RotationMode,
    CoordinateSpace,
    MotionType,
    BoneNamingConvention,
    blend_poses,
    quaternion_slerp,
    SCHEMA_VERSION
)

from blender_agent.modules.ground_truth_emitter import (
    GroundTruthEmitter,
    GroundTruthFrame,
    ActorGroundTruth,
    BoneGroundTruth,
    CameraGroundTruth,
    CameraIntrinsics,
    CameraExtrinsics,
    RenderMetadata,
    FrameSamplingConfig,
    DeterminismMetadata,
    VisibilityFlags,
    BoundingBox2D,
    BoundingBox3D,
    Vector3,
    SamplingMode,
    ProjectionType,
    ExportFormat
)


# ═══════════════════════════════════════════════════════════════════════════
# FIXTURES
# ═══════════════════════════════════════════════════════════════════════════

@pytest.fixture
def sample_bone_transform() -> BoneTransform:
    """Create a sample bone transform"""
    return BoneTransform(
        bone_name="LeftArm",
        rotation=(0.96, 0.0, 0.1, 0.26),
        rotation_mode=RotationMode.QUATERNION,
        location=(0.0, 0.0, 0.0),
        scale=(1.0, 1.0, 1.0),
        coordinate_space=CoordinateSpace.LOCAL
    )


@pytest.fixture
def sample_pose_definition() -> PoseDefinition:
    """Create a sample pose definition"""
    return PoseDefinition(
        pose_id="Test_Pose",
        pose_name="Test Pose",
        category=PoseCategory.STATIC,
        semantic_type=SemanticType.IDLE,
        bone_transforms=[
            BoneTransform(
                bone_name="Hips",
                rotation=(1.0, 0.0, 0.0, 0.0),
                rotation_mode=RotationMode.QUATERNION
            ),
            BoneTransform(
                bone_name="Spine",
                rotation=(0.998, 0.05, 0.0, 0.0),
                rotation_mode=RotationMode.QUATERNION
            ),
            BoneTransform(
                bone_name="LeftArm",
                rotation=(0.96, 0.0, 0.1, 0.26),
                rotation_mode=RotationMode.QUATERNION
            )
        ],
        version="1.0.0",
        description="Test pose for unit testing",
        tags=["test", "unit_test"]
    )


@pytest.fixture
def sample_skeleton() -> SkeletonDefinition:
    """Create a sample skeleton definition"""
    return SkeletonDefinition(
        skeleton_id="test_skeleton",
        naming_convention=BoneNamingConvention.MIXAMO,
        bone_hierarchy=[
            BoneHierarchyEntry(bone_name="Hips", parent_bone=None, bone_index=0),
            BoneHierarchyEntry(bone_name="Spine", parent_bone="Hips", bone_index=1),
            BoneHierarchyEntry(bone_name="LeftArm", parent_bone="Spine", bone_index=2),
            BoneHierarchyEntry(bone_name="RightArm", parent_bone="Spine", bone_index=3)
        ],
        bone_count=4
    )


@pytest.fixture
def sample_pose_library(sample_pose_definition, sample_skeleton) -> PoseLibrary:
    """Create a sample pose library"""
    return PoseLibrary(
        library_id="test-library-001",
        library_name="Test Pose Library",
        version="1.0.0",
        poses=[sample_pose_definition],
        target_skeleton=sample_skeleton,
        description="Test library for unit testing"
    )


@pytest.fixture
def sample_bone_ground_truth() -> BoneGroundTruth:
    """Create a sample bone ground truth"""
    return BoneGroundTruth(
        bone_name="Hips",
        bone_index=0,
        parent_bone=None,
        local_matrix=[
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 0.95],
            [0.0, 0.0, 0.0, 1.0]
        ],
        world_matrix=[
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 0.95],
            [0.0, 0.0, 0.0, 1.0]
        ],
        world_location=[0.0, 0.0, 0.95],
        local_rotation_quaternion=[1.0, 0.0, 0.0, 0.0],
        visibility=VisibilityFlags(
            is_visible=True,
            is_occluded=False,
            is_clipped=False,
            in_frustum=True
        )
    )


@pytest.fixture
def sample_camera_ground_truth() -> CameraGroundTruth:
    """Create a sample camera ground truth"""
    return CameraGroundTruth(
        camera_id="cam_test_001",
        camera_name="Camera_Test",
        projection_type=ProjectionType.PERSPECTIVE,
        intrinsics=CameraIntrinsics(
            focal_length_mm=50.0,
            sensor_width_mm=36.0,
            sensor_height_mm=24.0
        ),
        extrinsics=CameraExtrinsics(
            view_matrix=[
                [1.0, 0.0, 0.0, 0.0],
                [0.0, 1.0, 0.0, 0.0],
                [0.0, 0.0, 1.0, -5.0],
                [0.0, 0.0, 0.0, 1.0]
            ],
            world_matrix=[
                [1.0, 0.0, 0.0, 0.0],
                [0.0, 1.0, 0.0, 0.0],
                [0.0, 0.0, 1.0, 5.0],
                [0.0, 0.0, 0.0, 1.0]
            ],
            location=[0.0, 0.0, 5.0],
            rotation_quaternion=[1.0, 0.0, 0.0, 0.0]
        ),
        projection_matrix=[
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, -1.0, -0.2],
            [0.0, 0.0, -1.0, 0.0]
        ],
        near_clip=0.1,
        far_clip=1000.0
    )


# ═══════════════════════════════════════════════════════════════════════════
# POSE LIBRARY MODULE TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestBoneTransform:
    """Test BoneTransform data structure"""
    
    def test_creation(self, sample_bone_transform):
        """Test bone transform creation"""
        assert sample_bone_transform.bone_name == "LeftArm"
        assert len(sample_bone_transform.rotation) == 4
        assert sample_bone_transform.rotation_mode == RotationMode.QUATERNION
    
    def test_serialization(self, sample_bone_transform):
        """Test bone transform to_dict/from_dict"""
        data = sample_bone_transform.to_dict()
        restored = BoneTransform.from_dict(data)
        
        assert restored.bone_name == sample_bone_transform.bone_name
        assert restored.rotation == sample_bone_transform.rotation
        assert restored.rotation_mode == sample_bone_transform.rotation_mode
    
    def test_quaternion_normalization(self):
        """Test quaternion normalization"""
        # Create non-normalized quaternion
        bt = BoneTransform(
            bone_name="Test",
            rotation=(2.0, 0.0, 0.0, 0.0),  # Not normalized
            rotation_mode=RotationMode.QUATERNION
        )
        
        normalized = bt.normalize_quaternion()
        w, x, y, z = normalized.rotation
        
        # Check magnitude is ~1
        magnitude = math.sqrt(w*w + x*x + y*y + z*z)
        assert abs(magnitude - 1.0) < 0.0001


class TestPoseDefinition:
    """Test PoseDefinition data structure"""
    
    def test_creation(self, sample_pose_definition):
        """Test pose definition creation"""
        assert sample_pose_definition.pose_id == "Test_Pose"
        assert sample_pose_definition.category == PoseCategory.STATIC
        assert len(sample_pose_definition.bone_transforms) == 3
    
    def test_serialization(self, sample_pose_definition):
        """Test pose definition serialization"""
        data = sample_pose_definition.to_dict()
        restored = PoseDefinition.from_dict(data)
        
        assert restored.pose_id == sample_pose_definition.pose_id
        assert restored.category == sample_pose_definition.category
        assert len(restored.bone_transforms) == len(sample_pose_definition.bone_transforms)
    
    def test_hash_determinism(self, sample_pose_definition):
        """Test pose hash is deterministic"""
        hash1 = sample_pose_definition.compute_hash()
        hash2 = sample_pose_definition.compute_hash()
        
        assert hash1 == hash2
        assert len(hash1) == 64  # SHA-256 hex length
    
    def test_hash_changes_with_content(self, sample_pose_definition):
        """Test hash changes when content changes"""
        original_hash = sample_pose_definition.compute_hash()
        
        # Modify a rotation
        sample_pose_definition.bone_transforms[0].rotation = (0.99, 0.1, 0.0, 0.0)
        modified_hash = sample_pose_definition.compute_hash()
        
        assert original_hash != modified_hash


class TestPoseLibrary:
    """Test PoseLibrary container"""
    
    def test_creation(self, sample_pose_library):
        """Test library creation"""
        assert sample_pose_library.library_id == "test-library-001"
        assert len(sample_pose_library.poses) == 1
    
    def test_get_pose_by_id(self, sample_pose_library):
        """Test pose retrieval by ID"""
        pose = sample_pose_library.get_pose_by_id("Test_Pose")
        assert pose is not None
        assert pose.pose_id == "Test_Pose"
        
        missing = sample_pose_library.get_pose_by_id("Nonexistent")
        assert missing is None
    
    def test_get_poses_by_category(self, sample_pose_library):
        """Test pose filtering by category"""
        static_poses = sample_pose_library.get_poses_by_category(PoseCategory.STATIC)
        assert len(static_poses) == 1
        
        phased_poses = sample_pose_library.get_poses_by_category(PoseCategory.PHASED)
        assert len(phased_poses) == 0
    
    def test_validation_success(self, sample_pose_library):
        """Test library validation passes for valid library"""
        is_valid, errors = sample_pose_library.validate()
        assert is_valid
        assert len(errors) == 0
    
    def test_validation_duplicate_ids(self, sample_pose_library, sample_pose_definition):
        """Test validation catches duplicate pose IDs"""
        # Add duplicate pose
        sample_pose_library.poses.append(sample_pose_definition)
        
        is_valid, errors = sample_pose_library.validate()
        assert not is_valid
        assert "Duplicate pose IDs" in errors[0]
    
    def test_serialization_roundtrip(self, sample_pose_library):
        """Test library serialization roundtrip"""
        data = sample_pose_library.to_dict()
        json_str = json.dumps(data)
        parsed = json.loads(json_str)
        restored = PoseLibrary.from_dict(parsed)
        
        assert restored.library_id == sample_pose_library.library_id
        assert len(restored.poses) == len(sample_pose_library.poses)
    
    def test_library_hash(self, sample_pose_library):
        """Test library hash computation"""
        hash1 = sample_pose_library.compute_hash()
        hash2 = sample_pose_library.compute_hash()
        
        assert hash1 == hash2
        assert len(hash1) == 64


class TestPoseLibraryModule:
    """Test PoseLibraryModule functionality"""
    
    def test_module_creation(self):
        """Test module instantiation"""
        module = PoseLibraryModule()
        assert module._name == "pose_library"
        assert module._version == "1.0.0"
    
    def test_create_library(self):
        """Test library creation via module"""
        module = PoseLibraryModule()
        result = module.create_library(
            library_name="New Library",
            description="Test description"
        )
        
        assert result["success"]
        assert "library_id" in result
    
    def test_add_pose(self, sample_pose_definition):
        """Test adding pose to library"""
        module = PoseLibraryModule()
        module.create_library("Test Library")
        
        result = module.add_pose(sample_pose_definition.to_dict())
        
        assert result["success"]
        assert result["pose_id"] == "Test_Pose"
    
    def test_load_library_from_dict(self, sample_pose_library):
        """Test loading library from dict"""
        module = PoseLibraryModule()
        result = module.load_pose_library(sample_pose_library.to_dict())
        
        assert result["success"]
        assert result["pose_count"] == 1


class TestQuaternionSlerp:
    """Test quaternion interpolation"""
    
    def test_slerp_endpoints(self):
        """Test slerp at endpoints"""
        q1 = (1.0, 0.0, 0.0, 0.0)
        q2 = (0.707, 0.707, 0.0, 0.0)
        
        # t=0 should give q1
        result = quaternion_slerp(q1, q2, 0.0)
        assert abs(result[0] - q1[0]) < 0.001
        
        # t=1 should give q2
        result = quaternion_slerp(q1, q2, 1.0)
        assert abs(result[0] - q2[0]) < 0.001
    
    def test_slerp_midpoint(self):
        """Test slerp at midpoint"""
        q1 = (1.0, 0.0, 0.0, 0.0)
        q2 = (0.0, 1.0, 0.0, 0.0)
        
        result = quaternion_slerp(q1, q2, 0.5)
        
        # Should be normalized
        magnitude = math.sqrt(sum(x*x for x in result))
        assert abs(magnitude - 1.0) < 0.001


class TestBlendPoses:
    """Test pose blending"""
    
    def test_blend_at_zero(self, sample_pose_definition):
        """Test blend at factor 0 returns first pose"""
        pose_b = PoseDefinition(
            pose_id="Pose_B",
            pose_name="Pose B",
            category=PoseCategory.STATIC,
            semantic_type=SemanticType.IDLE,
            bone_transforms=[
                BoneTransform(
                    bone_name="Hips",
                    rotation=(0.0, 1.0, 0.0, 0.0),
                    rotation_mode=RotationMode.QUATERNION
                )
            ],
            version="1.0.0"
        )
        
        blended = blend_poses(sample_pose_definition, pose_b, 0.0)
        assert blended.pose_id == sample_pose_definition.pose_id


# ═══════════════════════════════════════════════════════════════════════════
# GROUND TRUTH EMITTER TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestBoneGroundTruth:
    """Test BoneGroundTruth data structure"""
    
    def test_creation(self, sample_bone_ground_truth):
        """Test bone ground truth creation"""
        assert sample_bone_ground_truth.bone_name == "Hips"
        assert sample_bone_ground_truth.bone_index == 0
        assert sample_bone_ground_truth.parent_bone is None
    
    def test_serialization(self, sample_bone_ground_truth):
        """Test bone ground truth serialization"""
        data = sample_bone_ground_truth.to_dict()
        restored = BoneGroundTruth.from_dict(data)
        
        assert restored.bone_name == sample_bone_ground_truth.bone_name
        assert restored.visibility.is_visible == sample_bone_ground_truth.visibility.is_visible


class TestCameraGroundTruth:
    """Test CameraGroundTruth data structure"""
    
    def test_creation(self, sample_camera_ground_truth):
        """Test camera ground truth creation"""
        assert sample_camera_ground_truth.camera_id == "cam_test_001"
        assert sample_camera_ground_truth.projection_type == ProjectionType.PERSPECTIVE
    
    def test_serialization(self, sample_camera_ground_truth):
        """Test camera ground truth serialization"""
        data = sample_camera_ground_truth.to_dict()
        restored = CameraGroundTruth.from_dict(data)
        
        assert restored.camera_id == sample_camera_ground_truth.camera_id
        assert restored.near_clip == sample_camera_ground_truth.near_clip


class TestGroundTruthFrame:
    """Test GroundTruthFrame data structure"""
    
    def test_creation(self, sample_bone_ground_truth, sample_camera_ground_truth):
        """Test frame creation"""
        actor = ActorGroundTruth(
            actor_id="actor_001",
            actor_name="TestActor",
            skeleton_id="test_skeleton",
            armature_world_matrix=[
                [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]
            ],
            bones=[sample_bone_ground_truth],
            bone_count=1
        )
        
        frame = GroundTruthFrame(
            frame_index=0,
            frame_number=1,
            timestamp_seconds=0.0,
            framerate=30.0,
            sequence_id="test_seq",
            actors=[actor],
            cameras=[sample_camera_ground_truth],
            active_camera_id="cam_test_001",
            render_metadata=RenderMetadata(
                resolution_x=1280,
                resolution_y=720,
                render_engine="CYCLES"
            ),
            determinism=DeterminismMetadata(
                blender_version="4.0.0",
                frame_hash="",
                capture_timestamp_utc=datetime.now(timezone.utc).isoformat()
            )
        )
        
        assert frame.frame_index == 0
        assert len(frame.actors) == 1
        assert len(frame.cameras) == 1
    
    def test_hash_determinism(self, sample_bone_ground_truth, sample_camera_ground_truth):
        """Test frame hash is deterministic"""
        actor = ActorGroundTruth(
            actor_id="actor_001",
            actor_name="TestActor",
            skeleton_id="test_skeleton",
            armature_world_matrix=[
                [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]
            ],
            bones=[sample_bone_ground_truth],
            bone_count=1
        )
        
        frame = GroundTruthFrame(
            frame_index=0,
            frame_number=1,
            timestamp_seconds=0.0,
            framerate=30.0,
            sequence_id="test_seq",
            actors=[actor],
            cameras=[sample_camera_ground_truth],
            active_camera_id="cam_test_001",
            render_metadata=RenderMetadata(
                resolution_x=1280,
                resolution_y=720,
                render_engine="CYCLES"
            ),
            determinism=DeterminismMetadata(
                blender_version="4.0.0",
                frame_hash="",
                capture_timestamp_utc=datetime.now(timezone.utc).isoformat()
            )
        )
        
        hash1 = frame.compute_hash()
        hash2 = frame.compute_hash()
        
        assert hash1 == hash2
        assert len(hash1) == 64


class TestGroundTruthEmitter:
    """Test GroundTruthEmitter module"""
    
    def test_module_creation(self):
        """Test emitter instantiation"""
        emitter = GroundTruthEmitter()
        assert emitter._name == "ground_truth_emitter"
    
    def test_configure(self):
        """Test emitter configuration"""
        emitter = GroundTruthEmitter()
        result = emitter.configure(
            sampling_mode="every_frame",
            export_format="json"
        )
        
        assert result["success"]
        assert result["sampling_mode"] == "every_frame"
    
    def test_start_sequence(self):
        """Test sequence initialization"""
        emitter = GroundTruthEmitter()
        result = emitter.start_sequence("test_sequence")
        
        assert result["success"]
        assert "sequence_id" in result
    
    def test_emit_frame(self, sample_bone_ground_truth, sample_camera_ground_truth):
        """Test frame emission"""
        emitter = GroundTruthEmitter()
        emitter.start_sequence("test")
        
        actor = ActorGroundTruth(
            actor_id="actor_001",
            actor_name="TestActor",
            skeleton_id="test_skeleton",
            armature_world_matrix=[
                [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]
            ],
            bones=[sample_bone_ground_truth],
            bone_count=1
        )
        
        frame = emitter.emit_frame(
            frame_index=0,
            frame_number=1,
            timestamp_seconds=0.0,
            framerate=30.0,
            actors=[actor],
            cameras=[sample_camera_ground_truth],
            active_camera_id="cam_test_001",
            render_metadata=RenderMetadata(
                resolution_x=1280,
                resolution_y=720,
                render_engine="CYCLES"
            ),
            blender_version="4.0.0"
        )
        
        assert frame.frame_index == 0
        assert frame.determinism.frame_hash != ""
    
    def test_hash_chain(self, sample_bone_ground_truth, sample_camera_ground_truth):
        """Test frame hash chain verification"""
        emitter = GroundTruthEmitter()
        emitter.start_sequence("chain_test")
        
        actor = ActorGroundTruth(
            actor_id="actor_001",
            actor_name="TestActor",
            skeleton_id="test_skeleton",
            armature_world_matrix=[
                [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]
            ],
            bones=[sample_bone_ground_truth],
            bone_count=1
        )
        
        render_meta = RenderMetadata(
            resolution_x=1280,
            resolution_y=720,
            render_engine="CYCLES"
        )
        
        # Emit multiple frames
        frame1 = emitter.emit_frame(
            frame_index=0, frame_number=1, timestamp_seconds=0.0, framerate=30.0,
            actors=[actor], cameras=[sample_camera_ground_truth],
            active_camera_id="cam_test_001", render_metadata=render_meta
        )
        
        frame2 = emitter.emit_frame(
            frame_index=1, frame_number=2, timestamp_seconds=0.033, framerate=30.0,
            actors=[actor], cameras=[sample_camera_ground_truth],
            active_camera_id="cam_test_001", render_metadata=render_meta
        )
        
        # Verify chain
        assert frame1.determinism.parent_frame_hash is None
        assert frame2.determinism.parent_frame_hash == frame1.determinism.frame_hash
    
    def test_validate_determinism(self, sample_bone_ground_truth, sample_camera_ground_truth):
        """Test determinism validation"""
        emitter = GroundTruthEmitter()
        emitter.start_sequence("validate_test")
        
        actor = ActorGroundTruth(
            actor_id="actor_001",
            actor_name="TestActor",
            skeleton_id="test_skeleton",
            armature_world_matrix=[
                [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]
            ],
            bones=[sample_bone_ground_truth],
            bone_count=1
        )
        
        frame = emitter.emit_frame(
            frame_index=0, frame_number=1, timestamp_seconds=0.0, framerate=30.0,
            actors=[actor], cameras=[sample_camera_ground_truth],
            active_camera_id="cam_test_001",
            render_metadata=RenderMetadata(
                resolution_x=1280, resolution_y=720, render_engine="CYCLES"
            )
        )
        
        # Should validate successfully
        result = emitter.validate_determinism(frame, frame.determinism.frame_hash)
        assert result["is_valid"]
        
        # Should fail with wrong hash
        result = emitter.validate_determinism(frame, "wrong_hash")
        assert not result["is_valid"]


class TestBoundingBoxes:
    """Test bounding box data structures"""
    
    def test_bounding_box_2d(self):
        """Test 2D bounding box properties"""
        bbox = BoundingBox2D(x_min=100, y_min=200, x_max=300, y_max=400)
        
        assert bbox.width == 200
        assert bbox.height == 200
        assert bbox.area == 40000
        assert bbox.center == (200, 300)
    
    def test_bounding_box_3d(self):
        """Test 3D bounding box properties"""
        bbox = BoundingBox3D(
            min_corner=Vector3(0, 0, 0),
            max_corner=Vector3(1, 2, 3)
        )
        
        assert bbox.dimensions.x == 1
        assert bbox.dimensions.y == 2
        assert bbox.dimensions.z == 3
        assert bbox.volume == 6
        assert len(bbox.get_corners()) == 8


# ═══════════════════════════════════════════════════════════════════════════
# INTEGRATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestIntegration:
    """Integration tests for pose library + ground truth"""
    
    def test_pose_library_to_ground_truth_flow(self, sample_pose_library):
        """Test full flow from pose library to ground truth"""
        # 1. Load pose library
        pose_module = PoseLibraryModule()
        result = pose_module.load_pose_library(sample_pose_library.to_dict())
        assert result["success"]
        
        # 2. Get a pose
        pose = pose_module.get_pose("Test_Pose")
        assert pose is not None
        
        # 3. Create ground truth referencing the pose
        emitter = GroundTruthEmitter()
        emitter.start_sequence("integration_test")
        
        # Create actor with pose reference
        actor = ActorGroundTruth(
            actor_id="actor_001",
            actor_name="TestActor",
            skeleton_id="test_skeleton",
            armature_world_matrix=[
                [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]
            ],
            bones=[
                BoneGroundTruth(
                    bone_name="Hips",
                    bone_index=0,
                    parent_bone=None,
                    local_matrix=[[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]],
                    world_matrix=[[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]],
                    world_location=[0, 0, 0.95],
                    visibility=VisibilityFlags(
                        is_visible=True, is_occluded=False,
                        is_clipped=False, in_frustum=True
                    )
                )
            ],
            bone_count=1,
            pose_id="Test_Pose",  # Reference to pose library
            pose_confidence=0.95
        )
        
        # Create camera
        camera = CameraGroundTruth(
            camera_id="cam_001",
            camera_name="Camera",
            projection_type=ProjectionType.PERSPECTIVE,
            intrinsics=CameraIntrinsics(focal_length_mm=50.0),
            extrinsics=CameraExtrinsics(
                view_matrix=[[1,0,0,0],[0,1,0,0],[0,0,1,-5],[0,0,0,1]],
                world_matrix=[[1,0,0,0],[0,1,0,0],[0,0,1,5],[0,0,0,1]],
                location=[0, 0, 5],
                rotation_quaternion=[1, 0, 0, 0]
            ),
            projection_matrix=[[1,0,0,0],[0,1,0,0],[0,0,-1,-0.2],[0,0,-1,0]],
            near_clip=0.1,
            far_clip=1000.0
        )
        
        frame = emitter.emit_frame(
            frame_index=0,
            frame_number=1,
            timestamp_seconds=0.0,
            framerate=30.0,
            actors=[actor],
            cameras=[camera],
            active_camera_id="cam_001",
            render_metadata=RenderMetadata(
                resolution_x=1280,
                resolution_y=720,
                render_engine="CYCLES"
            ),
            pose_library_ref=sample_pose_library.library_id,
            pose_library_hash=sample_pose_library.library_hash
        )
        
        # Verify integration
        assert frame.pose_library_ref == sample_pose_library.library_id
        assert frame.actors[0].pose_id == "Test_Pose"
        assert frame.determinism.frame_hash != ""


# ═══════════════════════════════════════════════════════════════════════════
# RUN TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
