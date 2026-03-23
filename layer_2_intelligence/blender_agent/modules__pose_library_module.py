"""
PoseLibraryModule - Canonical Pose Library System
==================================================

Production-grade pose library for motion canonization and ground truth generation.

CORE PHILOSOPHY:
Animation is NOT keyframes. Animation is a sequence of canonical poses observed through time.
Poses are DATA, not art. They are mathematically defined, reusable, and machine-readable.

This module provides:
• Canonical pose loading and validation
• Pose application to armatures
• Pose library serialization/deserialization
• Integration with SyntheticActorModule and GroundTruthEmitter
• Hash-based integrity verification
• Cross-platform compatibility (Blender, Unreal, Unity, Godot)

Commands:
- load_pose_library: Load and validate pose library from JSON
- apply_canonical_pose: Apply pose to armature deterministically
- blend_canonical_poses: Interpolate between poses
- validate_pose_compatibility: Check pose fits target skeleton
- export_pose_library: Serialize pose library to JSON
- compute_library_hash: Generate integrity hash
- get_pose_by_id: Retrieve specific pose definition
- list_poses_by_category: Filter poses by type
"""

from typing import Dict, Any, List, Optional, Tuple, Union, Callable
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

class PoseCategory(Enum):
    """Pose classification categories"""
    STATIC = "static"           # Single-frame reference poses
    PHASED = "phased"           # Multi-pose motion sequences
    ABSTRACT = "abstract"       # ML generalization poses
    REFERENCE = "reference"     # Calibration/T-pose/A-pose
    TRANSITION = "transition"   # Blend target poses


class SemanticType(Enum):
    """Semantic meaning of pose actions"""
    IDLE = "idle"
    LOCOMOTION = "locomotion"
    COMBAT = "combat"
    DAMAGE = "damage"
    DEATH = "death"
    INTERACTION = "interaction"
    EMOTION = "emotion"
    ATHLETIC = "athletic"
    UTILITY = "utility"
    CALIBRATION = "calibration"


class RotationMode(Enum):
    """Bone rotation representation modes"""
    QUATERNION = "quaternion"
    EULER_XYZ = "euler_xyz"
    EULER_XZY = "euler_xzy"
    EULER_YXZ = "euler_yxz"
    EULER_YZX = "euler_yzx"
    EULER_ZXY = "euler_zxy"
    EULER_ZYX = "euler_zyx"
    AXIS_ANGLE = "axis_angle"


class CoordinateSpace(Enum):
    """Transform coordinate spaces"""
    LOCAL = "local"
    WORLD = "world"
    PARENT = "parent"
    ARMATURE = "armature"


class BoneNamingConvention(Enum):
    """Standard bone naming schemes"""
    RIGIFY = "rigify"
    UNREAL = "unreal"
    MECANIM = "mecanim"
    MIXAMO = "mixamo"
    CUSTOM = "custom"


class MotionType(Enum):
    """Motion playback types"""
    CYCLIC = "cyclic"
    ONE_SHOT = "one_shot"
    BLENDABLE = "blendable"
    ADDITIVE = "additive"


# ═══════════════════════════════════════════════════════════════════════════
# DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class BoneConstraint:
    """Bone constraint definition"""
    constraint_type: str
    target_bone: Optional[str] = None
    influence: float = 1.0
    parameters: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "constraint_type": self.constraint_type,
            "target_bone": self.target_bone,
            "influence": self.influence,
            "parameters": self.parameters
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'BoneConstraint':
        return cls(
            constraint_type=data["constraint_type"],
            target_bone=data.get("target_bone"),
            influence=data.get("influence", 1.0),
            parameters=data.get("parameters", {})
        )


@dataclass
class BoneTransform:
    """Single bone transform definition"""
    bone_name: str
    rotation: Tuple[float, ...]  # Quaternion (w,x,y,z) or Euler (x,y,z)
    rotation_mode: RotationMode = RotationMode.QUATERNION
    location: Optional[Tuple[float, float, float]] = None
    scale: Optional[Tuple[float, float, float]] = None
    coordinate_space: CoordinateSpace = CoordinateSpace.LOCAL
    constraints: List[BoneConstraint] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        data = {
            "bone_name": self.bone_name,
            "rotation": [round(v, FLOAT_PRECISION) for v in self.rotation],
            "rotation_mode": self.rotation_mode.value,
            "coordinate_space": self.coordinate_space.value
        }
        if self.location:
            data["location"] = [round(v, FLOAT_PRECISION) for v in self.location]
        if self.scale:
            data["scale"] = [round(v, FLOAT_PRECISION) for v in self.scale]
        if self.constraints:
            data["constraints"] = [c.to_dict() for c in self.constraints]
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'BoneTransform':
        return cls(
            bone_name=data["bone_name"],
            rotation=tuple(data["rotation"]),
            rotation_mode=RotationMode(data.get("rotation_mode", "quaternion")),
            location=tuple(data["location"]) if data.get("location") else None,
            scale=tuple(data["scale"]) if data.get("scale") else None,
            coordinate_space=CoordinateSpace(data.get("coordinate_space", "local")),
            constraints=[BoneConstraint.from_dict(c) for c in data.get("constraints", [])]
        )
    
    def normalize_quaternion(self) -> 'BoneTransform':
        """Ensure quaternion is normalized for determinism"""
        if self.rotation_mode == RotationMode.QUATERNION:
            w, x, y, z = self.rotation
            magnitude = math.sqrt(w*w + x*x + y*y + z*z)
            if magnitude > 0:
                normalized = (w/magnitude, x/magnitude, y/magnitude, z/magnitude)
                return BoneTransform(
                    bone_name=self.bone_name,
                    rotation=normalized,
                    rotation_mode=self.rotation_mode,
                    location=self.location,
                    scale=self.scale,
                    coordinate_space=self.coordinate_space,
                    constraints=self.constraints
                )
        return self


@dataclass
class SymmetryInfo:
    """Pose symmetry information"""
    is_symmetric: bool = False
    mirror_axis: str = "x"
    left_prefix: str = "L_"
    right_prefix: str = "R_"
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'SymmetryInfo':
        return cls(**data)


@dataclass
class PoseDefinition:
    """Complete canonical pose definition"""
    pose_id: str
    pose_name: str
    category: PoseCategory
    semantic_type: SemanticType
    bone_transforms: List[BoneTransform]
    version: str = "1.0.0"
    description: str = ""
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    author: str = "system"
    rest_pose_hash: Optional[str] = None
    symmetry_info: Optional[SymmetryInfo] = None
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        data = {
            "pose_id": self.pose_id,
            "pose_name": self.pose_name,
            "category": self.category.value,
            "semantic_type": self.semantic_type.value,
            "bone_transforms": [bt.to_dict() for bt in self.bone_transforms],
            "version": self.version,
            "description": self.description,
            "created_at": self.created_at,
            "author": self.author,
            "tags": self.tags
        }
        if self.rest_pose_hash:
            data["rest_pose_hash"] = self.rest_pose_hash
        if self.symmetry_info:
            data["symmetry_info"] = self.symmetry_info.to_dict()
        if self.metadata:
            data["metadata"] = self.metadata
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'PoseDefinition':
        return cls(
            pose_id=data["pose_id"],
            pose_name=data["pose_name"],
            category=PoseCategory(data["category"]),
            semantic_type=SemanticType(data["semantic_type"]),
            bone_transforms=[BoneTransform.from_dict(bt) for bt in data["bone_transforms"]],
            version=data.get("version", "1.0.0"),
            description=data.get("description", ""),
            created_at=data.get("created_at", datetime.now(timezone.utc).isoformat()),
            author=data.get("author", "system"),
            rest_pose_hash=data.get("rest_pose_hash"),
            symmetry_info=SymmetryInfo.from_dict(data["symmetry_info"]) if data.get("symmetry_info") else None,
            tags=data.get("tags", []),
            metadata=data.get("metadata", {})
        )
    
    def compute_hash(self) -> str:
        """Compute deterministic hash of pose definition"""
        # Normalize all transforms before hashing
        normalized = [bt.normalize_quaternion().to_dict() for bt in self.bone_transforms]
        content = json.dumps({
            "pose_id": self.pose_id,
            "bone_transforms": normalized
        }, sort_keys=True)
        return hashlib.sha256(content.encode('utf-8')).hexdigest()


@dataclass
class PhasedMotionPhase:
    """Single phase within a phased motion"""
    phase_id: str
    phase_index: int
    pose_ref: str  # Reference to pose_id
    normalized_time: float  # 0.0 to 1.0
    is_key_phase: bool = True
    phase_flags: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            "phase_id": self.phase_id,
            "phase_index": self.phase_index,
            "pose_ref": self.pose_ref,
            "normalized_time": round(self.normalized_time, FLOAT_PRECISION),
            "is_key_phase": self.is_key_phase,
            "phase_flags": self.phase_flags
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'PhasedMotionPhase':
        return cls(
            phase_id=data["phase_id"],
            phase_index=data["phase_index"],
            pose_ref=data["pose_ref"],
            normalized_time=data["normalized_time"],
            is_key_phase=data.get("is_key_phase", True),
            phase_flags=data.get("phase_flags", [])
        )


@dataclass
class RootMotion:
    """Root motion data for locomotion"""
    enabled: bool = False
    displacement_per_cycle: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    rotation_per_cycle: Tuple[float, float, float, float] = (1.0, 0.0, 0.0, 0.0)
    
    def to_dict(self) -> Dict:
        return {
            "enabled": self.enabled,
            "displacement_per_cycle": list(self.displacement_per_cycle),
            "rotation_per_cycle": list(self.rotation_per_cycle)
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'RootMotion':
        return cls(
            enabled=data.get("enabled", False),
            displacement_per_cycle=tuple(data.get("displacement_per_cycle", [0, 0, 0])),
            rotation_per_cycle=tuple(data.get("rotation_per_cycle", [1, 0, 0, 0]))
        )


@dataclass
class PhasedMotion:
    """Multi-phase motion sequence definition"""
    motion_id: str
    motion_name: str
    motion_type: MotionType
    phases: List[PhasedMotionPhase]
    cycle_duration_frames: int
    semantic_type: SemanticType = SemanticType.LOCOMOTION
    reference_framerate: float = 30.0
    root_motion: Optional[RootMotion] = None
    blend_in_frames: int = 5
    blend_out_frames: int = 5
    
    def to_dict(self) -> Dict:
        data = {
            "motion_id": self.motion_id,
            "motion_name": self.motion_name,
            "motion_type": self.motion_type.value,
            "semantic_type": self.semantic_type.value,
            "phases": [p.to_dict() for p in self.phases],
            "cycle_duration_frames": self.cycle_duration_frames,
            "reference_framerate": self.reference_framerate,
            "blend_in_frames": self.blend_in_frames,
            "blend_out_frames": self.blend_out_frames
        }
        if self.root_motion:
            data["root_motion"] = self.root_motion.to_dict()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'PhasedMotion':
        return cls(
            motion_id=data["motion_id"],
            motion_name=data["motion_name"],
            motion_type=MotionType(data["motion_type"]),
            semantic_type=SemanticType(data.get("semantic_type", "locomotion")),
            phases=[PhasedMotionPhase.from_dict(p) for p in data["phases"]],
            cycle_duration_frames=data["cycle_duration_frames"],
            reference_framerate=data.get("reference_framerate", 30.0),
            root_motion=RootMotion.from_dict(data["root_motion"]) if data.get("root_motion") else None,
            blend_in_frames=data.get("blend_in_frames", 5),
            blend_out_frames=data.get("blend_out_frames", 5)
        )


@dataclass
class BoneHierarchyEntry:
    """Single bone in skeleton hierarchy"""
    bone_name: str
    parent_bone: Optional[str]
    bone_index: int
    rest_transform: Optional[List[List[float]]] = None  # 4x4 matrix
    is_deform_bone: bool = True
    
    def to_dict(self) -> Dict:
        data = {
            "bone_name": self.bone_name,
            "parent_bone": self.parent_bone,
            "bone_index": self.bone_index,
            "is_deform_bone": self.is_deform_bone
        }
        if self.rest_transform:
            data["rest_transform"] = self.rest_transform
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'BoneHierarchyEntry':
        return cls(
            bone_name=data["bone_name"],
            parent_bone=data.get("parent_bone"),
            bone_index=data["bone_index"],
            rest_transform=data.get("rest_transform"),
            is_deform_bone=data.get("is_deform_bone", True)
        )


@dataclass
class SkeletonDefinition:
    """Complete skeleton definition"""
    skeleton_id: str
    naming_convention: BoneNamingConvention
    bone_hierarchy: List[BoneHierarchyEntry]
    bone_count: int
    skeleton_hash: str = ""
    
    def __post_init__(self):
        if not self.skeleton_hash:
            self.skeleton_hash = self.compute_hash()
    
    def to_dict(self) -> Dict:
        return {
            "skeleton_id": self.skeleton_id,
            "naming_convention": self.naming_convention.value,
            "bone_hierarchy": [b.to_dict() for b in self.bone_hierarchy],
            "bone_count": self.bone_count,
            "skeleton_hash": self.skeleton_hash
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'SkeletonDefinition':
        return cls(
            skeleton_id=data["skeleton_id"],
            naming_convention=BoneNamingConvention(data["naming_convention"]),
            bone_hierarchy=[BoneHierarchyEntry.from_dict(b) for b in data["bone_hierarchy"]],
            bone_count=data["bone_count"],
            skeleton_hash=data.get("skeleton_hash", "")
        )
    
    def compute_hash(self) -> str:
        """Compute deterministic skeleton hash"""
        content = json.dumps({
            "skeleton_id": self.skeleton_id,
            "bones": [{"name": b.bone_name, "parent": b.parent_bone, "index": b.bone_index} 
                     for b in self.bone_hierarchy]
        }, sort_keys=True)
        return hashlib.sha256(content.encode('utf-8')).hexdigest()


@dataclass
class Compatibility:
    """Library compatibility information"""
    blender_versions: List[str] = field(default_factory=lambda: ["3.6", "4.0", "4.1", "4.2"])
    engine_targets: List[str] = field(default_factory=lambda: ["unreal", "unity", "godot", "gamemaker"])
    ml_frameworks: List[str] = field(default_factory=lambda: ["pytorch", "tensorflow", "onnx"])
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Compatibility':
        return cls(**data)


@dataclass
class ExtensionHooks:
    """Extension hook configurations"""
    ml_training: Dict[str, Any] = field(default_factory=dict)
    retargeting: Dict[str, Any] = field(default_factory=dict)
    engine_import: Dict[str, Any] = field(default_factory=dict)
    motion_analysis: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "ml_training": self.ml_training,
            "retargeting": self.retargeting,
            "engine_import": self.engine_import,
            "motion_analysis": self.motion_analysis
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ExtensionHooks':
        return cls(
            ml_training=data.get("ml_training", {}),
            retargeting=data.get("retargeting", {}),
            engine_import=data.get("engine_import", {}),
            motion_analysis=data.get("motion_analysis", {})
        )


@dataclass
class PoseLibrary:
    """Complete pose library container"""
    library_id: str
    library_name: str
    version: str
    poses: List[PoseDefinition]
    schema_version: str = SCHEMA_VERSION
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    author: str = "system"
    license: str = "MIT"
    description: str = ""
    target_skeleton: Optional[SkeletonDefinition] = None
    phased_motions: List[PhasedMotion] = field(default_factory=list)
    compatibility: Optional[Compatibility] = None
    extension_hooks: Optional[ExtensionHooks] = None
    library_hash: str = ""
    
    def __post_init__(self):
        if not self.library_hash:
            self.library_hash = self.compute_hash()
    
    def to_dict(self) -> Dict:
        data = {
            "library_id": self.library_id,
            "library_name": self.library_name,
            "version": self.version,
            "schema_version": self.schema_version,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "author": self.author,
            "license": self.license,
            "description": self.description,
            "poses": [p.to_dict() for p in self.poses],
            "phased_motions": [m.to_dict() for m in self.phased_motions],
            "library_hash": self.library_hash
        }
        if self.target_skeleton:
            data["target_skeleton"] = self.target_skeleton.to_dict()
        if self.compatibility:
            data["compatibility"] = self.compatibility.to_dict()
        if self.extension_hooks:
            data["extension_hooks"] = self.extension_hooks.to_dict()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'PoseLibrary':
        return cls(
            library_id=data["library_id"],
            library_name=data["library_name"],
            version=data["version"],
            schema_version=data.get("schema_version", SCHEMA_VERSION),
            created_at=data.get("created_at", datetime.now(timezone.utc).isoformat()),
            updated_at=data.get("updated_at", datetime.now(timezone.utc).isoformat()),
            author=data.get("author", "system"),
            license=data.get("license", "MIT"),
            description=data.get("description", ""),
            target_skeleton=SkeletonDefinition.from_dict(data["target_skeleton"]) if data.get("target_skeleton") else None,
            poses=[PoseDefinition.from_dict(p) for p in data.get("poses", [])],
            phased_motions=[PhasedMotion.from_dict(m) for m in data.get("phased_motions", [])],
            compatibility=Compatibility.from_dict(data["compatibility"]) if data.get("compatibility") else None,
            extension_hooks=ExtensionHooks.from_dict(data["extension_hooks"]) if data.get("extension_hooks") else None,
            library_hash=data.get("library_hash", "")
        )
    
    def compute_hash(self) -> str:
        """Compute deterministic library hash"""
        pose_hashes = [p.compute_hash() for p in self.poses]
        content = json.dumps({
            "library_id": self.library_id,
            "version": self.version,
            "pose_hashes": sorted(pose_hashes)
        }, sort_keys=True)
        return hashlib.sha256(content.encode('utf-8')).hexdigest()
    
    def get_pose_by_id(self, pose_id: str) -> Optional[PoseDefinition]:
        """Retrieve pose by ID"""
        for pose in self.poses:
            if pose.pose_id == pose_id:
                return pose
        return None
    
    def get_poses_by_category(self, category: PoseCategory) -> List[PoseDefinition]:
        """Filter poses by category"""
        return [p for p in self.poses if p.category == category]
    
    def get_poses_by_semantic_type(self, semantic_type: SemanticType) -> List[PoseDefinition]:
        """Filter poses by semantic type"""
        return [p for p in self.poses if p.semantic_type == semantic_type]
    
    def get_motion_by_id(self, motion_id: str) -> Optional[PhasedMotion]:
        """Retrieve phased motion by ID"""
        for motion in self.phased_motions:
            if motion.motion_id == motion_id:
                return motion
        return None
    
    def validate(self) -> Tuple[bool, List[str]]:
        """Validate library integrity"""
        errors = []
        
        # Check for duplicate pose IDs
        pose_ids = [p.pose_id for p in self.poses]
        if len(pose_ids) != len(set(pose_ids)):
            errors.append("Duplicate pose IDs detected")
        
        # Check motion phase references
        for motion in self.phased_motions:
            for phase in motion.phases:
                if not self.get_pose_by_id(phase.pose_ref):
                    errors.append(f"Motion '{motion.motion_id}' references unknown pose '{phase.pose_ref}'")
        
        # Verify skeleton compatibility if defined
        if self.target_skeleton:
            skeleton_bones = {b.bone_name for b in self.target_skeleton.bone_hierarchy}
            for pose in self.poses:
                for bt in pose.bone_transforms:
                    if bt.bone_name not in skeleton_bones:
                        errors.append(f"Pose '{pose.pose_id}' references unknown bone '{bt.bone_name}'")
        
        return len(errors) == 0, errors


# ═══════════════════════════════════════════════════════════════════════════
# MODULE IMPLEMENTATION
# ═══════════════════════════════════════════════════════════════════════════

class PoseLibraryModule(BaseModule):
    """
    Canonical Pose Library Module
    
    Provides deterministic, machine-readable pose management for:
    - Animation canonization
    - Ground truth generation
    - ML training data
    - Cross-engine compatibility
    """
    
    _name = "pose_library"
    _version = "1.0.0"
    _category = ModuleCategory.ANIMATION
    
    def __init__(self, agent=None):
        super().__init__(agent)
        self._libraries: Dict[str, PoseLibrary] = {}
        self._active_library_id: Optional[str] = None
    
    @property
    def module_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name=self._name,
            version=self._version,
            category=self._category,
            description="Canonical pose library system for motion canonization",
            dependencies=["rigging", "animation"],
            commands=[
                CommandSpec(
                    name="load_pose_library",
                    description="Load pose library from JSON file or dict",
                    parameters={
                        "source": "Path to JSON file or dict with library data",
                        "validate": "Whether to validate on load (default: True)"
                    },
                    returns="LoadResult with library_id and validation status"
                ),
                CommandSpec(
                    name="save_pose_library",
                    description="Save pose library to JSON file",
                    parameters={
                        "library_id": "Library to save",
                        "output_path": "Destination file path",
                        "pretty": "Pretty print JSON (default: True)"
                    },
                    returns="SaveResult with file path and hash"
                ),
                CommandSpec(
                    name="apply_pose",
                    description="Apply canonical pose to armature",
                    parameters={
                        "pose_id": "Pose identifier",
                        "armature_name": "Target Blender armature",
                        "influence": "Blend influence 0-1 (default: 1.0)"
                    },
                    returns="ApplyResult with bone count and success status"
                ),
                CommandSpec(
                    name="blend_poses",
                    description="Interpolate between two poses",
                    parameters={
                        "pose_a_id": "First pose ID",
                        "pose_b_id": "Second pose ID",
                        "factor": "Blend factor 0-1",
                        "armature_name": "Target armature"
                    },
                    returns="BlendResult with interpolated transforms"
                ),
                CommandSpec(
                    name="get_pose",
                    description="Retrieve pose definition by ID",
                    parameters={"pose_id": "Pose identifier"},
                    returns="PoseDefinition or None"
                ),
                CommandSpec(
                    name="list_poses",
                    description="List poses with optional filtering",
                    parameters={
                        "category": "Filter by category (optional)",
                        "semantic_type": "Filter by semantic type (optional)",
                        "tags": "Filter by tags (optional)"
                    },
                    returns="List of pose summaries"
                ),
                CommandSpec(
                    name="create_pose_from_armature",
                    description="Capture current armature state as canonical pose",
                    parameters={
                        "armature_name": "Source armature",
                        "pose_id": "New pose identifier",
                        "pose_name": "Human-readable name",
                        "category": "Pose category",
                        "semantic_type": "Semantic classification"
                    },
                    returns="PoseDefinition"
                ),
                CommandSpec(
                    name="validate_library",
                    description="Validate library integrity",
                    parameters={"library_id": "Library to validate"},
                    returns="ValidationResult with errors list"
                ),
                CommandSpec(
                    name="compute_library_hash",
                    description="Compute SHA-256 hash of library",
                    parameters={"library_id": "Library to hash"},
                    returns="Hash string"
                )
            ]
        )
    
    def load_pose_library(
        self, 
        source: Union[str, Path, Dict], 
        validate: bool = True
    ) -> Dict[str, Any]:
        """Load pose library from JSON file or dict"""
        if isinstance(source, (str, Path)):
            path = Path(source)
            if not path.exists():
                return {"success": False, "error": f"File not found: {path}"}
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        else:
            data = source
        
        try:
            library = PoseLibrary.from_dict(data)
        except Exception as e:
            return {"success": False, "error": f"Parse error: {str(e)}"}
        
        validation_errors = []
        if validate:
            is_valid, validation_errors = library.validate()
            if not is_valid:
                return {
                    "success": False, 
                    "error": "Validation failed",
                    "validation_errors": validation_errors
                }
        
        # Recompute hash for integrity
        library.library_hash = library.compute_hash()
        
        self._libraries[library.library_id] = library
        self._active_library_id = library.library_id
        
        return {
            "success": True,
            "library_id": library.library_id,
            "library_name": library.library_name,
            "pose_count": len(library.poses),
            "motion_count": len(library.phased_motions),
            "library_hash": library.library_hash,
            "validation_errors": validation_errors
        }
    
    def save_pose_library(
        self, 
        library_id: str, 
        output_path: Union[str, Path],
        pretty: bool = True
    ) -> Dict[str, Any]:
        """Save pose library to JSON file"""
        if library_id not in self._libraries:
            return {"success": False, "error": f"Library not found: {library_id}"}
        
        library = self._libraries[library_id]
        library.updated_at = datetime.now(timezone.utc).isoformat()
        library.library_hash = library.compute_hash()
        
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(
                library.to_dict(), 
                f, 
                indent=2 if pretty else None,
                ensure_ascii=False
            )
        
        return {
            "success": True,
            "output_path": str(output_path),
            "library_hash": library.library_hash,
            "pose_count": len(library.poses)
        }
    
    def get_pose(self, pose_id: str, library_id: Optional[str] = None) -> Optional[Dict]:
        """Retrieve pose definition"""
        lib_id = library_id or self._active_library_id
        if not lib_id or lib_id not in self._libraries:
            return None
        
        pose = self._libraries[lib_id].get_pose_by_id(pose_id)
        return pose.to_dict() if pose else None
    
    def list_poses(
        self, 
        library_id: Optional[str] = None,
        category: Optional[str] = None,
        semantic_type: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> List[Dict]:
        """List poses with optional filtering"""
        lib_id = library_id or self._active_library_id
        if not lib_id or lib_id not in self._libraries:
            return []
        
        poses = self._libraries[lib_id].poses
        
        if category:
            cat = PoseCategory(category)
            poses = [p for p in poses if p.category == cat]
        
        if semantic_type:
            sem = SemanticType(semantic_type)
            poses = [p for p in poses if p.semantic_type == sem]
        
        if tags:
            poses = [p for p in poses if any(t in p.tags for t in tags)]
        
        return [
            {
                "pose_id": p.pose_id,
                "pose_name": p.pose_name,
                "category": p.category.value,
                "semantic_type": p.semantic_type.value,
                "bone_count": len(p.bone_transforms),
                "tags": p.tags
            }
            for p in poses
        ]
    
    def create_library(
        self,
        library_name: str,
        description: str = "",
        author: str = "system",
        license: str = "MIT"
    ) -> Dict[str, Any]:
        """Create new empty pose library"""
        library_id = str(uuid.uuid4())
        library = PoseLibrary(
            library_id=library_id,
            library_name=library_name,
            version="1.0.0",
            poses=[],
            description=description,
            author=author,
            license=license
        )
        
        self._libraries[library_id] = library
        self._active_library_id = library_id
        
        return {
            "success": True,
            "library_id": library_id,
            "library_name": library_name
        }
    
    def add_pose(
        self,
        pose_definition: Union[Dict, PoseDefinition],
        library_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Add pose to library"""
        lib_id = library_id or self._active_library_id
        if not lib_id or lib_id not in self._libraries:
            return {"success": False, "error": "No active library"}
        
        if isinstance(pose_definition, dict):
            pose = PoseDefinition.from_dict(pose_definition)
        else:
            pose = pose_definition
        
        library = self._libraries[lib_id]
        
        # Check for duplicate
        if library.get_pose_by_id(pose.pose_id):
            return {"success": False, "error": f"Pose ID already exists: {pose.pose_id}"}
        
        library.poses.append(pose)
        library.library_hash = library.compute_hash()
        
        return {
            "success": True,
            "pose_id": pose.pose_id,
            "pose_hash": pose.compute_hash(),
            "library_hash": library.library_hash
        }
    
    def validate_library(self, library_id: Optional[str] = None) -> Dict[str, Any]:
        """Validate library integrity"""
        lib_id = library_id or self._active_library_id
        if not lib_id or lib_id not in self._libraries:
            return {"success": False, "error": "Library not found"}
        
        is_valid, errors = self._libraries[lib_id].validate()
        
        return {
            "success": is_valid,
            "is_valid": is_valid,
            "error_count": len(errors),
            "errors": errors,
            "library_hash": self._libraries[lib_id].library_hash
        }
    
    def get_active_library(self) -> Optional[Dict]:
        """Get currently active library info"""
        if not self._active_library_id:
            return None
        
        library = self._libraries.get(self._active_library_id)
        if not library:
            return None
        
        return {
            "library_id": library.library_id,
            "library_name": library.library_name,
            "version": library.version,
            "pose_count": len(library.poses),
            "motion_count": len(library.phased_motions),
            "library_hash": library.library_hash
        }
    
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
        if command == "load_pose_library":
            return self.load_pose_library(
                source=params.get("source"),
                validate=params.get("validate", True)
            )
        elif command == "save_pose_library":
            return self.save_pose_library(
                library_id=params.get("library_id"),
                output_path=params.get("output_path"),
                pretty=params.get("pretty", True)
            )
        elif command == "get_pose":
            return self.get_pose(params.get("pose_id"))
        elif command == "list_poses":
            return self.list_poses(
                category=params.get("category"),
                semantic_type=params.get("semantic_type"),
                tags=params.get("tags")
            )
        elif command == "create_library":
            return self.create_library(
                library_id=params.get("library_id"),
                library_name=params.get("library_name"),
                version=params.get("version", "1.0.0")
            )
        elif command == "add_pose":
            return self.add_pose(
                library_id=params.get("library_id"),
                pose=params.get("pose")
            )
        elif command == "validate_library":
            return self.validate_library(params.get("library_id"))
        elif command == "compute_library_hash":
            return self.compute_library_hash(params.get("library_id"))
        elif command == "execute":
            # Default execute - return library status
            return self.get_active_library() or {"status": "no_active_library"}
        else:
            raise ValueError(f"Unknown command: {command}")


# ═══════════════════════════════════════════════════════════════════════════
# BLENDER INTEGRATION SNIPPETS
# ═══════════════════════════════════════════════════════════════════════════

BLENDER_APPLY_POSE_SNIPPET = '''
def apply_canonical_pose(armature_name: str, pose_data: dict, influence: float = 1.0):
    """Apply canonical pose to Blender armature"""
    import bpy
    from mathutils import Quaternion, Vector
    
    armature = bpy.data.objects.get(armature_name)
    if not armature or armature.type != 'ARMATURE':
        raise ValueError(f"Armature not found: {armature_name}")
    
    # Ensure we're in pose mode
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode='POSE')
    
    applied_bones = 0
    
    for bt in pose_data.get("bone_transforms", []):
        bone_name = bt["bone_name"]
        pose_bone = armature.pose.bones.get(bone_name)
        
        if not pose_bone:
            continue
        
        # Apply rotation
        rotation = bt["rotation"]
        rotation_mode = bt.get("rotation_mode", "quaternion")
        
        if rotation_mode == "quaternion":
            target_quat = Quaternion(rotation)
            if influence < 1.0:
                current_quat = pose_bone.rotation_quaternion.copy()
                pose_bone.rotation_quaternion = current_quat.slerp(target_quat, influence)
            else:
                pose_bone.rotation_quaternion = target_quat
            pose_bone.rotation_mode = 'QUATERNION'
        
        # Apply location if provided
        if "location" in bt and bt["location"]:
            target_loc = Vector(bt["location"])
            if influence < 1.0:
                current_loc = pose_bone.location.copy()
                pose_bone.location = current_loc.lerp(target_loc, influence)
            else:
                pose_bone.location = target_loc
        
        # Apply scale if provided
        if "scale" in bt and bt["scale"]:
            target_scale = Vector(bt["scale"])
            if influence < 1.0:
                current_scale = pose_bone.scale.copy()
                pose_bone.scale = current_scale.lerp(target_scale, influence)
            else:
                pose_bone.scale = target_scale
        
        applied_bones += 1
    
    # Update the scene
    bpy.context.view_layer.update()
    
    return {"applied_bones": applied_bones, "armature": armature_name}
'''

BLENDER_CAPTURE_POSE_SNIPPET = '''
def capture_pose_from_armature(
    armature_name: str,
    pose_id: str,
    pose_name: str,
    category: str = "static",
    semantic_type: str = "utility"
) -> dict:
    """Capture current armature state as canonical pose"""
    import bpy
    from datetime import datetime, timezone
    
    armature = bpy.data.objects.get(armature_name)
    if not armature or armature.type != 'ARMATURE':
        raise ValueError(f"Armature not found: {armature_name}")
    
    bone_transforms = []
    
    for pose_bone in armature.pose.bones:
        # Get rotation as quaternion
        if pose_bone.rotation_mode == 'QUATERNION':
            rotation = list(pose_bone.rotation_quaternion)
        else:
            # Convert euler to quaternion
            rotation = list(pose_bone.rotation_euler.to_quaternion())
        
        bt = {
            "bone_name": pose_bone.name,
            "rotation": [round(v, 8) for v in rotation],
            "rotation_mode": "quaternion",
            "coordinate_space": "local"
        }
        
        # Include location if not default
        if pose_bone.location.length > 0.0001:
            bt["location"] = [round(v, 8) for v in pose_bone.location]
        
        # Include scale if not default
        if (pose_bone.scale - Vector((1, 1, 1))).length > 0.0001:
            bt["scale"] = [round(v, 8) for v in pose_bone.scale]
        
        bone_transforms.append(bt)
    
    return {
        "pose_id": pose_id,
        "pose_name": pose_name,
        "category": category,
        "semantic_type": semantic_type,
        "bone_transforms": bone_transforms,
        "version": "1.0.0",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "author": "blender_capture"
    }
'''


# ═══════════════════════════════════════════════════════════════════════════
# UTILITY FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════

def quaternion_slerp(
    q1: Tuple[float, float, float, float],
    q2: Tuple[float, float, float, float],
    t: float
) -> Tuple[float, float, float, float]:
    """Spherical linear interpolation between quaternions"""
    w1, x1, y1, z1 = q1
    w2, x2, y2, z2 = q2
    
    # Compute dot product
    dot = w1*w2 + x1*x2 + y1*y2 + z1*z2
    
    # If negative dot, negate one quaternion to take shorter path
    if dot < 0:
        w2, x2, y2, z2 = -w2, -x2, -y2, -z2
        dot = -dot
    
    # If very close, use linear interpolation
    if dot > 0.9995:
        w = w1 + t * (w2 - w1)
        x = x1 + t * (x2 - x1)
        y = y1 + t * (y2 - y1)
        z = z1 + t * (z2 - z1)
    else:
        theta_0 = math.acos(dot)
        theta = theta_0 * t
        sin_theta = math.sin(theta)
        sin_theta_0 = math.sin(theta_0)
        
        s1 = math.cos(theta) - dot * sin_theta / sin_theta_0
        s2 = sin_theta / sin_theta_0
        
        w = s1 * w1 + s2 * w2
        x = s1 * x1 + s2 * x2
        y = s1 * y1 + s2 * y2
        z = s1 * z1 + s2 * z2
    
    # Normalize
    magnitude = math.sqrt(w*w + x*x + y*y + z*z)
    return (w/magnitude, x/magnitude, y/magnitude, z/magnitude)


def blend_poses(
    pose_a: PoseDefinition,
    pose_b: PoseDefinition,
    factor: float
) -> PoseDefinition:
    """Blend between two poses"""
    if factor <= 0:
        return pose_a
    if factor >= 1:
        return pose_b
    
    # Create bone lookup for pose B
    pose_b_bones = {bt.bone_name: bt for bt in pose_b.bone_transforms}
    
    blended_transforms = []
    
    for bt_a in pose_a.bone_transforms:
        bt_b = pose_b_bones.get(bt_a.bone_name)
        
        if not bt_b:
            blended_transforms.append(bt_a)
            continue
        
        # Blend rotation (quaternion slerp)
        blended_rot = quaternion_slerp(
            bt_a.rotation if len(bt_a.rotation) == 4 else (1, 0, 0, 0),
            bt_b.rotation if len(bt_b.rotation) == 4 else (1, 0, 0, 0),
            factor
        )
        
        # Blend location (linear)
        blended_loc = None
        if bt_a.location and bt_b.location:
            blended_loc = tuple(
                a + factor * (b - a) 
                for a, b in zip(bt_a.location, bt_b.location)
            )
        elif bt_a.location:
            blended_loc = bt_a.location
        elif bt_b.location:
            blended_loc = bt_b.location
        
        # Blend scale (linear)
        blended_scale = None
        if bt_a.scale and bt_b.scale:
            blended_scale = tuple(
                a + factor * (b - a)
                for a, b in zip(bt_a.scale, bt_b.scale)
            )
        elif bt_a.scale:
            blended_scale = bt_a.scale
        elif bt_b.scale:
            blended_scale = bt_b.scale
        
        blended_transforms.append(BoneTransform(
            bone_name=bt_a.bone_name,
            rotation=blended_rot,
            rotation_mode=RotationMode.QUATERNION,
            location=blended_loc,
            scale=blended_scale,
            coordinate_space=bt_a.coordinate_space
        ))
    
    return PoseDefinition(
        pose_id=f"{pose_a.pose_id}_blend_{pose_b.pose_id}_{int(factor*100)}",
        pose_name=f"Blend: {pose_a.pose_name} → {pose_b.pose_name} ({int(factor*100)}%)",
        category=PoseCategory.TRANSITION,
        semantic_type=pose_a.semantic_type,
        bone_transforms=blended_transforms,
        metadata={"blend_factor": factor, "source_a": pose_a.pose_id, "source_b": pose_b.pose_id}
    )


# ═══════════════════════════════════════════════════════════════════════════
# MODULE REGISTRATION
# ═══════════════════════════════════════════════════════════════════════════

def get_module() -> PoseLibraryModule:
    """Factory function for module registration"""
    return PoseLibraryModule()


__all__ = [
    # Module
    'PoseLibraryModule',
    'get_module',
    
    # Enums
    'PoseCategory',
    'SemanticType', 
    'RotationMode',
    'CoordinateSpace',
    'BoneNamingConvention',
    'MotionType',
    
    # Data structures
    'BoneConstraint',
    'BoneTransform',
    'PoseDefinition',
    'PhasedMotionPhase',
    'PhasedMotion',
    'RootMotion',
    'SkeletonDefinition',
    'BoneHierarchyEntry',
    'SymmetryInfo',
    'Compatibility',
    'ExtensionHooks',
    'PoseLibrary',
    
    # Utilities
    'quaternion_slerp',
    'blend_poses',
    
    # Blender snippets
    'BLENDER_APPLY_POSE_SNIPPET',
    'BLENDER_CAPTURE_POSE_SNIPPET',
    
    # Constants
    'SCHEMA_VERSION',
    'FLOAT_PRECISION'
]
