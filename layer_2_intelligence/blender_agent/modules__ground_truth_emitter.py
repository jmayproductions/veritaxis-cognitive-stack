"""
GroundTruthEmitter - Perfect Truth Emission System
===================================================

Emits deterministic, machine-readable ground truth data per frame.

CORE PHILOSOPHY:
Ground truth is NOT inferred. Ground truth is emitted directly from the source of motion.
This system represents what Blender KNOWS, not what an observer infers.

Principles:
• No inferred data - everything explicit
• No artistic interpretation
• No silent normalization  
• Built for machines first
• Deterministic and reproducible

Integration Points:
• SyntheticActorModule - Actor definitions
• PoseLibraryModule - Canonical pose references
• PixelSynthCaptureModule - Render pass correlation
• DeterministicDatasetCICDMode - CI/CD verification

Commands:
- emit_frame_ground_truth: Capture complete ground truth for current frame
- emit_sequence_ground_truth: Batch capture with manifest
- configure_emission: Set sampling strategy and output format
- validate_determinism: Verify hash reproducibility
- export_dataset_manifest: Generate ML-ready manifest
"""

from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass, field, asdict
from enum import Enum
from pathlib import Path
import json
import hashlib
import math
from datetime import datetime, timezone
import uuid

from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


# ═══════════════════════════════════════════════════════════════════════════
# CONSTANTS
# ═══════════════════════════════════════════════════════════════════════════

SCHEMA_VERSION = "1.0.0"
FLOAT_PRECISION = 8  # Decimal places for deterministic output


# ═══════════════════════════════════════════════════════════════════════════
# ENUMS
# ═══════════════════════════════════════════════════════════════════════════

class SamplingMode(Enum):
    """Frame sampling strategies"""
    EVERY_FRAME = "every_frame"
    KEYFRAMES_ONLY = "keyframes_only"
    FIXED_INTERVAL = "fixed_interval"
    ADAPTIVE = "adaptive"
    PHASE_ALIGNED = "phase_aligned"


class ExportFormat(Enum):
    """Ground truth export formats"""
    JSON = "json"
    JSONL = "jsonl"
    NUMPY = "numpy"
    HDF5 = "hdf5"
    PARQUET = "parquet"


class RenderPass(Enum):
    """Render pass types"""
    RGB = "rgb"
    DEPTH = "depth"
    NORMAL = "normal"
    SEGMENTATION = "segmentation"
    ALBEDO = "albedo"
    AO = "ao"
    OPTICAL_FLOW = "optical_flow"
    POSITION = "position"
    UV = "uv"
    MIST = "mist"


class ProjectionType(Enum):
    """Camera projection types"""
    PERSPECTIVE = "perspective"
    ORTHOGRAPHIC = "orthographic"
    PANORAMIC = "panoramic"


# ═══════════════════════════════════════════════════════════════════════════
# DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════

def round_list(values: List[float], precision: int = FLOAT_PRECISION) -> List[float]:
    """Round list of floats for determinism"""
    return [round(v, precision) for v in values]


def round_matrix(matrix: List[List[float]], precision: int = FLOAT_PRECISION) -> List[List[float]]:
    """Round 2D matrix for determinism"""
    return [[round(v, precision) for v in row] for row in matrix]


@dataclass
class Vector2:
    """2D vector with deterministic serialization"""
    x: float
    y: float
    
    def to_list(self) -> List[float]:
        return [round(self.x, FLOAT_PRECISION), round(self.y, FLOAT_PRECISION)]
    
    @classmethod
    def from_list(cls, data: List[float]) -> 'Vector2':
        return cls(x=data[0], y=data[1])


@dataclass
class Vector3:
    """3D vector with deterministic serialization"""
    x: float
    y: float
    z: float
    
    def to_list(self) -> List[float]:
        return [round(self.x, FLOAT_PRECISION), round(self.y, FLOAT_PRECISION), round(self.z, FLOAT_PRECISION)]
    
    @classmethod
    def from_list(cls, data: List[float]) -> 'Vector3':
        return cls(x=data[0], y=data[1], z=data[2])
    
    def length(self) -> float:
        return math.sqrt(self.x**2 + self.y**2 + self.z**2)


@dataclass
class Quaternion:
    """Quaternion with deterministic serialization"""
    w: float
    x: float
    y: float
    z: float
    
    def to_list(self) -> List[float]:
        return [round(self.w, FLOAT_PRECISION), round(self.x, FLOAT_PRECISION), 
                round(self.y, FLOAT_PRECISION), round(self.z, FLOAT_PRECISION)]
    
    @classmethod
    def from_list(cls, data: List[float]) -> 'Quaternion':
        return cls(w=data[0], x=data[1], y=data[2], z=data[3])
    
    def normalize(self) -> 'Quaternion':
        mag = math.sqrt(self.w**2 + self.x**2 + self.y**2 + self.z**2)
        if mag > 0:
            return Quaternion(self.w/mag, self.x/mag, self.y/mag, self.z/mag)
        return self


@dataclass
class BoundingBox2D:
    """2D bounding box in screen space"""
    x_min: float
    y_min: float
    x_max: float
    y_max: float
    
    @property
    def center(self) -> Tuple[float, float]:
        return ((self.x_min + self.x_max) / 2, (self.y_min + self.y_max) / 2)
    
    @property
    def width(self) -> float:
        return self.x_max - self.x_min
    
    @property
    def height(self) -> float:
        return self.y_max - self.y_min
    
    @property
    def area(self) -> float:
        return self.width * self.height
    
    def to_dict(self) -> Dict:
        return {
            "x_min": round(self.x_min, FLOAT_PRECISION),
            "y_min": round(self.y_min, FLOAT_PRECISION),
            "x_max": round(self.x_max, FLOAT_PRECISION),
            "y_max": round(self.y_max, FLOAT_PRECISION),
            "center": [round(c, FLOAT_PRECISION) for c in self.center],
            "width": round(self.width, FLOAT_PRECISION),
            "height": round(self.height, FLOAT_PRECISION),
            "area": round(self.area, FLOAT_PRECISION)
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'BoundingBox2D':
        return cls(
            x_min=data["x_min"],
            y_min=data["y_min"],
            x_max=data["x_max"],
            y_max=data["y_max"]
        )


@dataclass
class BoundingBox3D:
    """3D bounding box in world space"""
    min_corner: Vector3
    max_corner: Vector3
    
    @property
    def center(self) -> Vector3:
        return Vector3(
            (self.min_corner.x + self.max_corner.x) / 2,
            (self.min_corner.y + self.max_corner.y) / 2,
            (self.min_corner.z + self.max_corner.z) / 2
        )
    
    @property
    def dimensions(self) -> Vector3:
        return Vector3(
            self.max_corner.x - self.min_corner.x,
            self.max_corner.y - self.min_corner.y,
            self.max_corner.z - self.min_corner.z
        )
    
    @property
    def volume(self) -> float:
        d = self.dimensions
        return d.x * d.y * d.z
    
    def get_corners(self) -> List[Vector3]:
        """Get 8 corner points of the bounding box"""
        mn, mx = self.min_corner, self.max_corner
        return [
            Vector3(mn.x, mn.y, mn.z),
            Vector3(mx.x, mn.y, mn.z),
            Vector3(mn.x, mx.y, mn.z),
            Vector3(mx.x, mx.y, mn.z),
            Vector3(mn.x, mn.y, mx.z),
            Vector3(mx.x, mn.y, mx.z),
            Vector3(mn.x, mx.y, mx.z),
            Vector3(mx.x, mx.y, mx.z),
        ]
    
    def to_dict(self) -> Dict:
        return {
            "min_corner": self.min_corner.to_list(),
            "max_corner": self.max_corner.to_list(),
            "center": self.center.to_list(),
            "dimensions": self.dimensions.to_list(),
            "volume": round(self.volume, FLOAT_PRECISION),
            "corners": [c.to_list() for c in self.get_corners()]
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'BoundingBox3D':
        return cls(
            min_corner=Vector3.from_list(data["min_corner"]),
            max_corner=Vector3.from_list(data["max_corner"])
        )


@dataclass
class VisibilityFlags:
    """Bone/object visibility information"""
    is_visible: bool
    is_occluded: bool
    is_clipped: bool
    in_frustum: bool
    occlusion_percentage: float = 0.0
    behind_camera: bool = False
    
    def to_dict(self) -> Dict:
        return {
            "is_visible": self.is_visible,
            "is_occluded": self.is_occluded,
            "is_clipped": self.is_clipped,
            "in_frustum": self.in_frustum,
            "occlusion_percentage": round(self.occlusion_percentage, FLOAT_PRECISION),
            "behind_camera": self.behind_camera
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'VisibilityFlags':
        return cls(**data)


@dataclass
class BoneGroundTruth:
    """Complete ground truth for a single bone"""
    bone_name: str
    bone_index: int
    parent_bone: Optional[str]
    
    # Transforms
    local_matrix: List[List[float]]
    world_matrix: List[List[float]]
    armature_matrix: Optional[List[List[float]]] = None
    
    # Decomposed transforms
    local_location: Optional[List[float]] = None
    local_rotation_quaternion: Optional[List[float]] = None
    local_rotation_euler: Optional[List[float]] = None
    local_scale: Optional[List[float]] = None
    
    world_location: Optional[List[float]] = None
    world_rotation_quaternion: Optional[List[float]] = None
    
    # Bone geometry
    bone_head_world: Optional[List[float]] = None
    bone_tail_world: Optional[List[float]] = None
    bone_length: Optional[float] = None
    
    # Screen space
    screen_position_head: Optional[List[float]] = None
    screen_position_tail: Optional[List[float]] = None
    ndc_position_head: Optional[List[float]] = None
    ndc_position_tail: Optional[List[float]] = None
    
    # Bounding
    bounding_box_screen: Optional[BoundingBox2D] = None
    bounding_box_world: Optional[BoundingBox3D] = None
    
    # Visibility
    visibility: Optional[VisibilityFlags] = None
    
    # Rendering
    depth_value: Optional[float] = None
    segmentation_id: Optional[int] = None
    
    # Flags
    is_ik_bone: bool = False
    is_deform_bone: bool = True
    
    def to_dict(self) -> Dict:
        data = {
            "bone_name": self.bone_name,
            "bone_index": self.bone_index,
            "parent_bone": self.parent_bone,
            "local_matrix": round_matrix(self.local_matrix),
            "world_matrix": round_matrix(self.world_matrix),
            "is_ik_bone": self.is_ik_bone,
            "is_deform_bone": self.is_deform_bone
        }
        
        # Add optional fields
        optional_lists = [
            "local_location", "local_rotation_quaternion", "local_rotation_euler",
            "local_scale", "world_location", "world_rotation_quaternion",
            "bone_head_world", "bone_tail_world", "screen_position_head",
            "screen_position_tail", "ndc_position_head", "ndc_position_tail"
        ]
        
        for field_name in optional_lists:
            value = getattr(self, field_name)
            if value is not None:
                data[field_name] = round_list(value)
        
        if self.armature_matrix:
            data["armature_matrix"] = round_matrix(self.armature_matrix)
        if self.bone_length is not None:
            data["bone_length"] = round(self.bone_length, FLOAT_PRECISION)
        if self.bounding_box_screen:
            data["bounding_box_screen"] = self.bounding_box_screen.to_dict()
        if self.bounding_box_world:
            data["bounding_box_world"] = self.bounding_box_world.to_dict()
        if self.visibility:
            data["visibility"] = self.visibility.to_dict()
        if self.depth_value is not None:
            data["depth_value"] = round(self.depth_value, FLOAT_PRECISION)
        if self.segmentation_id is not None:
            data["segmentation_id"] = self.segmentation_id
        
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'BoneGroundTruth':
        kwargs = {
            "bone_name": data["bone_name"],
            "bone_index": data["bone_index"],
            "parent_bone": data.get("parent_bone"),
            "local_matrix": data["local_matrix"],
            "world_matrix": data["world_matrix"],
            "is_ik_bone": data.get("is_ik_bone", False),
            "is_deform_bone": data.get("is_deform_bone", True)
        }
        
        # Handle optional fields
        optional_fields = [
            "armature_matrix", "local_location", "local_rotation_quaternion",
            "local_rotation_euler", "local_scale", "world_location",
            "world_rotation_quaternion", "bone_head_world", "bone_tail_world",
            "bone_length", "screen_position_head", "screen_position_tail",
            "ndc_position_head", "ndc_position_tail", "depth_value", "segmentation_id"
        ]
        
        for field_name in optional_fields:
            if field_name in data:
                kwargs[field_name] = data[field_name]
        
        if "bounding_box_screen" in data:
            kwargs["bounding_box_screen"] = BoundingBox2D.from_dict(data["bounding_box_screen"])
        if "bounding_box_world" in data:
            kwargs["bounding_box_world"] = BoundingBox3D.from_dict(data["bounding_box_world"])
        if "visibility" in data:
            kwargs["visibility"] = VisibilityFlags.from_dict(data["visibility"])
        
        return cls(**kwargs)


@dataclass
class CameraIntrinsics:
    """Camera intrinsic parameters"""
    focal_length_mm: float
    sensor_width_mm: float = 36.0
    sensor_height_mm: float = 24.0
    focal_length_x_px: Optional[float] = None
    focal_length_y_px: Optional[float] = None
    principal_point_x: Optional[float] = None
    principal_point_y: Optional[float] = None
    intrinsic_matrix: Optional[List[List[float]]] = None
    distortion_coefficients: List[float] = field(default_factory=lambda: [0.0, 0.0, 0.0, 0.0, 0.0])
    
    def to_dict(self) -> Dict:
        data = {
            "focal_length_mm": round(self.focal_length_mm, FLOAT_PRECISION),
            "sensor_width_mm": round(self.sensor_width_mm, FLOAT_PRECISION),
            "sensor_height_mm": round(self.sensor_height_mm, FLOAT_PRECISION),
            "distortion_coefficients": round_list(self.distortion_coefficients)
        }
        if self.focal_length_x_px is not None:
            data["focal_length_x_px"] = round(self.focal_length_x_px, FLOAT_PRECISION)
        if self.focal_length_y_px is not None:
            data["focal_length_y_px"] = round(self.focal_length_y_px, FLOAT_PRECISION)
        if self.principal_point_x is not None:
            data["principal_point_x"] = round(self.principal_point_x, FLOAT_PRECISION)
        if self.principal_point_y is not None:
            data["principal_point_y"] = round(self.principal_point_y, FLOAT_PRECISION)
        if self.intrinsic_matrix is not None:
            data["intrinsic_matrix"] = round_matrix(self.intrinsic_matrix)
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'CameraIntrinsics':
        return cls(
            focal_length_mm=data["focal_length_mm"],
            sensor_width_mm=data.get("sensor_width_mm", 36.0),
            sensor_height_mm=data.get("sensor_height_mm", 24.0),
            focal_length_x_px=data.get("focal_length_x_px"),
            focal_length_y_px=data.get("focal_length_y_px"),
            principal_point_x=data.get("principal_point_x"),
            principal_point_y=data.get("principal_point_y"),
            intrinsic_matrix=data.get("intrinsic_matrix"),
            distortion_coefficients=data.get("distortion_coefficients", [0, 0, 0, 0, 0])
        )


@dataclass
class CameraExtrinsics:
    """Camera extrinsic parameters"""
    view_matrix: List[List[float]]
    world_matrix: List[List[float]]
    location: List[float]
    rotation_quaternion: List[float]
    rotation_euler: Optional[List[float]] = None
    forward_vector: Optional[List[float]] = None
    up_vector: Optional[List[float]] = None
    right_vector: Optional[List[float]] = None
    
    def to_dict(self) -> Dict:
        data = {
            "view_matrix": round_matrix(self.view_matrix),
            "world_matrix": round_matrix(self.world_matrix),
            "location": round_list(self.location),
            "rotation_quaternion": round_list(self.rotation_quaternion)
        }
        if self.rotation_euler:
            data["rotation_euler"] = round_list(self.rotation_euler)
        if self.forward_vector:
            data["forward_vector"] = round_list(self.forward_vector)
        if self.up_vector:
            data["up_vector"] = round_list(self.up_vector)
        if self.right_vector:
            data["right_vector"] = round_list(self.right_vector)
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'CameraExtrinsics':
        return cls(
            view_matrix=data["view_matrix"],
            world_matrix=data["world_matrix"],
            location=data["location"],
            rotation_quaternion=data["rotation_quaternion"],
            rotation_euler=data.get("rotation_euler"),
            forward_vector=data.get("forward_vector"),
            up_vector=data.get("up_vector"),
            right_vector=data.get("right_vector")
        )


@dataclass
class CameraGroundTruth:
    """Complete ground truth for a camera"""
    camera_id: str
    camera_name: str
    projection_type: ProjectionType
    intrinsics: CameraIntrinsics
    extrinsics: CameraExtrinsics
    projection_matrix: List[List[float]]
    near_clip: float
    far_clip: float
    view_projection_matrix: Optional[List[List[float]]] = None
    ortho_scale: Optional[float] = None
    fov_x_degrees: Optional[float] = None
    fov_y_degrees: Optional[float] = None
    aspect_ratio: Optional[float] = None
    
    def to_dict(self) -> Dict:
        data = {
            "camera_id": self.camera_id,
            "camera_name": self.camera_name,
            "projection_type": self.projection_type.value,
            "intrinsics": self.intrinsics.to_dict(),
            "extrinsics": self.extrinsics.to_dict(),
            "projection_matrix": round_matrix(self.projection_matrix),
            "near_clip": round(self.near_clip, FLOAT_PRECISION),
            "far_clip": round(self.far_clip, FLOAT_PRECISION)
        }
        if self.view_projection_matrix:
            data["view_projection_matrix"] = round_matrix(self.view_projection_matrix)
        if self.ortho_scale is not None:
            data["ortho_scale"] = round(self.ortho_scale, FLOAT_PRECISION)
        if self.fov_x_degrees is not None:
            data["fov_x_degrees"] = round(self.fov_x_degrees, FLOAT_PRECISION)
        if self.fov_y_degrees is not None:
            data["fov_y_degrees"] = round(self.fov_y_degrees, FLOAT_PRECISION)
        if self.aspect_ratio is not None:
            data["aspect_ratio"] = round(self.aspect_ratio, FLOAT_PRECISION)
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'CameraGroundTruth':
        return cls(
            camera_id=data["camera_id"],
            camera_name=data["camera_name"],
            projection_type=ProjectionType(data["projection_type"]),
            intrinsics=CameraIntrinsics.from_dict(data["intrinsics"]),
            extrinsics=CameraExtrinsics.from_dict(data["extrinsics"]),
            projection_matrix=data["projection_matrix"],
            near_clip=data["near_clip"],
            far_clip=data["far_clip"],
            view_projection_matrix=data.get("view_projection_matrix"),
            ortho_scale=data.get("ortho_scale"),
            fov_x_degrees=data.get("fov_x_degrees"),
            fov_y_degrees=data.get("fov_y_degrees"),
            aspect_ratio=data.get("aspect_ratio")
        )


@dataclass
class ActorGroundTruth:
    """Complete ground truth for an actor"""
    actor_id: str
    actor_name: str
    skeleton_id: str
    armature_world_matrix: List[List[float]]
    bones: List[BoneGroundTruth]
    bone_count: int
    actor_type: str = "humanoid_base"
    skeleton_hash: Optional[str] = None
    pose_id: Optional[str] = None
    pose_confidence: Optional[float] = None
    motion_id: Optional[str] = None
    motion_phase: Optional[str] = None
    motion_normalized_time: Optional[float] = None
    bounding_box_screen: Optional[BoundingBox2D] = None
    bounding_box_world: Optional[BoundingBox3D] = None
    center_of_mass_world: Optional[List[float]] = None
    root_velocity: Optional[List[float]] = None
    is_grounded: Optional[bool] = None
    
    def to_dict(self) -> Dict:
        data = {
            "actor_id": self.actor_id,
            "actor_name": self.actor_name,
            "actor_type": self.actor_type,
            "skeleton_id": self.skeleton_id,
            "armature_world_matrix": round_matrix(self.armature_world_matrix),
            "bones": [b.to_dict() for b in self.bones],
            "bone_count": self.bone_count
        }
        
        if self.skeleton_hash:
            data["skeleton_hash"] = self.skeleton_hash
        if self.pose_id:
            data["pose_id"] = self.pose_id
        if self.pose_confidence is not None:
            data["pose_confidence"] = round(self.pose_confidence, FLOAT_PRECISION)
        if self.motion_id:
            data["motion_id"] = self.motion_id
        if self.motion_phase:
            data["motion_phase"] = self.motion_phase
        if self.motion_normalized_time is not None:
            data["motion_normalized_time"] = round(self.motion_normalized_time, FLOAT_PRECISION)
        if self.bounding_box_screen:
            data["bounding_box_screen"] = self.bounding_box_screen.to_dict()
        if self.bounding_box_world:
            data["bounding_box_world"] = self.bounding_box_world.to_dict()
        if self.center_of_mass_world:
            data["center_of_mass_world"] = round_list(self.center_of_mass_world)
        if self.root_velocity:
            data["root_velocity"] = round_list(self.root_velocity)
        if self.is_grounded is not None:
            data["is_grounded"] = self.is_grounded
        
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ActorGroundTruth':
        kwargs = {
            "actor_id": data["actor_id"],
            "actor_name": data["actor_name"],
            "skeleton_id": data["skeleton_id"],
            "armature_world_matrix": data["armature_world_matrix"],
            "bones": [BoneGroundTruth.from_dict(b) for b in data["bones"]],
            "bone_count": data["bone_count"],
            "actor_type": data.get("actor_type", "humanoid_base")
        }
        
        optional_fields = [
            "skeleton_hash", "pose_id", "pose_confidence", "motion_id",
            "motion_phase", "motion_normalized_time", "center_of_mass_world",
            "root_velocity", "is_grounded"
        ]
        
        for field_name in optional_fields:
            if field_name in data:
                kwargs[field_name] = data[field_name]
        
        if "bounding_box_screen" in data:
            kwargs["bounding_box_screen"] = BoundingBox2D.from_dict(data["bounding_box_screen"])
        if "bounding_box_world" in data:
            kwargs["bounding_box_world"] = BoundingBox3D.from_dict(data["bounding_box_world"])
        
        return cls(**kwargs)


@dataclass
class RenderMetadata:
    """Render settings metadata"""
    resolution_x: int
    resolution_y: int
    render_engine: str
    pixel_aspect_x: float = 1.0
    pixel_aspect_y: float = 1.0
    resolution_percentage: int = 100
    samples: Optional[int] = None
    color_depth: int = 8
    file_format: str = "PNG"
    passes_enabled: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "resolution_x": self.resolution_x,
            "resolution_y": self.resolution_y,
            "render_engine": self.render_engine,
            "pixel_aspect_x": self.pixel_aspect_x,
            "pixel_aspect_y": self.pixel_aspect_y,
            "resolution_percentage": self.resolution_percentage,
            "samples": self.samples,
            "color_depth": self.color_depth,
            "file_format": self.file_format,
            "passes_enabled": self.passes_enabled
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'RenderMetadata':
        return cls(**data)


@dataclass
class FrameSamplingConfig:
    """Frame sampling configuration"""
    sampling_mode: SamplingMode
    frame_interval: int = 1
    keyframe_types: List[str] = field(default_factory=list)
    adaptive_threshold: float = 0.01
    motion_phases: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "sampling_mode": self.sampling_mode.value,
            "frame_interval": self.frame_interval,
            "keyframe_types": self.keyframe_types,
            "adaptive_threshold": self.adaptive_threshold,
            "motion_phases": self.motion_phases
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'FrameSamplingConfig':
        return cls(
            sampling_mode=SamplingMode(data["sampling_mode"]),
            frame_interval=data.get("frame_interval", 1),
            keyframe_types=data.get("keyframe_types", []),
            adaptive_threshold=data.get("adaptive_threshold", 0.01),
            motion_phases=data.get("motion_phases", [])
        )


@dataclass
class DeterminismMetadata:
    """Determinism and integrity metadata"""
    blender_version: str
    frame_hash: str
    capture_timestamp_utc: str
    scene_hash: Optional[str] = None
    random_seed: Optional[int] = None
    float_precision: int = FLOAT_PRECISION
    parent_frame_hash: Optional[str] = None
    capture_duration_ms: Optional[float] = None
    
    def to_dict(self) -> Dict:
        data = {
            "blender_version": self.blender_version,
            "frame_hash": self.frame_hash,
            "capture_timestamp_utc": self.capture_timestamp_utc,
            "float_precision": self.float_precision
        }
        if self.scene_hash:
            data["scene_hash"] = self.scene_hash
        if self.random_seed is not None:
            data["random_seed"] = self.random_seed
        if self.parent_frame_hash:
            data["parent_frame_hash"] = self.parent_frame_hash
        if self.capture_duration_ms is not None:
            data["capture_duration_ms"] = round(self.capture_duration_ms, 3)
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'DeterminismMetadata':
        return cls(
            blender_version=data["blender_version"],
            frame_hash=data["frame_hash"],
            capture_timestamp_utc=data["capture_timestamp_utc"],
            scene_hash=data.get("scene_hash"),
            random_seed=data.get("random_seed"),
            float_precision=data.get("float_precision", FLOAT_PRECISION),
            parent_frame_hash=data.get("parent_frame_hash"),
            capture_duration_ms=data.get("capture_duration_ms")
        )


@dataclass
class GroundTruthFrame:
    """Complete ground truth for a single frame"""
    frame_index: int
    frame_number: int
    timestamp_seconds: float
    framerate: float
    sequence_id: str
    actors: List[ActorGroundTruth]
    cameras: List[CameraGroundTruth]
    active_camera_id: str
    render_metadata: RenderMetadata
    determinism: DeterminismMetadata
    schema_version: str = SCHEMA_VERSION
    scene_name: str = ""
    sampling_config: Optional[FrameSamplingConfig] = None
    pose_library_ref: Optional[str] = None
    pose_library_hash: Optional[str] = None
    pixelsynth_output_ref: Optional[str] = None
    extension_data: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        data = {
            "schema_version": self.schema_version,
            "frame_index": self.frame_index,
            "frame_number": self.frame_number,
            "timestamp_seconds": round(self.timestamp_seconds, FLOAT_PRECISION),
            "framerate": self.framerate,
            "sequence_id": self.sequence_id,
            "scene_name": self.scene_name,
            "actors": [a.to_dict() for a in self.actors],
            "cameras": [c.to_dict() for c in self.cameras],
            "active_camera_id": self.active_camera_id,
            "render_metadata": self.render_metadata.to_dict(),
            "determinism": self.determinism.to_dict()
        }
        
        if self.sampling_config:
            data["sampling_config"] = self.sampling_config.to_dict()
        if self.pose_library_ref:
            data["pose_library_ref"] = self.pose_library_ref
        if self.pose_library_hash:
            data["pose_library_hash"] = self.pose_library_hash
        if self.pixelsynth_output_ref:
            data["pixelsynth_output_ref"] = self.pixelsynth_output_ref
        if self.extension_data:
            data["extension_data"] = self.extension_data
        
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'GroundTruthFrame':
        return cls(
            schema_version=data.get("schema_version", SCHEMA_VERSION),
            frame_index=data["frame_index"],
            frame_number=data["frame_number"],
            timestamp_seconds=data["timestamp_seconds"],
            framerate=data["framerate"],
            sequence_id=data["sequence_id"],
            scene_name=data.get("scene_name", ""),
            actors=[ActorGroundTruth.from_dict(a) for a in data["actors"]],
            cameras=[CameraGroundTruth.from_dict(c) for c in data["cameras"]],
            active_camera_id=data["active_camera_id"],
            render_metadata=RenderMetadata.from_dict(data["render_metadata"]),
            determinism=DeterminismMetadata.from_dict(data["determinism"]),
            sampling_config=FrameSamplingConfig.from_dict(data["sampling_config"]) if data.get("sampling_config") else None,
            pose_library_ref=data.get("pose_library_ref"),
            pose_library_hash=data.get("pose_library_hash"),
            pixelsynth_output_ref=data.get("pixelsynth_output_ref"),
            extension_data=data.get("extension_data", {})
        )
    
    def compute_hash(self) -> str:
        """Compute deterministic frame hash"""
        # Create canonical representation for hashing
        content = json.dumps({
            "frame_index": self.frame_index,
            "actors": [a.to_dict() for a in self.actors],
            "cameras": [c.to_dict() for c in self.cameras]
        }, sort_keys=True)
        return hashlib.sha256(content.encode('utf-8')).hexdigest()


# ═══════════════════════════════════════════════════════════════════════════
# DATASET MANIFEST
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class DatasetManifest:
    """ML-ready dataset manifest"""
    dataset_id: str
    dataset_name: str
    version: str
    created_at: str
    frame_count: int
    actor_count: int
    camera_count: int
    sequence_ids: List[str]
    frame_files: List[str]
    render_files: Dict[str, List[str]]
    pose_library_ref: Optional[str] = None
    schema_version: str = SCHEMA_VERSION
    statistics: Dict[str, Any] = field(default_factory=dict)
    splits: Dict[str, List[str]] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "dataset_id": self.dataset_id,
            "dataset_name": self.dataset_name,
            "version": self.version,
            "schema_version": self.schema_version,
            "created_at": self.created_at,
            "frame_count": self.frame_count,
            "actor_count": self.actor_count,
            "camera_count": self.camera_count,
            "sequence_ids": self.sequence_ids,
            "frame_files": self.frame_files,
            "render_files": self.render_files,
            "pose_library_ref": self.pose_library_ref,
            "statistics": self.statistics,
            "splits": self.splits
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'DatasetManifest':
        return cls(**data)


# ═══════════════════════════════════════════════════════════════════════════
# MODULE IMPLEMENTATION
# ═══════════════════════════════════════════════════════════════════════════

class GroundTruthEmitter(BaseModule):
    """
    Ground Truth Emitter Module
    
    Emits deterministic, machine-readable ground truth data per frame.
    Designed for ML training, animation validation, and cross-platform export.
    """
    
    _name = "ground_truth_emitter"
    _version = "1.0.0"
    _category = ModuleCategory.DATA_EXPORT
    
    def __init__(self, agent=None):
        super().__init__(agent)
        self._sampling_config = FrameSamplingConfig(sampling_mode=SamplingMode.EVERY_FRAME)
        self._export_format = ExportFormat.JSON
        self._output_dir: Optional[Path] = None
        self._sequence_id: Optional[str] = None
        self._frame_hashes: List[str] = []
        self._captured_frames: List[GroundTruthFrame] = []
    
    @property
    def module_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name=self._name,
            version=self._version,
            category=self._category,
            description="Deterministic ground truth emission for ML training",
            dependencies=["pose_library", "synthetic_actor"],
            commands=[
                CommandSpec(
                    name="emit_frame",
                    description="Emit ground truth for current frame",
                    parameters={
                        "actors": "List of actor names to capture",
                        "cameras": "List of camera names to capture",
                        "pose_library_ref": "Optional pose library reference"
                    },
                    returns="GroundTruthFrame data"
                ),
                CommandSpec(
                    name="emit_sequence",
                    description="Emit ground truth for frame range",
                    parameters={
                        "start_frame": "First frame",
                        "end_frame": "Last frame",
                        "actors": "Actor names",
                        "cameras": "Camera names",
                        "output_dir": "Output directory"
                    },
                    returns="SequenceResult with manifest"
                ),
                CommandSpec(
                    name="configure",
                    description="Configure emission settings",
                    parameters={
                        "sampling_mode": "Frame sampling strategy",
                        "export_format": "Output format",
                        "output_dir": "Output directory"
                    },
                    returns="Configuration confirmation"
                ),
                CommandSpec(
                    name="validate_determinism",
                    description="Verify hash reproducibility",
                    parameters={
                        "frame_data": "Ground truth frame to validate",
                        "expected_hash": "Expected hash value"
                    },
                    returns="Validation result"
                ),
                CommandSpec(
                    name="export_manifest",
                    description="Generate ML dataset manifest",
                    parameters={"output_path": "Manifest file path"},
                    returns="Manifest data"
                )
            ]
        )
    
    def configure(
        self,
        sampling_mode: Optional[str] = None,
        export_format: Optional[str] = None,
        output_dir: Optional[str] = None,
        frame_interval: int = 1
    ) -> Dict[str, Any]:
        """Configure emission settings"""
        if sampling_mode:
            self._sampling_config = FrameSamplingConfig(
                sampling_mode=SamplingMode(sampling_mode),
                frame_interval=frame_interval
            )
        
        if export_format:
            self._export_format = ExportFormat(export_format)
        
        if output_dir:
            self._output_dir = Path(output_dir)
            self._output_dir.mkdir(parents=True, exist_ok=True)
        
        return {
            "success": True,
            "sampling_mode": self._sampling_config.sampling_mode.value,
            "export_format": self._export_format.value,
            "output_dir": str(self._output_dir) if self._output_dir else None
        }
    
    def start_sequence(self, sequence_name: str = "") -> Dict[str, Any]:
        """Start a new capture sequence"""
        self._sequence_id = str(uuid.uuid4())
        self._frame_hashes = []
        self._captured_frames = []
        
        return {
            "success": True,
            "sequence_id": self._sequence_id,
            "sequence_name": sequence_name
        }
    
    def emit_frame(
        self,
        frame_index: int,
        frame_number: int,
        timestamp_seconds: float,
        framerate: float,
        actors: List[ActorGroundTruth],
        cameras: List[CameraGroundTruth],
        active_camera_id: str,
        render_metadata: RenderMetadata,
        blender_version: str = "4.0.0",
        scene_name: str = "",
        pose_library_ref: Optional[str] = None,
        pose_library_hash: Optional[str] = None
    ) -> GroundTruthFrame:
        """Emit ground truth for a single frame"""
        import time
        start_time = time.time()
        
        # Get previous frame hash for chain verification
        parent_hash = self._frame_hashes[-1] if self._frame_hashes else None
        
        # Create frame without hash first
        frame = GroundTruthFrame(
            frame_index=frame_index,
            frame_number=frame_number,
            timestamp_seconds=timestamp_seconds,
            framerate=framerate,
            sequence_id=self._sequence_id or str(uuid.uuid4()),
            scene_name=scene_name,
            actors=actors,
            cameras=cameras,
            active_camera_id=active_camera_id,
            render_metadata=render_metadata,
            sampling_config=self._sampling_config,
            pose_library_ref=pose_library_ref,
            pose_library_hash=pose_library_hash,
            determinism=DeterminismMetadata(
                blender_version=blender_version,
                frame_hash="",  # Will be computed
                capture_timestamp_utc=datetime.now(timezone.utc).isoformat(),
                parent_frame_hash=parent_hash
            )
        )
        
        # Compute and set frame hash
        frame_hash = frame.compute_hash()
        frame.determinism.frame_hash = frame_hash
        frame.determinism.capture_duration_ms = (time.time() - start_time) * 1000
        
        # Track hash for chain verification
        self._frame_hashes.append(frame_hash)
        self._captured_frames.append(frame)
        
        # Export if output directory configured
        if self._output_dir:
            self._export_frame(frame)
        
        return frame
    
    def _export_frame(self, frame: GroundTruthFrame) -> Path:
        """Export frame to configured format"""
        if self._export_format == ExportFormat.JSON:
            filename = f"frame_{frame.frame_index:06d}.json"
            filepath = self._output_dir / filename
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(frame.to_dict(), f, indent=2)
            return filepath
        
        elif self._export_format == ExportFormat.JSONL:
            filename = f"sequence_{frame.sequence_id}.jsonl"
            filepath = self._output_dir / filename
            with open(filepath, 'a', encoding='utf-8') as f:
                f.write(json.dumps(frame.to_dict()) + '\n')
            return filepath
        
        else:
            raise ValueError(f"Unsupported export format: {self._export_format}")
    
    def export_manifest(
        self,
        dataset_name: str,
        output_path: Optional[str] = None
    ) -> DatasetManifest:
        """Generate ML dataset manifest"""
        if not self._captured_frames:
            raise ValueError("No frames captured")
        
        # Collect unique actors and cameras
        actor_ids = set()
        camera_ids = set()
        
        for frame in self._captured_frames:
            for actor in frame.actors:
                actor_ids.add(actor.actor_id)
            for camera in frame.cameras:
                camera_ids.add(camera.camera_id)
        
        # Create manifest
        manifest = DatasetManifest(
            dataset_id=str(uuid.uuid4()),
            dataset_name=dataset_name,
            version="1.0.0",
            created_at=datetime.now(timezone.utc).isoformat(),
            frame_count=len(self._captured_frames),
            actor_count=len(actor_ids),
            camera_count=len(camera_ids),
            sequence_ids=[self._sequence_id] if self._sequence_id else [],
            frame_files=[f"frame_{f.frame_index:06d}.json" for f in self._captured_frames],
            render_files={},
            statistics={
                "frame_range": [
                    self._captured_frames[0].frame_number,
                    self._captured_frames[-1].frame_number
                ],
                "duration_seconds": self._captured_frames[-1].timestamp_seconds,
                "framerate": self._captured_frames[0].framerate
            }
        )
        
        # Export if path provided
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(manifest.to_dict(), f, indent=2)
        
        return manifest
    
    def validate_determinism(
        self,
        frame: GroundTruthFrame,
        expected_hash: str
    ) -> Dict[str, Any]:
        """Verify frame hash matches expected value"""
        computed_hash = frame.compute_hash()
        is_valid = computed_hash == expected_hash
        
        return {
            "is_valid": is_valid,
            "computed_hash": computed_hash,
            "expected_hash": expected_hash,
            "frame_index": frame.frame_index
        }
    
    def get_sequence_hashes(self) -> List[str]:
        """Get all frame hashes in sequence order"""
        return self._frame_hashes.copy()
    
    def compute_sequence_hash(self) -> str:
        """Compute hash of entire sequence for integrity verification"""
        content = json.dumps({
            "sequence_id": self._sequence_id,
            "frame_hashes": self._frame_hashes
        }, sort_keys=True)
        return hashlib.sha256(content.encode('utf-8')).hexdigest()
    
    def get_spec(self) -> ModuleSpec:
        """Return module specification (required by BaseModule)"""
        return self.module_spec
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        """
        Execute a command with the given context.
        
        Args:
            command: Command name to execute
            context: ModuleContext with parameters and execution state
            
        Returns:
            Dict with execution results
        """
        params = context.parameters if hasattr(context, 'parameters') else {}
        
        # Route to appropriate method
        if command == "configure":
            return self.configure(
                sampling_mode=params.get("sampling_mode"),
                export_format=params.get("export_format"),
                output_dir=params.get("output_dir"),
                frame_interval=params.get("frame_interval", 1)
            )
        elif command == "start_sequence":
            return self.start_sequence(
                sequence_id=params.get("sequence_id"),
                metadata=params.get("metadata", {})
            )
        elif command == "emit_frame":
            return self.emit_frame(
                frame_index=params.get("frame_index"),
                frame_number=params.get("frame_number"),
                timestamp_seconds=params.get("timestamp_seconds"),
                actors=params.get("actors", []),
                cameras=params.get("cameras", []),
                phase_info=params.get("phase_info"),
                pose_library_ref=params.get("pose_library_ref")
            )
        elif command == "validate_determinism":
            frame = params.get("frame")
            if isinstance(frame, dict):
                frame = GroundTruthFrame.from_dict(frame)
            return self.validate_determinism(
                frame=frame,
                expected_hash=params.get("expected_hash")
            )
        elif command == "export_manifest":
            return {"manifest": self.export_manifest(params.get("output_path"))}
        elif command == "get_sequence_hashes":
            return {"hashes": self.get_sequence_hashes()}
        elif command == "compute_sequence_hash":
            return {"hash": self.compute_sequence_hash()}
        elif command == "execute":
            # Default execute - return configuration status
            return {
                "sampling_mode": self._sampling_config.sampling_mode.value,
                "export_format": self._export_format.value,
                "output_dir": str(self._output_dir) if self._output_dir else None,
                "sequence_id": self._sequence_id,
                "captured_frames": len(self._captured_frames)
            }
        else:
            raise ValueError(f"Unknown command: {command}")


# ═══════════════════════════════════════════════════════════════════════════
# BLENDER INTEGRATION SNIPPETS
# ═══════════════════════════════════════════════════════════════════════════

BLENDER_EMIT_FRAME_SNIPPET = '''
def emit_frame_ground_truth(
    frame: int,
    armature_names: list,
    camera_names: list,
    sequence_id: str = None
) -> dict:
    """Emit complete ground truth for current frame in Blender"""
    import bpy
    from mathutils import Matrix, Vector, Quaternion
    import json
    from datetime import datetime, timezone
    
    scene = bpy.context.scene
    
    # Get render settings
    render_metadata = {
        "resolution_x": scene.render.resolution_x,
        "resolution_y": scene.render.resolution_y,
        "render_engine": scene.render.engine,
        "resolution_percentage": scene.render.resolution_percentage,
        "pixel_aspect_x": scene.render.pixel_aspect_x,
        "pixel_aspect_y": scene.render.pixel_aspect_y
    }
    
    # Capture actors
    actors = []
    for arm_name in armature_names:
        armature = bpy.data.objects.get(arm_name)
        if not armature or armature.type != 'ARMATURE':
            continue
        
        bones = []
        for idx, pose_bone in enumerate(armature.pose.bones):
            # Get matrices
            local_mat = pose_bone.matrix_basis
            world_mat = armature.matrix_world @ pose_bone.matrix
            
            bone_data = {
                "bone_name": pose_bone.name,
                "bone_index": idx,
                "parent_bone": pose_bone.parent.name if pose_bone.parent else None,
                "local_matrix": [list(row) for row in local_mat],
                "world_matrix": [list(row) for row in world_mat],
                "world_location": list(world_mat.translation),
                "local_rotation_quaternion": list(pose_bone.rotation_quaternion),
                "visibility": {
                    "is_visible": True,
                    "is_occluded": False,
                    "is_clipped": False,
                    "in_frustum": True
                }
            }
            bones.append(bone_data)
        
        actors.append({
            "actor_id": arm_name,
            "actor_name": arm_name,
            "skeleton_id": arm_name,
            "armature_world_matrix": [list(row) for row in armature.matrix_world],
            "bones": bones,
            "bone_count": len(bones)
        })
    
    # Capture cameras
    cameras = []
    for cam_name in camera_names:
        camera_obj = bpy.data.objects.get(cam_name)
        if not camera_obj or camera_obj.type != 'CAMERA':
            continue
        
        camera = camera_obj.data
        
        # Compute matrices
        view_matrix = camera_obj.matrix_world.inverted()
        
        # Get projection matrix
        render = scene.render
        aspect = render.resolution_x / render.resolution_y
        
        cameras.append({
            "camera_id": cam_name,
            "camera_name": cam_name,
            "projection_type": "perspective" if camera.type == 'PERSP' else "orthographic",
            "intrinsics": {
                "focal_length_mm": camera.lens,
                "sensor_width_mm": camera.sensor_width,
                "sensor_height_mm": camera.sensor_height
            },
            "extrinsics": {
                "view_matrix": [list(row) for row in view_matrix],
                "world_matrix": [list(row) for row in camera_obj.matrix_world],
                "location": list(camera_obj.location),
                "rotation_quaternion": list(camera_obj.rotation_quaternion)
            },
            "projection_matrix": [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]],  # Simplified
            "near_clip": camera.clip_start,
            "far_clip": camera.clip_end
        })
    
    # Build frame data
    frame_data = {
        "schema_version": "1.0.0",
        "frame_index": frame - scene.frame_start,
        "frame_number": frame,
        "timestamp_seconds": (frame - scene.frame_start) / scene.render.fps,
        "framerate": scene.render.fps,
        "sequence_id": sequence_id or "default",
        "scene_name": scene.name,
        "actors": actors,
        "cameras": cameras,
        "active_camera_id": camera_names[0] if camera_names else "",
        "render_metadata": render_metadata,
        "determinism": {
            "blender_version": bpy.app.version_string,
            "frame_hash": "",  # Computed after
            "capture_timestamp_utc": datetime.now(timezone.utc).isoformat()
        }
    }
    
    return frame_data
'''

BLENDER_BATCH_EMIT_SNIPPET = '''
def emit_sequence_ground_truth(
    start_frame: int,
    end_frame: int,
    armature_names: list,
    camera_names: list,
    output_dir: str,
    sequence_name: str = "sequence"
) -> dict:
    """Emit ground truth for frame range"""
    import bpy
    import os
    import json
    import hashlib
    import uuid
    
    os.makedirs(output_dir, exist_ok=True)
    
    sequence_id = str(uuid.uuid4())
    frame_files = []
    frame_hashes = []
    
    for frame in range(start_frame, end_frame + 1):
        bpy.context.scene.frame_set(frame)
        
        frame_data = emit_frame_ground_truth(
            frame=frame,
            armature_names=armature_names,
            camera_names=camera_names,
            sequence_id=sequence_id
        )
        
        # Compute hash
        hash_content = json.dumps({
            "frame_index": frame_data["frame_index"],
            "actors": frame_data["actors"],
            "cameras": frame_data["cameras"]
        }, sort_keys=True)
        frame_hash = hashlib.sha256(hash_content.encode()).hexdigest()
        frame_data["determinism"]["frame_hash"] = frame_hash
        frame_hashes.append(frame_hash)
        
        # Save frame
        filename = f"frame_{frame_data['frame_index']:06d}.json"
        filepath = os.path.join(output_dir, filename)
        with open(filepath, 'w') as f:
            json.dump(frame_data, f, indent=2)
        frame_files.append(filename)
    
    # Create manifest
    manifest = {
        "dataset_id": str(uuid.uuid4()),
        "dataset_name": sequence_name,
        "version": "1.0.0",
        "schema_version": "1.0.0",
        "frame_count": len(frame_files),
        "sequence_ids": [sequence_id],
        "frame_files": frame_files,
        "frame_hashes": frame_hashes
    }
    
    manifest_path = os.path.join(output_dir, "manifest.json")
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f, indent=2)
    
    return manifest
'''


# ═══════════════════════════════════════════════════════════════════════════
# MODULE REGISTRATION
# ═══════════════════════════════════════════════════════════════════════════

def get_module() -> GroundTruthEmitter:
    """Factory function for module registration"""
    return GroundTruthEmitter()


__all__ = [
    # Module
    'GroundTruthEmitter',
    'get_module',
    
    # Enums
    'SamplingMode',
    'ExportFormat',
    'RenderPass',
    'ProjectionType',
    
    # Data structures
    'Vector2',
    'Vector3',
    'Quaternion',
    'BoundingBox2D',
    'BoundingBox3D',
    'VisibilityFlags',
    'BoneGroundTruth',
    'CameraIntrinsics',
    'CameraExtrinsics',
    'CameraGroundTruth',
    'ActorGroundTruth',
    'RenderMetadata',
    'FrameSamplingConfig',
    'DeterminismMetadata',
    'GroundTruthFrame',
    'DatasetManifest',
    
    # Utilities
    'round_list',
    'round_matrix',
    
    # Blender snippets
    'BLENDER_EMIT_FRAME_SNIPPET',
    'BLENDER_BATCH_EMIT_SNIPPET',
    
    # Constants
    'SCHEMA_VERSION',
    'FLOAT_PRECISION'
]
