# Orthographic Scale to Pixel Mapping Guide
## Pixel-Perfect Camera Framing for Sprite Capture

**Author:** MaySkull AI Systems  
**Date:** January 4, 2026  
**Purpose:** Deterministic ortho scale calculation for consistent sprite framing

---

## 🎯 Core Relationship

In Blender, **Orthographic Scale = world units visible across the camera view**.

### Pixels Per Unit (PPU) Formula

```
PPU = (Rx × S) / ortho_scale
```

Where:
- **Rx** = render width in pixels (e.g., 256)
- **S** = integer upscaler (pixel_scale, e.g., 2)
- **ortho_scale** = Blender camera "Orthographic Scale"

### Inverse Formula (Calculate Ortho Scale)

```
ortho_scale = (Rx × S) / PPU
```

**Goal:** Make PPU an integer so world-to-pixel mapping is clean and consistent.

---

## 📐 Recommended Presets for MK-Style Sprites

### Base Configuration
- **Render Resolution:** 256×256 pixels
- **Pixel Scale:** 2 (nearest-neighbor upscale)
- **Final Output:** 512×512 pixels

### Standard PPU Presets

| Final PPU | Ortho Scale | Notes |
|-----------|-------------|-------|
| **512** | **1.0** | Very tight framing, high detail |
| **256** | **2.0** | ✅ **Best default** (sweet spot) |
| **192** | **2.6667** | Classic fighter framing |
| **128** | **4.0** | Bigger scene, more margin |
| **64** | **8.0** | Very zoomed out, wide staging |

### ✅ Recommended Default

**PPU = 256** (256 final pixels per world unit)

```python
ortho_scale = (256 × 2) / 256 = 2.0
```

**Why?** Ultra clean math, lots of pixel density, not microscopic.

---

## 🎬 Automatic Actor Framing

### Step 1: Measure Actor Bounding Box

Get actor dimensions in world units:
- `bbox_width_world` (X span for side view)
- `bbox_height_world` (Z span, vertical)
- `bbox_depth_world` (Y span, forward/back)

### Step 2: Add Margin (Don't Clip Punches)

```python
margin = 0.20  # 20% margin (recommended)
desired_width = bbox_width_world × (1 + margin)
```

**Recommended Margins:**
- Side-scroller: 20-25% (allow for extended limbs)
- Top-down: 15-20%
- Isometric: 25-30% (diagonal projection needs extra space)

### Step 3: Quantize to Integer PPU

```python
PPU = round((Rx × S) / desired_width)
```

### Step 4: Calculate Ortho Scale

```python
ortho_scale = (Rx × S) / PPU
```

This guarantees **integer pixel mapping**.

### Python Implementation

```python
def calculate_ortho_scale(
    bbox_width: float,
    render_width: int = 256,
    pixel_scale: int = 2,
    margin: float = 0.20
) -> tuple[float, int]:
    """
    Calculate optimal orthographic scale for actor framing.
    
    Returns:
        (ortho_scale, PPU) - Deterministic pixel-perfect values
    """
    # Add margin
    desired_width = bbox_width * (1.0 + margin)
    
    # Calculate PPU (round to integer)
    final_resolution = render_width * pixel_scale
    PPU = round(final_resolution / desired_width)
    
    # Calculate ortho scale
    ortho_scale = final_resolution / PPU
    
    return ortho_scale, PPU
```

---

## 📏 Camera Distance for Orthographic Rigs

**Important:** Distance does NOT change framing in orthographic projection, so keep it simple.

### Safe Universal Rule

```
D = 10 × max(bbox_width, bbox_depth, bbox_height)
```

**Example:**
- Actor max dimension: 2.0 units
- Camera distance: D = 20.0 units

**Why 10×?** 
- Prevents near-clipping issues
- Keeps actor well within frustum
- Provides safe working distance

### Clipping Planes (Set Once, Forget Forever)

```python
clip_start = 0.01
clip_end = 1000.0  # Or 10× larger than D
```

This prevents "why did my mesh disappear?" moments.

---

## 🎮 MK-Style "Scan Stage" Standard

For consistency across all assets, standardize actor size first.

### Standardize Hero Height

Make your reference humanoid:
- **Height:** 1.8 world units (approximate human meters)
- **Target sprite height:** ~320-350 pixels in 512×512 frame

### Calculate Standard PPU

**Option 1: PPU = 256 (ultra clean)**

```
Actor height in pixels = 1.8 × 256 = 460 px
```

Result: Big, close-up fighter (Street Fighter style)

**Option 2: PPU = 192 (classic fighter)**

```
Actor height in pixels = 1.8 × 192 = 346 px
```

Result: Classic Mortal Kombat framing

**Option 3: PPU = 128 (full body with headroom)**

```
Actor height in pixels = 1.8 × 128 = 230 px
```

Result: More environment visible, wider shots

### Ortho Scale Calculation

For **PPU = 192** (recommended classic fighter):

```
ortho_scale = (256 × 2) / 192 = 2.6667
```

For **PPU = 256** (maximum simplicity):

```
ortho_scale = (256 × 2) / 256 = 2.0
```

---

## 🔧 Quick "Do This Now" Defaults

### Recommended Production Settings

```python
CAMERA_DEFAULTS = {
    # Render settings
    "render_width": 256,
    "render_height": 256,
    "pixel_scale": 2,
    
    # Framing settings
    "PPU": 192,  # Classic fighter framing
    "ortho_scale": 2.6667,  # Calculated from PPU
    "margin": 0.20,  # 20% margin
    
    # Distance and clipping
    "distance": 20.0,  # 10× typical actor max dimension
    "clip_start": 0.01,
    "clip_end": 1000.0,
    
    # Actor reference
    "reference_height": 1.8,  # Human-scale in world units
}
```

### Alternative: Maximum Simplicity

```python
CAMERA_DEFAULTS_SIMPLE = {
    "render_width": 256,
    "render_height": 256,
    "pixel_scale": 2,
    "PPU": 256,  # Ultra clean
    "ortho_scale": 2.0,  # Perfect integer
    "distance": 20.0,
    "clip_start": 0.01,
    "clip_end": 1000.0,
}
```

---

## 📊 Comparison Table: Different Actor Sizes

Assuming **ortho_scale = 2.667** (PPU = 192):

| Actor Height (world) | Height in Pixels | Framing |
|---------------------|------------------|---------|
| 1.5m | 288 px | Small character |
| 1.8m (human) | 346 px | ✅ Standard fighter |
| 2.0m | 384 px | Large fighter |
| 2.5m | 480 px | Boss character |

All with consistent PPU = 192 pixels per world unit.

---

## 🎯 Camera Rig Type Recommendations

### Side Scroller
```python
ortho_scale = 2.667  # PPU = 192
distance = 20.0
height = 0.95  # Hip height for side view
margin = 0.25  # Extra for extended punches
```

### 8-Direction Ring
```python
ortho_scale = 2.667  # PPU = 192
distance = 20.0
elevation = 0.0  # Horizontal ring
margin = 0.30  # Extra for diagonal attacks
```

### Top-Down (RTS)
```python
ortho_scale = 4.0  # PPU = 128 (wider view)
distance = 30.0
elevation = 90.0  # Straight down
margin = 0.15  # Less margin needed
```

### Isometric
```python
ortho_scale = 3.0  # PPU = 170 (compromise)
distance = 25.0
elevation = 35.264  # True isometric
margin = 0.30  # Extra for diagonal projection
```

---

## 🔐 Determinism Guarantees

### Integer PPU = Pixel-Perfect Mapping

When PPU is an integer:
- ✅ Each world unit maps to exact pixel count
- ✅ No sub-pixel aliasing
- ✅ Consistent scaling across all frames
- ✅ Predictable sprite dimensions

### Formula Verification

```python
# Given
render_width = 256
pixel_scale = 2
PPU = 192  # Integer

# Calculate ortho scale
ortho_scale = (256 × 2) / 192 = 2.6666666...

# Verify: What's visible in world units?
visible_width = (256 × 2) / 192 = 2.6667 units

# Verify: How many pixels per unit?
pixels_per_unit = (256 × 2) / 2.6667 = 192 ✅

# Perfect round-trip
```

---

## 📝 Integration with Camera Rig Builder

### Enhanced Camera Configuration Schema

```json
{
  "render_settings": {
    "width": 256,
    "height": 256,
    "pixel_scale": 2
  },
  "framing_settings": {
    "PPU": 192,
    "ortho_scale": 2.6667,
    "auto_calculate": true,
    "margin": 0.20
  },
  "actor_reference": {
    "height": 1.8,
    "bbox_width": 0.6,
    "bbox_depth": 0.4
  },
  "camera_settings": {
    "distance": 20.0,
    "clip_start": 0.01,
    "clip_end": 1000.0
  }
}
```

### Auto-Framing Function

```python
def auto_frame_actor(
    actor_bbox: dict,
    render_width: int = 256,
    pixel_scale: int = 2,
    margin: float = 0.20
) -> dict:
    """
    Automatically calculate optimal camera framing.
    
    Args:
        actor_bbox: {"width": 0.6, "height": 1.8, "depth": 0.4}
        render_width: Base render width in pixels
        pixel_scale: Integer upscale factor
        margin: Framing margin (0.0 to 1.0)
    
    Returns:
        {
            "ortho_scale": 2.6667,
            "PPU": 192,
            "distance": 20.0,
            "clip_start": 0.01,
            "clip_end": 1000.0
        }
    """
    # Determine controlling dimension (width for side views)
    bbox_width = actor_bbox["width"]
    bbox_height = actor_bbox["height"]
    bbox_depth = actor_bbox["depth"]
    
    # Add margin
    desired_width = bbox_width * (1.0 + margin)
    
    # Calculate integer PPU
    final_resolution = render_width * pixel_scale
    PPU = round(final_resolution / desired_width)
    
    # Calculate ortho scale
    ortho_scale = final_resolution / PPU
    
    # Calculate safe distance
    max_dimension = max(bbox_width, bbox_height, bbox_depth)
    distance = 10.0 * max_dimension
    
    return {
        "ortho_scale": ortho_scale,
        "PPU": PPU,
        "distance": distance,
        "clip_start": 0.01,
        "clip_end": max(1000.0, distance * 10)
    }
```

---

## 🎨 Artistic Guidelines

### When to Use Which PPU

**PPU = 512 (ortho_scale = 1.0)**
- Extreme close-ups
- Facial animations
- Detail showcase shots
- Not recommended for full-body combat

**PPU = 256 (ortho_scale = 2.0)** ✅
- Close-up fighters
- High detail sprites
- Modern 2D fighters
- Best for 512×512+ output

**PPU = 192 (ortho_scale = 2.667)** ✅
- Classic fighter framing
- Mortal Kombat style
- Full body with headroom
- **Recommended default**

**PPU = 128 (ortho_scale = 4.0)**
- Wider shots
- Multiple characters in frame
- Environmental context
- RTS-style games

**PPU = 64 (ortho_scale = 8.0)**
- Very wide shots
- Stage showcase
- Cinematic moments
- Not for gameplay sprites

---

## 🚀 Production Workflow

### 1. Define Your Standard

Pick one PPU and stick with it across all assets:

```python
STUDIO_STANDARD = {
    "PPU": 192,
    "ortho_scale": 2.6667,
    "reference_height": 1.8,
}
```

### 2. Size Your Actors

Scale all actors to fit the standard:
- Humans: 1.8 units tall
- Small characters: 1.5 units tall
- Large characters: 2.5 units tall

### 3. Let the Math Handle Framing

```python
# Actor dimensions
actor = {"width": 0.6, "height": 1.8, "depth": 0.4}

# Auto-calculate camera
camera_config = auto_frame_actor(actor, margin=0.20)

# Use the calculated ortho_scale
# Result: Consistent framing across all assets
```

### 4. Verify Pixel Mapping

```python
# Check that actor height maps to expected pixels
expected_pixels = actor["height"] * PPU
print(f"Actor will be {expected_pixels} pixels tall")

# For 1.8m actor with PPU=192:
# 1.8 × 192 = 345.6 ≈ 346 pixels ✅
```

---

## 📊 Quick Reference Table

| Config | Render | Scale | PPU | Ortho | Actor Height | Use Case |
|--------|--------|-------|-----|-------|--------------|----------|
| Tight | 256 | 2 | 512 | 1.0 | 921px | Close-up |
| Standard | 256 | 2 | 256 | 2.0 | 460px | Modern fighter |
| Classic | 256 | 2 | 192 | 2.667 | 346px | ✅ MK-style |
| Wide | 256 | 2 | 128 | 4.0 | 230px | RTS view |
| Cinematic | 256 | 2 | 64 | 8.0 | 115px | Showcase |

*Assumes 1.8 unit tall actor*

---

## ✅ Validation Checklist

- [ ] PPU is an integer
- [ ] Ortho scale calculated from PPU formula
- [ ] Distance = 10× max actor dimension
- [ ] Clip start = 0.01, clip end = 1000+
- [ ] Margin applied (15-30% depending on rig type)
- [ ] Actor height × PPU = expected pixel height
- [ ] Consistent PPU across all camera rigs in project

---

## 🔗 Related Documentation

- [CAMERA_RIG_MATH_SPEC.md](CAMERA_RIG_MATH_SPEC.md) - Camera mathematics
- [camera_rig_builder.py](modules/camera_rig_builder.py) - Implementation
- [MK_DEMO](demo/MK_DEMO) - Reference implementation

---

**Generated by MaySkull AI Systems**  
**"Integer PPU = Pixel-Perfect Sprites"**
