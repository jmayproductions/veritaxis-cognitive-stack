# PixelSynth ML Pipeline
## Procedural Sprite Generation & ML Training Data System

**Version:** 1.0.0  
**Author:** MaySkull Systems  
**Status:** Production-Ready

---

## 🎯 Overview

PixelSynth ML Pipeline is a production-grade Blender automation system for:

1. **Procedural Asset Generation**
   - 2.5D pixel art sprites (NES, SNES, PS1, GBA, Modern)
   - Faux 3D pre-rendered sprites (DKC-style, Octopath HD-2D)
   - Photorealistic reference renders

2. **ML Training Data Export**
   - ControlNet conditioning data (pose, depth, normal)
   - AnimateDiff motion sequences
   - Motion LoRA training pairs
   - Labeled ground truth per frame

3. **Motion Integration**
   - 50+ dance styles via `dance_factory.py`
   - Combat/fighting/wrestling styles
   - Soft-body physics simulation
   - Character physique profiles

---

## 🏗️ Architecture

```
blender_agent/
├── __init__.py                     # Package entry point
├── pixelsynth_pipeline.py          # Master orchestration pipeline
├── style_engine.py                 # Pixel art / faux 3D styling
├── ml_data_exporter.py             # ControlNet / AnimateDiff / LoRA export
├── synthetic_actor_module.py       # Procedural character generation
├── pose_library_module.py          # Motion canonization
├── ground_truth_emitter.py         # Per-frame annotations
├── camera_rig_builder.py           # Deterministic camera geometry
├── motion_adapters/
│   ├── __init__.py
│   ├── dance_factory_adapter.py    # 50+ dance styles
│   ├── combat_adapter.py           # Fighting game motions
│   └── physics_adapter.py          # Soft-body simulation
├── examples/
│   ├── config_dance_snes.json      # SNES dance sprites
│   ├── config_combat_modern.json   # Fighting game sprites
│   └── config_rpg_hd2d.json        # HD-2D RPG sprites
└── docs/
    ├── SYNTHETIC_ACTOR_MODULE_DESIGN.md
    ├── POSE_LIBRARY_GROUNDTRUTH_SYSTEM.md
    ├── CAMERA_RIG_MATH_SPEC.md
    └── PIXELSYNTH_ML_PIPELINE_DESIGN.md
```

---

## 🚀 Quick Start

### Basic Usage (Python)

```python
from blender_agent import run_pixelsynth, PRESET_SNES, EXPORT_ALL_ML

config = {
    "pipeline_id": "my_first_sprite_batch",
    "actor": {
        "type": "HUMANOID_STYLIZED"
    },
    "motion": {
        "source": "dance_factory",
        "library_id": "swing_basic",
        "frame_range": [0, 64]
    },
    "camera": {
        "rig_type": "side_scroller",
        "distance": 5.0
    },
    **PRESET_SNES,
    **EXPORT_ALL_ML,
    "export": {
        **EXPORT_ALL_ML["export"],
        "output_dir": "./output/swing_sprites"
    }
}

result = run_pixelsynth(config)
print(f"Generated {result['frames_captured']} frames")
```

### Headless Blender Execution

```bash
blender --background --python pixelsynth_pipeline.py -- config.json
```

### From Configuration File

```python
from blender_agent import run_pixelsynth
import json

with open("examples/config_dance_snes.json") as f:
    config = json.load(f)

result = run_pixelsynth(config)
```

---

## 📐 Configuration Reference

### Actor Configuration

```json
{
  "actor": {
    "type": "HUMANOID_BASE | HUMANOID_STYLIZED | QUADRUPED_BASE | ABSTRACT_RIG",
    "physique_profile": {
      "height": 1.8,
      "hip_scale": 1.0,
      "chest_scale": 1.0,
      "waist_scale": 1.0,
      "arm_scale": 1.0,
      "leg_scale": 1.0,
      "head_scale": 1.0
    },
    "skeleton_variant": "standard | combat | rpg | dance",
    "output_collection": "ActorCollection"
  }
}
```

### Motion Configuration

```json
{
  "motion": {
    "source": "pose_library | dance_factory | combat_library | physics_sim | custom",
    "library_id": "reggaeton_basic",
    "sequence_ids": ["pose_1", "pose_2"],
    "frame_range": [0, 60]
  }
}
```

### Camera Configuration

```json
{
  "camera": {
    "rig_type": "side_scroller | topdown | iso_true | iso_faux | directional_ring | orbital",
    "distance": 5.0,
    "direction_count": 8,
    "elevation_angle": 15.0
  }
}
```

### Style Configuration

```json
{
  "style": {
    "output_type": "pixel_art | faux_3d | photorealistic",
    "platform": "nes | snes | ps1 | gba | modern | 2.5d",
    "palette_size": 16,
    "dithering": "none | bayer | ordered | floyd_steinberg",
    "resolution": [64, 64],
    "outline": "none | black | colored | selective"
  }
}
```

### Export Configuration

```json
{
  "export": {
    "formats": ["sprite_sheet", "frames", "controlnet", "animatediff", "motion_lora"],
    "output_dir": "./output/my_batch",
    "include_ground_truth": true,
    "include_masks": true
  }
}
```

---

## 🎨 Platform Presets

| Platform | Palette | Resolution | Dithering | Notes |
|----------|---------|------------|-----------|-------|
| NES | 4 | 16×16 | None | 3 colors + transparent |
| SNES | 16 | 32×32 | None | 15 colors + transparent |
| GBA | 256 | 64×64 | Ordered | Full 8-bit palette |
| PS1 | 256 | 128×128 | None | With affine texture hints |
| Modern | 32 | 64×64 | Bayer | Indie pixel art style |
| 2.5D | 64 | 128×128 | None | HD-2D / Octopath style |

---

## 🤖 ML Export Formats

### ControlNet

```
controlnet/
├── source_images/        # RGB sprite renders
├── conditioning/         # Pose skeleton images + JSON
├── captions/             # Text descriptions
└── manifest.json         # Dataset manifest
```

**Conditioning Types:**
- OpenPose skeleton (18 keypoints)
- Depth maps
- Normal maps
- Segmentation masks

### AnimateDiff

```
animatediff/
├── seq_0000/             # 16-frame sequence
│   ├── 0000.png
│   ├── 0001.png
│   └── ...
├── seq_0001/
└── manifest.json
```

### Motion LoRA

```
motion_lora/
├── vectors/              # Per-frame motion deltas
│   ├── pair_0000.json
│   └── ...
└── labels.json           # Motion classification
```

**Motion Labels:**
- idle, subtle, walk, run, jump
- dance_swing, dance_twerk, dance_bollywood
- combat_punch, combat_kick, combat_block

---

## 🎭 Motion Libraries

### Dance Factory (50+ styles)

```python
from blender_agent import get_dance_adapter

adapter = get_dance_adapter()()
styles = adapter.get_available_styles()
# ['swing_basic', 'charleston', 'salsa', 'reggaeton', 'bollywood', ...]

poses = adapter.convert_to_pose_library("reggaeton_basic", frame_count=64)
```

**Categories:**
- **Latin:** salsa, bachata, merengue, cumbia, reggaeton
- **Urban:** hip_hop, breaking, popping, locking, krump
- **Swing:** swing_basic, charleston, lindy_hop
- **South Asian:** bollywood, bhangra, kathak
- **African:** afrobeat, kizomba, kuduro
- **Caribbean:** dancehall, soca, twerk
- **Club:** house, techno_shuffle, voguing

### Combat Adapter

```python
from blender_agent import get_combat_adapter

adapter = get_combat_adapter()()
styles = adapter.get_available_styles()
# {'combat': [...], 'fighting': [...], 'wrestling': [...]}

poses = adapter.convert_to_pose_sequence("fighting_karate_jab")
combo = adapter.generate_combo_sequence(["jab", "cross", "hook"], transition_frames=4)
```

### Physics Adapter

```python
from blender_agent import get_physics_adapter

adapter = get_physics_adapter()()

# Create soft-body region
adapter.create_soft_body_region("chest", [0, 0, 1.2], size=0.15)

# Simulate motion sequence
enhanced_poses = adapter.simulate_motion_sequence(base_poses, ["chest"], substeps=4)
```

---

## 📊 Ground Truth Schema

Per-frame ground truth includes:

```json
{
  "frame_index": 42,
  "timestamp_ms": 700.0,
  "actor_id": "actor_001",
  "pose_id": "reggaeton_frame_042",
  "skeleton": {
    "bone_transforms": {
      "Pelvis": {
        "head_world": [0.0, 0.0, 1.0],
        "tail_world": [0.0, 0.0, 1.2],
        "rotation_quaternion": [1, 0, 0, 0]
      }
    }
  },
  "camera": {
    "position": [5.0, 0.0, 1.5],
    "rotation": [0.707, 0.707, 0, 0],
    "projection_matrix": [[...], [...], [...], [...]]
  },
  "visibility": {
    "Pelvis": {
      "visible": true,
      "screen_position": [0.5, 0.4],
      "occluded": false
    }
  }
}
```

---

## 🔧 Dependencies

**Required:**
- Blender 3.6+ or 4.x
- Python 3.10+
- Pillow (PIL)

**Optional (for advanced features):**
- scikit-learn (color quantization)
- NumPy

---

## 📁 Integrated Source Modules

The pipeline integrates these existing modules from your codebase:

| Module | Purpose |
|--------|---------|
| `dance_factory.py` | 50+ dance style generators |
| `combat_styles.json` | Combat motion definitions |
| `fighting_styles.json` | Fighting game moves |
| `wrestling_styles.json` | Wrestling/grappling moves |
| `nsfw_soft_body_animation.py` | Soft-body physics |
| `procedural_physique_builder.py` | Body proportions |
| `Pixel_Art_Animation_Bible.markdown` | Style reference |
| `ANIMLOGICLAWS.md` | Frame consistency rules |
| `Dynamic_Palette_Swapping_Databank.json` | Palette systems |
| `AI_Assisted_Pixel_Art_Style_Transfer*.json` | Style transfer |

---

## 📝 License

MaySkull Systems - Internal Use

---

## 🔗 Related Documentation

- [SYNTHETIC_ACTOR_MODULE_DESIGN.md](./SYNTHETIC_ACTOR_MODULE_DESIGN.md)
- [POSE_LIBRARY_GROUNDTRUTH_SYSTEM.md](./POSE_LIBRARY_GROUNDTRUTH_SYSTEM.md)
- [CAMERA_RIG_MATH_SPEC.md](./CAMERA_RIG_MATH_SPEC.md)
- [PIXELSYNTH_ML_PIPELINE_DESIGN.md](./PIXELSYNTH_ML_PIPELINE_DESIGN.md)
