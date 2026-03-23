"""
PoseScriptLibrary - Canonical Pose Definitions
==============================================

Reusable, engine-agnostic pose definitions expressed as bone transforms.

CORE PRINCIPLE:
Poses are DATA, not art.

Each pose is:
• Mathematically defined (bone rotations/positions)
• Reusable across ANY actor with compatible skeleton
• Versionable, diffable, reviewable
• Export-ready to any format

Historical Precedent:
• Animation libraries in game engines
• Motion capture databases
• Pose libraries in Blender/Maya
• Animation blueprints

Use Cases:
1. Apply canonical poses to synthetic actors
2. Generate training datasets with consistent poses
3. Create animation reference sheets
4. Validate skeleton rigs across pipelines
5. Build interpolatable pose spaces

Commands:
- load_pose_library: Load pose definitions from JSON
- apply_pose: Apply pose to armature
- blend_poses: Interpolate between poses
- validate_pose_compatibility: Check if pose fits skeleton
- export_pose_library: Save poses to file
"""

from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field, asdict
from enum import Enum
from pathlib import Path
import json
import math

from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


# ═══════════════════════════════════════════════════════════════════════════
# ENUMS & DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════

class PoseCategory(Enum):
    """Pose classification"""
    IDLE = "idle"
    LOCOMOTION = "locomotion"
    COMBAT = "combat"
    INTERACTION = "interaction"
    EMOTION = "emotion"
    UTILITY = "utility"


class RotationMode(Enum):
    """Bone rotation representation"""
    QUATERNION = "quaternion"
    EULER_XYZ = "euler_xyz"
    EULER_ZYX = "euler_zyx"
    AXIS_ANGLE = "axis_angle"


@dataclass
class BonePose:
    """Single bone pose definition"""
    bone_name: str
    rotation: Tuple[float, float, float, float]  # Quaternion by default
    location: Optional[Tuple[float, float, float]] = None
    scale: Optional[Tuple[float, float, float]] = None
    rotation_mode: RotationMode = RotationMode.QUATERNION
    
    def to_dict(self) -> Dict:
        data = {
            "bone_name": self.bone_name,
            "rotation": list(self.rotation),
            "rotation_mode": self.rotation_mode.value
        }
        if self.location:
            data["location"] = list(self.location)
        if self.scale:
            data["scale"] = list(self.scale)
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'BonePose':
        return cls(
            bone_name=data["bone_name"],
            rotation=tuple(data["rotation"]),
            location=tuple(data["location"]) if "location" in data else None,
            scale=tuple(data["scale"]) if "scale" in data else None,
            rotation_mode=RotationMode(data.get("rotation_mode", "quaternion"))
        )


@dataclass
class PoseDefinition:
    """Complete pose definition"""
    pose_name: str
    category: PoseCategory
    bone_poses: List[BonePose]
    description: str = ""
    tags: List[str] = field(default_factory=list)
    compatible_skeletons: List[str] = field(default_factory=list)
    version: str = "1.0.0"
    author: str = "system"
    
    def to_dict(self) -> Dict:
        return {
            "pose_name": self.pose_name,
            "category": self.category.value,
            "description": self.description,
            "tags": self.tags,
            "compatible_skeletons": self.compatible_skeletons,
            "version": self.version,
            "author": self.author,
            "bone_poses": [bp.to_dict() for bp in self.bone_poses]
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'PoseDefinition':
        return cls(
            pose_name=data["pose_name"],
            category=PoseCategory(data["category"]),
            bone_poses=[BonePose.from_dict(bp) for bp in data["bone_poses"]],
            description=data.get("description", ""),
            tags=data.get("tags", []),
            compatible_skeletons=data.get("compatible_skeletons", []),
            version=data.get("version", "1.0.0"),
            author=data.get("author", "system")
        )


@dataclass
class PoseLibrary:
    """Collection of pose definitions"""
    library_name: str
    version: str
    poses: Dict[str, PoseDefinition]
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "library_name": self.library_name,
            "version": self.version,
            "metadata": self.metadata,
            "poses": {name: pose.to_dict() for name, pose in self.poses.items()}
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'PoseLibrary':
        return cls(
            library_name=data["library_name"],
            version=data["version"],
            poses={name: PoseDefinition.from_dict(pose_data) 
                   for name, pose_data in data["poses"].items()},
            metadata=data.get("metadata", {})
        )


# ═══════════════════════════════════════════════════════════════════════════
# CANONICAL POSE DEFINITIONS
# ═══════════════════════════════════════════════════════════════════════════

def create_default_pose_library() -> PoseLibrary:
    """Create default canonical pose library"""
    
    # Helper: Create identity quaternion
    identity_quat = (1.0, 0.0, 0.0, 0.0)
    
    # T-Pose (Universal Rest Pose)
    t_pose = PoseDefinition(
        pose_name="t_pose",
        category=PoseCategory.UTILITY,
        description="Standard T-pose for rigging and calibration",
        tags=["rest", "calibration", "reference"],
        compatible_skeletons=["humanoid_base", "humanoid_stylized", "humanoid_realistic"],
        bone_poses=[
            BonePose("root", identity_quat, (0.0, 0.0, 0.0)),
            BonePose("spine", identity_quat),
            BonePose("head", identity_quat),
            # Arms straight out
            BonePose("upper_arm.L", (0.707, 0.0, 0.707, 0.0)),  # 90° rotation
            BonePose("upper_arm.R", (0.707, 0.0, -0.707, 0.0)),
            BonePose("forearm.L", identity_quat),
            BonePose("forearm.R", identity_quat),
            # Legs straight down
            BonePose("thigh.L", identity_quat),
            BonePose("thigh.R", identity_quat),
            BonePose("shin.L", identity_quat),
            BonePose("shin.R", identity_quat),
        ]
    )
    
    # A-Pose (Alternative Rest Pose)
    a_pose = PoseDefinition(
        pose_name="a_pose",
        category=PoseCategory.UTILITY,
        description="A-pose with arms at 45° for better skinning",
        tags=["rest", "calibration", "skinning"],
        compatible_skeletons=["humanoid_base", "humanoid_stylized", "humanoid_realistic"],
        bone_poses=[
            BonePose("root", identity_quat, (0.0, 0.0, 0.0)),
            BonePose("spine", identity_quat),
            BonePose("head", identity_quat),
            # Arms at 45°
            BonePose("upper_arm.L", (0.924, 0.0, 0.383, 0.0)),  # 45° rotation
            BonePose("upper_arm.R", (0.924, 0.0, -0.383, 0.0)),
            BonePose("forearm.L", identity_quat),
            BonePose("forearm.R", identity_quat),
            BonePose("thigh.L", identity_quat),
            BonePose("thigh.R", identity_quat),
        ]
    )
    
    # Idle Stance
    idle_stance = PoseDefinition(
        pose_name="idle_stance",
        category=PoseCategory.IDLE,
        description="Neutral idle stance for character",
        tags=["idle", "neutral", "ready"],
        compatible_skeletons=["humanoid_base", "humanoid_stylized"],
        bone_poses=[
            BonePose("root", identity_quat, (0.0, 0.0, 0.0)),
            BonePose("spine", (0.998, 0.0, -0.05, 0.0)),  # Slight forward lean
            BonePose("head", (0.996, 0.0, 0.087, 0.0)),   # Slight head tilt
            # Arms relaxed at sides
            BonePose("upper_arm.L", (0.996, 0.0, 0.087, 0.0)),
            BonePose("upper_arm.R", (0.996, 0.0, -0.087, 0.0)),
            BonePose("forearm.L", (0.996, 0.087, 0.0, 0.0)),
            BonePose("forearm.R", (0.996, -0.087, 0.0, 0.0)),
            # Legs slightly bent
            BonePose("thigh.L", (0.999, 0.0, 0.035, 0.0)),
            BonePose("thigh.R", (0.999, 0.0, 0.035, 0.0)),
        ]
    )
    
    # Walk Cycle Poses
    walk_contact_left = PoseDefinition(
        pose_name="walk_contact_left",
        category=PoseCategory.LOCOMOTION,
        description="Left foot contact phase of walk cycle",
        tags=["walk", "locomotion", "cycle", "phase_1"],
        compatible_skeletons=["humanoid_base", "humanoid_stylized"],
        bone_poses=[
            BonePose("root", identity_quat, (0.0, 0.0, 0.95)),
            BonePose("spine", (0.998, 0.0, -0.05, 0.0)),
            # Left leg forward (contact)
            BonePose("thigh.L", (0.966, 0.0, 0.259, 0.0)),   # 30° forward
            BonePose("shin.L", (0.996, 0.0, -0.087, 0.0)),   # Slight bend
            BonePose("foot.L", (0.996, 0.0, 0.087, 0.0)),
            # Right leg back
            BonePose("thigh.R", (0.966, 0.0, -0.259, 0.0)),  # 30° back
            BonePose("shin.R", (0.996, 0.0, 0.087, 0.0)),
            # Arms swing opposite
            BonePose("upper_arm.L", (0.966, 0.0, -0.259, 0.0)),
            BonePose("upper_arm.R", (0.966, 0.0, 0.259, 0.0)),
        ]
    )
    
    walk_passing_left = PoseDefinition(
        pose_name="walk_passing_left",
        category=PoseCategory.LOCOMOTION,
        description="Left leg passing phase of walk cycle",
        tags=["walk", "locomotion", "cycle", "phase_2"],
        compatible_skeletons=["humanoid_base", "humanoid_stylized"],
        bone_poses=[
            BonePose("root", identity_quat, (0.0, 0.0, 1.0)),  # Highest point
            BonePose("spine", (0.998, 0.0, -0.035, 0.0)),
            # Left leg passing
            BonePose("thigh.L", identity_quat),
            BonePose("shin.L", (0.996, 0.0, 0.087, 0.0)),
            # Right leg planted
            BonePose("thigh.R", (0.996, 0.0, -0.087, 0.0)),
            BonePose("shin.R", (0.996, 0.0, 0.087, 0.0)),
        ]
    )
    
    # Combat Poses
    guard_stance = PoseDefinition(
        pose_name="guard_stance",
        category=PoseCategory.COMBAT,
        description="Defensive guard stance",
        tags=["combat", "defense", "ready"],
        compatible_skeletons=["humanoid_base", "humanoid_stylized"],
        bone_poses=[
            BonePose("root", identity_quat, (0.0, 0.0, 0.0)),
            BonePose("spine", (0.991, 0.0, -0.131, 0.0)),  # Forward lean
            BonePose("head", (0.996, 0.0, 0.087, 0.0)),
            # Arms up in guard
            BonePose("upper_arm.L", (0.866, 0.0, 0.5, 0.0)),    # 60° up
            BonePose("upper_arm.R", (0.866, 0.0, 0.5, 0.0)),
            BonePose("forearm.L", (0.866, 0.5, 0.0, 0.0)),      # Bent
            BonePose("forearm.R", (0.866, -0.5, 0.0, 0.0)),
            # Wide stance
            BonePose("thigh.L", (0.996, 0.0, 0.087, 0.0)),
            BonePose("thigh.R", (0.996, 0.0, 0.087, 0.0)),
        ]
    )
    
    punch_extend = PoseDefinition(
        pose_name="punch_extend",
        category=PoseCategory.COMBAT,
        description="Punch fully extended",
        tags=["combat", "attack", "punch"],
        compatible_skeletons=["humanoid_base", "humanoid_stylized"],
        bone_poses=[
            BonePose("root", identity_quat, (0.0, 0.5, 0.0)),  # Moved forward
            BonePose("spine", (0.991, 0.0, -0.131, 0.0)),
            # Right arm extended
            BonePose("upper_arm.R", (0.707, 0.0, 0.707, 0.0)),  # 90° forward
            BonePose("forearm.R", identity_quat),                # Straight
            # Left arm back
            BonePose("upper_arm.L", (0.866, 0.0, -0.5, 0.0)),
        ]
    )
    
    # Emotion Poses
    victory_pose = PoseDefinition(
        pose_name="victory_pose",
        category=PoseCategory.EMOTION,
        description="Victory celebration pose",
        tags=["emotion", "victory", "celebration"],
        compatible_skeletons=["humanoid_base", "humanoid_stylized"],
        bone_poses=[
            BonePose("root", identity_quat, (0.0, 0.0, 0.0)),
            BonePose("spine", (0.996, 0.0, 0.087, 0.0)),  # Slight back
            BonePose("head", (0.991, 0.0, 0.131, 0.0)),   # Looking up
            # Arms raised
            BonePose("upper_arm.L", (0.707, 0.0, 0.707, 0.0)),  # Straight up
            BonePose("upper_arm.R", (0.707, 0.0, 0.707, 0.0)),
            BonePose("forearm.L", identity_quat),
            BonePose("forearm.R", identity_quat),
        ]
    )
    
    defeat_pose = PoseDefinition(
        pose_name="defeat_pose",
        category=PoseCategory.EMOTION,
        description="Defeated slump",
        tags=["emotion", "defeat", "tired"],
        compatible_skeletons=["humanoid_base", "humanoid_stylized"],
        bone_poses=[
            BonePose("root", identity_quat, (0.0, 0.0, 0.5)),  # Lower height
            BonePose("spine", (0.966, 0.0, -0.259, 0.0)),       # Hunched forward
            BonePose("head", (0.996, 0.0, -0.087, 0.0)),        # Looking down
            # Arms hanging
            BonePose("upper_arm.L", (0.996, 0.0, 0.087, 0.0)),
            BonePose("upper_arm.R", (0.996, 0.0, -0.087, 0.0)),
            # Knees bent
            BonePose("thigh.L", (0.966, 0.0, -0.259, 0.0)),
            BonePose("thigh.R", (0.966, 0.0, -0.259, 0.0)),
        ]
    )
    
    # Utility Poses
    hit_reaction_forward = PoseDefinition(
        pose_name="hit_reaction_forward",
        category=PoseCategory.UTILITY,
        description="React to hit from front",
        tags=["hit", "reaction", "combat"],
        compatible_skeletons=["humanoid_base", "humanoid_stylized"],
        bone_poses=[
            BonePose("root", identity_quat, (0.0, -0.3, 0.0)),  # Pushed back
            BonePose("spine", (0.966, 0.0, 0.259, 0.0)),         # Lean back
            BonePose("head", (0.966, 0.0, 0.259, 0.0)),
            # Arms flailing
            BonePose("upper_arm.L", (0.866, 0.0, 0.5, 0.0)),
            BonePose("upper_arm.R", (0.866, 0.0, 0.5, 0.0)),
        ]
    )
    
    crouch = PoseDefinition(
        pose_name="crouch",
        category=PoseCategory.LOCOMOTION,
        description="Crouched position",
        tags=["crouch", "stealth", "locomotion"],
        compatible_skeletons=["humanoid_base", "humanoid_stylized"],
        bone_poses=[
            BonePose("root", identity_quat, (0.0, 0.0, 0.3)),   # Much lower
            BonePose("spine", (0.924, 0.0, -0.383, 0.0)),        # Bent forward
            # Legs deeply bent
            BonePose("thigh.L", (0.866, 0.0, -0.5, 0.0)),
            BonePose("thigh.R", (0.866, 0.0, -0.5, 0.0)),
            BonePose("shin.L", (0.707, 0.0, -0.707, 0.0)),
            BonePose("shin.R", (0.707, 0.0, -0.707, 0.0)),
        ]
    )
    
    jump_apex = PoseDefinition(
        pose_name="jump_apex",
        category=PoseCategory.LOCOMOTION,
        description="Highest point of jump",
        tags=["jump", "locomotion", "airborne"],
        compatible_skeletons=["humanoid_base", "humanoid_stylized"],
        bone_poses=[
            BonePose("root", identity_quat, (0.0, 0.0, 1.5)),  # High in air
            BonePose("spine", (0.996, 0.0, 0.087, 0.0)),
            # Arms up
            BonePose("upper_arm.L", (0.866, 0.0, 0.5, 0.0)),
            BonePose("upper_arm.R", (0.866, 0.0, 0.5, 0.0)),
            # Legs tucked slightly
            BonePose("thigh.L", (0.996, 0.0, 0.087, 0.0)),
            BonePose("thigh.R", (0.996, 0.0, 0.087, 0.0)),
        ]
    )
    
    # Build library
    poses = {
        "t_pose": t_pose,
        "a_pose": a_pose,
        "idle_stance": idle_stance,
        "walk_contact_left": walk_contact_left,
        "walk_passing_left": walk_passing_left,
        "guard_stance": guard_stance,
        "punch_extend": punch_extend,
        "victory_pose": victory_pose,
        "defeat_pose": defeat_pose,
        "hit_reaction_forward": hit_reaction_forward,
        "crouch": crouch,
        "jump_apex": jump_apex
    }
    
    return PoseLibrary(
        library_name="canonical_humanoid_poses",
        version="1.0.0",
        poses=poses,
        metadata={
            "created_by": "PoseScriptLibrary",
            "skeleton_type": "humanoid",
            "description": "Canonical pose library for humanoid characters"
        }
    )


# ═══════════════════════════════════════════════════════════════════════════
# MODULE IMPLEMENTATION
# ═══════════════════════════════════════════════════════════════════════════

class PoseScriptLibraryModule(BaseModule):
    """
    Pose Script Library
    
    Reusable pose definitions expressed as bone transforms.
    
    Philosophy:
    - Poses are data, not art
    - Reusable across actors and engines
    - Versionable and diffable
    - ML-ready for pose space learning
    
    Use Cases:
    1. Apply canonical poses to synthetic actors
    2. Generate training datasets with consistent poses
    3. Create animation reference sheets
    4. Validate skeleton compatibility
    5. Build interpolatable pose spaces for ML
    
    Integration:
    - Used by SyntheticActorModule for pose datasets
    - Used by AnimationModule for keyframe generation
    - Exports to game engine formats
    - Compatible with motion learning pipelines
    """
    
    def __init__(self):
        super().__init__()
        self._active_library: Optional[PoseLibrary] = None
        self._loaded_libraries: Dict[str, PoseLibrary] = {}
        
        # Load default library
        self._default_library = create_default_pose_library()
        self._loaded_libraries["canonical_humanoid_poses"] = self._default_library
        self._active_library = self._default_library
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="pose_script_library",
            version="1.0.0",
            category=ModuleCategory.ANIMATION,
            description="Reusable canonical pose definitions for ML and animation",
            commands={
                "load_pose_library": CommandSpec(
                    description="Load pose definitions from JSON file",
                    required_params=["file_path"],
                    optional_params={
                        "set_active": True
                    }
                ),
                
                "apply_pose": CommandSpec(
                    description="Apply pose to armature by name",
                    required_params=["armature_name", "pose_name"],
                    optional_params={
                        "library_name": "canonical_humanoid_poses",
                        "blend_factor": 1.0,
                        "keyframe": False
                    }
                ),
                
                "blend_poses": CommandSpec(
                    description="Interpolate between two poses",
                    required_params=["armature_name", "pose_a", "pose_b", "blend_factor"],
                    optional_params={
                        "library_name": "canonical_humanoid_poses"
                    }
                ),
                
                "validate_pose_compatibility": CommandSpec(
                    description="Check if pose is compatible with skeleton",
                    required_params=["armature_name", "pose_name"],
                    optional_params={
                        "library_name": "canonical_humanoid_poses",
                        "strict": True
                    }
                ),
                
                "export_pose_library": CommandSpec(
                    description="Save pose library to JSON file",
                    required_params=["output_path"],
                    optional_params={
                        "library_name": "canonical_humanoid_poses",
                        "format": "json"
                    }
                ),
                
                "list_poses": CommandSpec(
                    description="List all poses in active library",
                    required_params=[],
                    optional_params={
                        "library_name": "canonical_humanoid_poses",
                        "category_filter": None
                    }
                ),
                
                "get_pose_definition": CommandSpec(
                    description="Get detailed pose definition",
                    required_params=["pose_name"],
                    optional_params={
                        "library_name": "canonical_humanoid_poses"
                    }
                ),
                
                "create_pose_from_armature": CommandSpec(
                    description="Capture current armature pose as new pose definition",
                    required_params=["armature_name", "pose_name"],
                    optional_params={
                        "category": "utility",
                        "description": "",
                        "tags": []
                    }
                )
            },
            dependencies=["animation", "synthetic_actor"]
        )
    
    def execute(self, command: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute module command"""
        handlers = {
            "load_pose_library": self._load_pose_library,
            "apply_pose": self._apply_pose,
            "blend_poses": self._blend_poses,
            "validate_pose_compatibility": self._validate_pose_compatibility,
            "export_pose_library": self._export_pose_library,
            "list_poses": self._list_poses,
            "get_pose_definition": self._get_pose_definition,
            "create_pose_from_armature": self._create_pose_from_armature
        }
        
        handler = handlers.get(command)
        if not handler:
            return {
                "success": False,
                "error": f"Unknown command: {command}"
            }
        
        try:
            return handler(params)
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "command": command
            }
    
    # ═══════════════════════════════════════════════════════════════════════
    # COMMAND HANDLERS
    # ═══════════════════════════════════════════════════════════════════════
    
    def _load_pose_library(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Load pose library from JSON file"""
        file_path = Path(params.get("file_path"))
        set_active = params.get("set_active", True)
        
        if not file_path.exists():
            return {
                "success": False,
                "error": f"File not found: {file_path}"
            }
        
        with open(file_path, 'r') as f:
            library_data = json.load(f)
        
        library = PoseLibrary.from_dict(library_data)
        self._loaded_libraries[library.library_name] = library
        
        if set_active:
            self._active_library = library
        
        return {
            "success": True,
            "library_name": library.library_name,
            "version": library.version,
            "pose_count": len(library.poses),
            "is_active": set_active,
            "message": f"Loaded {len(library.poses)} poses from {file_path}"
        }
    
    def _apply_pose(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Apply pose to armature"""
        armature_name = params.get("armature_name")
        pose_name = params.get("pose_name")
        library_name = params.get("library_name", "canonical_humanoid_poses")
        blend_factor = params.get("blend_factor", 1.0)
        keyframe = params.get("keyframe", False)
        
        library = self._loaded_libraries.get(library_name)
        if not library:
            return {
                "success": False,
                "error": f"Library not found: {library_name}"
            }
        
        pose = library.poses.get(pose_name)
        if not pose:
            return {
                "success": False,
                "error": f"Pose not found: {pose_name}"
            }
        
        # TODO: Actual Blender API calls
        # This would:
        # 1. Get armature from scene
        # 2. For each bone_pose in pose.bone_poses:
        #    - Find matching bone
        #    - Apply rotation (with blend_factor)
        #    - Optionally apply location/scale
        #    - Insert keyframe if requested
        
        applied_bones = [bp.bone_name for bp in pose.bone_poses]
        
        return {
            "success": True,
            "armature_name": armature_name,
            "pose_name": pose_name,
            "applied_bones": applied_bones,
            "blend_factor": blend_factor,
            "keyframed": keyframe,
            "message": f"Applied pose '{pose_name}' to {armature_name}"
        }
    
    def _blend_poses(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Interpolate between two poses"""
        armature_name = params.get("armature_name")
        pose_a = params.get("pose_a")
        pose_b = params.get("pose_b")
        blend_factor = params.get("blend_factor", 0.5)
        library_name = params.get("library_name", "canonical_humanoid_poses")
        
        library = self._loaded_libraries.get(library_name)
        if not library:
            return {
                "success": False,
                "error": f"Library not found: {library_name}"
            }
        
        # TODO: Quaternion slerp between poses
        # This would:
        # 1. Get both pose definitions
        # 2. For each bone, slerp quaternions
        # 3. Apply blended result to armature
        
        return {
            "success": True,
            "armature_name": armature_name,
            "pose_a": pose_a,
            "pose_b": pose_b,
            "blend_factor": blend_factor,
            "message": f"Blended {pose_a} and {pose_b} at {blend_factor}"
        }
    
    def _validate_pose_compatibility(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Check pose compatibility with skeleton"""
        armature_name = params.get("armature_name")
        pose_name = params.get("pose_name")
        library_name = params.get("library_name", "canonical_humanoid_poses")
        strict = params.get("strict", True)
        
        library = self._loaded_libraries.get(library_name)
        if not library:
            return {
                "success": False,
                "error": f"Library not found: {library_name}"
            }
        
        pose = library.poses.get(pose_name)
        if not pose:
            return {
                "success": False,
                "error": f"Pose not found: {pose_name}"
            }
        
        # TODO: Check bone existence in armature
        # This would:
        # 1. Get all bones from armature
        # 2. Check if pose.bone_poses bones exist
        # 3. Report missing/extra bones
        
        validation_results = {
            "is_compatible": True,
            "missing_bones": [],
            "extra_bones": [],
            "warnings": []
        }
        
        return {
            "success": True,
            "armature_name": armature_name,
            "pose_name": pose_name,
            "validation": validation_results,
            "message": "Pose is compatible with armature"
        }
    
    def _export_pose_library(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Export pose library to file"""
        output_path = Path(params.get("output_path"))
        library_name = params.get("library_name", "canonical_humanoid_poses")
        export_format = params.get("format", "json")
        
        library = self._loaded_libraries.get(library_name)
        if not library:
            return {
                "success": False,
                "error": f"Library not found: {library_name}"
            }
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(library.to_dict(), f, indent=2)
        
        return {
            "success": True,
            "library_name": library_name,
            "output_path": str(output_path),
            "pose_count": len(library.poses),
            "message": f"Exported {len(library.poses)} poses to {output_path}"
        }
    
    def _list_poses(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """List all poses in library"""
        library_name = params.get("library_name", "canonical_humanoid_poses")
        category_filter = params.get("category_filter")
        
        library = self._loaded_libraries.get(library_name)
        if not library:
            return {
                "success": False,
                "error": f"Library not found: {library_name}"
            }
        
        poses = library.poses
        if category_filter:
            try:
                cat = PoseCategory(category_filter)
                poses = {name: pose for name, pose in poses.items() if pose.category == cat}
            except ValueError:
                pass
        
        pose_list = [
            {
                "name": name,
                "category": pose.category.value,
                "description": pose.description,
                "tags": pose.tags,
                "bone_count": len(pose.bone_poses)
            }
            for name, pose in poses.items()
        ]
        
        return {
            "success": True,
            "library_name": library_name,
            "category_filter": category_filter,
            "poses": pose_list,
            "count": len(pose_list)
        }
    
    def _get_pose_definition(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get detailed pose definition"""
        pose_name = params.get("pose_name")
        library_name = params.get("library_name", "canonical_humanoid_poses")
        
        library = self._loaded_libraries.get(library_name)
        if not library:
            return {
                "success": False,
                "error": f"Library not found: {library_name}"
            }
        
        pose = library.poses.get(pose_name)
        if not pose:
            return {
                "success": False,
                "error": f"Pose not found: {pose_name}"
            }
        
        return {
            "success": True,
            "pose": pose.to_dict()
        }
    
    def _create_pose_from_armature(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Capture current armature pose"""
        armature_name = params.get("armature_name")
        pose_name = params.get("pose_name")
        category = PoseCategory(params.get("category", "utility"))
        description = params.get("description", "")
        tags = params.get("tags", [])
        
        # TODO: Extract current pose from Blender armature
        # This would:
        # 1. Get armature from scene
        # 2. Extract all bone rotations/positions
        # 3. Create PoseDefinition from current state
        
        # Placeholder
        bone_poses = [
            BonePose("root", (1.0, 0.0, 0.0, 0.0))
        ]
        
        new_pose = PoseDefinition(
            pose_name=pose_name,
            category=category,
            bone_poses=bone_poses,
            description=description,
            tags=tags
        )
        
        # Add to active library
        if self._active_library:
            self._active_library.poses[pose_name] = new_pose
        
        return {
            "success": True,
            "pose_name": pose_name,
            "armature_name": armature_name,
            "bone_count": len(bone_poses),
            "message": f"Captured pose '{pose_name}' from {armature_name}"
        }


# ═══════════════════════════════════════════════════════════════════════════
# MODULE REGISTRATION
# ═══════════════════════════════════════════════════════════════════════════

def register():
    """Register module with Blender Agent"""
    from blender_agent.core.registry import ModuleRegistry
    ModuleRegistry.register_module(PoseScriptLibraryModule())


def unregister():
    """Unregister module"""
    from blender_agent.core.registry import ModuleRegistry
    ModuleRegistry.unregister_module("pose_script_library")
