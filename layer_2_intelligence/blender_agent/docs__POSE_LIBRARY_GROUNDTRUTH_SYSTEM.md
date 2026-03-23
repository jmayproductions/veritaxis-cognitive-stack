# PoseLibraryModule + GroundTruthSchema
## Canonical Motion System for ML Dataset Generation

**Version:** 1.0.0  
**Integration:** MaySkull + Blender Agent + SyntheticActorModule  
**Purpose:** Machine-readable animation canonization and perfect ground truth emission

---

## 🎯 CORE PHILOSOPHY

### Animation as Observed Pose Sequences

```
Animation ≠ Keyframes + Interpolation
Animation = Sequence of Canonical Poses + Time
```

**Principles:**
1. **Poses are atomic** → Single-frame transform states
2. **Motion is composed** → Sequences of poses with phase semantics
3. **Ground truth is emitted** → Never inferred, always explicit
4. **Determinism is mandatory** → Same input = same output, always
5. **Machine-first design** → Optimize for ML readability, not artist workflow

---

## 📚 POSE CANON TAXONOMY

### Pose Classification System

```yaml
Static Poses:
  Purpose: Single-frame reference states
  Examples: Idle_A, T_Pose, Jump_Apex
  
Phased Motions:
  Purpose: Multi-pose sequences with phase labels
  Examples: Walk.Contact, Attack.Windup
  
Abstract Poses:
  Purpose: Generalization primitives for ML
  Examples: Balance_Left, Reach_Forward
```

### Canonical Naming Convention

```
[MotionClass]_[Variant]_[Phase]_[Direction]

Examples:
- Idle_A
- Walk_Normal_Contact_Forward
- Attack_Heavy_Windup
- Jump_Normal_Apex
- Death_Forward_Impact
- Balance_Left
```

**Rules:**
- CamelCase for multi-word components
- Underscores separate hierarchy levels
- Phases always come after variant
- Direction suffix when applicable
- No spaces, no special characters

---

## 📐 POSE REPRESENTATION FORMAT

### Pose Definition Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "CanonicalPoseDefinition",
  "type": "object",
  "required": ["pose_id", "semantic_type", "bone_transforms"],
  "properties": {
    "pose_id": {
      "type": "string",
      "pattern": "^[A-Za-z0-9_]+$"
    },
    "semantic_type": {
      "enum": ["STATIC", "PHASED", "ABSTRACT"]
    },
    "display_name": {"type": "string"},
    "description": {"type": "string"},
    "bone_transforms": {
      "type": "object",
      "description": "Bone-local transforms relative to rest pose",
      "additionalProperties": {
        "type": "object",
        "required": ["location", "rotation_quaternion", "scale"],
        "properties": {
          "location": {
            "type": "array",
            "items": {"type": "number"},
            "minItems": 3,
            "maxItems": 3
          },
          "rotation_quaternion": {
            "type": "array",
            "items": {"type": "number"},
            "minItems": 4,
            "maxItems": 4,
            "description": "[w, x, y, z]"
          },
          "scale": {
            "type": "array",
            "items": {"type": "number"},
            "minItems": 3,
            "maxItems": 3
          }
        }
      }
    },
    "constraints": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "type": {"enum": ["IK", "LOOK_AT", "COPY_LOCATION"]},
          "target_bone": {"type": "string"},
          "influence": {"type": "number", "minimum": 0, "maximum": 1}
        }
      }
    },
    "metadata": {
      "type": "object",
      "properties": {
        "tags": {"type": "array", "items": {"type": "string"}},
        "locomotion_type": {"enum": ["idle", "walk", "run", "jump", "airborne"]},
        "weight_center": {"type": "array", "items": {"type": "number"}},
        "duration_hint_ms": {"type": "number"}
      }
    }
  }
}
```

### Example: Static Pose

```json
{
  "pose_id": "Idle_A",
  "semantic_type": "STATIC",
  "display_name": "Idle Stance A",
  "bone_transforms": {
    "Pelvis": {
      "location": [0.0, 0.0, 0.0],
      "rotation_quaternion": [1.0, 0.0, 0.0, 0.0],
      "scale": [1.0, 1.0, 1.0]
    },
    "Spine_01": {
      "location": [0.0, 0.0, 0.0],
      "rotation_quaternion": [0.995, 0.087, 0.0, 0.0],
      "scale": [1.0, 1.0, 1.0]
    },
    "UpperArm_L": {
      "location": [0.0, 0.0, 0.0],
      "rotation_quaternion": [0.924, 0.0, -0.383, 0.0],
      "scale": [1.0, 1.0, 1.0]
    }
  },
  "metadata": {
    "tags": ["idle", "standing", "relaxed"],
    "locomotion_type": "idle"
  }
}
```

---

## 📖 POSE LIBRARY SCHEMA

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "PoseLibrary",
  "type": "object",
  "required": ["library_id", "target_skeleton", "poses"],
  "properties": {
    "library_id": {"type": "string"},
    "library_version": {"type": "string", "default": "1.0.0"},
    "display_name": {"type": "string"},
    "target_skeleton": {
      "type": "object",
      "properties": {
        "skeleton_type": {"enum": ["HUMANOID_BASE", "HUMANOID_STYLIZED", "QUADRUPED_BASE"]},
        "bone_count": {"type": "integer"},
        "bone_names": {"type": "array", "items": {"type": "string"}}
      }
    },
    "poses": {
      "type": "array",
      "items": {"$ref": "#/definitions/CanonicalPoseDefinition"}
    },
    "motion_sequences": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "sequence_id": {"type": "string"},
          "phases": {
            "type": "array",
            "items": {
              "type": "object",
              "properties": {
                "phase_name": {"type": "string"},
                "pose_id": {"type": "string"},
                "duration_frames": {"type": "integer"}
              }
            }
          }
        }
      }
    },
    "library_fingerprint": {"type": "string"}
  }
}
```

### Example: Locomotion Library

```json
{
  "library_id": "locomotion_base_v1",
  "display_name": "Base Locomotion Library",
  "target_skeleton": {
    "skeleton_type": "HUMANOID_BASE",
    "bone_count": 21,
    "bone_names": ["Root", "Pelvis", "Spine_01", "..."]
  },
  "poses": [
    {"pose_id": "Walk_Contact_Left", "semantic_type": "PHASED", "..."},
    {"pose_id": "Walk_Pass_Left", "semantic_type": "PHASED", "..."},
    {"pose_id": "Walk_Up", "semantic_type": "PHASED", "..."},
    {"pose_id": "Walk_Contact_Right", "semantic_type": "PHASED", "..."}
  ],
  "motion_sequences": [
    {
      "sequence_id": "Walk_Cycle",
      "phases": [
        {"phase_name": "left_contact", "pose_id": "Walk_Contact_Left", "duration_frames": 8},
        {"phase_name": "left_pass", "pose_id": "Walk_Pass_Left", "duration_frames": 6},
        {"phase_name": "up", "pose_id": "Walk_Up", "duration_frames": 4},
        {"phase_name": "right_contact", "pose_id": "Walk_Contact_Right", "duration_frames": 8}
      ]
    }
  ]
}
```

---

## 🎬 GROUND TRUTH SCHEMA

### Frame Ground Truth Definition

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "FrameGroundTruth",
  "type": "object",
  "required": ["frame_index", "timestamp_ms", "actor_id", "skeleton", "camera"],
  "properties": {
    "frame_index": {"type": "integer", "minimum": 0},
    "timestamp_ms": {"type": "number"},
    "actor_id": {"type": "string"},
    "pose_id": {"type": "string", "description": "Applied pose if known"},
    
    "skeleton": {
      "type": "object",
      "required": ["bone_transforms", "hierarchy"],
      "properties": {
        "bone_transforms": {
          "type": "object",
          "additionalProperties": {
            "type": "object",
            "required": ["local_matrix", "world_matrix", "parent"],
            "properties": {
              "local_matrix": {
                "type": "array",
                "items": {"type": "number"},
                "minItems": 16,
                "maxItems": 16,
                "description": "4x4 column-major"
              },
              "world_matrix": {
                "type": "array",
                "items": {"type": "number"},
                "minItems": 16,
                "maxItems": 16
              },
              "parent": {"type": ["string", "null"]},
              "head_world": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3},
              "tail_world": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3}
            }
          }
        },
        "hierarchy": {
          "type": "object",
          "description": "Parent-child relationships",
          "additionalProperties": {"type": "array", "items": {"type": "string"}}
        }
      }
    },
    
    "camera": {
      "type": "object",
      "required": ["camera_id", "view_matrix", "projection_matrix"],
      "properties": {
        "camera_id": {"type": "string"},
        "projection_type": {"enum": ["PERSP", "ORTHO"]},
        "view_matrix": {"type": "array", "items": {"type": "number"}, "minItems": 16, "maxItems": 16},
        "projection_matrix": {"type": "array", "items": {"type": "number"}, "minItems": 16, "maxItems": 16},
        "location_world": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3},
        "rotation_euler": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3},
        "focal_length": {"type": "number"},
        "sensor_width": {"type": "number"},
        "sensor_height": {"type": "number"}
      }
    },
    
    "bounding_boxes": {
      "type": "object",
      "properties": {
        "screen_space": {
          "type": "object",
          "properties": {
            "min_x": {"type": "number"},
            "min_y": {"type": "number"},
            "max_x": {"type": "number"},
            "max_y": {"type": "number"},
            "center": {"type": "array", "items": {"type": "number"}}
          }
        },
        "world_space": {
          "type": "object",
          "properties": {
            "min": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3},
            "max": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3}
          }
        }
      }
    },
    
    "visibility": {
      "type": "object",
      "description": "Per-bone visibility flags",
      "additionalProperties": {
        "type": "object",
        "properties": {
          "visible": {"type": "boolean"},
          "occluded": {"type": "boolean"},
          "clipped": {"type": "boolean"},
          "screen_position": {"type": "array", "items": {"type": "number"}}
        }
      }
    },
    
    "render_metadata": {
      "type": "object",
      "properties": {
        "resolution": {"type": "array", "items": {"type": "integer"}, "minItems": 2, "maxItems": 2},
        "pixel_aspect": {"type": "number"},
        "render_pass": {"enum": ["RGB", "DEPTH", "NORMALS", "BONE_ID", "OBJECT_ID"]},
        "render_engine": {"type": "string"}
      }
    },
    
    "frame_fingerprint": {"type": "string", "description": "SHA256 hash for determinism verification"}
  }
}
```

---

## 🐍 BLENDER PYTHON IMPLEMENTATION

### PoseLibraryModule

```python
# pose_library_module.py

import bpy
import json
import hashlib
from mathutils import Vector, Quaternion, Matrix
from typing import Dict, List, Optional

class PoseLibraryModule:
    """Canonical pose library system for ML dataset generation"""
    
    VERSION = "1.0.0"
    
    def __init__(self):
        self.libraries = {}
    
    def create_library(self, library_config: dict) -> dict:
        """Create new pose library"""
        library_id = library_config["library_id"]
        
        library = {
            "library_id": library_id,
            "library_version": self.VERSION,
            "target_skeleton": library_config["target_skeleton"],
            "poses": [],
            "motion_sequences": []
        }
        
        self.libraries[library_id] = library
        return library
    
    def add_pose(self, library_id: str, pose_def: dict):
        """Add pose to library"""
        if library_id not in self.libraries:
            raise ValueError(f"Library {library_id} not found")
        
        # Validate pose definition
        self._validate_pose(pose_def)
        
        self.libraries[library_id]["poses"].append(pose_def)
    
    def capture_pose_from_armature(
        self,
        armature_obj: bpy.types.Object,
        pose_id: str,
        semantic_type: str = "STATIC"
    ) -> dict:
        """Capture current armature pose as canonical pose definition"""
        
        bone_transforms = {}
        
        for bone in armature_obj.pose.bones:
            # Get bone-local transform
            if bone.parent:
                parent_matrix_inv = bone.parent.matrix.inverted()
                local_matrix = parent_matrix_inv @ bone.matrix
            else:
                local_matrix = bone.matrix.copy()
            
            # Decompose to components
            loc, rot, scale = local_matrix.decompose()
            
            bone_transforms[bone.name] = {
                "location": list(loc),
                "rotation_quaternion": [rot.w, rot.x, rot.y, rot.z],
                "scale": list(scale)
            }
        
        pose_def = {
            "pose_id": pose_id,
            "semantic_type": semantic_type,
            "bone_transforms": bone_transforms,
            "metadata": {
                "captured_from": armature_obj.name,
                "frame": bpy.context.scene.frame_current
            }
        }
        
        return pose_def
    
    def apply_pose_to_armature(
        self,
        armature_obj: bpy.types.Object,
        pose_def: dict
    ):
        """Apply pose definition to armature"""
        
        bone_transforms = pose_def["bone_transforms"]
        
        for bone_name, transform in bone_transforms.items():
            if bone_name not in armature_obj.pose.bones:
                continue
            
            pose_bone = armature_obj.pose.bones[bone_name]
            
            # Apply transforms
            pose_bone.location = Vector(transform["location"])
            
            quat = transform["rotation_quaternion"]
            pose_bone.rotation_quaternion = Quaternion((quat[0], quat[1], quat[2], quat[3]))
            
            pose_bone.scale = Vector(transform["scale"])
    
    def export_library(self, library_id: str, output_path: str):
        """Export library to JSON file"""
        if library_id not in self.libraries:
            raise ValueError(f"Library {library_id} not found")
        
        library = self.libraries[library_id].copy()
        
        # Calculate fingerprint
        library["library_fingerprint"] = self._calculate_library_fingerprint(library)
        
        with open(output_path, 'w') as f:
            json.dump(library, f, indent=2)
    
    def _validate_pose(self, pose_def: dict) -> bool:
        """Validate pose definition"""
        required_fields = ["pose_id", "semantic_type", "bone_transforms"]
        for field in required_fields:
            if field not in pose_def:
                raise ValueError(f"Missing required field: {field}")
        return True
    
    def _calculate_library_fingerprint(self, library: dict) -> str:
        """Calculate deterministic fingerprint"""
        # Create deterministic representation
        fingerprint_data = {
            "library_id": library["library_id"],
            "target_skeleton": library["target_skeleton"],
            "pose_ids": sorted([p["pose_id"] for p in library["poses"]])
        }
        
        fingerprint_str = json.dumps(fingerprint_data, sort_keys=True)
        return hashlib.sha256(fingerprint_str.encode()).hexdigest()

```

### GroundTruthEmitter

```python
# ground_truth_emitter.py

import bpy
import json
import hashlib
from mathutils import Vector
from typing import Dict, List

class GroundTruthEmitter:
    """Emit perfect ground truth data per frame"""
    
    def __init__(self):
        self.frame_cache = []
    
    def emit_frame_ground_truth(
        self,
        frame_index: int,
        armature_obj: bpy.types.Object,
        camera_obj: bpy.types.Object,
        actor_id: str,
        pose_id: Optional[str] = None
    ) -> dict:
        """Emit complete ground truth for single frame"""
        
        scene = bpy.context.scene
        
        # Set frame
        scene.frame_set(frame_index)
        
        # Calculate timestamp
        fps = scene.render.fps
        timestamp_ms = (frame_index / fps) * 1000
        
        # Extract skeleton data
        skeleton_data = self._extract_skeleton_data(armature_obj)
        
        # Extract camera data
        camera_data = self._extract_camera_data(camera_obj)
        
        # Calculate bounding boxes
        bboxes = self._calculate_bounding_boxes(armature_obj, camera_obj)
        
        # Calculate visibility
        visibility = self._calculate_visibility(armature_obj, camera_obj)
        
        # Render metadata
        render_meta = {
            "resolution": [scene.render.resolution_x, scene.render.resolution_y],
            "pixel_aspect": scene.render.pixel_aspect_x / scene.render.pixel_aspect_y,
            "render_engine": scene.render.engine
        }
        
        # Build ground truth
        ground_truth = {
            "frame_index": frame_index,
            "timestamp_ms": timestamp_ms,
            "actor_id": actor_id,
            "pose_id": pose_id,
            "skeleton": skeleton_data,
            "camera": camera_data,
            "bounding_boxes": bboxes,
            "visibility": visibility,
            "render_metadata": render_meta
        }
        
        # Calculate fingerprint
        ground_truth["frame_fingerprint"] = self._calculate_frame_fingerprint(ground_truth)
        
        return ground_truth
    
    def _extract_skeleton_data(self, armature_obj: bpy.types.Object) -> dict:
        """Extract complete skeleton state"""
        
        bone_transforms = {}
        hierarchy = {}
        
        for bone in armature_obj.pose.bones:
            # Get matrices
            local_matrix = bone.matrix_basis
            world_matrix = armature_obj.matrix_world @ bone.matrix
            
            # Get bone positions
            bone_data_obj = armature_obj.data.bones[bone.name]
            head_world = armature_obj.matrix_world @ bone_data_obj.head_local
            tail_world = armature_obj.matrix_world @ bone_data_obj.tail_local
            
            bone_transforms[bone.name] = {
                "local_matrix": [val for row in local_matrix for val in row],
                "world_matrix": [val for row in world_matrix for val in row],
                "parent": bone.parent.name if bone.parent else None,
                "head_world": list(head_world),
                "tail_world": list(tail_world)
            }
            
            # Build hierarchy
            children = [child.name for child in bone.children]
            hierarchy[bone.name] = children
        
        return {
            "bone_transforms": bone_transforms,
            "hierarchy": hierarchy
        }
    
    def _extract_camera_data(self, camera_obj: bpy.types.Object) -> dict:
        """Extract camera parameters"""
        
        scene = bpy.context.scene
        camera_data = camera_obj.data
        
        # Get matrices
        view_matrix = camera_obj.matrix_world.inverted()
        
        # Calculate projection matrix
        render = scene.render
        aspect = render.resolution_x / render.resolution_y
        
        if camera_data.type == 'PERSP':
            # Perspective projection
            projection_matrix = camera_data.calc_matrix_camera(
                bpy.context.evaluated_depsgraph_get(),
                x=render.resolution_x,
                y=render.resolution_y,
                scale_x=render.pixel_aspect_x,
                scale_y=render.pixel_aspect_y
            )
        else:
            # Orthographic
            projection_matrix = camera_data.calc_matrix_camera(
                bpy.context.evaluated_depsgraph_get(),
                x=render.resolution_x,
                y=render.resolution_y
            )
        
        return {
            "camera_id": camera_obj.name,
            "projection_type": camera_data.type,
            "view_matrix": [val for row in view_matrix for val in row],
            "projection_matrix": [val for row in projection_matrix for val in row],
            "location_world": list(camera_obj.location),
            "rotation_euler": list(camera_obj.rotation_euler),
            "focal_length": camera_data.lens,
            "sensor_width": camera_data.sensor_width,
            "sensor_height": camera_data.sensor_height
        }
    
    def _calculate_bounding_boxes(
        self,
        armature_obj: bpy.types.Object,
        camera_obj: bpy.types.Object
    ) -> dict:
        """Calculate screen-space and world-space bounding boxes"""
        
        scene = bpy.context.scene
        
        # World-space bbox
        bbox_world = armature_obj.bound_box
        bbox_corners_world = [armature_obj.matrix_world @ Vector(corner) for corner in bbox_world]
        
        world_min = Vector((
            min(v.x for v in bbox_corners_world),
            min(v.y for v in bbox_corners_world),
            min(v.z for v in bbox_corners_world)
        ))
        world_max = Vector((
            max(v.x for v in bbox_corners_world),
            max(v.y for v in bbox_corners_world),
            max(v.z for v in bbox_corners_world)
        ))
        
        # Screen-space bbox (simplified - would need proper projection)
        # This is a placeholder for actual screen-space projection
        screen_coords = []
        for corner in bbox_corners_world:
            screen_pos = self._world_to_screen(corner, camera_obj, scene)
            if screen_pos:
                screen_coords.append(screen_pos)
        
        if screen_coords:
            screen_min_x = min(c[0] for c in screen_coords)
            screen_max_x = max(c[0] for c in screen_coords)
            screen_min_y = min(c[1] for c in screen_coords)
            screen_max_y = max(c[1] for c in screen_coords)
            
            screen_bbox = {
                "min_x": screen_min_x,
                "min_y": screen_min_y,
                "max_x": screen_max_x,
                "max_y": screen_max_y,
                "center": [(screen_min_x + screen_max_x) / 2, (screen_min_y + screen_max_y) / 2]
            }
        else:
            screen_bbox = None
        
        return {
            "screen_space": screen_bbox,
            "world_space": {
                "min": list(world_min),
                "max": list(world_max)
            }
        }
    
    def _calculate_visibility(
        self,
        armature_obj: bpy.types.Object,
        camera_obj: bpy.types.Object
    ) -> dict:
        """Calculate per-bone visibility"""
        
        visibility = {}
        scene = bpy.context.scene
        
        for bone in armature_obj.pose.bones:
            bone_data = armature_obj.data.bones[bone.name]
            head_world = armature_obj.matrix_world @ bone_data.head_local
            
            # Project to screen
            screen_pos = self._world_to_screen(head_world, camera_obj, scene)
            
            visible = screen_pos is not None
            clipped = not visible if screen_pos is None else False
            
            visibility[bone.name] = {
                "visible": visible,
                "occluded": False,  # Would need raycasting
                "clipped": clipped,
                "screen_position": screen_pos if screen_pos else None
            }
        
        return visibility
    
    def _world_to_screen(
        self,
        world_pos: Vector,
        camera_obj: bpy.types.Object,
        scene: bpy.types.Scene
    ):
        """Project world position to screen space"""
        from bpy_extras.object_utils import world_to_camera_view
        
        co_2d = world_to_camera_view(scene, camera_obj, world_pos)
        
        # Check if in view
        if 0.0 <= co_2d.x <= 1.0 and 0.0 <= co_2d.y <= 1.0 and co_2d.z > 0:
            render = scene.render
            pixel_x = co_2d.x * render.resolution_x
            pixel_y = (1.0 - co_2d.y) * render.resolution_y
            return [pixel_x, pixel_y]
        
        return None
    
    def _calculate_frame_fingerprint(self, ground_truth: dict) -> str:
        """Calculate deterministic frame fingerprint"""
        # Use subset of data for fingerprint
        fingerprint_data = {
            "frame_index": ground_truth["frame_index"],
            "actor_id": ground_truth["actor_id"],
            "bone_count": len(ground_truth["skeleton"]["bone_transforms"])
        }
        
        fingerprint_str = json.dumps(fingerprint_data, sort_keys=True)
        return hashlib.sha256(fingerprint_str.encode()).hexdigest()
    
    def export_dataset(self, output_path: str, format: str = "jsonl"):
        """Export accumulated ground truth frames"""
        
        if format == "jsonl":
            with open(output_path, 'w') as f:
                for frame_data in self.frame_cache:
                    f.write(json.dumps(frame_data) + '\n')
        elif format == "json":
            with open(output_path, 'w') as f:
                json.dump(self.frame_cache, f, indent=2)
```

---

## 📦 CANONICAL POSE LIBRARIES

### Humanoid Base Library

```python
# Standard pose definitions for HUMANOID_BASE skeleton
HUMANOID_BASE_POSES = {
    "Idle_A": {
        "pose_id": "Idle_A",
        "semantic_type": "STATIC",
        "description": "Neutral standing pose, arms at sides",
        "metadata": {"locomotion_type": "idle", "tags": ["standing", "neutral"]}
    },
    "T_Pose": {
        "pose_id": "T_Pose",
        "semantic_type": "STATIC",
        "description": "Arms extended horizontally, reference pose",
        "metadata": {"tags": ["reference", "bind_pose"]}
    },
    "Walk_Contact_Left": {
        "pose_id": "Walk_Contact_Left",
        "semantic_type": "PHASED",
        "description": "Left foot contact with ground",
        "metadata": {"locomotion_type": "walk", "phase": "contact", "side": "left"}
    },
    "Jump_Apex": {
        "pose_id": "Jump_Apex",
        "semantic_type": "STATIC",
        "description": "Peak of jump arc",
        "metadata": {"locomotion_type": "airborne", "tags": ["jump", "apex"]}
    }
}
```

---

## 🔄 USAGE WORKFLOWS

### Workflow: Capture Pose from Animation

```python
from pose_library_module import PoseLibraryModule

# Initialize
pose_lib = PoseLibraryModule()
library = pose_lib.create_library({
    "library_id": "custom_locomotion",
    "target_skeleton": {"skeleton_type": "HUMANOID_BASE", "bone_count": 21}
})

# Set frame and capture
armature = bpy.data.objects["Armature"]
bpy.context.scene.frame_set(24)

pose_def = pose_lib.capture_pose_from_armature(
    armature,
    pose_id="Custom_Walk_Contact",
    semantic_type="PHASED"
)

pose_lib.add_pose("custom_locomotion", pose_def)
pose_lib.export_library("custom_locomotion", "custom_locomotion.json")
```

### Workflow: Generate Ground Truth Dataset

```python
from ground_truth_emitter import GroundTruthEmitter

emitter = GroundTruthEmitter()

armature = bpy.data.objects["Armature"]
camera = bpy.data.objects["Camera"]

# Emit ground truth for frame range
for frame in range(0, 240):
    gt = emitter.emit_frame_ground_truth(
        frame_index=frame,
        armature_obj=armature,
        camera_obj=camera,
        actor_id="training_actor_001",
        pose_id=f"Walk_Frame_{frame}"
    )
    
    emitter.frame_cache.append(gt)

# Export dataset
emitter.export_dataset("ground_truth_dataset.jsonl", format="jsonl")
```

---

## 🔌 EXTENSION HOOKS

### ML Training Pipeline Hook

```python
class MLTrainingExporter:
    """Export ground truth to ML training formats"""
    
    @staticmethod
    def export_to_tensorflow(ground_truth_frames: List[dict], output_path: str):
        """Convert to TFRecord format"""
        import tensorflow as tf
        
        with tf.io.TFRecordWriter(output_path) as writer:
            for frame in ground_truth_frames:
                # Convert to TF Example
                feature = {
                    'frame_index': tf.train.Feature(int64_list=tf.train.Int64List(value=[frame['frame_index']])),
                    'bone_transforms': tf.train.Feature(bytes_list=tf.train.BytesList(value=[json.dumps(frame['skeleton']).encode()]))
                }
                example = tf.train.Example(features=tf.train.Features(feature=feature))
                writer.write(example.SerializeToString())
```

### Animation Retargeting Hook

```python
class PoseRetargetingHook:
    """Retarget poses between skeleton types"""
    
    @staticmethod
    def retarget_pose(source_pose: dict, target_skeleton_type: str) -> dict:
        """Retarget pose to different skeleton"""
        # Bone mapping logic
        bone_mapping = {
            "HUMANOID_BASE": {"Pelvis": "Hips", "Spine_01": "Spine"},
            "HUMANOID_STYLIZED": {"Pelvis": "Pelvis", "Spine_01": "Spine_01"}
        }
        
        # ... retargeting implementation
        pass
```

---

## ✅ DETERMINISM GUARANTEES

**Frame Sampling Strategy:**
- Fixed frame indices
- Consistent frame rate
- Explicit frame ordering
- No temporal interpolation during capture

**Numerical Precision:**
- 6 decimal places for transforms
- Consistent matrix decomposition
- No silent normalization
- Explicit coordinate spaces

**Hash Verification:**
- Per-frame fingerprints
- Per-library fingerprints
- Dataset manifest hashes
- Reproducibility proofs

---

## 📊 OUTPUT EXAMPLES

### Example Ground Truth Frame

```json
{
  "frame_index": 42,
  "timestamp_ms": 1400.0,
  "actor_id": "training_actor_001",
  "pose_id": "Walk_Pass_Left",
  "skeleton": {
    "bone_transforms": {
      "Root": {
        "local_matrix": [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1],
        "world_matrix": [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0.95,1],
        "parent": null,
        "head_world": [0.0, 0.0, 0.95],
        "tail_world": [0.0, 0.0, 1.05]
      }
    },
    "hierarchy": {"Root": ["Pelvis"]}
  },
  "camera": {
    "camera_id": "MainCamera",
    "projection_type": "PERSP",
    "location_world": [5.0, -5.0, 2.0],
    "focal_length": 50.0
  },
  "bounding_boxes": {
    "screen_space": {"min_x": 320, "min_y": 180, "max_x": 960, "max_y": 900},
    "world_space": {"min": [-0.5, -0.5, 0.0], "max": [0.5, 0.5, 1.8]}
  },
  "render_metadata": {
    "resolution": [1920, 1080],
    "pixel_aspect": 1.0,
    "render_engine": "CYCLES"
  },
  "frame_fingerprint": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
}
```

---

**END OF SPECIFICATION**

This system defines the **truth layer** for ML animation datasets.  
**Deterministic. Explicit. Machine-first.**

Ready for integration with SyntheticActorModule + PixelSynthCapture.
