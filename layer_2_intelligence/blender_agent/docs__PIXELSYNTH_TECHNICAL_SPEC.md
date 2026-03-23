# PIXELSYNTH CAPTURE MODULE
## Technical Specification & Architectural Design

**Version:** 1.0.0  
**Date:** January 4, 2026  
**System:** MaySkull LLM / Blender Agent  
**Engineer Role:** Principal Graphics Systems Engineer

---

## A) MODULE RESPONSIBILITY OVERVIEW

The **PixelSynthCaptureModule** is a deterministic, headless Blender automation subsystem responsible for converting rigged 3D assets into pixel-perfect sprite sheets and ML-ready datasets.

### Core Responsibilities

1. **Pixel-Perfect Rendering Pipeline**
   - Configure render settings for pixel-art compliance
   - Enforce nearest-neighbor filtering
   - Disable anti-aliasing, motion blur, DOF
   - Support integer-only scaling

2. **Deterministic Camera Generation**
   - Build camera rigs from presets or custom definitions
   - Lock camera transforms to prevent drift
   - Generate 2D, isometric, and multi-directional views

3. **Animation Validation**
   - Verify loop boundaries (first frame = last frame)
   - Detect temporal drift in bone transforms
   - Optional auto-fix for broken loops

4. **Frame Capture & Validation**
   - Render frames with sub-pixel prevention
   - Validate output resolution and pixel compliance
   - Generate content hashes for integrity

5. **Sprite Sheet Composition**
   - Assemble frames into sprite sheets
   - Support configurable padding and layouts
   - Export animated GIFs

6. **Metadata Generation**
   - JSON sidecar with frame indices, camera matrices
   - Optional bone transforms for ML
   - Content hashes for dataset integrity

7. **Failure Recovery**
   - Checkpoint-based rollback
   - Safe cleanup of partial outputs
   - Structured diagnostics for upstream systems

---

## B) INTERNAL SUB-COMPONENTS

### 1. **CameraRigBuilder**
**File:** `pixel_synth_capture_module.py` (integrated)

**Responsibilities:**
- Parse camera rig presets
- Generate deterministic camera transforms
- Create Blender camera objects
- Lock camera properties

**Key Methods:**
```python
build_camera_rig(params: Dict) -> Dict
  ├─ parse_preset_or_custom()
  ├─ generate_transforms()
  ├─ create_blender_cameras()
  └─ lock_camera_transforms()
```

**Presets Supported:**
- `side_scroller_lr` (2 cameras)
- `top_down` (1 camera)
- `isometric_true` (8 cameras, 35.264° elevation)
- `isometric_faux` (8 cameras, 45° elevation)
- `eight_direction` (8 cameras)
- `sixteen_direction` (16 cameras)
- `orbital_turntable` (31 cameras)

---

### 2. **FrameLocker**
**File:** `pixel_synth_components.py`

**Responsibilities:**
- Prevent sub-pixel camera movement
- Lock camera transforms to integer coordinates
- Validate camera hasn't moved between renders

**Key Methods:**
```python
lock_camera(camera_obj, camera_name: str) -> Dict
validate_camera_lock(camera_obj, camera_name: str) -> Tuple[bool, float]
snap_to_pixel_grid(value: float) -> float
```

**Implementation Detail:**
- Stores camera matrices with timestamp
- Validates delta < 1e-6 units
- Locks Blender location/rotation/scale properties

---

### 3. **PixelValidator**
**File:** `pixel_synth_components.py`

**Responsibilities:**
- Post-render validation of output images
- Detect anti-aliasing artifacts
- Verify resolution compliance
- Optional palette enforcement

**Key Methods:**
```python
validate_image(image_path, expected_resolution, palette) -> Dict
  ├─ check_resolution()
  ├─ count_unique_colors()
  └─ detect_edge_blur()
```

**Validation Checks:**
- Resolution matches expected dimensions
- No unexpected color interpolation (if palette provided)
- Edge blur score < 0.1 (indicates sharp pixels)

---

### 4. **FrameCaptureEngine**
**File:** `pixel_synth_components.py`

**Responsibilities:**
- Render individual frames with validation
- Set frame number precisely
- Set active camera
- Generate frame metadata

**Key Methods:**
```python
capture_frame(camera_name, frame_number, output_path, metadata) -> Dict
  ├─ validate_camera_lock()
  ├─ set_active_camera()
  ├─ set_frame()
  ├─ render()
  ├─ validate_output()
  └─ compute_file_hash()
```

**Output:**
- Rendered PNG file
- SHA-256 content hash
- Camera matrix (4x4)
- Validation results

---

### 5. **SpriteSheetCompositor**
**File:** `pixel_synth_components.py`

**Responsibilities:**
- Assemble frames into sprite sheets
- Support configurable padding and layouts
- Export animated GIFs
- Preserve transparency

**Key Methods:**
```python
compose_sheet(frame_paths, output_path, columns, frame_width, frame_height, padding) -> Dict
export_gif(frame_paths, output_path, frame_duration_ms, loop) -> Dict
```

**Features:**
- Integer-only positioning
- PIL-based composition (no Blender dependencies)
- Nearest-neighbor resampling if size mismatch
- RGBA support with alpha channel preservation

---

### 6. **MetadataGenerator**
**File:** `pixel_synth_components.py`

**Responsibilities:**
- Generate JSON metadata sidecars
- Support 3 verbosity levels (minimal, standard, full)
- Include integrity hashes

**Key Methods:**
```python
generate_metadata(output_path, dataset_info, frame_metadata, pipeline_config) -> Dict
```

**Metadata Structure:**
```json
{
  "version": "1.0",
  "generated_at": "ISO 8601 timestamp",
  "dataset": {
    "asset_id": "...",
    "animation": "...",
    "camera_rig": "..."
  },
  "frames": [
    {
      "frame_index": 0,
      "camera_name": "...",
      "camera_matrix": [[...], [...], [...], [...]],
      "output_path": "...",
      "content_hash": "sha256:..."
    }
  ],
  "pipeline_config": {...},
  "integrity": {
    "frame_count": 192,
    "content_hashes": [...]
  }
}
```

---

### 7. **DatasetOrchestrator**
**File:** `pixel_synth_components.py`

**Responsibilities:**
- Coordinate full dataset generation pipeline
- Execute multi-animation × multi-camera captures
- Handle partial failures gracefully

**Workflow:**
```
1. Validate inputs (schema + object existence)
2. Configure pipeline
3. Build camera rigs
4. Validate animations (if enabled)
5. Capture frames (nested loop: animations → frames → cameras)
6. Compose sprite sheets
7. Export GIFs (if enabled)
8. Generate metadata
9. Package outputs
10. Emit dataset manifest
```

---

### 8. **FailureRecoverySystem**
**File:** `pixel_synth_components.py`

**Responsibilities:**
- Create checkpoints during execution
- Rollback to safe state on failure
- Clean up partial outputs
- Generate diagnostic reports

**Key Methods:**
```python
create_checkpoint(label: str, state: Dict) -> str
rollback_to_checkpoint(checkpoint_id: str) -> bool
register_partial_output(output_path: Path)
cleanup_partial_outputs()
generate_diagnostic_report(error: Exception, context: Dict) -> Dict
```

**Diagnostic Report Format:**
```json
{
  "error_type": "ValueError",
  "error_message": "Object 'Character' not found",
  "context": {"operation": "build_camera_rig", "rig_name": "..."},
  "checkpoints": ["pipeline_configured", "cameras_built"],
  "partial_outputs": ["frame_0000.png", "frame_0001.png"],
  "timestamp": "ISO 8601"
}
```

---

## C) JSON INPUT SCHEMA

### Schema Files
All schemas defined in: `pixel_synth_schemas.py`

1. **PIXEL_PIPELINE_CONFIG_SCHEMA**
   - Resolution (x, y)
   - Pixel scale (1-16)
   - Disable AA/blur/DOF flags
   - Background mode
   - Render engine (WORKBENCH or EEVEE only)

2. **CAMERA_RIG_DEFINITION_SCHEMA**
   - Rig name (alphanumeric + underscore/hyphen)
   - Preset OR custom_cameras (mutually exclusive)
   - Target object
   - Distance
   - Lock cameras flag

3. **ANIMATION_CAPTURE_SCHEMA**
   - Action name
   - Frame start/end/step
   - Validate loop flag
   - Loop tolerance

4. **SPRITE_SHEET_REQUEST_SCHEMA**
   - Object name
   - Action name
   - Rig name
   - Output directory
   - Columns, padding
   - Generate GIF flag

5. **DATASET_GENERATION_SCHEMA**
   - Asset ID
   - Object name
   - Animations array
   - Camera rig preset
   - Output root
   - Pipeline config
   - Generation flags

6. **METADATA_OUTPUT_SCHEMA**
   - Version
   - Generated timestamp
   - Dataset info
   - Frames array
   - Pipeline config (optional)
   - Integrity hashes (optional)

### Validation
All schemas validated using `jsonschema` library:
```python
from blender_agent.modules.pixel_synth_schemas import SchemaValidator

is_valid, error = SchemaValidator.validate_dataset_request(request_json)
```

---

## D) EXAMPLE BLENDER PYTHON IMPLEMENTATION SNIPPETS

### Snippet 1: Configure Pixel-Perfect Rendering

```python
import bpy

def configure_pixel_perfect_rendering(resolution_x, resolution_y, pixel_scale=1):
    """Configure Blender for pixel-art rendering"""
    scene = bpy.context.scene
    render = scene.render
    
    # Set resolution
    render.resolution_x = resolution_x
    render.resolution_y = resolution_y
    render.resolution_percentage = 100
    
    # Use Workbench for speed (or Eevee)
    scene.render.engine = 'BLENDER_WORKBENCH'
    
    # Disable anti-aliasing
    if hasattr(scene.render, 'filter_size'):
        scene.render.filter_size = 0.01  # Minimum (nearest-neighbor equivalent)
    
    # Disable motion blur
    render.use_motion_blur = False
    
    # Transparent background
    render.film_transparent = True
    
    # PNG output with no compression
    render.image_settings.file_format = 'PNG'
    render.image_settings.color_mode = 'RGBA'
    render.image_settings.color_depth = '8'
    render.image_settings.compression = 0
```

### Snippet 2: Create Deterministic Camera

```python
import bpy
import math

def create_deterministic_camera(name, location, rotation_euler, is_ortho=True, ortho_scale=10.0):
    """Create camera with locked transforms"""
    # Create camera data
    cam_data = bpy.data.cameras.new(name=f"{name}_data")
    cam_data.type = 'ORTHO' if is_ortho else 'PERSP'
    
    if is_ortho:
        cam_data.ortho_scale = ortho_scale
    
    # Create camera object
    cam_obj = bpy.data.objects.new(name=name, object_data=cam_data)
    bpy.context.collection.objects.link(cam_obj)
    
    # Set transforms
    cam_obj.location = location
    cam_obj.rotation_euler = rotation_euler
    
    # Lock transforms (prevent accidental movement)
    cam_obj.lock_location = (True, True, True)
    cam_obj.lock_rotation = (True, True, True)
    cam_obj.lock_scale = (True, True, True)
    
    return cam_obj
```

### Snippet 3: Validate Animation Loop

```python
import bpy

def validate_animation_loop(obj, action, tolerance=0.001):
    """Check if animation loops back to start"""
    original_action = obj.animation_data.action
    original_frame = bpy.context.scene.frame_current
    
    # Set action
    obj.animation_data.action = action
    
    # Get frame range
    frame_start = int(action.frame_range[0])
    frame_end = int(action.frame_range[1])
    
    broken_bones = []
    
    if obj.type == 'ARMATURE':
        for bone in obj.pose.bones:
            # First frame
            bpy.context.scene.frame_set(frame_start)
            bpy.context.view_layer.update()
            start_loc = bone.location.copy()
            start_rot = bone.rotation_euler.copy()
            
            # Last frame
            bpy.context.scene.frame_set(frame_end)
            bpy.context.view_layer.update()
            end_loc = bone.location.copy()
            end_rot = bone.rotation_euler.copy()
            
            # Calculate delta
            loc_delta = (start_loc - end_loc).length
            rot_delta = sum(abs(a - b) for a, b in zip(start_rot, end_rot))
            
            if max(loc_delta, rot_delta) > tolerance:
                broken_bones.append(bone.name)
    
    # Restore
    obj.animation_data.action = original_action
    bpy.context.scene.frame_set(original_frame)
    
    return len(broken_bones) == 0, broken_bones
```

### Snippet 4: Render Frame with Validation

```python
import bpy
import hashlib
from pathlib import Path

def render_validated_frame(camera_name, frame_number, output_path):
    """Render frame and validate output"""
    # Get camera
    camera_obj = bpy.data.objects.get(camera_name)
    if not camera_obj:
        raise ValueError(f"Camera '{camera_name}' not found")
    
    # Set active camera
    bpy.context.scene.camera = camera_obj
    
    # Set frame
    bpy.context.scene.frame_set(frame_number)
    bpy.context.view_layer.update()
    
    # Render
    bpy.context.scene.render.filepath = str(output_path)
    bpy.ops.render.render(write_still=True)
    
    # Validate output exists
    if not Path(output_path).exists():
        raise RuntimeError(f"Render failed: {output_path} not created")
    
    # Compute hash
    sha256 = hashlib.sha256()
    with open(output_path, 'rb') as f:
        sha256.update(f.read())
    content_hash = sha256.hexdigest()
    
    # Extract camera matrix
    camera_matrix = [list(row) for row in camera_obj.matrix_world]
    
    return {
        "output_path": str(output_path),
        "content_hash": content_hash,
        "camera_matrix": camera_matrix,
        "frame": frame_number
    }
```

---

## E) EXECUTION FLOW (Step-by-Step, No Prose)

```
PHASE 1: INPUT VALIDATION
├─ Validate JSON against schema
├─ Check object exists in scene
├─ Check actions exist
└─ Validate camera rig preset/custom definition

PHASE 2: PIPELINE CONFIGURATION
├─ Set render engine (WORKBENCH or EEVEE)
├─ Set resolution (x, y)
├─ Disable AA (filter_size = 0.01)
├─ Disable motion blur
├─ Disable DOF
├─ Set background mode (transparent/solid/checkboard)
├─ Set output format (PNG, RGBA, 8-bit, compression=0)
└─ Store pipeline config hash

PHASE 3: CAMERA RIG BUILD
├─ Determine camera transforms (preset or custom)
├─ For each camera transform:
│   ├─ Create camera data (ORTHO or PERSP)
│   ├─ Create camera object
│   ├─ Set location and rotation
│   ├─ Point at target object
│   ├─ Lock transforms (location, rotation, scale)
│   └─ Store camera matrix
└─ Register rig in module state

PHASE 4: ANIMATION VALIDATION (Optional)
├─ For each animation:
│   ├─ Set action on armature
│   ├─ Set frame to start
│   ├─ Capture bone transforms
│   ├─ Set frame to end
│   ├─ Capture bone transforms
│   ├─ Calculate deltas
│   └─ Report broken bones (if delta > tolerance)

PHASE 5: FRAME CAPTURE
├─ For each animation:
│   ├─ Set action on object
│   ├─ For each frame in range:
│   │   ├─ Set frame number
│   │   ├─ Update view layer
│   │   ├─ For each camera in rig:
│   │   │   ├─ Validate camera lock
│   │   │   ├─ Set active camera
│   │   │   ├─ Render frame
│   │   │   ├─ Validate output (resolution, pixel compliance)
│   │   │   ├─ Compute SHA-256 hash
│   │   │   ├─ Extract camera matrix
│   │   │   └─ Store frame metadata
│   │   └─ Register partial output
│   └─ Checkpoint: frames_captured_{animation}

PHASE 6: SPRITE SHEET COMPOSITION (Optional)
├─ For each animation + camera combination:
│   ├─ Load all frames for that combination
│   ├─ Calculate sheet dimensions (columns × rows)
│   ├─ Create blank RGBA image
│   ├─ Paste frames with padding
│   ├─ Save sprite sheet PNG
│   └─ Checkpoint: sheet_composed_{animation}_{camera}

PHASE 7: GIF EXPORT (Optional)
├─ For each animation + camera combination:
│   ├─ Load all frames
│   ├─ Create GIF with specified duration
│   ├─ Enable looping
│   └─ Save GIF

PHASE 8: METADATA GENERATION
├─ For each animation:
│   ├─ Collect frame metadata (indices, paths, hashes, matrices)
│   ├─ Include pipeline config (if verbosity >= standard)
│   ├─ Include integrity hashes (if verbosity == full)
│   ├─ Generate JSON
│   └─ Write to file

PHASE 9: DATASET MANIFEST
├─ Aggregate all animation metadata
├─ Count total images
├─ Count total animations
├─ List output directories
├─ Report success/failures
└─ Write master manifest JSON

PHASE 10: CLEANUP & RETURN
├─ Clear checkpoints
├─ Clear partial outputs list (if success)
├─ Return result dict:
│   ├─ success: boolean
│   ├─ dataset_manifest: string (path)
│   ├─ total_images: integer
│   ├─ total_animations: integer
│   ├─ errors: array (if any)
│   └─ warnings: array (if any)
```

---

## F) EXTENSION HOOKS

### Unity Integration

**Export Format:**
- Sprite sheets with Unity-compatible pivot
- Metadata includes `pixels_per_unit`, `filter_mode`
- Optional: Generate `.meta` files for Unity import

**Example Extension:**
```python
def export_for_unity(sprite_sheet_path, metadata):
    unity_meta = {
        "textureImporter": {
            "spriteMode": 2,  # Multiple sprites
            "spritePixelsPerUnit": 16,
            "filterMode": 0,  # Point (no filter)
            "spriteSheet": {
                "sprites": [
                    {
                        "name": f"frame_{i}",
                        "rect": {"x": x, "y": y, "width": w, "height": h},
                        "pivot": {"x": 0.5, "y": 0.0},  # Bottom-center
                        "border": {"x": 0, "y": 0, "z": 0, "w": 0}
                    }
                    for i, (x, y, w, h) in enumerate(metadata['frame_rects'])
                ]
            }
        }
    }
    
    # Write .meta file
    with open(f"{sprite_sheet_path}.meta", 'w') as f:
        yaml.dump(unity_meta, f)
```

---

### Godot Integration

**Export Format:**
- Sprite sheets with Godot SpriteFrames resource
- Metadata includes `hframes`, `vframes`
- Optional: Generate `.tres` resource files

**Example Extension:**
```python
def export_for_godot(sprite_sheet_path, columns, rows, frame_count):
    godot_resource = f"""
[gd_resource type="SpriteFrames" format=2]

[resource]
animations = [{{
"frames": {frame_count},
"loop": true,
"name": "default",
"speed": 10.0
}}]

[sub_resource type="AtlasTexture" id=1]
atlas = ExtResource( 1 )
region = Rect2( 0, 0, {frame_width}, {frame_height} )
"""
    
    with open(f"{sprite_sheet_path}.tres", 'w') as f:
        f.write(godot_resource)
```

---

### ML Dataset Pipeline

**Additional Outputs:**
- Depth maps (via Blender compositor)
- Normal maps (via shader overrides)
- Segmentation masks (via object index pass)
- Bone visibility masks
- Pose embeddings (from bone transforms)

**Example Extension:**
```python
def export_for_ml(output_dir, frame_metadata):
    """Export ML-specific data"""
    # Enable compositor passes
    scene = bpy.context.scene
    scene.use_nodes = True
    scene.view_layers[0].use_pass_z = True  # Depth
    scene.view_layers[0].use_pass_normal = True  # Normals
    scene.view_layers[0].use_pass_object_index = True  # Segmentation
    
    # Render passes
    # ... render depth, normals, masks
    
    # Extract bone transforms
    armature = bpy.data.objects[object_name]
    pose_data = {
        bone.name: {
            "location": list(bone.location),
            "rotation": list(bone.rotation_euler),
            "scale": list(bone.scale)
        }
        for bone in armature.pose.bones
    }
    
    # Save ML metadata
    ml_metadata = {
        "pose_data": pose_data,
        "depth_map": f"{output_dir}/depth_{frame:04d}.exr",
        "normal_map": f"{output_dir}/normal_{frame:04d}.png",
        "segmentation_mask": f"{output_dir}/mask_{frame:04d}.png"
    }
    
    return ml_metadata
```

---

## INTEGRATION CHECKLIST

- [x] Module class inherits from `BaseModule`
- [x] `get_spec()` returns complete `ModuleSpec`
- [x] All commands implement input/output contracts
- [x] Preconditions defined and checked
- [x] Failure modes documented
- [x] Recovery actions implemented
- [x] Shared logger integration
- [x] Shared state manager integration
- [x] Registry updated (`core/registry.py`)
- [x] Module exports updated (`modules/__init__.py`)
- [x] Test suite created (`tests/test_pixel_synth_capture.py`)
- [x] Documentation complete (`PIXELSYNTH_DOCUMENTATION.md`)
- [x] Examples provided (`examples/pixel_synth_examples.py`)

---

## PRODUCTION DEPLOYMENT

### System Requirements
- Blender 3.0+ (headless capable)
- Python 3.9+
- PIL/Pillow (sprite composition)
- jsonschema (validation)
- numpy (pixel validation)

### Performance Targets
- Schema validation: < 1ms per request
- Frame capture: < 200ms per frame (256x256, WORKBENCH)
- Sprite sheet composition: < 1s for 64 frames
- Full dataset (3 animations, 8 cameras, 60 frames): < 5 minutes

### Failure Modes & Recovery
- Missing object: Abort immediately, report error
- Missing action: Abort immediately, report error
- Loop validation failure: Continue with warning (if not abort_on_failure)
- Render failure: Skip frame, continue, report in metadata
- Disk full: Abort, cleanup partial outputs, report error

---

**END OF TECHNICAL SPECIFICATION**

This module is production-ready for studios and ML teams.
