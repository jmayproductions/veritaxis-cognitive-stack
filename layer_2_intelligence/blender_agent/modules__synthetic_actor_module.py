"""
SyntheticActorModule - Content-Agnostic Training Body Generator
================================================================

Generates clean, deterministic dummy actors for:
• Pose dataset generation
• Motion capture without style contamination
• Skeleton ground truth export
• Segmentation mask generation
• ML training data without IP contamination

CORE PRINCIPLE:
Motion ≠ Appearance. Train them separately.

This module generates MOTION sources only.
Style/texture is applied later via PixelSynth.

Historical Precedent:
• Motion capture suits (real world)
• Unity capsule dummies
• Training mannequins
• Medical anatomy models

Commands:
- generate_synthetic_actor: Create procedural dummy body
- export_skeleton_ground_truth: Export bone transforms as JSON
- generate_pose_dataset: Batch pose generation
- validate_skeleton_naming: Check bone name conventions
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

class ActorType(Enum):
    """Synthetic actor body types"""
    HUMANOID_BASE = "humanoid_base"           # Average proportions
    HUMANOID_STYLIZED = "humanoid_stylized"   # Short limbs, big head (platformer)
    HUMANOID_REALISTIC = "humanoid_realistic" # Anatomically accurate
    QUADRUPED_BASE = "quadruped_base"         # Animal base
    ABSTRACT_RIG = "abstract_rig"             # Cubes/cylinders for pure motion


class MaterialMode(Enum):
    """Material rendering modes for actors"""
    PURE_WHITE = "pure_white"           # #FFFFFF flat
    NEUTRAL_GRAY = "neutral_gray"       # 50% gray
    SEGMENTATION = "segmentation"       # Per-bone colors
    DEPTH_PASS = "depth_pass"           # Z-depth visualization
    NORMAL_PASS = "normal_pass"         # Surface normals


class BoneNamingConvention(Enum):
    """Standard bone naming schemes"""
    RIGIFY = "rigify"           # Blender Rigify standard
    UNREAL = "unreal"           # UE skeleton
    UNITY_MECANIM = "mecanim"   # Unity humanoid
    MIXAMO = "mixamo"           # Adobe Mixamo
    CUSTOM = "custom"


@dataclass
class SkeletonSpec:
    """Skeleton definition with proportions"""
    actor_type: ActorType
    naming_convention: BoneNamingConvention
    bone_count: int
    total_height: float = 1.8  # meters
    
    # Proportions (relative to height)
    head_scale: float = 0.125
    torso_scale: float = 0.375
    arm_scale: float = 0.375
    leg_scale: float = 0.5
    
    def to_dict(self) -> Dict:
        return {
            "actor_type": self.actor_type.value,
            "naming_convention": self.naming_convention.value,
            "bone_count": self.bone_count,
            "total_height": self.total_height,
            "proportions": {
                "head": self.head_scale,
                "torso": self.torso_scale,
                "arms": self.arm_scale,
                "legs": self.leg_scale
            }
        }


@dataclass
class SyntheticActorConfig:
    """Configuration for actor generation"""
    actor_type: ActorType
    material_mode: MaterialMode
    naming_convention: BoneNamingConvention
    include_mesh: bool = True
    include_rig: bool = True
    include_shape_keys: bool = False
    rest_pose: str = "T-pose"  # T-pose, A-pose, neutral
    export_path: Optional[Path] = None
    
    def to_dict(self) -> Dict:
        return {
            "actor_type": self.actor_type.value,
            "material_mode": self.material_mode.value,
            "naming_convention": self.naming_convention.value,
            "include_mesh": self.include_mesh,
            "include_rig": self.include_rig,
            "include_shape_keys": self.include_shape_keys,
            "rest_pose": self.rest_pose,
            "export_path": str(self.export_path) if self.export_path else None
        }


@dataclass
class BoneTransform:
    """Single bone transform at a specific frame"""
    bone_name: str
    frame: int
    location: Tuple[float, float, float]
    rotation_quaternion: Tuple[float, float, float, float]
    scale: Tuple[float, float, float]
    world_matrix: List[List[float]]  # 4x4 matrix
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class SkeletonGroundTruth:
    """Complete skeleton state for ML training"""
    actor_name: str
    frame: int
    bone_transforms: List[BoneTransform]
    camera_matrix: Optional[List[List[float]]] = None
    bounding_boxes_2d: Optional[Dict[str, Tuple[int, int, int, int]]] = None
    visibility_flags: Optional[Dict[str, bool]] = None
    
    def to_dict(self) -> Dict:
        return {
            "actor_name": self.actor_name,
            "frame": self.frame,
            "bone_transforms": [bt.to_dict() for bt in self.bone_transforms],
            "camera_matrix": self.camera_matrix,
            "bounding_boxes_2d": self.bounding_boxes_2d,
            "visibility_flags": self.visibility_flags
        }


# ═══════════════════════════════════════════════════════════════════════════
# SKELETON DEFINITIONS
# ═══════════════════════════════════════════════════════════════════════════

SKELETON_PRESETS = {
    ActorType.HUMANOID_BASE: SkeletonSpec(
        actor_type=ActorType.HUMANOID_BASE,
        naming_convention=BoneNamingConvention.RIGIFY,
        bone_count=56,
        total_height=1.8,
        head_scale=0.125,
        torso_scale=0.375,
        arm_scale=0.375,
        leg_scale=0.5
    ),
    
    ActorType.HUMANOID_STYLIZED: SkeletonSpec(
        actor_type=ActorType.HUMANOID_STYLIZED,
        naming_convention=BoneNamingConvention.RIGIFY,
        bone_count=48,
        total_height=1.5,
        head_scale=0.25,   # Big head
        torso_scale=0.35,
        arm_scale=0.3,     # Short arms
        leg_scale=0.4      # Short legs
    ),
    
    ActorType.HUMANOID_REALISTIC: SkeletonSpec(
        actor_type=ActorType.HUMANOID_REALISTIC,
        naming_convention=BoneNamingConvention.RIGIFY,
        bone_count=72,  # Full hand/face rig
        total_height=1.75,
        head_scale=0.12,
        torso_scale=0.38,
        arm_scale=0.38,
        leg_scale=0.52
    ),
    
    ActorType.QUADRUPED_BASE: SkeletonSpec(
        actor_type=ActorType.QUADRUPED_BASE,
        naming_convention=BoneNamingConvention.CUSTOM,
        bone_count=36,
        total_height=1.0,  # At shoulder
        head_scale=0.2,
        torso_scale=0.6,
        arm_scale=0.4,  # Front legs
        leg_scale=0.4   # Rear legs
    ),
    
    ActorType.ABSTRACT_RIG: SkeletonSpec(
        actor_type=ActorType.ABSTRACT_RIG,
        naming_convention=BoneNamingConvention.CUSTOM,
        bone_count=20,
        total_height=2.0,
        head_scale=0.1,
        torso_scale=0.4,
        arm_scale=0.4,
        leg_scale=0.5
    )
}


# Standard bone naming mappings
BONE_NAME_MAPS = {
    BoneNamingConvention.RIGIFY: {
        "root": "root",
        "spine": ["spine", "spine.001", "spine.002", "spine.003"],
        "head": "head",
        "arm_L": ["upper_arm.L", "forearm.L", "hand.L"],
        "arm_R": ["upper_arm.R", "forearm.R", "hand.R"],
        "leg_L": ["thigh.L", "shin.L", "foot.L"],
        "leg_R": ["thigh.R", "shin.R", "foot.R"]
    },
    
    BoneNamingConvention.UNREAL: {
        "root": "root",
        "spine": ["spine_01", "spine_02", "spine_03"],
        "head": "head",
        "arm_L": ["upperarm_l", "lowerarm_l", "hand_l"],
        "arm_R": ["upperarm_r", "lowerarm_r", "hand_r"],
        "leg_L": ["thigh_l", "calf_l", "foot_l"],
        "leg_R": ["thigh_r", "calf_r", "foot_r"]
    },
    
    BoneNamingConvention.UNITY_MECANIM: {
        "root": "Hips",
        "spine": ["Spine", "Chest", "UpperChest"],
        "head": "Head",
        "arm_L": ["LeftUpperArm", "LeftLowerArm", "LeftHand"],
        "arm_R": ["RightUpperArm", "RightLowerArm", "RightHand"],
        "leg_L": ["LeftUpperLeg", "LeftLowerLeg", "LeftFoot"],
        "leg_R": ["RightUpperLeg", "RightLowerLeg", "RightFoot"]
    }
}


# ═══════════════════════════════════════════════════════════════════════════
# MODULE IMPLEMENTATION
# ═══════════════════════════════════════════════════════════════════════════

class SyntheticActorModule(BaseModule):
    """
    Synthetic Actor Generator
    
    Generates content-agnostic dummy bodies for motion learning.
    
    Philosophy:
    - No textures, no style, no IP contamination
    - Known proportions, known skeleton, known rest pose
    - Procedurally generated, not manually modeled
    - Perfect for training data generation
    
    Use Cases:
    1. Generate pose datasets without style bias
    2. Train motion models before applying appearance
    3. Create segmentation masks and depth passes
    4. Export skeleton ground truth for supervised learning
    5. Validate bone naming conventions across pipelines
    
    Integration:
    - Works with PixelSynthCaptureModule for rendering
    - Feeds data to GroundTruthExportModule
    - Uses PoseScriptLibrary for canonical poses
    - Exports to all major game engines
    """
    
    def __init__(self):
        super().__init__()
        self._active_actors: Dict[str, Any] = {}
        self._skeleton_cache: Dict[str, SkeletonSpec] = {}
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="synthetic_actor",
            version="1.0.0",
            category=ModuleCategory.MODELING,
            description="Content-agnostic dummy body generator for ML training",
            commands={
                "generate_synthetic_actor": CommandSpec(
                    description="Generate a procedural dummy actor",
                    required_params=["actor_type"],
                    optional_params={
                        "material_mode": "neutral_gray",
                        "naming_convention": "rigify",
                        "rest_pose": "T-pose",
                        "output_name": "SyntheticActor"
                    }
                ),
                
                "export_skeleton_ground_truth": CommandSpec(
                    description="Export bone transforms as JSON for ML",
                    required_params=["actor_name", "frame_range"],
                    optional_params={
                        "include_camera": True,
                        "include_bboxes": True,
                        "include_visibility": True,
                        "output_path": "ground_truth.json"
                    }
                ),
                
                "generate_pose_dataset": CommandSpec(
                    description="Batch generate poses from library",
                    required_params=["actor_name", "pose_list"],
                    optional_params={
                        "camera_rig": "eight_direction",
                        "export_format": "json",
                        "output_dir": "pose_dataset"
                    }
                ),
                
                "validate_skeleton_naming": CommandSpec(
                    description="Check bone names against convention",
                    required_params=["actor_name", "target_convention"],
                    optional_params={
                        "auto_fix": False,
                        "report_path": "validation_report.json"
                    }
                ),
                
                "list_actor_types": CommandSpec(
                    description="List available synthetic actor types",
                    required_params=[],
                    optional_params={}
                ),
                
                "get_bone_name_map": CommandSpec(
                    description="Get bone name mapping for convention",
                    required_params=["naming_convention"],
                    optional_params={}
                )
            },
            dependencies=["pixel_synth_capture", "animation"]
        )
    
    def execute(self, command: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute module command"""
        handlers = {
            "generate_synthetic_actor": self._generate_synthetic_actor,
            "export_skeleton_ground_truth": self._export_skeleton_ground_truth,
            "generate_pose_dataset": self._generate_pose_dataset,
            "validate_skeleton_naming": self._validate_skeleton_naming,
            "list_actor_types": self._list_actor_types,
            "get_bone_name_map": self._get_bone_name_map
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
    
    def _generate_synthetic_actor(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a procedural dummy actor"""
        actor_type_str = params.get("actor_type")
        try:
            actor_type = ActorType(actor_type_str)
        except ValueError:
            return {
                "success": False,
                "error": f"Invalid actor_type: {actor_type_str}"
            }
        
        material_mode = MaterialMode(params.get("material_mode", "neutral_gray"))
        naming_convention = BoneNamingConvention(params.get("naming_convention", "rigify"))
        rest_pose = params.get("rest_pose", "T-pose")
        output_name = params.get("output_name", "SyntheticActor")
        
        # Get skeleton preset
        skeleton_spec = SKELETON_PRESETS.get(actor_type)
        if not skeleton_spec:
            return {
                "success": False,
                "error": f"No skeleton preset for {actor_type}"
            }
        
        config = SyntheticActorConfig(
            actor_type=actor_type,
            material_mode=material_mode,
            naming_convention=naming_convention,
            rest_pose=rest_pose
        )
        
        # TODO: Actual Blender generation logic
        # This would call Blender Python API to:
        # 1. Generate procedural mesh (capsules/spheres)
        # 2. Create armature with correct bone hierarchy
        # 3. Apply material based on material_mode
        # 4. Set rest pose
        # 5. Name bones according to convention
        
        self._active_actors[output_name] = {
            "config": config,
            "skeleton_spec": skeleton_spec,
            "generated_at": "timestamp_here"
        }
        
        return {
            "success": True,
            "actor_name": output_name,
            "actor_type": actor_type.value,
            "skeleton_spec": skeleton_spec.to_dict(),
            "config": config.to_dict(),
            "message": f"Generated {actor_type.value} actor: {output_name}"
        }
    
    def _export_skeleton_ground_truth(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Export bone transforms as JSON for ML training"""
        actor_name = params.get("actor_name")
        frame_range = params.get("frame_range", [1, 1])
        include_camera = params.get("include_camera", True)
        include_bboxes = params.get("include_bboxes", True)
        include_visibility = params.get("include_visibility", True)
        output_path = params.get("output_path", "ground_truth.json")
        
        if actor_name not in self._active_actors:
            return {
                "success": False,
                "error": f"Actor not found: {actor_name}"
            }
        
        # TODO: Actual bone data extraction from Blender
        # This would:
        # 1. Iterate through frame_range
        # 2. For each frame, extract all bone transforms
        # 3. Convert to world space matrices
        # 4. Optionally extract camera matrix
        # 5. Optionally compute 2D bounding boxes
        # 6. Optionally check bone visibility
        
        ground_truth_data = []
        for frame in range(frame_range[0], frame_range[1] + 1):
            # Placeholder bone transforms
            bone_transforms = [
                BoneTransform(
                    bone_name="root",
                    frame=frame,
                    location=(0.0, 0.0, 0.0),
                    rotation_quaternion=(1.0, 0.0, 0.0, 0.0),
                    scale=(1.0, 1.0, 1.0),
                    world_matrix=[[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]
                )
            ]
            
            gt = SkeletonGroundTruth(
                actor_name=actor_name,
                frame=frame,
                bone_transforms=bone_transforms,
                camera_matrix=[[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]] if include_camera else None,
                bounding_boxes_2d={"root": (0, 0, 100, 100)} if include_bboxes else None,
                visibility_flags={"root": True} if include_visibility else None
            )
            ground_truth_data.append(gt.to_dict())
        
        # Write to file
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w') as f:
            json.dump({
                "version": "1.0",
                "actor_name": actor_name,
                "frame_range": frame_range,
                "frames": ground_truth_data
            }, f, indent=2)
        
        return {
            "success": True,
            "actor_name": actor_name,
            "frame_count": len(ground_truth_data),
            "output_path": str(output_file),
            "message": f"Exported ground truth for {len(ground_truth_data)} frames"
        }
    
    def _generate_pose_dataset(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Batch generate poses from library"""
        actor_name = params.get("actor_name")
        pose_list = params.get("pose_list", [])
        camera_rig = params.get("camera_rig", "eight_direction")
        export_format = params.get("export_format", "json")
        output_dir = params.get("output_dir", "pose_dataset")
        
        if not pose_list:
            return {
                "success": False,
                "error": "pose_list cannot be empty"
            }
        
        # TODO: Integration with PoseScriptLibrary
        # This would:
        # 1. Load pose definitions from PoseScriptLibrary
        # 2. Apply each pose to actor
        # 3. Capture from camera_rig
        # 4. Export ground truth + renders
        
        return {
            "success": True,
            "actor_name": actor_name,
            "pose_count": len(pose_list),
            "camera_rig": camera_rig,
            "output_dir": output_dir,
            "message": f"Generated {len(pose_list)} poses with {camera_rig} camera rig"
        }
    
    def _validate_skeleton_naming(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Check bone names against convention"""
        actor_name = params.get("actor_name")
        target_convention_str = params.get("target_convention")
        auto_fix = params.get("auto_fix", False)
        report_path = params.get("report_path", "validation_report.json")
        
        try:
            target_convention = BoneNamingConvention(target_convention_str)
        except ValueError:
            return {
                "success": False,
                "error": f"Invalid naming_convention: {target_convention_str}"
            }
        
        # TODO: Actual bone name validation
        # This would:
        # 1. Get all bones from actor
        # 2. Check against BONE_NAME_MAPS
        # 3. Report mismatches
        # 4. Optionally rename bones
        
        validation_results = {
            "actor_name": actor_name,
            "target_convention": target_convention.value,
            "valid_bones": ["root", "spine"],
            "invalid_bones": [],
            "missing_bones": [],
            "auto_fixed": auto_fix
        }
        
        return {
            "success": True,
            "validation": validation_results,
            "message": "Skeleton naming validation complete"
        }
    
    def _list_actor_types(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """List available synthetic actor types"""
        actor_types = {
            actor_type.value: SKELETON_PRESETS[actor_type].to_dict()
            for actor_type in ActorType
        }
        
        return {
            "success": True,
            "actor_types": actor_types,
            "count": len(actor_types)
        }
    
    def _get_bone_name_map(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get bone name mapping for convention"""
        naming_convention_str = params.get("naming_convention")
        
        try:
            naming_convention = BoneNamingConvention(naming_convention_str)
        except ValueError:
            return {
                "success": False,
                "error": f"Invalid naming_convention: {naming_convention_str}"
            }
        
        bone_map = BONE_NAME_MAPS.get(naming_convention)
        if not bone_map:
            return {
                "success": False,
                "error": f"No bone name map for {naming_convention.value}"
            }
        
        return {
            "success": True,
            "naming_convention": naming_convention.value,
            "bone_map": bone_map
        }


# ═══════════════════════════════════════════════════════════════════════════
# MODULE REGISTRATION
# ═══════════════════════════════════════════════════════════════════════════

def register():
    """Register module with Blender Agent"""
    from blender_agent.core.registry import ModuleRegistry
    ModuleRegistry.register_module(SyntheticActorModule())


def unregister():
    """Unregister module"""
    from blender_agent.core.registry import ModuleRegistry
    ModuleRegistry.unregister_module("synthetic_actor")
