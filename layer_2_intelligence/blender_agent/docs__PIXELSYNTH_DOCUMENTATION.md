# PixelSynthCaptureModule

## Production-Grade Pixel-Art Sprite Factory for Blender

**Version:** 1.0.0  
**Category:** Dataset Generation  
**Integration:** MaySkull LLM System

---

## 📋 MODULE OVERVIEW

The **PixelSynthCaptureModule** is a deterministic, headless Blender automation system designed to convert fully rigged 3D assets into:

- ✅ **Pixel-perfect sprite sheets**
- ✅ **Loopable animations** (idle, walk, run, attack, emote)
- ✅ **Multi-angle camera captures** (2D, isometric, directional)
- ✅ **ML-ready datasets** with strict consistency guarantees

This is a **DATA FACTORY**, not an art tool.

---

## 🎯 DESIGN PHILOSOPHY

### Hard Requirements

| Requirement | Implementation |
|------------|----------------|
| **Headless Operation** | Runs via `blender -b` with no UI assumptions |
| **Determinism** | Fixed seeds, no temporal jitter, frame-perfect loops |
| **Pixel Safety** | Nearest-neighbor only, no AA, integer scaling |
| **Camera Authority** | Predefined + custom rigs, programmatically generated |
| **Pose Validation** | Loop boundary checking, drift detection |
| **Failure Recovery** | Checkpoint-based rollback, safe cleanup |

### Pixel-Perfect Guarantees

```python
• Render engine: WORKBENCH or EEVEE only (Cycles disabled)
• Anti-aliasing: Forced OFF
• Motion blur: Disabled
• Depth of field: Disabled
• Pixel filter: BOX (nearest-neighbor equivalent)
• Scaling: Integer multiples only
• Sub-pixel movement: Prevented via FrameLocker
```

---

## 🧩 ARCHITECTURE

### Module Components

```
PixelSynthCaptureModule (Core)
├── CameraRigBuilder          → Deterministic camera generation
├── FrameLocker               → Sub-pixel prevention system
├── PixelValidator            → Render output validation
├── FrameCaptureEngine        → Individual frame rendering
├── SpriteSheetCompositor     → Sheet assembly & GIF export
├── MetadataGenerator         → JSON sidecar generation
├── DatasetOrchestrator       → Full pipeline coordination
└── FailureRecoverySystem     → Rollback & diagnostics
```

### Data Flow

```
1. INPUT: JSON configuration
   ↓
2. VALIDATE: Schema validation
   ↓
3. CONFIGURE: Pixel pipeline setup
   ↓
4. BUILD: Camera rig generation
   ↓
5. VALIDATE: Animation loop checking
   ↓
6. CAPTURE: Frame-by-frame rendering
   ↓
7. COMPOSE: Sprite sheet assembly
   ↓
8. EXPORT: Metadata + GIF generation
   ↓
9. OUTPUT: Dataset manifest
```

---

## 📦 INPUT CONTRACT (JSON SCHEMA)

### Full Dataset Generation Request

```json
{
  "asset_id": "character_hero_001",
  "object_name": "Hero_Armature",
  "animations": [
    {
      "action_name": "Idle",
      "frame_start": 1,
      "frame_end": 24,
      "label": "idle"
    },
    {
      "action_name": "Walk",
      "frame_start": 1,
      "frame_end": 16,
      "label": "walk"
    }
  ],
  "camera_rig_preset": "eight_direction",
  "output_root": "S:/Output/Datasets/hero_001",
  "pipeline_config": {
    "resolution_x": 256,
    "resolution_y": 256,
    "pixel_scale": 2,
    "disable_antialiasing": true,
    "background_mode": "transparent",
    "render_engine": "BLENDER_WORKBENCH"
  },
  "validate_all_loops": true,
  "generate_sprite_sheets": true,
  "generate_gifs": true,
  "metadata_verbosity": "full"
}
```

### Camera Rig Presets

| Preset | Description | Camera Count |
|--------|-------------|--------------|
| `side_scroller_lr` | Left + Right views | 2 |
| `top_down` | Single orthographic top-down | 1 |
| `isometric_true` | True isometric (35.264° elevation) | 8 |
| `isometric_faux` | Faux isometric (45° elevation) | 8 |
| `eight_direction` | 8-direction sprites (30° elevation) | 8 |
| `sixteen_direction` | 16-direction sprites | 16 |
| `orbital_turntable` | ML/3D reconstruction | 31 |

### Custom Camera Rig

```json
{
  "rig_name": "custom_rig_001",
  "target_object": "Character",
  "custom_cameras": [
    {
      "name": "cam_front",
      "location": [0.0, -10.0, 0.0],
      "rotation": [1.5708, 0.0, 0.0],
      "orthographic": true,
      "ortho_scale": 10.0
    }
  ]
}
```

---

## 📤 OUTPUT CONTRACT

### Directory Structure

```
output_root/
├── metadata.json                    # Dataset manifest
├── idle/
│   ├── idle_cam_dir8_00.png
│   ├── idle_cam_dir8_01.png
│   ├── ...
│   ├── idle_spritesheet_cam_dir8_00.png
│   ├── idle_animation_cam_dir8_00.gif
│   └── idle_metadata.json
├── walk/
│   ├── walk_cam_dir8_00.png
│   ├── ...
│   └── walk_metadata.json
└── errors.json                      # If any failures occurred
```

### Metadata JSON (per animation)

```json
{
  "version": "1.0",
  "generated_at": "2026-01-04T10:30:00Z",
  "dataset": {
    "asset_id": "character_hero_001",
    "animation": "idle",
    "camera_rig": "eight_direction",
    "frame_range": [1, 24]
  },
  "frames": [
    {
      "frame_index": 1,
      "camera_name": "rig_cam_dir8_00",
      "camera_matrix": [[...], [...], [...], [...]],
      "output_path": "idle/idle_cam_dir8_00_0001.png",
      "content_hash": "sha256:abcdef...",
      "timestamp": "2026-01-04T10:30:01Z"
    }
  ],
  "pipeline_config": {
    "resolution_x": 256,
    "resolution_y": 256,
    "pixel_scale": 2
  },
  "integrity": {
    "frame_count": 192,
    "content_hashes": ["sha256:...", "sha256:..."]
  }
}
```

---

## 🚀 USAGE EXAMPLES

### Example 1: Simple Sprite Sheet (Python API)

```python
from blender_agent.modules.pixel_synth_capture_module import PixelSynthCaptureModule

module = PixelSynthCaptureModule()

# Configure pipeline
pipeline_result = module.configure_pixel_pipeline({
    "resolution_x": 128,
    "resolution_y": 128,
    "pixel_scale": 2,
    "background_mode": "transparent"
})

# Build camera rig
rig_result = module.build_camera_rig({
    "rig_name": "sprite_rig",
    "preset": "eight_direction",
    "target_object": "Character",
    "distance": 8.0
})

# Capture sprite sheet
capture_result = module.capture_sprite_sheet({
    "object_name": "Character",
    "action_name": "Idle",
    "rig_name": "sprite_rig",
    "output_dir": "S:/Output/sprites",
    "frame_start": 1,
    "frame_end": 24,
    "columns": 8,
    "generate_gif": True
})
```

### Example 2: Full Dataset via JSON

```bash
# dataset_request.json
{
  "asset_id": "goblin_001",
  "object_name": "Goblin_Rig",
  "animations": [
    {"action_name": "Idle", "frame_start": 1, "frame_end": 20},
    {"action_name": "Walk", "frame_start": 1, "frame_end": 16},
    {"action_name": "Attack", "frame_start": 1, "frame_end": 12}
  ],
  "camera_rig_preset": "sixteen_direction",
  "output_root": "S:/ML_Datasets/goblin_001",
  "pipeline_config": {
    "resolution_x": 64,
    "resolution_y": 64,
    "pixel_scale": 4
  }
}
```

```python
import json
from blender_agent.modules.pixel_synth_capture_module import PixelSynthCaptureModule

with open('dataset_request.json') as f:
    request = json.load(f)

module = PixelSynthCaptureModule()
result = module.generate_pixel_dataset(request)

if result['success']:
    print(f"✅ Dataset complete: {result['total_images']} images")
    print(f"📄 Manifest: {result['dataset_manifest']}")
else:
    print(f"❌ Dataset failed: {result['errors']}")
```

### Example 3: Animation Loop Validation

```python
validation_result = module.validate_animation_loop({
    "object_name": "Character",
    "action_name": "Walk",
    "tolerance": 0.001,
    "check_bones": True,
    "fix_if_broken": False
})

if validation_result['is_valid']:
    print("✅ Animation loops perfectly")
else:
    print(f"❌ Loop broken (delta={validation_result['delta_max']:.6f})")
    for bone in validation_result['broken_bones']:
        print(f"  - Bone '{bone['bone']}': loc={bone['location_delta']:.6f}, rot={bone['rotation_delta']:.6f}")
```

---

## 🔌 EXTENSION HOOKS

### Unity Integration

```python
# Export sprite sheets with Unity-compatible metadata
unity_metadata = {
    "pivot": [0.5, 0.0],  # Bottom-center pivot
    "pixels_per_unit": 16,
    "sprite_mode": "multiple",
    "filter_mode": "point"  # Nearest-neighbor
}

module.capture_sprite_sheet({
    ...,
    "metadata_extension": unity_metadata
})
```

### Godot Integration

```python
# Export with Godot AnimatedSprite metadata
godot_metadata = {
    "hframes": 8,  # Horizontal frames
    "vframes": 3,  # Vertical frames
    "playing": True,
    "animation": "idle"
}
```

### ML Dataset Pipeline

```python
# Add ML-specific metadata
ml_metadata = {
    "class_label": "character",
    "pose_embedding": True,
    "bone_visibility_masks": True,
    "depth_maps": True,
    "normal_maps": True
}
```

---

## 🛡️ FAILURE DETECTION & RECOVERY

### Detected Failures

| Failure Mode | Detection | Recovery |
|--------------|-----------|----------|
| Missing armature | Pre-execution check | Abort with error report |
| Missing animation | Action lookup | Abort with error report |
| Non-loopable action | Loop validation | Optional auto-fix or skip |
| Camera clipping | Post-render validation | Adjust camera distance |
| Resolution mismatch | Image validation | Abort or resize |
| Shader violations | Pixel validator | Switch to WORKBENCH |
| Partial render failure | Frame capture errors | Continue with warnings |

### Safe Rollback

```python
# Automatic checkpoint creation
recovery.create_checkpoint("pipeline_configured", state)
recovery.create_checkpoint("cameras_built", state)
recovery.create_checkpoint("frames_captured", state)

# On failure, rollback to last checkpoint
recovery.rollback_to_checkpoint("cameras_built")
recovery.cleanup_partial_outputs()

# Generate diagnostic report for MaySkull
diagnostic = recovery.generate_diagnostic_report(error, context)
```

---

## 📊 EXECUTION FLOW (Step-by-Step)

```
┌─────────────────────────────────────────┐
│ 1. VALIDATE INPUT JSON                  │
│    ├─ Schema validation                 │
│    ├─ Object existence check            │
│    └─ Action existence check            │
└─────────────────────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│ 2. CONFIGURE PIXEL PIPELINE             │
│    ├─ Set render engine                 │
│    ├─ Disable AA/blur/DOF               │
│    ├─ Set resolution + pixel scale      │
│    └─ Configure background              │
└─────────────────────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│ 3. BUILD CAMERA RIG                     │
│    ├─ Generate camera transforms        │
│    ├─ Create Blender cameras            │
│    ├─ Lock camera transforms            │
│    └─ Validate camera rig               │
└─────────────────────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│ 4. VALIDATE ANIMATIONS (Optional)       │
│    ├─ Check loop boundaries             │
│    ├─ Measure start/end deltas          │
│    └─ Report broken bones               │
└─────────────────────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│ 5. CAPTURE FRAMES                       │
│    ├─ For each animation:               │
│    │   ├─ For each frame:               │
│    │   │   ├─ For each camera:          │
│    │   │   │   ├─ Set frame number      │
│    │   │   │   ├─ Set active camera     │
│    │   │   │   ├─ Render frame          │
│    │   │   │   ├─ Validate output       │
│    │   │   │   └─ Compute hash          │
└─────────────────────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│ 6. COMPOSE SPRITE SHEETS                │
│    ├─ Group frames by animation+camera  │
│    ├─ Assemble sprite sheet             │
│    ├─ Apply padding (if any)            │
│    └─ Save PNG                          │
└─────────────────────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│ 7. EXPORT GIFS (Optional)               │
│    ├─ Combine frames into GIF           │
│    ├─ Set frame duration                │
│    └─ Enable looping                    │
└─────────────────────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│ 8. GENERATE METADATA                    │
│    ├─ Per-animation JSON                │
│    ├─ Frame indices + paths             │
│    ├─ Camera matrices                   │
│    ├─ Content hashes                    │
│    └─ Pipeline configuration            │
└─────────────────────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│ 9. EMIT DATASET MANIFEST                │
│    ├─ Total images count                │
│    ├─ Animation list                    │
│    ├─ Success/failure status            │
│    └─ Error report (if any)             │
└─────────────────────────────────────────┘
```

---

## ⚙️ INTEGRATION WITH EXISTING BLENDER AGENT

### Shared Dependencies

```python
from blender_agent.core.logger import AgentLogger          # Shared logging
from blender_agent.core.state import BlenderState         # Shared state management
from blender_agent.core.registry import BaseModule        # Module interface
from blender_agent.modules.camera_array_module import CameraArrayModule
from blender_agent.modules.render_module import RenderModule
from blender_agent.modules.animation_module import AnimationModule
```

### Module Registration

```python
# modules/__init__.py
__all__ = [
    ...,
    'PixelSynthCaptureModule',  # Add to exports
]

# core/registry.py
AVAILABLE_MODULES = {
    ...,
    'pixel_synth_capture': PixelSynthCaptureModule,
}
```

---

## 🧪 TESTING

### Run Test Suite

```bash
cd "S:\Stack Template\Modules\blender_agent"
pytest tests/test_pixel_synth_capture.py -v --tb=short
```

### Test Categories

- ✅ Schema validation tests
- ✅ FrameLocker tests (sub-pixel prevention)
- ✅ PixelValidator tests (AA detection)
- ✅ SpriteSheetCompositor tests
- ✅ MetadataGenerator tests
- ✅ FailureRecovery tests
- ✅ Module integration tests
- ✅ Performance benchmarks

---

## 🎯 PRODUCTION READINESS CHECKLIST

- [x] Headless operation (no UI dependencies)
- [x] Deterministic output (fixed seeds, no drift)
- [x] Pixel-perfect rendering (no AA, integer scaling)
- [x] Camera rig authority (7 presets + custom)
- [x] Animation loop validation
- [x] Frame-by-frame capture with validation
- [x] Sprite sheet composition
- [x] GIF export
- [x] Metadata generation (3 verbosity levels)
- [x] Failure detection & rollback
- [x] Comprehensive test suite
- [x] JSON schema validation
- [x] Extension hooks (Unity, Godot, ML)
- [x] Integration with existing blender_agent
- [x] Documentation + examples

---

## 📚 API REFERENCE

See:
- [`pixel_synth_capture_module.py`](pixel_synth_capture_module.py) - Core module
- [`pixel_synth_components.py`](pixel_synth_components.py) - Sub-components
- [`pixel_synth_schemas.py`](pixel_synth_schemas.py) - JSON schemas
- [`test_pixel_synth_capture.py`](../tests/test_pixel_synth_capture.py) - Test suite

---

## 🤝 CREDITS

**System Role:** Principal Graphics Systems Engineer  
**Embedded System:** MaySkull LLM  
**Integration Target:** Blender Agent (modular architecture)

---

## 📄 LICENSE

Part of the MaySkull LLM System.  
All rights reserved.

---

**This is production-grade infrastructure. Studios and ML teams can trust it.**
