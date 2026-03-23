# SyntheticActorModule
## Production-Grade Procedural Actor Generation for ML Dataset Creation

**Version:** 1.0.0  
**Status:** Design Specification  
**Integration:** MaySkull + Blender Agent Environment  
**Purpose:** Canonical reference character generation for motion/pose datasets

---

## 🎯 MODULE PHILOSOPHY

### Core Principle: Separation of Motion from Appearance

Synthetic actors are **reference geometries**, not artistic assets. They exist to provide:

- **Ground truth** for skeleton hierarchy and joint positions
- **Canonical topology** for consistent vertex mapping
- **Content-agnostic** representations for IP-clean datasets
- **Deterministic output** for reproducible ML training
- **Minimal geometry** to maximize throughput

### Design Axioms

1. **Skeleton-First Architecture** → Rig defines the actor, not the mesh
2. **Procedural Purity** → Zero external dependencies, zero imported meshes
3. **Deterministic Generation** → Same input = Same output, always
4. **Topological Simplicity** → Clean quads, predictable vertex order
5. **Style Neutrality** → No artistic choices, only functional form

---

## 🤖 ACTOR TYPE DEFINITIONS

### 1️⃣ HUMANOID_BASE

**Purpose:** Industry-standard biped reference for motion capture, animation retargeting, and pose learning.

**Specification:**
```yaml
Type: HUMANOID_BASE
Skeleton: 
  - 21 bones (spine, limbs, extremities)
  - T-pose rest position
  - Standard Mixamo/UE5 bone naming
Proportions:
  - Height: 1.8m (1 BU = 1m)
  - Arm span: 1.7m
  - Neutral human ratios
Geometry:
  - Capsule-based limbs
  - Sphere joints
  - Box torso
  - 2,000-4,000 vertices total
Materials:
  - Solid gray (RGB: 0.5, 0.5, 0.5)
  - Lambert shading
```

**Bone Hierarchy:**
```
Root
├── Pelvis
│   ├── Spine_01
│   │   ├── Spine_02
│   │   │   ├── Spine_03
│   │   │   │   ├── Neck
│   │   │   │   │   └── Head
│   │   │   │   ├── Clavicle_L
│   │   │   │   │   ├── UpperArm_L
│   │   │   │   │   │   ├── LowerArm_L
│   │   │   │   │   │   │   └── Hand_L
│   │   │   │   └── Clavicle_R
│   │   │   │       └── UpperArm_R
│   │   │   │           └── LowerArm_R
│   │   │   │               └── Hand_R
│   ├── Thigh_L
│   │   ├── Calf_L
│   │   │   └── Foot_L
│   └── Thigh_R
│       └── Calf_R
│           └── Foot_R
```

---

### 2️⃣ HUMANOID_STYLIZED

**Purpose:** Exaggerated proportions for platformer/indie game motion datasets.

**Specification:**
```yaml
Type: HUMANOID_STYLIZED
Skeleton:
  - Identical to HUMANOID_BASE (21 bones)
  - Same bone names (critical for retargeting)
Proportions:
  - Height: 1.2m
  - Head: 1.5x larger
  - Limbs: 0.7x shorter
  - Torso: 0.8x compressed
Geometry:
  - Rounder shapes (higher subdivision optional)
  - Larger sphere joints
  - Chibi/toony silhouette
  - 1,500-3,000 vertices
Materials:
  - Solid white (RGB: 0.9, 0.9, 0.9)
```

**Proportion Modifiers:**
- Head scale: 1.5
- Torso scale: 0.8
- Limb length: 0.7
- Joint sphere radius: 1.2

---

### 3️⃣ QUADRUPED_BASE

**Purpose:** Four-legged motion reference for animals, creatures, mechs.

**Specification:**
```yaml
Type: QUADRUPED_BASE
Skeleton:
  - 25 bones (spine, 4 legs, tail optional)
  - Neutral standing pose
Proportions:
  - Body length: 1.5m
  - Leg length: 0.6m
  - Generic mammal ratios
Geometry:
  - Cylinder body
  - Capsule limbs
  - Sphere joints
  - 2,500-5,000 vertices
Materials:
  - Solid gray (RGB: 0.5, 0.5, 0.5)
```

**Bone Hierarchy:**
```
Root
├── Pelvis
│   ├── Spine_01
│   │   ├── Spine_02
│   │   │   ├── Spine_03
│   │   │   │   └── Neck
│   │   │   │       └── Head
│   │   ├── Tail_01 (optional)
│   │   │   └── Tail_02
│   ├── Thigh_FL
│   │   └── Calf_FL
│   │       └── Foot_FL
│   ├── Thigh_FR
│   │   └── Calf_FR
│   │       └── Foot_FR
│   ├── Thigh_BL
│   │   └── Calf_BL
│   │       └── Foot_BL
│   └── Thigh_BR
│       └── Calf_BR
│           └── Foot_BR
```

---

### 4️⃣ ABSTRACT_RIG

**Purpose:** Pure motion capture without anatomical constraints.

**Specification:**
```yaml
Type: ABSTRACT_RIG
Skeleton:
  - User-defined bone count (5-50)
  - Linear chain or custom topology
Proportions:
  - Uniform 1.0 scale
  - Equal bone lengths (configurable)
Geometry:
  - Cubes per bone (0.1m)
  - Spheres at joints (0.05m)
  - 500-2,000 vertices
Materials:
  - Per-bone color coding
  - Bone ID visualization
```

**Use Cases:**
- Pure FK/IK testing
- Motion learning without anatomy
- Constraint system validation
- Minimal geometry performance testing

---

## 📐 SKELETON NAMING CONVENTIONS

### Standard Naming Schema

```
[BodyPart]_[Index]_[Side]

Examples:
- Spine_01
- UpperArm_L
- Thigh_R
- Finger_01_L
- Tail_03
```

### Rules:
1. **CamelCase** for multi-word parts: `UpperArm`, `LowerLeg`
2. **Zero-padded indices** for chains: `_01`, `_02`, `_03`
3. **Suffix sides:** `_L` (left), `_R` (right), no suffix = center
4. **Root bone** always named `Root`
5. **Pelvis** is primary locomotion bone (not `Hips`)

### Compatibility Mapping

| Standard | Mixamo | UE5 | Unity Mecanim |
|----------|--------|-----|---------------|
| Root | Hips | root | Hips |
| Pelvis | Hips | pelvis | Hips |
| Spine_01 | Spine | spine_01 | Spine |
| UpperArm_L | LeftArm | upperarm_l | LeftUpperArm |

**Module exports mapping JSON for each actor type.**

---

## 🔨 GEOMETRY CONSTRUCTION STRATEGY

### Procedural Primitive System

All geometry constructed via Blender Python API primitives:

```python
import bpy
import bmesh
from mathutils import Vector, Matrix

def create_capsule(length, radius, segments=16):
    """Generate capsule primitive (cylinder + hemispheres)"""
    bm = bmesh.new()
    
    # Cylinder body
    bmesh.ops.create_cylinder(
        bm, 
        cap_ends=False,
        radius=radius,
        depth=length,
        segments=segments
    )
    
    # Top hemisphere
    bmesh.ops.create_uvsphere(
        bm,
        u_segments=segments,
        v_segments=segments//2,
        radius=radius
    )
    # Transform to top
    bmesh.ops.translate(bm, vec=(0, 0, length/2))
    
    # Bottom hemisphere (mirrored)
    # ... similar construction
    
    return bm
```

### Geometry Components

| Body Part | Primitive | Vertices | Construction |
|-----------|-----------|----------|--------------|
| Torso | Box | 24 | `bmesh.ops.create_cube` |
| Limbs | Capsule | 128 | Cylinder + 2 hemispheres |
| Joints | UV Sphere | 32 | `bmesh.ops.create_uvsphere` |
| Head | UV Sphere | 64 | Higher res sphere |
| Hands/Feet | Box | 24 | Scaled cube |

### Construction Pipeline

```
1. Generate Armature
   └─> Create bone hierarchy
   └─> Set rest pose matrices
   └─> Apply roll corrections

2. Generate Geometry per Bone
   └─> Create primitive mesh
   └─> Parent to bone (automatic weights)
   └─> Apply smooth shading
   └─> Merge into single mesh (optional)

3. Apply Material
   └─> Create shader node tree
   └─> Assign base color
   └─> Enable backface culling

4. Validate Topology
   └─> Check manifold geometry
   └─> Verify vertex order
   └─> Calculate fingerprint hash
```

### Vertex Order Determinism

```python
def ensure_deterministic_mesh(mesh):
    """Guarantee consistent vertex ordering"""
    # Sort vertices by spatial position
    vertices = sorted(
        mesh.vertices,
        key=lambda v: (
            round(v.co.x, 6),
            round(v.co.y, 6),
            round(v.co.z, 6)
        )
    )
    
    # Rebuild mesh with sorted verts
    # ... reindex faces accordingly
    
    return mesh
```

---

## 📋 JSON INPUT SCHEMA

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "SyntheticActorGenerationRequest",
  "type": "object",
  "required": ["actor_type", "output_collection"],
  "properties": {
    "actor_type": {
      "type": "string",
      "enum": [
        "HUMANOID_BASE",
        "HUMANOID_STYLIZED",
        "QUADRUPED_BASE",
        "ABSTRACT_RIG"
      ],
      "description": "Type of synthetic actor to generate"
    },
    "actor_id": {
      "type": "string",
      "pattern": "^[A-Za-z0-9_-]+$",
      "description": "Unique identifier for this actor instance"
    },
    "output_collection": {
      "type": "string",
      "description": "Blender collection name to place actor"
    },
    "rest_pose": {
      "type": "string",
      "enum": ["T_POSE", "A_POSE", "NEUTRAL"],
      "default": "T_POSE"
    },
    "proportion_modifiers": {
      "type": "object",
      "properties": {
        "height_scale": {
          "type": "number",
          "minimum": 0.1,
          "maximum": 10.0,
          "default": 1.0
        },
        "head_scale": {
          "type": "number",
          "minimum": 0.5,
          "maximum": 3.0,
          "default": 1.0
        },
        "limb_length_scale": {
          "type": "number",
          "minimum": 0.5,
          "maximum": 2.0,
          "default": 1.0
        },
        "torso_scale": {
          "type": "number",
          "minimum": 0.5,
          "maximum": 2.0,
          "default": 1.0
        }
      }
    },
    "geometry_options": {
      "type": "object",
      "properties": {
        "merge_meshes": {
          "type": "boolean",
          "default": true,
          "description": "Combine all body parts into single mesh"
        },
        "subdivision_level": {
          "type": "integer",
          "minimum": 0,
          "maximum": 3,
          "default": 0
        },
        "vertex_count_target": {
          "type": "string",
          "enum": ["LOW", "MEDIUM", "HIGH"],
          "default": "LOW"
        }
      }
    },
    "material_options": {
      "type": "object",
      "properties": {
        "base_color": {
          "type": "array",
          "items": {"type": "number", "minimum": 0, "maximum": 1},
          "minItems": 3,
          "maxItems": 3,
          "default": [0.5, 0.5, 0.5]
        },
        "enable_bone_colors": {
          "type": "boolean",
          "default": false,
          "description": "Color-code geometry by bone assignment"
        }
      }
    },
    "render_passes": {
      "type": "object",
      "properties": {
        "rgb": {"type": "boolean", "default": true},
        "depth": {"type": "boolean", "default": false},
        "normals": {"type": "boolean", "default": false},
        "object_id": {"type": "boolean", "default": false},
        "bone_id": {"type": "boolean", "default": false}
      }
    },
    "skeleton_variant": {
      "type": "string",
      "enum": ["STANDARD", "EXTENDED_SPINE", "DETAILED_HANDS", "FACIAL_RIG"],
      "default": "STANDARD"
    },
    "determinism_seed": {
      "type": "integer",
      "minimum": 0,
      "description": "Random seed for any procedural variation (if enabled)"
    },
    "metadata": {
      "type": "object",
      "description": "User-defined metadata attached to actor",
      "additionalProperties": true
    }
  }
}
```

### Example Input

```json
{
  "actor_type": "HUMANOID_BASE",
  "actor_id": "training_actor_001",
  "output_collection": "SyntheticActors",
  "rest_pose": "T_POSE",
  "proportion_modifiers": {
    "height_scale": 1.0,
    "head_scale": 1.0,
    "limb_length_scale": 1.0,
    "torso_scale": 1.0
  },
  "geometry_options": {
    "merge_meshes": true,
    "subdivision_level": 0,
    "vertex_count_target": "LOW"
  },
  "material_options": {
    "base_color": [0.5, 0.5, 0.5],
    "enable_bone_colors": false
  },
  "render_passes": {
    "rgb": true,
    "depth": true,
    "normals": true,
    "object_id": true,
    "bone_id": true
  },
  "skeleton_variant": "STANDARD",
  "determinism_seed": 42,
  "metadata": {
    "purpose": "locomotion_dataset",
    "frame_range": [0, 240],
    "target_fps": 30
  }
}
```

---

## 📤 JSON OUTPUT SCHEMA

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "SyntheticActorGenerationResult",
  "type": "object",
  "required": ["status", "actor_id", "actor_type"],
  "properties": {
    "status": {
      "type": "string",
      "enum": ["SUCCESS", "FAILED", "PARTIAL"]
    },
    "actor_id": {
      "type": "string",
      "description": "Unique identifier for this actor"
    },
    "actor_type": {
      "type": "string"
    },
    "blender_objects": {
      "type": "object",
      "properties": {
        "armature": {
          "type": "string",
          "description": "Blender object name of armature"
        },
        "mesh": {
          "type": "string",
          "description": "Blender object name of geometry"
        },
        "collection": {
          "type": "string",
          "description": "Parent collection name"
        }
      }
    },
    "skeleton_definition": {
      "type": "object",
      "properties": {
        "bone_count": {"type": "integer"},
        "bone_names": {
          "type": "array",
          "items": {"type": "string"}
        },
        "bone_hierarchy": {
          "type": "object",
          "description": "Parent-child relationships",
          "additionalProperties": {
            "type": "array",
            "items": {"type": "string"}
          }
        },
        "rest_pose_matrices": {
          "type": "object",
          "description": "4x4 matrices per bone (world space)",
          "additionalProperties": {
            "type": "array",
            "items": {"type": "number"},
            "minItems": 16,
            "maxItems": 16
          }
        },
        "bone_lengths": {
          "type": "object",
          "description": "Length in Blender units per bone",
          "additionalProperties": {"type": "number"}
        }
      }
    },
    "geometry_stats": {
      "type": "object",
      "properties": {
        "vertex_count": {"type": "integer"},
        "face_count": {"type": "integer"},
        "triangle_count": {"type": "integer"},
        "edge_count": {"type": "integer"},
        "is_manifold": {"type": "boolean"},
        "bounding_box": {
          "type": "object",
          "properties": {
            "min": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3},
            "max": {"type": "array", "items": {"type": "number"}, "minItems": 3, "maxItems": 3}
          }
        }
      }
    },
    "material_setup": {
      "type": "object",
      "properties": {
        "material_name": {"type": "string"},
        "shader_type": {"type": "string"},
        "base_color": {"type": "array", "items": {"type": "number"}}
      }
    },
    "render_pass_outputs": {
      "type": "object",
      "description": "Setup information for enabled render passes",
      "additionalProperties": {
        "type": "object",
        "properties": {
          "node_setup": {"type": "string"},
          "output_socket": {"type": "string"}
        }
      }
    },
    "actor_fingerprint": {
      "type": "string",
      "description": "SHA256 hash of actor configuration for determinism verification"
    },
    "generation_timestamp": {
      "type": "string",
      "format": "date-time"
    },
    "generation_time_ms": {
      "type": "number",
      "description": "Time taken to generate actor"
    },
    "validation_results": {
      "type": "object",
      "properties": {
        "topology_valid": {"type": "boolean"},
        "skeleton_valid": {"type": "boolean"},
        "weights_valid": {"type": "boolean"},
        "errors": {"type": "array", "items": {"type": "string"}},
        "warnings": {"type": "array", "items": {"type": "string"}}
      }
    },
    "compatibility_exports": {
      "type": "object",
      "description": "Bone name mappings for other platforms",
      "properties": {
        "mixamo_mapping": {"type": "object"},
        "ue5_mapping": {"type": "object"},
        "unity_mecanim_mapping": {"type": "object"}
      }
    }
  }
}
```

### Example Output

```json
{
  "status": "SUCCESS",
  "actor_id": "training_actor_001",
  "actor_type": "HUMANOID_BASE",
  "blender_objects": {
    "armature": "Armature_training_actor_001",
    "mesh": "Mesh_training_actor_001",
    "collection": "SyntheticActors"
  },
  "skeleton_definition": {
    "bone_count": 21,
    "bone_names": ["Root", "Pelvis", "Spine_01", "..."],
    "bone_hierarchy": {
      "Root": ["Pelvis"],
      "Pelvis": ["Spine_01", "Thigh_L", "Thigh_R"],
      "...": []
    },
    "rest_pose_matrices": {
      "Root": [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1],
      "...": []
    },
    "bone_lengths": {
      "Spine_01": 0.25,
      "UpperArm_L": 0.35,
      "...": 0.0
    }
  },
  "geometry_stats": {
    "vertex_count": 2048,
    "face_count": 1920,
    "triangle_count": 3840,
    "edge_count": 3968,
    "is_manifold": true,
    "bounding_box": {
      "min": [-0.5, -0.5, 0.0],
      "max": [0.5, 0.5, 1.8]
    }
  },
  "actor_fingerprint": "a3f5e8d9c2b1...",
  "generation_timestamp": "2026-01-04T10:30:00Z",
  "generation_time_ms": 145.3,
  "validation_results": {
    "topology_valid": true,
    "skeleton_valid": true,
    "weights_valid": true,
    "errors": [],
    "warnings": []
  }
}
```

---

## 🐍 BLENDER PYTHON IMPLEMENTATION

### Core Module Structure

```python
# synthetic_actor_module.py

import bpy
import bmesh
import json
import hashlib
from mathutils import Vector, Matrix, Euler
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime

@dataclass
class BoneDefinition:
    """Single bone specification"""
    name: str
    parent: Optional[str]
    head: Vector  # Local position
    tail: Vector
    roll: float = 0.0
    length: float = 0.0

@dataclass
class ActorConfig:
    """Parsed actor generation configuration"""
    actor_type: str
    actor_id: str
    output_collection: str
    rest_pose: str = "T_POSE"
    proportion_modifiers: Dict = None
    geometry_options: Dict = None
    material_options: Dict = None
    render_passes: Dict = None
    skeleton_variant: str = "STANDARD"
    determinism_seed: int = 42
    metadata: Dict = None

class SyntheticActorModule:
    """
    Procedural actor generation system for ML dataset creation.
    
    Generates clean, deterministic character rigs for:
    - Motion capture datasets
    - Pose libraries
    - Segmentation training
    - Camera training data
    """
    
    VERSION = "1.0.0"
    SUPPORTED_TYPES = [
        "HUMANOID_BASE",
        "HUMANOID_STYLIZED",
        "QUADRUPED_BASE",
        "ABSTRACT_RIG"
    ]
    
    def __init__(self):
        self.generated_actors = []
        self.bone_definitions = {}
        
    def generate_actor(self, config_json: str) -> Dict:
        """
        Main entry point for actor generation.
        
        Args:
            config_json: JSON string matching input schema
            
        Returns:
            Result dictionary matching output schema
        """
        start_time = datetime.now()
        
        # Parse and validate config
        config = self._parse_config(config_json)
        
        # Ensure collection exists
        collection = self._get_or_create_collection(config.output_collection)
        
        # Generate skeleton
        armature = self._generate_armature(config)
        
        # Generate geometry
        mesh = self._generate_geometry(config, armature)
        
        # Apply materials
        self._apply_materials(mesh, config)
        
        # Setup render passes
        self._setup_render_passes(mesh, config)
        
        # Validate result
        validation = self._validate_actor(armature, mesh)
        
        # Build output
        result = self._build_output(
            config, armature, mesh, validation,
            start_time
        )
        
        self.generated_actors.append(result)
        
        return result
    
    def _parse_config(self, config_json: str) -> ActorConfig:
        """Parse and validate JSON config"""
        data = json.loads(config_json)
        
        # Validate required fields
        if data["actor_type"] not in self.SUPPORTED_TYPES:
            raise ValueError(f"Unsupported actor type: {data['actor_type']}")
        
        return ActorConfig(
            actor_type=data["actor_type"],
            actor_id=data.get("actor_id", f"actor_{len(self.generated_actors)}"),
            output_collection=data["output_collection"],
            rest_pose=data.get("rest_pose", "T_POSE"),
            proportion_modifiers=data.get("proportion_modifiers", {}),
            geometry_options=data.get("geometry_options", {}),
            material_options=data.get("material_options", {}),
            render_passes=data.get("render_passes", {}),
            skeleton_variant=data.get("skeleton_variant", "STANDARD"),
            determinism_seed=data.get("determinism_seed", 42),
            metadata=data.get("metadata", {})
        )
    
    def _generate_armature(self, config: ActorConfig) -> bpy.types.Object:
        """Generate procedural skeleton"""
        # Get bone definitions for actor type
        bones = self._get_bone_definitions(config.actor_type, config)
        
        # Create armature
        armature = bpy.data.armatures.new(f"Armature_{config.actor_id}")
        armature_obj = bpy.data.objects.new(f"Armature_{config.actor_id}", armature)
        
        # Link to collection
        collection = bpy.data.collections[config.output_collection]
        collection.objects.link(armature_obj)
        
        # Enter edit mode to create bones
        bpy.context.view_layer.objects.active = armature_obj
        bpy.ops.object.mode_set(mode='EDIT')
        
        for bone_def in bones:
            bone = armature.edit_bones.new(bone_def.name)
            bone.head = bone_def.head
            bone.tail = bone_def.tail
            bone.roll = bone_def.roll
            
            if bone_def.parent:
                bone.parent = armature.edit_bones[bone_def.parent]
        
        bpy.ops.object.mode_set(mode='OBJECT')
        
        return armature_obj
    
    def _get_bone_definitions(
        self, 
        actor_type: str, 
        config: ActorConfig
    ) -> List[BoneDefinition]:
        """Generate bone definitions for actor type"""
        
        if actor_type == "HUMANOID_BASE":
            return self._define_humanoid_skeleton(config)
        elif actor_type == "HUMANOID_STYLIZED":
            return self._define_humanoid_skeleton(config, stylized=True)
        elif actor_type == "QUADRUPED_BASE":
            return self._define_quadruped_skeleton(config)
        elif actor_type == "ABSTRACT_RIG":
            return self._define_abstract_skeleton(config)
        else:
            raise ValueError(f"Unknown actor type: {actor_type}")
    
    def _define_humanoid_skeleton(
        self, 
        config: ActorConfig,
        stylized: bool = False
    ) -> List[BoneDefinition]:
        """Define humanoid biped skeleton"""
        
        # Get proportion modifiers
        mods = config.proportion_modifiers or {}
        height_scale = mods.get("height_scale", 1.0)
        limb_scale = mods.get("limb_length_scale", 1.0)
        
        if stylized:
            height_scale *= 0.67
            limb_scale *= 0.7
        
        bones = []
        
        # Root
        bones.append(BoneDefinition(
            name="Root",
            parent=None,
            head=Vector((0, 0, 0)),
            tail=Vector((0, 0, 0.1))
        ))
        
        # Pelvis
        bones.append(BoneDefinition(
            name="Pelvis",
            parent="Root",
            head=Vector((0, 0, 0.95 * height_scale)),
            tail=Vector((0, 0, 1.05 * height_scale))
        ))
        
        # Spine chain
        spine_height = 0.25 * height_scale
        bones.append(BoneDefinition(
            name="Spine_01",
            parent="Pelvis",
            head=Vector((0, 0, 1.05 * height_scale)),
            tail=Vector((0, 0, 1.05 * height_scale + spine_height))
        ))
        
        bones.append(BoneDefinition(
            name="Spine_02",
            parent="Spine_01",
            head=Vector((0, 0, 1.05 * height_scale + spine_height)),
            tail=Vector((0, 0, 1.05 * height_scale + spine_height * 2))
        ))
        
        # ... Continue with full skeleton definition
        
        return bones
    
    def _generate_geometry(
        self, 
        config: ActorConfig,
        armature: bpy.types.Object
    ) -> bpy.types.Object:
        """Generate procedural geometry for actor"""
        
        mesh = bpy.data.meshes.new(f"Mesh_{config.actor_id}")
        mesh_obj = bpy.data.objects.new(f"Mesh_{config.actor_id}", mesh)
        
        # Link to collection
        collection = bpy.data.collections[config.output_collection]
        collection.objects.link(mesh_obj)
        
        # Build geometry per bone
        bm = bmesh.new()
        
        for bone in armature.data.bones:
            bone_geom = self._create_bone_geometry(bone, config)
            bm.from_mesh(bone_geom)
        
        bm.to_mesh(mesh)
        bm.free()
        
        # Parent to armature with automatic weights
        mesh_obj.parent = armature
        mesh_obj.parent_type = 'ARMATURE'
        
        # Apply modifiers
        modifier = mesh_obj.modifiers.new(type='ARMATURE', name='Armature')
        modifier.object = armature
        
        return mesh_obj
    
    def _create_bone_geometry(
        self, 
        bone: bpy.types.Bone,
        config: ActorConfig
    ) -> bpy.types.Mesh:
        """Create procedural geometry for single bone"""
        
        length = bone.length
        radius = 0.05  # Base radius
        
        # Create capsule primitive
        bm = bmesh.new()
        
        # Cylinder body
        bmesh.ops.create_cone(
            bm,
            cap_ends=False,
            segments=16,
            radius1=radius,
            radius2=radius,
            depth=length
        )
        
        # Top sphere joint
        result = bmesh.ops.create_uvsphere(
            bm,
            u_segments=16,
            v_segments=8,
            radius=radius * 1.2
        )
        
        bmesh.ops.translate(
            bm,
            verts=result['verts'],
            vec=(0, 0, length / 2)
        )
        
        # Convert to mesh
        mesh = bpy.data.meshes.new(f"temp_{bone.name}")
        bm.to_mesh(mesh)
        bm.free()
        
        return mesh
    
    def _apply_materials(
        self,
        mesh_obj: bpy.types.Object,
        config: ActorConfig
    ):
        """Apply procedural materials"""
        
        mat_opts = config.material_options or {}
        base_color = mat_opts.get("base_color", [0.5, 0.5, 0.5])
        
        # Create material
        mat = bpy.data.materials.new(f"Material_{config.actor_id}")
        mat.use_nodes = True
        
        nodes = mat.node_tree.nodes
        nodes.clear()
        
        # Add shader nodes
        output = nodes.new('ShaderNodeOutputMaterial')
        shader = nodes.new('ShaderNodeBsdfPrincipled')
        
        shader.inputs['Base Color'].default_value = (*base_color, 1.0)
        shader.inputs['Roughness'].default_value = 1.0
        shader.inputs['Specular'].default_value = 0.0
        
        mat.node_tree.links.new(shader.outputs['BSDF'], output.inputs['Surface'])
        
        # Assign to mesh
        if mesh_obj.data.materials:
            mesh_obj.data.materials[0] = mat
        else:
            mesh_obj.data.materials.append(mat)
    
    def _setup_render_passes(
        self,
        mesh_obj: bpy.types.Object,
        config: ActorConfig
    ):
        """Setup render pass outputs"""
        
        passes = config.render_passes or {}
        
        scene = bpy.context.scene
        scene.use_nodes = True
        nodes = scene.node_tree.nodes
        
        # Enable view layer passes
        view_layer = bpy.context.view_layer
        
        if passes.get("depth"):
            view_layer.use_pass_z = True
        
        if passes.get("normals"):
            view_layer.use_pass_normal = True
        
        if passes.get("object_id"):
            view_layer.use_pass_object_index = True
            mesh_obj.pass_index = 1
    
    def _validate_actor(
        self,
        armature: bpy.types.Object,
        mesh: bpy.types.Object
    ) -> Dict:
        """Validate generated actor"""
        
        errors = []
        warnings = []
        
        # Check topology
        topology_valid = self._check_manifold(mesh)
        if not topology_valid:
            errors.append("Mesh is not manifold")
        
        # Check skeleton
        skeleton_valid = len(armature.data.bones) > 0
        if not skeleton_valid:
            errors.append("Skeleton has no bones")
        
        # Check weights
        weights_valid = self._check_weights(mesh)
        if not weights_valid:
            warnings.append("Some vertices have no weight assignment")
        
        return {
            "topology_valid": topology_valid,
            "skeleton_valid": skeleton_valid,
            "weights_valid": weights_valid,
            "errors": errors,
            "warnings": warnings
        }
    
    def _check_manifold(self, mesh_obj: bpy.types.Object) -> bool:
        """Check if mesh is manifold"""
        bm = bmesh.new()
        bm.from_mesh(mesh_obj.data)
        
        # Check for non-manifold edges
        non_manifold = [e for e in bm.edges if not e.is_manifold]
        
        bm.free()
        return len(non_manifold) == 0
    
    def _check_weights(self, mesh_obj: bpy.types.Object) -> bool:
        """Check vertex weight assignment"""
        # Implementation for weight validation
        return True
    
    def _build_output(
        self,
        config: ActorConfig,
        armature: bpy.types.Object,
        mesh: bpy.types.Object,
        validation: Dict,
        start_time: datetime
    ) -> Dict:
        """Build output JSON result"""
        
        # Calculate generation time
        gen_time = (datetime.now() - start_time).total_seconds() * 1000
        
        # Extract skeleton definition
        skeleton_def = self._extract_skeleton_definition(armature)
        
        # Extract geometry stats
        geom_stats = self._extract_geometry_stats(mesh)
        
        # Calculate fingerprint
        fingerprint = self._calculate_fingerprint(config, skeleton_def)
        
        result = {
            "status": "SUCCESS" if not validation["errors"] else "FAILED",
            "actor_id": config.actor_id,
            "actor_type": config.actor_type,
            "blender_objects": {
                "armature": armature.name,
                "mesh": mesh.name,
                "collection": config.output_collection
            },
            "skeleton_definition": skeleton_def,
            "geometry_stats": geom_stats,
            "actor_fingerprint": fingerprint,
            "generation_timestamp": datetime.now().isoformat(),
            "generation_time_ms": gen_time,
            "validation_results": validation
        }
        
        return result
    
    def _extract_skeleton_definition(
        self,
        armature: bpy.types.Object
    ) -> Dict:
        """Extract skeleton hierarchy and rest pose"""
        
        bone_names = [bone.name for bone in armature.data.bones]
        
        bone_hierarchy = {}
        for bone in armature.data.bones:
            children = [child.name for child in bone.children]
            bone_hierarchy[bone.name] = children
        
        rest_pose_matrices = {}
        for bone in armature.pose.bones:
            matrix = bone.matrix.copy()
            rest_pose_matrices[bone.name] = [
                val for row in matrix for val in row
            ]
        
        bone_lengths = {
            bone.name: bone.length
            for bone in armature.data.bones
        }
        
        return {
            "bone_count": len(bone_names),
            "bone_names": bone_names,
            "bone_hierarchy": bone_hierarchy,
            "rest_pose_matrices": rest_pose_matrices,
            "bone_lengths": bone_lengths
        }
    
    def _extract_geometry_stats(self, mesh_obj: bpy.types.Object) -> Dict:
        """Extract mesh statistics"""
        
        mesh = mesh_obj.data
        
        # Calculate bounding box
        bbox_corners = [mesh_obj.matrix_world @ Vector(corner) for corner in mesh_obj.bound_box]
        bbox_min = Vector((
            min(v.x for v in bbox_corners),
            min(v.y for v in bbox_corners),
            min(v.z for v in bbox_corners)
        ))
        bbox_max = Vector((
            max(v.x for v in bbox_corners),
            max(v.y for v in bbox_corners),
            max(v.z for v in bbox_corners)
        ))
        
        return {
            "vertex_count": len(mesh.vertices),
            "face_count": len(mesh.polygons),
            "triangle_count": sum(len(poly.vertices) - 2 for poly in mesh.polygons),
            "edge_count": len(mesh.edges),
            "is_manifold": self._check_manifold(mesh_obj),
            "bounding_box": {
                "min": list(bbox_min),
                "max": list(bbox_max)
            }
        }
    
    def _calculate_fingerprint(
        self,
        config: ActorConfig,
        skeleton_def: Dict
    ) -> str:
        """Calculate deterministic fingerprint hash"""
        
        # Create deterministic string representation
        fingerprint_data = {
            "actor_type": config.actor_type,
            "skeleton_variant": config.skeleton_variant,
            "bone_count": skeleton_def["bone_count"],
            "bone_names": sorted(skeleton_def["bone_names"]),
            "proportion_modifiers": config.proportion_modifiers,
            "seed": config.determinism_seed
        }
        
        fingerprint_str = json.dumps(fingerprint_data, sort_keys=True)
        return hashlib.sha256(fingerprint_str.encode()).hexdigest()

# ========================================
# UTILITY FUNCTIONS
# ========================================

def create_capsule_primitive(length: float, radius: float, segments: int = 16) -> bmesh.types.BMesh:
    """Generate capsule primitive"""
    bm = bmesh.new()
    
    # Cylinder body
    bmesh.ops.create_cone(
        bm,
        cap_ends=False,
        segments=segments,
        radius1=radius,
        radius2=radius,
        depth=length
    )
    
    # Top hemisphere
    result_top = bmesh.ops.create_uvsphere(
        bm,
        u_segments=segments,
        v_segments=segments // 2,
        radius=radius
    )
    bmesh.ops.translate(bm, verts=result_top['verts'], vec=(0, 0, length / 2))
    
    # Bottom hemisphere
    result_bottom = bmesh.ops.create_uvsphere(
        bm,
        u_segments=segments,
        v_segments=segments // 2,
        radius=radius
    )
    bmesh.ops.translate(bm, verts=result_bottom['verts'], vec=(0, 0, -length / 2))
    
    return bm

# ========================================
# HEADLESS EXECUTION
# ========================================

def run_headless(config_file_path: str, output_file_path: str):
    """Run module in headless mode"""
    
    # Load config
    with open(config_file_path, 'r') as f:
        config_json = f.read()
    
    # Generate actor
    module = SyntheticActorModule()
    result = module.generate_actor(config_json)
    
    # Write result
    with open(output_file_path, 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"Actor generated: {result['actor_id']}")
    print(f"Status: {result['status']}")
    print(f"Generation time: {result['generation_time_ms']:.2f}ms")

if __name__ == "__main__":
    import sys
    if len(sys.argv) == 3:
        run_headless(sys.argv[1], sys.argv[2])
```

---

## 🔄 EXAMPLE WORKFLOWS

### Workflow 1: Single Actor Generation

```python
# workflow_single_actor.py

from synthetic_actor_module import SyntheticActorModule
import json

# Define configuration
config = {
    "actor_type": "HUMANOID_BASE",
    "actor_id": "training_actor_001",
    "output_collection": "ML_Dataset_Actors",
    "rest_pose": "T_POSE",
    "geometry_options": {
        "merge_meshes": True,
        "subdivision_level": 0
    },
    "render_passes": {
        "rgb": True,
        "depth": True,
        "normals": True
    }
}

# Generate actor
module = SyntheticActorModule()
result = module.generate_actor(json.dumps(config))

# Print summary
print(f"Generated: {result['actor_id']}")
print(f"Bones: {result['skeleton_definition']['bone_count']}")
print(f"Vertices: {result['geometry_stats']['vertex_count']}")
```

### Workflow 2: Batch Actor Generation

```python
# workflow_batch_generation.py

from synthetic_actor_module import SyntheticActorModule
import json

module = SyntheticActorModule()

# Generate multiple actor types
actor_types = [
    "HUMANOID_BASE",
    "HUMANOID_STYLIZED",
    "QUADRUPED_BASE"
]

results = []

for idx, actor_type in enumerate(actor_types):
    config = {
        "actor_type": actor_type,
        "actor_id": f"batch_actor_{idx:03d}",
        "output_collection": "Batch_Actors",
        "rest_pose": "T_POSE"
    }
    
    result = module.generate_actor(json.dumps(config))
    results.append(result)
    
    print(f"Generated {actor_type}: {result['generation_time_ms']:.2f}ms")

# Export batch manifest
manifest = {
    "batch_id": "batch_001",
    "actor_count": len(results),
    "actors": [r["actor_id"] for r in results]
}

with open("batch_manifest.json", "w") as f:
    json.dump(manifest, f, indent=2)
```

### Workflow 3: Integration with Pose Library

```python
# workflow_pose_application.py

from synthetic_actor_module import SyntheticActorModule
import bpy
import json

# Generate actor
module = SyntheticActorModule()
config = {
    "actor_type": "HUMANOID_BASE",
    "actor_id": "pose_test_actor",
    "output_collection": "Pose_Testing"
}

result = module.generate_actor(json.dumps(config))

# Get armature object
armature_name = result['blender_objects']['armature']
armature_obj = bpy.data.objects[armature_name]

# Apply pose from library
pose_library = bpy.data.actions["PoseLibrary_Locomotion"]
armature_obj.animation_data_create()
armature_obj.animation_data.action = pose_library

# Step through frames
for frame in range(1, 241):
    bpy.context.scene.frame_set(frame)
    
    # Export pose data
    pose_data = {
        "frame": frame,
        "bone_transforms": {}
    }
    
    for bone in armature_obj.pose.bones:
        pose_data["bone_transforms"][bone.name] = {
            "location": list(bone.location),
            "rotation_quaternion": list(bone.rotation_quaternion),
            "scale": list(bone.scale)
        }
    
    # Save pose snapshot
    with open(f"pose_frame_{frame:04d}.json", "w") as f:
        json.dump(pose_data, f)
```

---

## 🔌 EXTENSION HOOKS

### Hook 1: Custom Actor Type Plugin

```python
# extension_custom_actor.py

from synthetic_actor_module import SyntheticActorModule, BoneDefinition
from mathutils import Vector

class CustomActorExtension:
    """
    Extension interface for custom actor types.
    Allows external plugins to define new actor variants.
    """
    
    @staticmethod
    def register_actor_type(
        module: SyntheticActorModule,
        type_name: str,
        skeleton_generator_func
    ):
        """Register new actor type"""
        module.SUPPORTED_TYPES.append(type_name)
        module.custom_skeleton_generators[type_name] = skeleton_generator_func

# Example: Spider-like creature
def generate_spider_skeleton(config) -> List[BoneDefinition]:
    bones = []
    
    # Central body
    bones.append(BoneDefinition(
        name="Root",
        parent=None,
        head=Vector((0, 0, 0.5)),
        tail=Vector((0, 0, 0.6))
    ))
    
    # 8 legs (procedural)
    for leg_idx in range(8):
        angle = (leg_idx / 8) * 3.14159 * 2
        
        # Leg chain
        for segment in range(3):
            bone_name = f"Leg_{leg_idx:02d}_Segment_{segment:02d}"
            # ... define bone positions
    
    return bones

# Register with module
module = SyntheticActorModule()
CustomActorExtension.register_actor_type(
    module,
    "SPIDER_BASE",
    generate_spider_skeleton
)
```

### Hook 2: ML Dataset Export Bridge

```python
# extension_ml_dataset.py

import json
import numpy as np

class MLDatasetExporter:
    """
    Export synthetic actors to ML training formats:
    - TFRecord
    - HDF5
    - PyTorch Dataset
    """
    
    def __init__(self, module: SyntheticActorModule):
        self.module = module
    
    def export_pose_dataset(
        self,
        actor_id: str,
        frame_range: tuple,
        output_path: str,
        format: str = "hdf5"
    ):
        """Export pose sequence as ML dataset"""
        
        # Get actor result
        actor_result = self._find_actor(actor_id)
        
        # Extract pose data per frame
        dataset = {
            "poses": [],
            "bone_positions": [],
            "bone_rotations": [],
            "metadata": actor_result["skeleton_definition"]
        }
        
        for frame in range(frame_range[0], frame_range[1]):
            pose_data = self._extract_frame_pose(actor_id, frame)
            dataset["poses"].append(pose_data)
        
        # Export to format
        if format == "hdf5":
            self._export_hdf5(dataset, output_path)
        elif format == "tfrecord":
            self._export_tfrecord(dataset, output_path)
        elif format == "pytorch":
            self._export_pytorch(dataset, output_path)
    
    def _export_hdf5(self, dataset, path):
        """Export to HDF5 format"""
        import h5py
        
        with h5py.File(path, 'w') as f:
            f.create_dataset('poses', data=np.array(dataset['poses']))
            f.attrs['metadata'] = json.dumps(dataset['metadata'])
```

### Hook 3: PixelSynth Capture Integration

```python
# extension_pixelsynth_capture.py

class PixelSynthCaptureHook:
    """
    Bridge between SyntheticActorModule and PixelSynthCaptureModule.
    Automatically feeds actors to sprite capture pipeline.
    """
    
    def __init__(
        self,
        actor_module: SyntheticActorModule,
        capture_module  # PixelSynthCaptureModule instance
    ):
        self.actor_module = actor_module
        self.capture_module = capture_module
    
    def generate_and_capture(
        self,
        actor_config: dict,
        capture_config: dict
    ) -> dict:
        """Generate actor and immediately capture sprites"""
        
        # Generate actor
        actor_result = self.actor_module.generate_actor(
            json.dumps(actor_config)
        )
        
        # Configure capture for this actor
        capture_config["target_object"] = actor_result["blender_objects"]["mesh"]
        capture_config["armature_object"] = actor_result["blender_objects"]["armature"]
        
        # Run capture
        sprite_result = self.capture_module.capture_sprite_sheet(
            json.dumps(capture_config)
        )
        
        # Combine results
        combined = {
            "actor": actor_result,
            "sprites": sprite_result,
            "pipeline": "synthetic_to_sprite"
        }
        
        return combined
```

### Hook 4: Game Engine Validation

```python
# extension_engine_validation.py

class EngineValidationHook:
    """
    Validate synthetic actors for game engine compatibility.
    Checks skeleton, naming, and export readiness.
    """
    
    ENGINE_SPECS = {
        "unreal": {
            "max_bones": 256,
            "max_influences": 4,
            "required_root": "Root",
            "coordinate_system": "Z_UP"
        },
        "unity": {
            "max_bones": 256,
            "max_influences": 4,
            "required_root": "Root",
            "coordinate_system": "Y_UP"
        },
        "godot": {
            "max_bones": 256,
            "max_influences": 4,
            "required_root": "Skeleton",
            "coordinate_system": "Y_UP"
        }
    }
    
    def validate_for_engine(
        self,
        actor_result: dict,
        target_engine: str
    ) -> dict:
        """Validate actor compatibility"""
        
        spec = self.ENGINE_SPECS[target_engine]
        issues = []
        warnings = []
        
        # Check bone count
        bone_count = actor_result["skeleton_definition"]["bone_count"]
        if bone_count > spec["max_bones"]:
            issues.append(f"Bone count {bone_count} exceeds {spec['max_bones']}")
        
        # Check root naming
        bone_names = actor_result["skeleton_definition"]["bone_names"]
        if spec["required_root"] not in bone_names:
            warnings.append(f"Root bone should be named '{spec['required_root']}'")
        
        # Check coordinate system
        # ... validation logic
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "warnings": warnings,
            "target_engine": target_engine
        }
    
    def export_for_engine(
        self,
        actor_result: dict,
        target_engine: str,
        output_path: str
    ):
        """Export actor in engine-specific format"""
        
        if target_engine == "unreal":
            self._export_fbx(actor_result, output_path, z_up=True)
        elif target_engine == "unity":
            self._export_fbx(actor_result, output_path, z_up=False)
        elif target_engine == "godot":
            self._export_gltf(actor_result, output_path)
```

---

## ✅ VALIDATION & QA CHECKLIST

### Pre-Generation Validation
- [ ] Config JSON validates against schema
- [ ] Actor type is supported
- [ ] Proportion modifiers are within bounds
- [ ] Determinism seed is set (if reproducibility needed)
- [ ] Output collection exists or can be created

### Post-Generation Validation
- [ ] Armature created successfully
- [ ] All bones have valid hierarchy
- [ ] Mesh geometry is manifold
- [ ] All vertices have weight assignment
- [ ] Materials applied correctly
- [ ] Render passes configured (if requested)
- [ ] Fingerprint hash calculated
- [ ] Output JSON matches schema

### Integration Testing
- [ ] Actor can be posed via Blender animation
- [ ] Actor exports to FBX cleanly
- [ ] Actor compatible with PixelSynthCapture
- [ ] Actor validates against engine specs
- [ ] Batch generation produces consistent results
- [ ] Determinism: Same config = same fingerprint

---

## 🚀 PERFORMANCE TARGETS

| Actor Type | Generation Time | Vertex Count | Bone Count |
|------------|----------------|--------------|------------|
| HUMANOID_BASE | < 200ms | 2,000-4,000 | 21 |
| HUMANOID_STYLIZED | < 180ms | 1,500-3,000 | 21 |
| QUADRUPED_BASE | < 220ms | 2,500-5,000 | 25 |
| ABSTRACT_RIG | < 100ms | 500-2,000 | Variable |

**Batch Processing:** 
- 100 actors in < 15 seconds
- Headless mode supported
- Multi-threaded capable (external orchestration)

---

## 📚 REFERENCES & STANDARDS

### Skeleton Standards
- Mixamo Standard Skeleton
- Unreal Engine 5 Mannequin
- Unity Humanoid Avatar
- Blender Rigify Conventions

### ML Dataset Formats
- SMPL (Skinned Multi-Person Linear Model)
- COCO Keypoints
- OpenPose Format
- MediaPipe Pose

### Render Pass Conventions
- RGB: Standard color
- Depth: Normalized Z-buffer (0-1)
- Normals: World-space normals (-1 to 1)
- Object ID: Integer per-object mask
- Bone ID: Per-vertex bone influence visualization

---

## 🏗️ ROADMAP

### Phase 1: Core Implementation ✅
- [x] Design specification complete
- [ ] Core module implementation
- [ ] Basic actor types (HUMANOID_BASE, QUADRUPED_BASE)
- [ ] JSON I/O schemas
- [ ] Unit tests

### Phase 2: Extension System
- [ ] Custom actor type plugins
- [ ] ML dataset export hooks
- [ ] PixelSynth integration
- [ ] Engine validation hooks

### Phase 3: Advanced Features
- [ ] Facial rig support
- [ ] Detailed hand rigs
- [ ] Dynamic topology (LOD levels)
- [ ] Procedural variation (within determinism)

### Phase 4: Production Optimization
- [ ] Batch processing pipeline
- [ ] Distributed generation
- [ ] Asset caching system
- [ ] Performance profiling

---

## 📞 MODULE INTERFACE SUMMARY

```python
# Quick Reference

from synthetic_actor_module import SyntheticActorModule

module = SyntheticActorModule()

# Generate single actor
result = module.generate_actor(config_json_string)

# Access generated objects
armature_name = result["blender_objects"]["armature"]
mesh_name = result["blender_objects"]["mesh"]

# Extract skeleton data
bone_hierarchy = result["skeleton_definition"]["bone_hierarchy"]
rest_pose = result["skeleton_definition"]["rest_pose_matrices"]

# Verify determinism
fingerprint = result["actor_fingerprint"]

# Check validation
if result["validation_results"]["topology_valid"]:
    print("Actor is manifold and ready")
```

---

**END OF DESIGN SPECIFICATION**

This module is designed for **production-grade ML dataset generation**.  
It is **deterministic**, **IP-clean**, and **skeleton-first**.

Ready for implementation in the MaySkull + Blender Agent environment.
