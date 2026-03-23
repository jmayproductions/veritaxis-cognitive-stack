# Motion Canon Philosophy & Ground Truth Architecture

## The Pose Library + Ground Truth System

**Version:** 1.0.0  
**System:** MaySkull + Blender Agent Ecosystem  
**Author:** Principal Motion Systems Architect

---

## 🧠 Core Philosophy

### Animation is NOT Keyframes

Animation is a **sequence of canonical poses observed through time**.

This is not a philosophical distinction—it's an architectural one. When you treat animation as keyframes, you're storing:
- Interpolation curves
- Timing data
- Editor-specific metadata
- Implicit assumptions

When you treat animation as **canonical poses**, you're storing:
- Pure bone transforms
- Semantic meaning
- Machine-readable truth
- Reproducible data

### Ground Truth is NOT Inferred

Ground truth is **emitted directly from the source of motion**.

Every other approach is reconstruction. Reconstruction introduces:
- Estimation error
- Model assumptions
- Confidence intervals
- Information loss

Direct emission provides:
- Perfect accuracy
- Complete information
- Deterministic reproduction
- Hash-verifiable integrity

---

## 📐 Pose Taxonomy

### 1️⃣ STATIC POSES

Single-frame reference poses with complete meaning at a single instant.

| Pose ID | Category | Purpose |
|---------|----------|---------|
| `T_Pose` | Reference | Calibration, bind pose, skeleton validation |
| `A_Pose` | Reference | Improved shoulder deformation, engine import |
| `Idle_A` | Static | Default standing state, weight left |
| `Idle_B` | Static | Alternate standing, weight right |
| `Hit_Forward` | Static | Damage reaction, impact response |
| `Hit_Back` | Static | Knockback reaction |
| `Jump_Start` | Static | Anticipation, crouch before jump |
| `Jump_Apex` | Static | Maximum height, extended body |
| `Land` | Static | Ground contact recovery |

### 2️⃣ PHASED MOTIONS

Multi-pose sequences with phase labels. Each phase is a key moment in the motion cycle.

**Walk Cycle Phases:**
```
Contact → Pass → Up → Down → [repeat]
```

| Phase | Description | Flags |
|-------|-------------|-------|
| `contact_left` | Left heel strike, maximum stride | `ground_contact` |
| `pass_left` | Right leg passing through | - |
| `up_left` | Left leg supporting, right lifting | - |
| `down_left` | Right leg descending | - |
| `contact_right` | Mirror of contact_left | `ground_contact` |

**Attack Phases:**
```
Windup → Strike → Impact → Recover
```

| Phase | Description | Flags |
|-------|-------------|-------|
| `windup` | Energy gathering, anticipation | `anticipation` |
| `strike` | Active motion toward target | - |
| `impact` | Contact moment | `impact` |
| `recover` | Return to neutral | `follow_through` |

### 3️⃣ ABSTRACT POSES

Machine learning generalization poses. Not meant for direct animation playback.

| Pose ID | Purpose |
|---------|---------|
| `Balance_Left` | Weight distribution training |
| `Balance_Right` | Mirror training data |
| `Reach_Forward` | Arm extension limits |
| `Crouch_Depth` | Leg bend range testing |

---

## 🔢 Pose Representation Format

### Bone Transform Structure

Every pose is defined as a collection of bone transforms, each containing:

```json
{
  "bone_name": "LeftArm",
  "rotation": [0.96, 0.0, 0.1, 0.26],
  "rotation_mode": "quaternion",
  "coordinate_space": "local",
  "location": [0.0, 0.0, 0.0],
  "scale": [1.0, 1.0, 1.0],
  "constraints": []
}
```

### Critical Rules

1. **Quaternion is canonical** - Always use quaternion for rotation (w, x, y, z order)
2. **Local space by default** - Transforms are relative to parent bone
3. **No baked curves** - No time interpolation inside pose definitions
4. **Explicit everything** - No implicit defaults, all values stated
5. **Normalized quaternions** - All quaternions must be unit quaternions

### Rotation Mode Support

| Mode | Format | Use Case |
|------|--------|----------|
| `quaternion` | `[w, x, y, z]` | **Default**, interpolation-safe |
| `euler_xyz` | `[x, y, z]` radians | Engine compatibility |
| `axis_angle` | `[x, y, z, angle]` | Programmatic generation |

---

## 📊 Ground Truth Schema

### Frame-Level Data

Every captured frame emits:

```
┌─────────────────────────────────────────┐
│             FRAME GROUND TRUTH          │
├─────────────────────────────────────────┤
│ Frame Index: 0                          │
│ Timestamp: 0.0s                         │
│ Sequence ID: seq_20260104_001           │
│ Scene: MotionCapture_Studio             │
├─────────────────────────────────────────┤
│ ACTORS                                  │
│ ├── Actor ID: synth_humanoid_001        │
│ │   ├── Skeleton: humanoid_base_65      │
│ │   ├── Pose ID: Walk_Contact_Left      │
│ │   ├── Motion Phase: contact_left      │
│ │   └── Bones: [22 entries]             │
│ └── [additional actors...]              │
├─────────────────────────────────────────┤
│ CAMERAS                                 │
│ ├── Camera ID: cam_front_001            │
│ │   ├── Intrinsics (K matrix)           │
│ │   ├── Extrinsics (view matrix)        │
│ │   └── Projection matrix               │
│ └── [additional cameras...]             │
├─────────────────────────────────────────┤
│ RENDER METADATA                         │
│ ├── Resolution: 1280x720                │
│ ├── Engine: CYCLES                      │
│ └── Passes: [rgb, depth, normal, seg]   │
├─────────────────────────────────────────┤
│ DETERMINISM                             │
│ ├── Frame Hash: d4e5f6...               │
│ ├── Parent Hash: null (first frame)     │
│ └── Blender Version: 4.0.2              │
└─────────────────────────────────────────┘
```

### Per-Bone Data

Every bone in every frame contains:

| Data | Description |
|------|-------------|
| `local_matrix` | 4x4 transform in parent space |
| `world_matrix` | 4x4 transform in world space |
| `local_rotation_quaternion` | Rotation component |
| `world_location` | Position in scene |
| `bone_head_world` | Bone head position |
| `bone_tail_world` | Bone tail position |
| `screen_position_head` | 2D projection (pixels) |
| `ndc_position_head` | Normalized device coordinates |
| `bounding_box_screen` | 2D bounding box |
| `bounding_box_world` | 3D bounding box |
| `visibility` | Occlusion, clipping, frustum flags |
| `depth_value` | Depth buffer value |
| `segmentation_id` | Unique ID for masks |

---

## 🎯 Frame Sampling Strategies

### Available Modes

| Mode | Description | Use Case |
|------|-------------|----------|
| `every_frame` | Capture all frames | Maximum data, small sequences |
| `keyframes_only` | Only animation keyframes | Sparse training data |
| `fixed_interval` | Every N frames | Balanced coverage |
| `adaptive` | Motion-change threshold | Efficient capture |
| `phase_aligned` | Sync to motion phases | Phase-consistent datasets |

### Phase-Aligned Sampling

For cyclic animations, phase-aligned sampling ensures consistent coverage:

```
Walk Cycle (30 frames):
├── Frame 0:  contact_left  (normalized_time: 0.00)
├── Frame 7:  pass_left     (normalized_time: 0.25)
├── Frame 15: contact_right (normalized_time: 0.50)
└── Frame 22: pass_right    (normalized_time: 0.75)
```

---

## 🔐 Determinism Requirements

### Reproducibility Contract

The system guarantees:

1. **Identical inputs → Identical outputs**
   - Same scene state produces same ground truth
   - Frame order is deterministic
   - Precision is consistent

2. **Hash verification**
   - Every frame has a SHA-256 hash
   - Chain verification via `parent_frame_hash`
   - Library-level hashes for version control

3. **Floating point stability**
   - 8 decimal place precision standard
   - Consistent rounding (round half to even)
   - No floating point accumulation drift

### Hash Chain Structure

```
Frame 0: hash_0 = SHA256(frame_0_data)
         parent_hash = null

Frame 1: hash_1 = SHA256(frame_1_data)
         parent_hash = hash_0

Frame N: hash_N = SHA256(frame_N_data)
         parent_hash = hash_N-1

Sequence Hash = SHA256(sequence_id + [hash_0, hash_1, ..., hash_N])
```

---

## 🔌 Integration Architecture

### Module Dependencies

```
┌─────────────────────────────────────────────────────────────┐
│                    POSE LIBRARY MODULE                       │
│  ├── load_pose_library()                                    │
│  ├── apply_canonical_pose()                                 │
│  ├── blend_poses()                                          │
│  └── validate_compatibility()                               │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                  GROUND TRUTH EMITTER                        │
│  ├── emit_frame()                                           │
│  ├── emit_sequence()                                        │
│  ├── validate_determinism()                                 │
│  └── export_manifest()                                      │
└─────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┼───────────────┐
              ▼               ▼               ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│ SyntheticActor  │ │ PixelSynthCapture│ │ GameEngineValid │
│     Module      │ │     Module       │ │     Agent       │
└─────────────────┘ └─────────────────┘ └─────────────────┘
```

### Data Flow

```
1. Pose Library defines canonical poses
                    ↓
2. Synthetic Actor uses poses for motion
                    ↓
3. Ground Truth Emitter captures frame data
                    ↓
4. PixelSynth renders multi-pass imagery
                    ↓
5. Dataset CICD validates determinism
                    ↓
6. ML Training consumes labeled data
```

---

## 🎮 Engine Export Mappings

### Unreal Engine

| Blender Bone | UE5 Skeleton |
|--------------|--------------|
| `Hips` | `pelvis` |
| `Spine` | `spine_01` |
| `LeftArm` | `upperarm_l` |
| `LeftForeArm` | `lowerarm_l` |

### Unity Mecanim

| Blender Bone | Unity Avatar |
|--------------|--------------|
| `Hips` | `Hips` |
| `Spine` | `Spine` |
| `LeftArm` | `LeftUpperArm` |
| `LeftForeArm` | `LeftLowerArm` |

### Godot 4.x

| Blender Bone | Godot Skeleton3D |
|--------------|------------------|
| Direct mapping supported |
| Rest pose in local space |
| Quaternion rotation mode |

---

## 🧪 Extension Hooks

### ML Training

```json
{
  "ml_training": {
    "dataset_format": "coco_keypoints",
    "annotation_type": "pose_estimation",
    "normalization": "skeleton_normalized",
    "augmentation_compatible": true
  }
}
```

### Retargeting

```json
{
  "retargeting": {
    "source_skeleton": "mixamo",
    "bone_mapping_version": "1.0",
    "ik_support": true,
    "constraints_preserved": true
  }
}
```

### Motion Analysis

```json
{
  "motion_analysis": {
    "trajectory_export": true,
    "phase_detection": true,
    "velocity_curves": true,
    "contact_detection": true
  }
}
```

---

## 📁 Output Structure

### Pose Library Files

```
pose_libraries/
├── canonical_humanoid_base.json    # Main library
├── combat_poses_v2.json            # Extension pack
└── locomotion_advanced.json        # Motion set
```

### Ground Truth Dataset

```
datasets/
└── walk_cycle_20260104/
    ├── manifest.json               # Dataset manifest
    ├── frames/
    │   ├── frame_000000.json       # Per-frame ground truth
    │   ├── frame_000001.json
    │   └── ...
    ├── renders/
    │   ├── rgb/
    │   ├── depth/
    │   ├── normal/
    │   └── segmentation/
    └── hashes.txt                  # Frame hash chain
```

---

## ✅ Validation Checklist

Before any release:

- [ ] All poses have unique IDs
- [ ] All quaternions are normalized
- [ ] All bone references exist in skeleton
- [ ] Library hash is current
- [ ] No inferred data (everything explicit)
- [ ] Determinism test passes (hash reproducibility)
- [ ] Engine export mappings verified
- [ ] Phase references resolve correctly

---

## 🏁 System Completion Status

This system closes the motion truth loop:

| Component | Status |
|-----------|--------|
| Synthetic Actors | ✅ Source of truth |
| Canonical Poses | ✅ Motion language |
| Ground Truth Emission | ✅ Perfect labels |
| Camera Automation | ✅ MK-style capture |
| PixelSynth | ✅ 2D asset factory |
| GameSynth | ✅ Engine copilots |
| CI/CD Determinism | ✅ Hash verification |
| Licensing | ✅ Product layer |

**From here:** Implementation, Performance, Packaging, Storytelling.

---

*This document represents the architectural truth of the motion system. All implementations must conform to these specifications.*
