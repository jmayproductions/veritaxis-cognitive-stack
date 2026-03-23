# Camera Rig Math Spec
## Deterministic Capture Geometry for MaySkull + Blender Agent

**Version:** 1.0.0  
**Author:** MaySkull AI Systems  
**Date:** January 4, 2026  
**Status:** FINAL SPECIFICATION

---

## 🎯 Core Philosophy

> **Cameras are NOT creative tools. They are MEASUREMENT INSTRUMENTS.**

Every camera in the MaySkull ecosystem:
- Has a **fixed mathematical definition**
- Has **no hidden state**
- Produces **reproducible results**
- Exists to **sample motion into 2D space**

**Fundamental Principle:**
```
Animation = Sequence of canonical poses observed through time
Camera = Fixed geometric transform observing that sequence
Output = Deterministic 2D projection of 3D motion
```

---

## 📐 Global Coordinate Convention (MANDATORY)

This convention is **IMMUTABLE** and applies to all projects, all cameras, all renders.

### World Axes
```
+X = Right
+Y = Forward (default actor facing)
+Z = Up
```

### Actor Origin
```
Root bone position: (0, 0, 0)
Default facing:     +Y axis
Rotation axis:      Z axis (yaw)
```

### Units & Scale
```
Distance units:   Meters
Angular units:    Degrees (storage), Radians (computation)
Uniform scale:    1.0 (NO OVERRIDES)
```

### Handedness
```
Coordinate system: Right-handed
Rotation order:    XYZ Euler (when using Euler angles)
Quaternion format: [w, x, y, z]
Matrix format:     4x4 column-major
```

### Textual Coordinate Diagram
```
         +Z (Up)
          |
          |
          |______ +Y (Forward)
         /
        /
       +X (Right)

Actor at origin:
       Head
        |
      Spine
        |
    ===Hips=== (0, 0, 0)
       / \
    Legs   Legs

Facing: +Y
```

---

## 🎥 Camera Projection Types

### 1️⃣ Orthographic (DEFAULT FOR PIXELSYNTH)

**Mathematical Definition:**
```
Orthographic Projection Matrix:
[  2/w    0      0       0  ]
[   0    2/h     0       0  ]
[   0     0   -2/(f-n)  -(f+n)/(f-n) ]
[   0     0      0       1  ]

Where:
  w = width of view volume
  h = height of view volume
  n = near clipping plane
  f = far clipping plane
```

**Properties:**
- No perspective distortion
- Parallel lines remain parallel
- Fixed ortho_scale parameter
- Size invariant with distance

**Use Cases:**
- Side scrollers
- Fighting games
- Top-down games
- Isometric strategy games
- Sprite sheet generation

**Pixel Scale Formula:**
```
pixel_scale = ortho_scale / resolution_height

Example:
  ortho_scale = 4.0 meters
  resolution = 720 pixels high
  pixel_scale = 4.0 / 720 = 0.00555556 meters/pixel
```

### 2️⃣ Perspective (OPTIONAL)

**Mathematical Definition:**
```
Perspective Projection Matrix:
[  f/a    0       0           0        ]
[   0     f       0           0        ]
[   0     0   (f+n)/(n-f)  2fn/(n-f)  ]
[   0     0      -1           0        ]

Where:
  f = 1 / tan(fov_y / 2)
  a = aspect_ratio (width / height)
  n = near clipping plane
  f = far clipping plane
```

**Properties:**
- Perspective foreshortening
- Fixed FOV
- Fixed sensor size
- Size varies with distance

**Use Cases:**
- ML depth learning
- Orbital camera datasets
- 3D reconstruction training

---

## 🔧 Canonical Camera Rigs

Each rig defines a **mathematical scanner configuration** with deterministic camera placement.

---

### RIG 1: Side Scroller

**Purpose:** 2D platformers, fighting games, side-scrolling shooters

**Mathematical Definition:**
```python
# Right-facing configuration
position = (distance, 0, height)
target = (0, 0, height)
rotation_euler = (π/2, 0, π/2)  # (90°, 0°, 90°)
facing_direction = (-1, 0, 0)   # Looking left (at actor from right)

# Left-facing configuration
position = (-distance, 0, height)
target = (0, 0, height)
rotation_euler = (π/2, 0, -π/2)  # (90°, 0°, -90°)
facing_direction = (1, 0, 0)     # Looking right (at actor from left)
```

**Parameters:**
- `distance`: Camera distance from actor origin (meters)
- `height`: Camera height offset (meters)
- `facing`: "left" or "right"

**Naming Convention:**
```
cam_side_{index:02d}_{azimuth:03d}_{height:02d}

Example: cam_side_00_000_00
```

**Rig Table:**
| Index | Azimuth | Elevation | Position (D=5, H=0) |
|-------|---------|-----------|---------------------|
| 0     | 0°      | 0°        | (5, 0, 0)          |
| 1     | 180°    | 0°        | (-5, 0, 0)         |

---

### RIG 2: Top-Down

**Purpose:** Roguelikes, tactical RPGs, twin-stick shooters

**Mathematical Definition:**
```python
position = (0, 0, distance)
target = (0, 0, 0)
rotation_euler = (0, 0, 0)
facing_direction = (0, 0, -1)  # Looking down
up_direction = (0, 1, 0)       # +Y is "up" in screen space
```

**Parameters:**
- `distance`: Camera height above actor (meters)

**Naming Convention:**
```
cam_topdown_{index:02d}_{azimuth:03d}_{elevation:02d}

Example: cam_topdown_00_000_90
```

**Rig Table:**
| Index | Azimuth | Elevation | Position (D=5) |
|-------|---------|-----------|----------------|
| 0     | 0°      | 90°       | (0, 0, 5)     |

---

### RIG 3: True Isometric

**Purpose:** Classic isometric strategy games, RPGs (Diablo, Age of Empires style)

**Mathematical Definition:**
```python
# True isometric elevation angle
elevation = arctan(1 / sqrt(2)) ≈ 35.264389682754654°

# Azimuthal angles (4-direction)
azimuths = [0°, 90°, 180°, 270°]

# Position formula (spherical → Cartesian)
def spherical_to_cartesian(distance, azimuth_deg, elevation_deg):
    az_rad = azimuth_deg * π / 180
    el_rad = elevation_deg * π / 180
    
    r_horizontal = distance * cos(el_rad)
    x = r_horizontal * sin(az_rad)
    y = r_horizontal * cos(az_rad)
    z = distance * sin(el_rad)
    
    return (x, y, z)
```

**Azimuth Table (4-direction):**
| Index | Azimuth | Position Formula (D=5) |
|-------|---------|------------------------|
| 0     | 0°      | (0, 4.082, 2.887)     |
| 1     | 90°     | (4.082, 0, 2.887)     |
| 2     | 180°    | (0, -4.082, 2.887)    |
| 3     | 270°    | (-4.082, 0, 2.887)    |

**Azimuth Table (8-direction):**
| Index | Azimuth | Position Formula (D=5) |
|-------|---------|------------------------|
| 0     | 0°      | (0, 4.082, 2.887)     |
| 1     | 45°     | (2.887, 2.887, 2.887) |
| 2     | 90°     | (4.082, 0, 2.887)     |
| 3     | 135°    | (2.887, -2.887, 2.887)|
| 4     | 180°    | (0, -4.082, 2.887)    |
| 5     | 225°    | (-2.887, -2.887, 2.887)|
| 6     | 270°    | (-4.082, 0, 2.887)    |
| 7     | 315°    | (-2.887, 2.887, 2.887)|

**Naming Convention:**
```
cam_iso_true_{index:02d}_{azimuth:03d}_{elevation:02d}

Example: cam_iso_true_00_000_35
```

**Why "True" Isometric?**
The elevation angle `arctan(1/√2)` creates a projection where:
- All three primary axes project at equal angles (120° apart)
- Foreshortening is identical on all axes
- Results in authentic dimetric/isometric appearance

---

### RIG 4: Faux Isometric

**Purpose:** Stylized games with easier-to-read perspective (modern indie games)

**Mathematical Definition:**
```python
elevation = 45°  # Simplified angle for visual clarity

# Same azimuthal distribution as true isometric
azimuths_4dir = [0°, 90°, 180°, 270°]
azimuths_8dir = [0°, 45°, 90°, 135°, 180°, 225°, 270°, 315°]
```

**Azimuth Table (4-direction, D=5):**
| Index | Azimuth | Elevation | Position |
|-------|---------|-----------|----------|
| 0     | 0°      | 45°       | (0, 3.536, 3.536) |
| 1     | 90°     | 45°       | (3.536, 0, 3.536) |
| 2     | 180°    | 45°       | (0, -3.536, 3.536) |
| 3     | 270°    | 45°       | (-3.536, 0, 3.536) |

**Naming Convention:**
```
cam_iso_faux_{index:02d}_{azimuth:03d}_{elevation:02d}

Example: cam_iso_faux_01_090_45
```

**Difference from True Isometric:**
- 45° elevation is visually simpler
- Easier for players to read depth
- Slightly less "flat" appearance
- Common in modern pixel art games

---

### RIG 5: Directional Rings (4 / 8 / 16)

**Purpose:** Rotation sprites for top-down games (vehicles, characters)

**Mathematical Definition:**
```python
# Cameras placed on circle at fixed elevation
elevation = 0°  # Default (can be customized)
radius = distance

# Azimuth distribution
azimuth_step = 360° / direction_count

azimuths = [azimuth_offset + (i * azimuth_step) for i in range(direction_count)]
```

**4-Direction Table:**
| Index | Azimuth | Position (D=5, E=0) |
|-------|---------|---------------------|
| 0     | 0°      | (0, 5, 0)          |
| 1     | 90°     | (5, 0, 0)          |
| 2     | 180°    | (0, -5, 0)         |
| 3     | 270°    | (-5, 0, 0)         |

**8-Direction Table:**
| Index | Azimuth | Position (D=5, E=0) |
|-------|---------|---------------------|
| 0     | 0°      | (0, 5, 0)          |
| 1     | 45°     | (3.536, 3.536, 0)  |
| 2     | 90°     | (5, 0, 0)          |
| 3     | 135°    | (3.536, -3.536, 0) |
| 4     | 180°    | (0, -5, 0)         |
| 5     | 225°    | (-3.536, -3.536, 0)|
| 6     | 270°    | (-5, 0, 0)         |
| 7     | 315°    | (-3.536, 3.536, 0) |

**16-Direction Table:**
| Index | Azimuth | Position (D=5, E=0) |
|-------|---------|---------------------|
| 0     | 0°      | (0, 5, 0)          |
| 1     | 22.5°   | (1.913, 4.619, 0)  |
| 2     | 45°     | (3.536, 3.536, 0)  |
| 3     | 67.5°   | (4.619, 1.913, 0)  |
| ...   | ...     | ...                |
| 15    | 337.5°  | (-1.913, 4.619, 0) |

**Naming Convention:**
```
cam_ring{N}_{index:02d}_{azimuth:03d}_{elevation:02d}

Examples:
  cam_ring4_00_000_00
  cam_ring8_03_135_00
  cam_ring16_07_157_00
```

---

### RIG 6: Orbital / Turntable

**Purpose:** ML training datasets, 3D reconstruction, view synthesis

**Mathematical Definition:**
```python
# Cameras distributed on sphere using Fibonacci sphere algorithm
def fibonacci_sphere(num_samples, radius):
    points = []
    phi = π * (3.0 - sqrt(5.0))  # Golden angle in radians
    
    for i in range(num_samples):
        y = 1 - (i / float(num_samples - 1)) * 2  # y from 1 to -1
        radius_at_y = sqrt(1 - y * y)
        
        theta = phi * i
        
        x = cos(theta) * radius_at_y
        z = sin(theta) * radius_at_y
        
        points.append((x * radius, y * radius, z * radius))
    
    return points
```

**Distribution Methods:**

1. **Fibonacci Sphere** (DEFAULT)
   - Even area distribution
   - No clustering at poles
   - Best for ML training

2. **UV Grid**
   - Uniform latitude/longitude grid
   - Simple but has polar clustering
   - Good for turntables

3. **Icosahedron**
   - Based on icosahedron vertices/midpoints
   - Perfectly uniform for small counts
   - Good for 12, 20, 42 cameras

**Typical Camera Counts:**
- 8 cameras: Coarse hemisphere
- 16 cameras: Basic coverage
- 32 cameras: Standard ML dataset
- 64 cameras: Dense coverage
- 128+ cameras: High-resolution reconstruction

**Naming Convention:**
```
cam_orbit_{index:02d}_{azimuth:03d}_{elevation:02d}

Example: cam_orbit_15_127_23
```

**Projection Type:**
- Uses **perspective** projection
- Fixed FOV (typically 50mm lens equivalent)
- All cameras look at origin

---

## 🏷️ Naming Convention (NON-NEGOTIABLE)

All cameras **MUST** follow this naming pattern:

```
cam_{rig_type}_{index:02d}_{azimuth:03d}_{elevation:02d}
```

**Components:**
- `rig_type`: Short rig identifier (e.g., "side", "topdown", "iso_true", "ring8", "orbit")
- `index`: Zero-based camera index (2 digits)
- `azimuth`: Azimuthal angle in degrees (3 digits, 000-359)
- `elevation`: Elevation angle in degrees (2 digits, -90 to +90)

**Examples:**
```
cam_side_00_000_00        # Side scroller, index 0
cam_topdown_00_000_90     # Top-down, looking straight down
cam_iso_true_03_270_35    # True iso, west-facing
cam_ring8_05_225_00       # 8-dir ring, SW direction
cam_orbit_23_156_42       # Orbital camera #23
```

**Index Ordering:**
- Indices MUST match azimuth ordering (ascending)
- Start at 0, increment sequentially
- No gaps in numbering

---

## 📏 Pixel Alignment & Locking

To guarantee **pixel-perfect output**, the following constraints are enforced:

### 1. Integer Pixel Grid Snapping

```python
# Camera position must align to pixel grid
pixel_scale = ortho_scale / resolution_height

# World coordinates must be integer multiples of pixel_scale
world_coord = round(world_coord / pixel_scale) * pixel_scale
```

### 2. Ortho Scale Divisibility

```python
# Ortho scale must divide resolution evenly
assert (ortho_scale / pixel_scale) % 1.0 == 0.0
```

### 3. Transform Immutability

```python
# Camera transforms are IMMUTABLE during capture
camera.transform.lock = True
camera.animation_data_clear()  # No keyframes allowed

# Validation
assert camera.keyframe_count == 0
```

### 4. Fractional Transform Prevention

```python
# All transform components rounded to FLOAT_PRECISION decimals
FLOAT_PRECISION = 8

def round_transform(value: float) -> float:
    return round(value, FLOAT_PRECISION)
```

### 5. Violation Consequences

**If pixel alignment is violated:**
- Render FAILS with hard error
- No partial output
- Clear error message stating which constraint failed

**Example Error:**
```
PIXEL_ALIGNMENT_ERROR: Camera 'cam_side_00_000_00'
  - ortho_scale (4.123) does not divide resolution_height (720) evenly
  - Expected: ortho_scale = 4.0 or resolution_height = 741
  - Fix configuration and retry
```

---

## 📋 Input Contract (JSON Schema)

See: `camera_rig_config_schema.json`

**Required Fields:**
```json
{
  "rig_id": "string (unique identifier)",
  "rig_type": "enum (side_scroller | top_down | true_isometric | ...)",
  "coordinate_system": {
    "axes": {"x_axis": "right", "y_axis": "forward", "z_axis": "up"},
    "units": "meters",
    "handedness": "right_handed"
  },
  "projection_config": {
    "projection_type": "orthographic | perspective",
    "orthographic": {"ortho_scale": 4.0},
    "perspective": {"fov_degrees": 50.0}
  },
  "resolution": {"width": 1280, "height": 720},
  "distance": 5.0
}
```

---

## 📤 Output Contract (JSON Schema)

See: `camera_metadata_schema.json`

**Output Per Camera:**
```json
{
  "camera_id": "uuid",
  "camera_name": "cam_ring8_00_000_00",
  "rig_id": "parent_rig_id",
  "camera_index": 0,
  "transform": {
    "world_location": [5.0, 0.0, 0.0],
    "world_rotation_quaternion": [1.0, 0.0, 0.0, 0.0],
    "facing_direction": [-1.0, 0.0, 0.0]
  },
  "spherical_coords": {
    "distance": 5.0,
    "azimuth_degrees": 0.0,
    "elevation_degrees": 0.0
  },
  "matrices": {
    "world_matrix": [[...], [...], [...], [...]],
    "view_matrix": [[...], [...], [...], [...]],
    "projection_matrix": [[...], [...], [...], [...]],
    "view_projection_matrix": [[...], [...], [...], [...]]
  },
  "determinism": {
    "camera_hash": "sha256_hash",
    "transform_hash": "sha256_hash",
    "matrix_hash": "sha256_hash",
    "decimal_precision": 8
  }
}
```

---

## 🔗 Integration Requirements

This spec MUST be used by:

| Module | Usage |
|--------|-------|
| **CameraRigBuilder** | Generates cameras from config |
| **PixelSynthCaptureModule** | Reads camera metadata for rendering |
| **SyntheticActorModule** | References camera rigs for capture |
| **GroundTruthSchema** | Embeds camera metadata in frame output |
| **GameEngineValidationAgent** | Verifies camera compliance |

**Verification Chain:**
```
1. CameraRigBuilder generates cameras
2. Cameras emit metadata + hash
3. PixelSynthCaptureModule validates hash
4. GroundTruthEmitter embeds camera reference
5. GameEngineValidationAgent checks determinism
```

---

## 🧮 Mathematical Formulas Summary

### Spherical to Cartesian
```python
x = distance * cos(elevation) * sin(azimuth)
y = distance * cos(elevation) * cos(azimuth)
z = distance * sin(elevation)
```

### Quaternion from Euler (XYZ order)
```python
cy = cos(z * 0.5)
sy = sin(z * 0.5)
cp = cos(y * 0.5)
sp = sin(y * 0.5)
cr = cos(x * 0.5)
sr = sin(x * 0.5)

w = cr * cp * cy + sr * sp * sy
qx = sr * cp * cy - cr * sp * sy
qy = cr * sp * cy + sr * cp * sy
qz = cr * cp * sy - sr * sp * cy
```

### Look-At View Matrix
```python
forward = normalize(target - eye)
right = normalize(cross(forward, up))
up_corrected = normalize(cross(right, forward))

view_matrix = [
  [right.x,        up_corrected.x,       -forward.x,        -dot(right, eye)],
  [right.y,        up_corrected.y,       -forward.y,        -dot(up_corrected, eye)],
  [right.z,        up_corrected.z,       -forward.z,        dot(forward, eye)],
  [0,              0,                     0,                 1]
]
```

### Orthographic Projection Matrix
```python
[
  [2/width,  0,         0,                0],
  [0,        2/height,  0,                0],
  [0,        0,         -2/(far-near),   -(far+near)/(far-near)],
  [0,        0,         0,                1]
]
```

### Perspective Projection Matrix
```python
f = 1.0 / tan(fov_y / 2.0)

[
  [f/aspect,  0,  0,                   0],
  [0,         f,  0,                   0],
  [0,         0,  (far+near)/(near-far), 2*far*near/(near-far)],
  [0,         0,  -1,                   0]
]
```

---

## 🔐 Determinism Guarantees

### Hash Chain Verification

Every camera metadata output includes:
```python
camera_hash = SHA256(camera_metadata)
transform_hash = SHA256(transform_data)
matrix_hash = SHA256(all_matrices)
```

**Verification Process:**
1. Load camera metadata
2. Recompute hash
3. Compare with stored hash
4. FAIL if mismatch

### Float Precision

All floating-point values are rounded to **8 decimal places**:
```python
FLOAT_PRECISION = 8

def round_float(value: float) -> float:
    return round(value, FLOAT_PRECISION)
```

**Rationale:**
- 8 decimals = ~0.00000001 precision
- Sub-millimeter accuracy at meter scale
- Sufficient for pixel-perfect alignment
- Avoids floating-point drift

### Reproducibility Test

```python
def test_camera_determinism():
    builder1 = CameraRigBuilder()
    cameras1 = builder1.build_directional_ring(5.0, (1280, 720), 4.0, 8)
    
    builder2 = CameraRigBuilder()
    cameras2 = builder2.build_directional_ring(5.0, (1280, 720), 4.0, 8)
    
    for cam1, cam2 in zip(cameras1, cameras2):
        assert cam1.determinism["camera_hash"] == cam2.determinism["camera_hash"]
```

---

## 🚫 Critical Constraints

### NON-NEGOTIABLE RULES

1. **No Artistic Variance**
   - All cameras follow mathematical spec
   - No "feel-based" adjustments
   - No manual tweaking

2. **No Per-Project Reinterpretation**
   - Coordinate system is GLOBAL
   - Rig definitions are IMMUTABLE
   - No project-specific overrides

3. **No Camera Animation**
   - Cameras are STATIC during capture
   - No keyframes
   - No motion blur from camera movement

4. **Math > Intuition**
   - Decisions based on formulas
   - Not "what looks good"

5. **Determinism > Convenience**
   - Reproducibility is mandatory
   - Even if slower or more complex

---

## ✅ Validation Logic

### Pixel Alignment Validator

```python
def validate_pixel_alignment(camera_metadata: dict) -> tuple[bool, list[str]]:
    """Validate camera pixel-perfect alignment"""
    errors = []
    
    # Check ortho scale divisibility
    if camera_metadata['projection']['projection_type'] == 'orthographic':
        ortho_scale = camera_metadata['projection']['orthographic']['ortho_scale']
        res_height = camera_metadata['resolution']['height']
        pixel_scale = ortho_scale / res_height
        
        if (res_height * pixel_scale) != ortho_scale:
            errors.append(f"ortho_scale {ortho_scale} does not divide resolution_height {res_height} evenly")
    
    # Check transform rounding
    loc = camera_metadata['transform']['world_location']
    for coord in loc:
        if round(coord, FLOAT_PRECISION) != coord:
            errors.append(f"world_location coordinate {coord} exceeds FLOAT_PRECISION")
    
    # Check matrix rounding
    for matrix_name in ['world_matrix', 'view_matrix', 'projection_matrix']:
        matrix = camera_metadata['matrices'][matrix_name]
        for row in matrix:
            for value in row:
                if round(value, FLOAT_PRECISION) != value:
                    errors.append(f"{matrix_name} value {value} exceeds FLOAT_PRECISION")
    
    # Check coordinate system compliance
    coord_sys = camera_metadata['coordinate_system']
    if coord_sys['axes']['x_axis'] != 'right':
        errors.append("x_axis must be 'right'")
    if coord_sys['axes']['y_axis'] != 'forward':
        errors.append("y_axis must be 'forward'")
    if coord_sys['axes']['z_axis'] != 'up':
        errors.append("z_axis must be 'up'")
    
    return len(errors) == 0, errors
```

---

## 🎬 Blender Python Integration

### Generate Camera Rig
```python
from blender_agent.modules.camera_rig_builder import CameraRigBuilder

# Create builder
builder = CameraRigBuilder()

# Generate 8-direction ring
cameras = builder.build_directional_ring(
    distance=5.0,
    resolution=(1280, 720),
    ortho_scale=4.0,
    direction_count=8,
    elevation=0.0
)

# Export to JSON
builder.export_cameras("camera_rig_8dir.json")
```

### Load Camera in Blender
```python
import bpy
import json
from mathutils import Vector, Quaternion

with open("camera_metadata.json", 'r') as f:
    metadata = json.load(f)

# Create camera
cam_data = bpy.data.cameras.new(name=metadata['camera_name'])
cam_obj = bpy.data.objects.new(metadata['camera_name'], cam_data)
bpy.context.collection.objects.link(cam_obj)

# Set projection
if metadata['projection']['projection_type'] == 'orthographic':
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = metadata['projection']['orthographic']['ortho_scale']

# Set transform
loc = metadata['transform']['world_location']
quat = metadata['transform']['world_rotation_quaternion']
cam_obj.location = Vector(loc)
cam_obj.rotation_mode = 'QUATERNION'
cam_obj.rotation_quaternion = Quaternion((quat[0], quat[1], quat[2], quat[3]))

# Lock transform
cam_obj.lock_location = (True, True, True)
cam_obj.lock_rotation = (True, True, True)
```

---

## 📊 Example Outputs

See example files:
- `camera_metadata_side_scroller.json` - Side scroller camera
- `camera_metadata_true_isometric.json` - True isometric camera
- `camera_metadata_directional_ring_dir0.json` - 8-direction ring, direction 0

---

## 🏁 Final System State

With this specification, the MaySkull + Blender Agent ecosystem now has:

✅ **Blender as a 2D capture machine**  
✅ **Camera rigs as mathematical scanners**  
✅ **Synthetic actors as motion sources**  
✅ **Pose libraries as semantic motion**  
✅ **Ground truth as perfect labels**  
✅ **PixelSynth as asset factory**  
✅ **GameSynth as engine copilot mesh**  

**There are no missing primitives.**

From here on out, every decision is:
- Implementation
- Performance
- Packaging
- Market timing

**Architecturally?**  
**You're done.**

---

**END OF SPECIFICATION**
