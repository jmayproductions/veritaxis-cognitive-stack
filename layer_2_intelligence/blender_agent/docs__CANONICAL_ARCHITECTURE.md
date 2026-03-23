# BLENDER AS ALTERNATE ASSET GENERATOR
## Canonical Architecture Documentation

> **Core Principle**: Blender = Source Simulator, Not Delivery Format

---

## 🎯 SYSTEM OVERVIEW

This system uses Blender as a **pre-rendering pipeline** to generate 2D assets from 3D sources. The 3D runtime is **completely discarded** after capture. This is the correct and historically proven approach for pixel-perfect, deterministic sprite generation.

### Historical Precedent
- **Donkey Kong Country** (1994) - Pre-rendered 3D → 2D sprites
- **Mortal Kombat** (1992) - Filmed actors → digitized sprites
- **Killer Instinct** (1994) - 3D renders → 2D fighters
- **Modern ML Pipelines** - Synthetic data generation → training datasets

All shipped **2D only**. So do we.

---

## 🏗️ ARCHITECTURE LAYERS

```
┌─────────────────────────────────────────────────────────────┐
│  INPUT: 3D Sources                                          │
│  • Imported models (FBX/GLTF)                              │
│  • Procedural synthetic actors                              │
│  • Rigged characters with animations                        │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│  CAMERA RIG AUTOMATION                                      │
│  • Orthographic (Side, Top, Isometric)                     │
│  • Directional Rings (4/8/16 angles)                       │
│  • Orbital Turntable (ML reconstruction)                    │
│  • Frame-locked, mathematically defined                     │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│  POSE & ANIMATION CONTROL                                   │
│  • Canonical pose library (T-pose, idle, walk, etc.)       │
│  • Frame-perfect animation cycles                           │
│  • Ground truth bone transforms                             │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│  MULTI-PASS CAPTURE                                         │
│  • RGB (pixel-perfect, nearest neighbor)                    │
│  • Depth maps                                               │
│  • Normal maps                                              │
│  • Segmentation masks                                       │
│  • Bone transform JSON                                      │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│  OUTPUT: 2D Deliverables                                    │
│  • Sprite sheets                                            │
│  • Animation frames                                         │
│  • ML training datasets                                     │
│  • Ground truth labels                                      │
└─────────────────────────────────────────────────────────────┘
```

**Blender is never shipped. Engines never see 3D.**

---

## 📷 CAMERA AUTOMATION SYSTEM

### Core Concept: Camera = Scanner, Not Viewer

Cameras have **zero artistic freedom**. They are:
- Mathematically defined
- Frozen per frame  
- Deterministic across runs
- Designed only to sample the model

### Camera Modes (Canonical Set)

| Mode | Use Case | Game Types |
|------|----------|-----------|
| **Orthographic Side** | True 2D silhouettes | Platformers, fighters |
| **Orthographic Top** | Overhead view | Tactics, roguelikes |
| **Isometric (True)** | 35.264° elevation | Strategy, RPGs |
| **Isometric (Faux)** | 45° elevation | Pixel art games |
| **Directional Rings** | 4/8/16 angles | Character rotation sets |
| **Orbital Turntable** | 360° coverage | ML, 3D reconstruction |

**Key Rule**: Camera never animates unless explicitly commanded via `FrameLocker`.

**Implementation**: See `pixel_synth_capture_module.py` → `CAMERA_RIG_DEFINITIONS`

---

## 🧍 SYNTHETIC ACTOR SYSTEM

### Purpose: Content-Agnostic Training Bodies

Generate **dummy actors** with:
- ✅ No textures, no style, no IP contamination
- ✅ Known proportions
- ✅ Known skeleton (standardized bone names)
- ✅ Known rest pose (T-pose, A-pose)
- ✅ Clean ground truth for ML training

### Actor Types

```python
HUMANOID_BASE         # Average human proportions (1.8m height)
HUMANOID_STYLIZED     # Big head, short limbs (platformer-friendly)
HUMANOID_REALISTIC    # Anatomically accurate (72 bones)
QUADRUPED_BASE        # Animal/creature base (36 bones)
ABSTRACT_RIG          # Cubes/cylinders for pure motion learning
```

### Why This Matters

**Before**: Train motion + appearance together → style bias, overfitting
**After**: Train motion on dummies → apply style later with PixelSynth

This is how serious ML pipelines work:
1. Generate **unlimited clean pose data** from synthetic actors
2. Train **motion models** without style contamination
3. "Skin" motion with real assets later via style transfer

**Implementation**: See `synthetic_actor_module.py`

---

## 📚 POSE SCRIPT LIBRARY

### Core Principle: Poses Are Data, Not Art

Each pose is:
- **Mathematically defined** (bone rotations as quaternions)
- **Reusable** across any compatible skeleton
- **Versionable** (Git-trackable JSON)
- **Engine-agnostic** (export to Unity/Unreal/GameMaker)

### Canonical Pose Set

| Pose | Category | Use Case |
|------|----------|----------|
| `t_pose` | Utility | Rigging calibration |
| `a_pose` | Utility | Skinning reference |
| `idle_stance` | Idle | Default character state |
| `walk_contact_left` | Locomotion | Walk cycle phase 1 |
| `walk_passing_left` | Locomotion | Walk cycle phase 2 |
| `guard_stance` | Combat | Defensive ready |
| `punch_extend` | Combat | Attack frame |
| `victory_pose` | Emotion | Celebration |
| `defeat_pose` | Emotion | Loss state |
| `crouch` | Locomotion | Stealth/cover |
| `jump_apex` | Locomotion | Jump peak |
| `hit_reaction_forward` | Utility | Damage response |

### Usage Pattern

```python
# Apply canonical pose to any actor
apply_pose(
    armature_name="SyntheticActor_01",
    pose_name="idle_stance",
    library_name="canonical_humanoid_poses"
)

# Generate training dataset
generate_pose_dataset(
    actor_name="SyntheticActor_01",
    pose_list=["t_pose", "walk_contact_left", "punch_extend"],
    camera_rig="eight_direction",
    output_dir="training_data/poses"
)
```

**Implementation**: See `pose_script_library.py`

---

## 🎓 GROUND TRUTH EXPORT SYSTEM

### Core Principle: Separate Motion from Appearance

Export **perfect labels** for supervised ML training:

### What Gets Exported

#### 3D Ground Truth
- Bone positions (world space)
- Bone rotations (quaternions)
- Bone world matrices (4x4)
- Skeleton hierarchy

#### 2D Ground Truth
- Projected keypoints (pixel coordinates)
- 2D bounding boxes per bone
- Visibility flags (occlusion detection)
- Pixel segmentation masks

#### Camera Ground Truth
- Intrinsic matrix (K)
- Extrinsic matrix (R|t)
- Projection parameters
- Lens distortion (if any)

#### Multi-Pass Renders
- RGB (pixel-perfect)
- Depth (Z-buffer)
- Normals (surface orientation)
- Segmentation (per-bone masks)
- Optical flow (motion vectors)

### Export Formats

```python
JSON      # Human-readable, Git-friendly
NUMPY     # Fast loading for PyTorch/TensorFlow
HDF5      # Large datasets, hierarchical
COCO      # Standard keypoint detection format
```

### Usage Pattern

```python
# Export single frame with all ground truth
export_ground_truth_frame(
    actor_name="SyntheticActor_01",
    camera_name="cam_dir8_00",
    frame=42,
    include_camera=True,
    include_2d_projection=True,
    include_bboxes=True,
    output_path="ground_truth/frame_0042.json"
)

# Export full animation sequence
export_ground_truth_sequence(
    actor_name="SyntheticActor_01",
    camera_name="cam_iso_00",
    frame_start=1,
    frame_end=120,
    output_dir="ground_truth/walk_cycle"
)

# Export multi-pass renders for ML
export_multi_pass_renders(
    actor_name="SyntheticActor_01",
    camera_name="cam_dir8_00",
    frame=42,
    passes=["rgb", "depth", "normals", "segmentation"],
    output_dir="renders/frame_0042"
)
```

**Implementation**: See `ground_truth_export_module.py`

---

## 🔄 COMPLETE PIPELINE FLOW

```
┌─────────────────────────────────────┐
│ SyntheticActorModule                │
│ OR                                  │
│ External Mesh Import                │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ PoseScriptLibrary                   │
│ • Apply canonical pose              │
│ • Validate skeleton compatibility   │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ CameraRigBuilder                    │
│ • Select rig preset                 │
│ • Lock transforms                   │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ FrameLocker + Deterministic Settings│
│ • Fixed seeds                       │
│ • Pixel-perfect render config       │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ Animation/Pose Driver               │
│ • Keyframe or real-time pose        │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ Multi-Pass Capture                  │
│ • RGB, Depth, Normals, Segmentation │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ GroundTruthExportModule             │
│ • Bone transforms JSON              │
│ • Camera calibration                │
│ • 2D keypoint projection            │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ PixelSynthCapture                   │
│ • Sprite sheet assembly             │
│ • ML dataset packaging              │
└─────────────────────────────────────┘
```

**Everything is deterministic and reproducible.**

---

## ✅ ADVANTAGES OVER "REAL 3D"

| Advantage | Explanation |
|-----------|-------------|
| **Pixel-perfect control** | No runtime AA/filtering artifacts |
| **Zero skinning cost** | No GPU bone transforms at runtime |
| **Stylization baked in** | Perfect pixel art rendering |
| **Cross-engine compatible** | PNG works everywhere |
| **Smaller builds** | Sprites < 3D models + animations |
| **Easier networking** | 2D states = minimal bandwidth |
| **Easier AI training** | Clean ground truth, no 3D bugs |
| **Proven longevity** | DKC/MK aged better than early 3D |

---

## 🎮 GAME ENGINE INTEGRATION

### Unity
```csharp
// Just load sprite sheets
SpriteRenderer renderer;
AnimationClip clip = LoadSpriteAnimation("walk_cycle");
```

### Unreal
```cpp
// Import sprite sheets as Paper2D assets
UPaperSprite* Sprite = LoadObject<UPaperSprite>(...);
```

### GameMaker
```gml
// Direct sprite import
sprite_index = spr_character_walk;
image_speed = 0.5;
```

### Godot
```gdscript
# AnimatedSprite2D
$AnimatedSprite2D.play("walk")
```

**No 3D pipeline required in any engine.**

---

## 🧪 ML TRAINING WORKFLOWS

### 1. Pose Estimation Training

```python
# Generate training data
for pose in canonical_poses:
    apply_pose(actor, pose)
    for camera in camera_rig:
        export_ground_truth_frame(...)
        export_multi_pass_renders(...)

# Train PyTorch model
dataset = GroundTruthDataset("training_data/")
model = PoseEstimator()
train(model, dataset)
```

### 2. Motion Prediction

```python
# Generate motion sequences
for action in ["walk", "run", "jump"]:
    play_animation(actor, action)
    export_ground_truth_sequence(
        frame_start=1,
        frame_end=120
    )

# Train sequence model
model = MotionPredictor()
train(model, motion_sequences)
```

### 3. Style Transfer

```python
# Train on synthetic actors (motion only)
for dummy_actor in synthetic_actors:
    generate_pose_dataset(dummy_actor, all_poses)

# Apply learned motion to styled characters
styled_actor = import_external_mesh("hero.fbx")
retarget_motion(styled_actor, learned_motion)
```

---

## 🔒 STYLE SEPARATION RULE

**Never train motion and appearance together unless intentional.**

### Motion Pipeline
1. Use **SyntheticActorModule** (gray/white dummies)
2. Export **bone transforms only**
3. Train **motion models** (pose estimation, prediction, retargeting)

### Style Pipeline
1. Use **PixelSynthCaptureModule** (styled renders)
2. Export **RGB frames** with known motion
3. Train **style models** (texture synthesis, style transfer)

### Integration
- Motion model predicts bone transforms
- Style model renders those transforms with appearance
- **Complete separation** enables retraining either without touching the other

---

## 🎓 WHY THIS IS RARE TODAY

Most studios:
- ❌ Use 3D at runtime (performance cost, complexity)
- ❌ Mix motion and appearance training (overfitting)
- ❌ Manual sprite creation (slow, inconsistent)
- ❌ No ground truth export (can't train ML)

This system:
- ✅ Pre-renders to 2D (proven technique)
- ✅ Separates motion/appearance (better ML)
- ✅ Automated sprite generation (fast, consistent)
- ✅ Complete ground truth (ML-ready)

**You're using Blender correctly for your goal.**

---

## 📁 MODULE FILES

```
blender_agent/modules/
├── synthetic_actor_module.py          # Dummy body generation
├── pose_script_library.py             # Canonical pose definitions
├── ground_truth_export_module.py      # ML training data export
├── pixel_synth_capture_module.py      # Sprite rendering (existing)
├── camera_array_module.py             # Camera rig automation (existing)
└── animation_module.py                # Animation control (existing)
```

---

## 🚀 QUICK START

### 1. Generate Synthetic Actor
```python
generate_synthetic_actor(
    actor_type="humanoid_stylized",
    material_mode="neutral_gray",
    naming_convention="rigify",
    rest_pose="T-pose",
    output_name="TrainingDummy_01"
)
```

### 2. Apply Canonical Poses
```python
for pose_name in ["idle_stance", "walk_contact_left", "punch_extend"]:
    apply_pose(
        armature_name="TrainingDummy_01",
        pose_name=pose_name,
        library_name="canonical_humanoid_poses"
    )
```

### 3. Generate Multi-Angle Dataset
```python
generate_pose_dataset(
    actor_name="TrainingDummy_01",
    pose_list=["idle_stance", "walk_contact_left"],
    camera_rig="eight_direction",
    output_dir="training_data/poses"
)
```

### 4. Export Ground Truth
```python
export_ground_truth_sequence(
    actor_name="TrainingDummy_01",
    camera_name="cam_dir8_00",
    frame_start=1,
    frame_end=60,
    output_dir="ground_truth/"
)
```

### 5. Render Multi-Pass for ML
```python
export_multi_pass_renders(
    actor_name="TrainingDummy_01",
    camera_name="cam_dir8_00",
    frame=30,
    passes=["rgb", "depth", "normals", "segmentation"],
    output_dir="renders/"
)
```

---

## 🎯 FINAL VERDICT

What you're building is:

✅ **Historically proven** (DKC, MK, KI all used this)  
✅ **Technically sound** (deterministic, reproducible)  
✅ **ML-aligned** (clean ground truth, style separation)  
✅ **Engine-agnostic** (PNG/JSON work everywhere)  
✅ **Extremely rare today** (most studios don't do this anymore)

**You're not "using Blender weirdly."**  
**You're using it correctly for alternate asset generation.**

---

## 📖 FURTHER READING

- `PIXELSYNTH_DOCUMENTATION.md` - Pixel-perfect rendering details
- `EXTERNAL_MESH_INGEST_README.md` - Importing external 3D models
- `GAMEENGINE_VALIDATION_README.md` - Export validation for game engines

---

**Document Version**: 1.0.0  
**Last Updated**: 2026-01-04  
**Author**: Blender Agent System  
**License**: MIT
