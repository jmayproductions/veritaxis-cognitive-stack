# Camera Framing Integration Guide
## Complete Orthographic Scale Workflow

**Author:** MaySkull AI Systems  
**Date:** January 4, 2026  
**Status:** Production Ready

---

## 🎯 Quick Integration

### Step 1: Define Your Actor

```python
actor_bbox = {
    "width": 0.6,   # Shoulder width (world units)
    "height": 1.8,  # Full height
    "depth": 0.4    # Front-to-back depth
}
```

### Step 2: Auto-Calculate Camera Settings

```python
from modules.camera_rig_builder import auto_frame_actor

camera_config = auto_frame_actor(
    bbox_width=actor_bbox["width"],
    bbox_height=actor_bbox["height"],
    bbox_depth=actor_bbox["depth"],
    render_width=256,
    pixel_scale=2,
    margin=0.20  # 20% margin for extended limbs
)

# Result:
# {
#     'ortho_scale': 0.720113,
#     'PPU': 711,
#     'distance': 18.0,
#     'clip_start': 0.01,
#     'clip_end': 1000.0
# }
```

### Step 3: Use in Camera Rig Builder

```python
from modules.camera_rig_builder import CameraRigBuilder, FacingDirection

builder = CameraRigBuilder()

# Create side-scroller with auto-calculated settings
cameras = builder.build_side_scroller(
    distance=camera_config["distance"],
    height=0.95,  # Hip height
    resolution=(256, 256),
    ortho_scale=camera_config["ortho_scale"],
    facing=FacingDirection.RIGHT,
    rig_id="auto_framed_side"
)
```

---

## 📐 Standard Presets

### Option 1: Use Fixed PPU (Recommended)

```python
from modules.camera_rig_builder import calculate_ortho_scale_from_ppu

# Choose your PPU standard
PPU = 192  # Classic MK-style

# Calculate ortho scale
ortho_scale = calculate_ortho_scale_from_ppu(
    ppu=PPU,
    render_width=256,
    pixel_scale=2
)
# Result: ortho_scale = 2.6667

# Use this ortho_scale for ALL cameras in your project
```

### Option 2: Auto-Frame Each Actor

```python
# Different actor sizes, consistent framing
actors = {
    "hero": {"width": 0.6, "height": 1.8, "depth": 0.4},
    "boss": {"width": 0.9, "height": 2.5, "depth": 0.6},
    "minion": {"width": 0.5, "height": 1.5, "depth": 0.35}
}

for name, bbox in actors.items():
    config = auto_frame_actor(
        bbox["width"], bbox["height"], bbox["depth"],
        margin=0.20
    )
    print(f"{name}: PPU={config['PPU']}, ortho={config['ortho_scale']:.4f}")
```

---

## 🎮 Production Workflow

### Standardized Studio Setup

```python
# config/studio_standard.py

STUDIO_STANDARD = {
    # Rendering
    "render_width": 256,
    "render_height": 256,
    "pixel_scale": 2,
    "framerate": 30,
    
    # Framing (pick one and stick with it)
    "PPU": 192,  # Classic fighter framing
    "ortho_scale": 2.6667,
    "margin": 0.20,
    
    # Reference actor (for consistency)
    "reference_height": 1.8,  # Standard humanoid
    "reference_width": 0.6,
    "reference_depth": 0.4,
    
    # Camera settings
    "default_distance": 20.0,
    "clip_start": 0.01,
    "clip_end": 1000.0
}
```

### Build All Cameras with Standard

```python
from modules.camera_rig_builder import CameraRigBuilder
from config.studio_standard import STUDIO_STANDARD

def create_standard_camera_rigs():
    """Create all camera rigs with studio standard settings"""
    builder = CameraRigBuilder()
    
    resolution = (STUDIO_STANDARD["render_width"], 
                  STUDIO_STANDARD["render_height"])
    ortho_scale = STUDIO_STANDARD["ortho_scale"]
    distance = STUDIO_STANDARD["default_distance"]
    
    rigs = {}
    
    # Side scroller
    rigs["side_scroller"] = builder.build_side_scroller(
        distance=distance,
        height=0.95,
        resolution=resolution,
        ortho_scale=ortho_scale,
        facing=FacingDirection.RIGHT
    )
    
    # 8-direction ring
    rigs["ring_8"] = builder.build_directional_ring(
        distance=distance,
        resolution=resolution,
        ortho_scale=ortho_scale,
        direction_count=8,
        elevation=0.0
    )
    
    # Top-down
    rigs["top_down"] = builder.build_top_down(
        distance=distance,
        resolution=resolution,
        ortho_scale=ortho_scale
    )
    
    return rigs
```

---

## 📊 PPU Selection Guide

### By Game Genre

| Genre | Recommended PPU | Ortho Scale | Actor Height (1.8m) |
|-------|----------------|-------------|---------------------|
| **Fighting Game** | 192 | 2.667 | 346 px |
| **Beat 'em Up** | 256 | 2.0 | 461 px |
| **Platformer** | 128 | 4.0 | 230 px |
| **RTS** | 64-96 | 5.3-8.0 | 115-173 px |
| **Isometric RPG** | 128-192 | 2.667-4.0 | 230-346 px |

### By Art Style

| Style | Recommended PPU | Notes |
|-------|----------------|-------|
| **Pixel Art (Clean)** | 256 | Ultra clean math, 2.0 ortho |
| **Pixel Art (Classic)** | 192 | MK-style, good detail |
| **Low-Res** | 128 | More environment visible |
| **High-Res** | 384-512 | Very detailed, close-up |

---

## 🧪 Testing Your Setup

### Test Script

```python
# test_camera_setup.py

from modules.camera_rig_builder import (
    calculate_actor_pixel_height,
    calculate_ortho_scale_from_ppu
)

def test_camera_setup(ppu, actor_height, render_width=256, pixel_scale=2):
    """Test your camera setup"""
    
    # Calculate ortho scale
    ortho_scale = calculate_ortho_scale_from_ppu(ppu, render_width, pixel_scale)
    
    # Calculate sprite height
    sprite_height = calculate_actor_pixel_height(actor_height, ppu)
    
    # Calculate final output size
    final_size = render_width * pixel_scale
    
    # Calculate headroom
    headroom = final_size - sprite_height
    headroom_pct = (headroom / final_size) * 100
    
    print(f"PPU: {ppu}")
    print(f"Ortho Scale: {ortho_scale:.4f}")
    print(f"Actor Height: {actor_height}m → {sprite_height}px")
    print(f"Final Output: {final_size}×{final_size}px")
    print(f"Headroom: {headroom}px ({headroom_pct:.1f}%)")
    
    # Validation
    if sprite_height > final_size:
        print("⚠️  WARNING: Actor too large for frame!")
    elif headroom_pct < 5:
        print("⚠️  WARNING: Very tight framing, consider more margin")
    elif headroom_pct > 50:
        print("⚠️  WARNING: Actor too small, lots of wasted space")
    else:
        print("✅ Good framing!")

# Test your setup
test_camera_setup(ppu=192, actor_height=1.8)
```

---

## 🎯 Common Patterns

### Pattern 1: Fixed PPU for Entire Project

```python
# Best for: Consistent art style, roster of similar characters

PROJECT_PPU = 192

# All cameras use this
ortho_scale = calculate_ortho_scale_from_ppu(PROJECT_PPU, 256, 2)

# Scale actors to fit
# - Standard human: 1.8m → 346px
# - Large boss: 2.5m → 480px (still fits)
# - Small enemy: 1.2m → 230px
```

### Pattern 2: Auto-Frame Each Actor Type

```python
# Best for: Varied character sizes, focus on each character

def create_actor_camera(actor_name, bbox):
    config = auto_frame_actor(
        bbox["width"], bbox["height"], bbox["depth"],
        margin=0.25  # Extra margin for safety
    )
    
    # Each actor gets optimal framing
    return config

# Hero gets PPU=711 (tight)
# Boss gets PPU=474 (wider to fit)
```

### Pattern 3: Hybrid (Recommended)

```python
# Best for: Production quality + flexibility

# Define PPU tiers
PPU_TIERS = {
    "hero": 256,     # Main characters, high detail
    "standard": 192,  # Normal characters
    "wide": 128      # Crowds, environment shots
}

def get_camera_for_actor(actor_type):
    ppu = PPU_TIERS.get(actor_type, 192)
    ortho_scale = calculate_ortho_scale_from_ppu(ppu, 256, 2)
    return ortho_scale
```

---

## 📋 Integration Checklist

### Setup Phase
- [ ] Choose studio standard PPU (recommended: 192 or 256)
- [ ] Define reference actor dimensions
- [ ] Calculate standard ortho_scale
- [ ] Set camera distance (10× max actor dimension)
- [ ] Configure clipping planes

### Per-Actor Phase
- [ ] Measure actor bounding box
- [ ] Decide: use standard PPU or auto-frame?
- [ ] Calculate expected sprite dimensions
- [ ] Verify actor fits in frame with margin
- [ ] Test render one frame

### Validation Phase
- [ ] Check sprite pixel height matches expectation
- [ ] Verify PPU is integer (pixel-perfect)
- [ ] Confirm consistent scaling across cameras
- [ ] Test extreme poses (punches, kicks extended)

---

## 🔧 Troubleshooting

### Actor Too Large in Frame

**Problem:** Sprite height > frame height

**Solution:**
```python
# Option 1: Increase ortho_scale (zoom out)
ortho_scale = ortho_scale * 1.2

# Option 2: Lower PPU
PPU = PPU - 32

# Option 3: Add more margin
margin = 0.30  # Instead of 0.20
```

### Actor Too Small in Frame

**Problem:** Sprite using < 50% of frame height

**Solution:**
```python
# Option 1: Decrease ortho_scale (zoom in)
ortho_scale = ortho_scale * 0.8

# Option 2: Increase PPU
PPU = PPU + 64
```

### Inconsistent Scaling

**Problem:** Different cameras show different actor sizes

**Solution:**
```python
# Ensure ALL cameras use same PPU/ortho_scale
STANDARD_ORTHO = 2.6667

# Apply to all rig types
for rig in rigs:
    rig.ortho_scale = STANDARD_ORTHO
```

---

## 📚 Additional Resources

- [ORTHOGRAPHIC_SCALE_GUIDE.md](ORTHOGRAPHIC_SCALE_GUIDE.md) - Complete math reference
- [CAMERA_RIG_MATH_SPEC.md](CAMERA_RIG_MATH_SPEC.md) - Camera specifications
- [demo/test_auto_framing.py](demo/test_auto_framing.py) - Auto-framing test suite
- [modules/camera_rig_builder.py](modules/camera_rig_builder.py) - Implementation

---

## ✅ Quick Start Summary

**For MK-style sprites (recommended):**

```python
# 1. Set standard
PPU = 192
ortho_scale = 2.6667
render_size = 256
pixel_scale = 2

# 2. Create cameras
from modules.camera_rig_builder import CameraRigBuilder

builder = CameraRigBuilder()
cameras = builder.build_side_scroller(
    distance=20.0,
    height=0.95,
    resolution=(256, 256),
    ortho_scale=2.6667,
    facing=FacingDirection.RIGHT
)

# 3. Done! All actors at 1.8m will be ~346px tall
```

---

**Generated by MaySkull AI Systems**  
**"Integer PPU = Pixel-Perfect Sprites"**
