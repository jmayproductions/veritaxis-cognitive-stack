# Sprite Camera Calibration Guide

**How to visualize and verify your sprite camera is set up correctly.**

## Overview

Sprite capture quality depends entirely on camera calibration:
- ✅ **Frame coverage**: Character fills 50-80% of frame
- ✅ **Orthogonal vectors**: Up/forward/right are perpendicular
- ✅ **Consistent framing**: All animation frames fit within bounds
- ✅ **No distortion**: Orthographic projection only

## Tools Available

### 1. **Python CLI Tool** - `sprite_camera_visualizer.py`

Fast validation from command line without GUI.

```bash
python tools/sprite_camera_visualizer.py
```

**Output:**
- ASCII diagram of camera setup
- Frame coverage calculation
- Direction vector validation
- Orthogonality check
- JSON report with full details

**Example Output:**
```
╔════════════════════════════════════════╗
║       SPRITE CAMERA SIDE VIEW          ║
╠════════════════════════════════════════╣
║  Camera at: (0.0, -10.0, 1.7)         ║
║  Orthoscale: 3.5                      ║
║  Character height: 2.0 units          ║
║  CAM                                  ║
║   \                                   ║
║    \→ [====CHAR====]                  ║
╚════════════════════════════════════════╝

VALIDATION RESULTS
Valid: True
Successes:
  ✓ Orthographic scale is reasonable
  ✓ Character fill ratio is good: 57.1%
Frame Coverage:
  Fill: 57.1% (GOOD)
```

### 2. **Interactive Web Tool** - `sprite_calibrator.py`

Real-time visualization with live adjustments.

```bash
python -m uvicorn tools.sprite_calibrator:app --reload --port 8001
```

Then open: http://localhost:8001

**Features:**
- Preset camera positions (side-scroller, top-down, isometric)
- Slider adjustments for all parameters
- Live 2D preview showing character in frame
- Fill ratio calculation
- Direction vector display
- Generate calibration report

## Key Parameters

### Camera Position (X, Y, Z)

| Preset | Position | Use Case |
|--------|----------|----------|
| Side Scroller | (0, -10, 1.7) | Classic 2D platformer view |
| Top Down | (0, 0, 12) | Bird's eye view (Zelda-style) |
| Isometric | (8, 8, 8) | 3/4 angle (Diablo-style) |
| Custom | User defined | Experiment with sliders |

**Intuition:**
- **X**: Left (-) to Right (+)
- **Y**: Back (-10 = away) to Front (0 = at origin)
- **Z**: Below (0) to Above (↑)

### Orthographic Scale

Controls the size of the visible area. **This is the most important parameter.**

```
Ortho Scale = 3.5
Resolution = 64x64 pixels

Visible area in Blender units = 3.5 (height) x 4.67 (width)
```

**Finding the Right Value:**

1. Character is 2.0 units tall
2. You want it to fill 50-80% of frame
3. Calculate ortho_scale:

```
ortho_scale = character_height / desired_fill_ratio
ortho_scale = 2.0 / 0.6 = 3.33
```

### Pixels Per Unit

How many pixels represent 1 Blender unit.

- **64 PPU**: Standard (1 Blender unit = 64 pixels)
- **128 PPU**: Hi-res (more detail per unit)
- **32 PPU**: Lo-res (larger visible area)

## Validation Checklist

### ✅ Camera Setup
- [ ] Camera position makes sense (not clipping character)
- [ ] Rotation points camera at origin/character
- [ ] Orthographic scale is set (not perspective)
- [ ] Distance from origin is reasonable (5-15 units)

### ✅ Frame Coverage
- [ ] Character fills 50-80% of frame height
- [ ] Head has clearance above
- [ ] Feet have clearance below
- [ ] Character doesn't rotate in 2D space

### ✅ Direction Vectors
- [ ] Forward and Up vectors are orthogonal (dot ≈ 0.0)
- [ ] All three axes are perpendicular
- [ ] Forward points toward character
- [ ] Up points up (positive Z)

### ✅ Capture Preparation
- [ ] Character is at origin or known offset
- [ ] Animations are properly keyed
- [ ] Pose library is loaded
- [ ] Test render shows correct framing

## Common Issues & Fixes

### Issue: Character too large (>90% fill)

**Problem:** Character fills almost entire frame, will be cut off in corners.

**Solution:**
```
# Increase ortho_scale
ortho_scale = 5.0  # was 3.5
```

**Or:** Move camera further away
```
position = (0, -15, 1.7)  # was (0, -10, 1.7)
```

### Issue: Character too small (<30% fill)

**Problem:** Character appears tiny in frame, loses detail.

**Solution:**
```
# Decrease ortho_scale
ortho_scale = 2.0  # was 3.5
```

**Or:** Move camera closer
```
position = (0, -8, 1.7)  # was (0, -10, 1.7)
```

### Issue: "Forward and Up not orthogonal"

**Problem:** Camera rotation angles aren't correct, directions cross.

**Solution:** Use a preset camera setup instead:
```python
# Instead of custom angles:
rotation = (0, 90, 0)  # Side scroller
rotation = (90, 0, 0)  # Top down
rotation = (54.74, 45, 0)  # Isometric (true)
```

### Issue: Animation clips during rotation

**Problem:** Character bounding box rotates outside frame bounds.

**Solution:**
1. Increase ortho_scale by 10-20%
2. Or reduce character height in pose library
3. Or add bone constraints to prevent extreme rotation

## Recommended Configurations

### Side Scroller (Classic 2D)
```python
camera = {
    "location": (0, -10, 1.7),
    "rotation": (0, 90, 0),
    "ortho_scale": 3.5,
    "pixels_per_unit": 64,
    "character_height": 2.0  # Should fill ~57%
}
```

### Top Down (Isometric)
```python
camera = {
    "location": (0, 0, 12),
    "rotation": (90, 0, 0),
    "ortho_scale": 8.0,
    "pixels_per_unit": 64,
    "character_height": 2.0  # Should fill ~25%
}
```

### True Isometric (3/4 View)
```python
camera = {
    "location": (8, 8, 8),
    "rotation": (54.74, 45, 0),
    "ortho_scale": 5.0,
    "pixels_per_unit": 64,
    "character_height": 2.0  # Should fill ~40%
}
```

## Calibration Workflow

### Step 1: Choose Preset
```bash
python tools/sprite_calibrator.py
# Load "Side Scroller" preset
```

### Step 2: Adjust Ortho Scale
- Slider: "Orthoscale"
- Target: Character fill 50-80%
- Watch: Fill ratio updates in real-time

### Step 3: Fine-tune Position
- Adjust X, Y, Z sliders
- Watch: ASCII preview updates
- Target: Character centered, not clipping

### Step 4: Validate Vectors
- Check: Direction vectors orthogonal
- Check: Forward points correct direction
- Check: Up points up

### Step 5: Generate Report
- Click: "Generate Report"
- Get: JSON config to use in Blender

### Step 6: Test in Blender
```python
# In Blender script:
from camera_config import config
setup_camera(**config)
```

## Programmatic Usage

### Python API

```python
from tools.sprite_camera_visualizer import (
    SpriteCameraVisualizer,
    CameraConfig,
    SpriteFrameSpec,
    CameraType
)

# Define camera
camera = CameraConfig(
    name="my_camera",
    location=(0, -10, 1.7),
    rotation_euler=(0, 1.5708, 0),  # 90 degrees
    ortho_scale=3.5,
    camera_type=CameraType.ORTHOGRAPHIC
)

# Define frame
frame = SpriteFrameSpec(
    resolution_width=64,
    resolution_height=64,
    pixels_per_unit=64.0,
    expected_character_height=2.0
)

# Validate
visualizer = SpriteCameraVisualizer(camera, frame)
report = visualizer.generate_calibration_report()

# Check result
if report["sections"]["validation"]["valid"]:
    print("✓ Camera is calibrated correctly!")
else:
    for issue in report["sections"]["validation"]["issues"]:
        print(f"✗ {issue}")
```

## Integration with DAG Pipeline

In the orchestrator DAG:

```yaml
nodes:
  - node_id: camera_setup
    module_name: camera_array
    command: create_camera
    inputs:
      name: "sprite_cam"
      location: [0, -10, 1.7]
      rotation: [0, 1.5708, 0]
      orthographic: true
      ortho_scale: 3.5
    outputs:
      - camera_name
```

## Troubleshooting

**"Direction vectors don't match my setup"**
- Make sure rotation is in radians, not degrees
- Order matters: typically XYZ rotation order
- Use a preset instead of manual angles

**"JSON report shows different values"**
- JSON uses radians for rotation (multiply degrees by π/180)
- Location is in Blender units
- Ortho scale is final, not multiplied

**"Frame coverage changes with animation"**
- Characters bend/rotate during animation
- Increase ortho_scale by 10-20% for safety
- Or constrain bone rotations

## Next Steps

1. **Use Interactive Tool**: Run `sprite_calibrator.py` to experiment
2. **Generate Config**: Get JSON config from web tool
3. **Test in Blender**: Load config and do test render
4. **Iterate**: Adjust parameters and re-validate
5. **Save Config**: Store in orchestrator DAG

## Reference

- [CAMERA_RIG_MATH_SPEC.md](../docs/CAMERA_RIG_MATH_SPEC.md) - Mathematical details
- [PIXELSYNTH_TECHNICAL_SPEC.md](../docs/PIXELSYNTH_TECHNICAL_SPEC.md) - Full pixel pipeline
- [PixelSynthCaptureModule](../modules/pixel_synth_capture_module.py) - Implementation
