# INTEGRATION QUICK REFERENCE

## New Modules Added

### 1. SyntheticActorModule
**File**: `modules/synthetic_actor_module.py`

**Purpose**: Generate content-agnostic dummy bodies for ML training

**Key Commands**:
```python
# Generate dummy actor
generate_synthetic_actor(
    actor_type="humanoid_base",
    material_mode="neutral_gray",
    naming_convention="rigify"
)

# Export skeleton ground truth
export_skeleton_ground_truth(
    actor_name="SyntheticActor",
    frame_range=[1, 120],
    include_camera=True,
    include_bboxes=True
)
```

**Actor Types**: `humanoid_base`, `humanoid_stylized`, `humanoid_realistic`, `quadruped_base`, `abstract_rig`

---

### 2. PoseScriptLibrary
**File**: `modules/pose_script_library.py`

**Purpose**: Reusable canonical pose definitions

**Key Commands**:
```python
# Apply pose to actor
apply_pose(
    armature_name="SyntheticActor",
    pose_name="idle_stance",
    blend_factor=1.0
)

# List available poses
list_poses(
    library_name="canonical_humanoid_poses",
    category_filter="locomotion"
)
```

**Canonical Poses**: `t_pose`, `a_pose`, `idle_stance`, `walk_contact_left`, `walk_passing_left`, `guard_stance`, `punch_extend`, `victory_pose`, `defeat_pose`, `crouch`, `jump_apex`, `hit_reaction_forward`

---

### 3. GroundTruthExportModule
**File**: `modules/ground_truth_export_module.py`

**Purpose**: Export ML-ready training data with complete ground truth

**Key Commands**:
```python
# Export single frame ground truth
export_ground_truth_frame(
    actor_name="SyntheticActor",
    camera_name="cam_dir8_00",
    frame=42,
    include_camera=True,
    include_2d_projection=True
)

# Export animation sequence
export_ground_truth_sequence(
    actor_name="SyntheticActor",
    camera_name="cam_dir8_00",
    frame_start=1,
    frame_end=120
)

# Export multi-pass renders
export_multi_pass_renders(
    actor_name="SyntheticActor",
    camera_name="cam_dir8_00",
    frame=42,
    passes=["rgb", "depth", "normals", "segmentation"]
)
```

**Export Formats**: `json`, `numpy`, `hdf5`, `coco`

---

## Complete Workflow Example

### ML Training Dataset Generation

```python
# Step 1: Create synthetic actor
generate_synthetic_actor(
    actor_type="humanoid_stylized",
    material_mode="neutral_gray",
    naming_convention="rigify",
    output_name="ML_Actor_01"
)

# Step 2: Apply canonical poses
for pose in ["t_pose", "idle_stance", "walk_contact_left", "punch_extend"]:
    apply_pose(
        armature_name="ML_Actor_01",
        pose_name=pose,
        keyframe=True
    )

# Step 3: Set up camera rig
configure_pixel_pipeline(
    camera_rig="eight_direction",
    resolution=[512, 512],
    pixel_scale_mode="integer_only"
)

# Step 4: Generate pose dataset
generate_pose_dataset(
    actor_name="ML_Actor_01",
    pose_list=["idle_stance", "walk_contact_left", "punch_extend"],
    camera_rig="eight_direction",
    output_dir="training_data/poses"
)

# Step 5: Export ground truth for each angle
for camera_idx in range(8):
    export_ground_truth_frame(
        actor_name="ML_Actor_01",
        camera_name=f"cam_dir8_{camera_idx:02d}",
        frame=1,
        include_camera=True,
        include_2d_projection=True,
        include_bboxes=True,
        output_path=f"ground_truth/pose_idle_cam{camera_idx:02d}.json"
    )

# Step 6: Export multi-pass renders
for camera_idx in range(8):
    export_multi_pass_renders(
        actor_name="ML_Actor_01",
        camera_name=f"cam_dir8_{camera_idx:02d}",
        frame=1,
        passes=["rgb", "depth", "normals", "segmentation"],
        output_dir=f"renders/pose_idle_cam{camera_idx:02d}"
    )
```

---

## Integration with Existing Modules

### Works With PixelSynthCaptureModule
```python
# Synthetic actor → PixelSynth pipeline
generate_synthetic_actor(actor_type="humanoid_base")
configure_pixel_pipeline(camera_rig="eight_direction")
capture_sprite_sheet(actor_name="SyntheticActor", animation="walk")
```

### Works With AnimationModule
```python
# Apply pose → Animate → Export
apply_pose(armature_name="SyntheticActor", pose_name="idle_stance")
# ... animate with AnimationModule ...
export_ground_truth_sequence(actor_name="SyntheticActor", frame_start=1, frame_end=120)
```

### Works With CameraArrayModule
```python
# Camera rig → Ground truth export
# CameraArrayModule creates camera rig
# GroundTruthExportModule exports camera calibration
export_camera_calibration(camera_name="cam_iso_00", output_path="calibration.json")
```

---

## Module Dependencies

```
SyntheticActorModule
  ↓
PoseScriptLibrary → AnimationModule
  ↓
PixelSynthCaptureModule → CameraArrayModule
  ↓
GroundTruthExportModule → RenderModule
```

---

## Testing Integration

### Run Module Tests
```powershell
cd "S:\Stack Template\Modules\blender_agent"
& "S:\Stack Template\Modules\.venv\Scripts\python.exe" -m pytest tests/ -v -k "synthetic_actor or pose_library or ground_truth"
```

### Manual Integration Test
```python
# In Blender Python console or script
import sys
sys.path.append("S:/Stack Template/Modules")

from blender_agent.modules.synthetic_actor_module import SyntheticActorModule
from blender_agent.modules.pose_script_library import PoseScriptLibraryModule
from blender_agent.modules.ground_truth_export_module import GroundTruthExportModule

# Create module instances
actor_module = SyntheticActorModule()
pose_module = PoseScriptLibraryModule()
gt_module = GroundTruthExportModule()

# Test basic workflow
actor_result = actor_module.execute("generate_synthetic_actor", {
    "actor_type": "humanoid_base",
    "output_name": "TestActor"
})
print(actor_result)

pose_result = pose_module.execute("apply_pose", {
    "armature_name": "TestActor",
    "pose_name": "idle_stance"
})
print(pose_result)

gt_result = gt_module.execute("export_ground_truth_frame", {
    "actor_name": "TestActor",
    "camera_name": "Camera",
    "frame": 1
})
print(gt_result)
```

---

## Registration

Add to `blender_agent/modules/__init__.py`:

```python
from .synthetic_actor_module import SyntheticActorModule
from .pose_script_library import PoseScriptLibraryModule
from .ground_truth_export_module import GroundTruthExportModule

__all__ = [
    # ... existing exports ...
    'SyntheticActorModule',
    'PoseScriptLibraryModule',
    'GroundTruthExportModule',
]
```

---

## Configuration Example

Create `config/ml_training.json`:

```json
{
  "synthetic_actors": {
    "default_type": "humanoid_stylized",
    "material_mode": "neutral_gray",
    "naming_convention": "rigify"
  },
  "pose_library": {
    "active_library": "canonical_humanoid_poses",
    "custom_pose_dir": "custom_poses/"
  },
  "ground_truth_export": {
    "default_format": "json",
    "include_camera": true,
    "include_2d_projection": true,
    "include_bboxes": true,
    "coordinate_space": "world"
  },
  "render_passes": ["rgb", "depth", "normals", "segmentation"],
  "camera_rigs": {
    "ml_training": "eight_direction",
    "sprite_sheets": "side_scroller_lr"
  }
}
```

---

## Next Steps

1. **Implement Blender API Integration**: All modules have placeholder TODOs for actual Blender Python API calls
2. **Add Unit Tests**: Create test files for each new module
3. **Create Example Scripts**: Build end-to-end example workflows
4. **Document ML Training Pipeline**: Show how to use exported data in PyTorch/TensorFlow
5. **Add Batch Processing**: Multi-actor, multi-pose batch operations

---

## File Structure

```
blender_agent/
├── modules/
│   ├── synthetic_actor_module.py          ✓ NEW
│   ├── pose_script_library.py             ✓ NEW
│   ├── ground_truth_export_module.py      ✓ NEW
│   ├── pixel_synth_capture_module.py      (existing)
│   ├── camera_array_module.py             (existing)
│   └── animation_module.py                (existing)
├── CANONICAL_ARCHITECTURE.md              ✓ NEW
└── INTEGRATION_QUICK_REFERENCE.md         ✓ THIS FILE
```

---

**Document Version**: 1.0.0  
**Last Updated**: 2026-01-04  
**Status**: Ready for Blender API implementation
