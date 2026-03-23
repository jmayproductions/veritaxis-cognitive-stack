"""
DatasetCaptureModule - ML Dataset Generation
=============================================

Specialized module for generating ML training datasets from Blender.

Commands:
- generate_pose_dataset: Capture poses from multiple angles
- generate_animation_dataset: Capture animation frames
- generate_sprite_sheet: Create sprite sheets from frames
- generate_turntable: Create turntable sequence
- export_with_metadata: Export with JSON metadata sidecar
"""

from typing import Dict, Any, List
from pathlib import Path
import json
from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


class DatasetCaptureModule(BaseModule):
    """
    ML dataset generation module.
    
    Designed for creating high-quality, consistent datasets for:
    - Sprite generation
    - Pose estimation
    - 3D reconstruction
    - Animation training data
    - Style transfer
    """
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="dataset_capture",
            version="1.0.0",
            category=ModuleCategory.DATASET,
            description="ML dataset generation with metadata and consistency enforcement",
            commands={
                "generate_pose_dataset": CommandSpec(
                    name="generate_pose_dataset",
                    description="Generate dataset of object/armature poses from multiple camera angles",
                    inputs={
                        "armature_name": {"type": "string", "required": False, "description": "Armature for pose data (optional)"},
                        "object_name": {"type": "string", "required": True, "description": "Main object to capture"},
                        "output_dir": {"type": "string", "required": True},
                        "poses": {"type": "array", "items": "object", "required": True,
                                 "description": "List of pose definitions [{name, transforms}]"},
                        "camera_preset": {"type": "string", "default": "ISOMETRIC_8"},
                        "resolution": {"type": "integer", "default": 512},
                        "format": {"type": "string", "enum": ["PNG", "JPEG"], "default": "PNG"},
                        "include_depth": {"type": "boolean", "default": False},
                        "include_normals": {"type": "boolean", "default": False}
                    },
                    outputs={"image_count": "integer", "metadata_file": "string", "output_files": "array"},
                    preconditions=["Object must exist"],
                    failure_modes=["Object not found", "Invalid pose data"],
                    recovery_actions=["Skip invalid poses"]
                ),
                
                "generate_animation_dataset": CommandSpec(
                    name="generate_animation_dataset",
                    description="Capture animation frames from multiple angles",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "action_name": {"type": "string", "required": False},
                        "output_dir": {"type": "string", "required": True},
                        "frame_start": {"type": "integer", "required": True},
                        "frame_end": {"type": "integer", "required": True},
                        "frame_step": {"type": "integer", "default": 1},
                        "camera_preset": {"type": "string", "default": "SPRITE_8"},
                        "resolution": {"type": "integer", "default": 256},
                        "export_gif": {"type": "boolean", "default": True},
                        "export_spritesheet": {"type": "boolean", "default": True}
                    },
                    outputs={"frame_count": "integer", "animations": "object"},
                    preconditions=["Object must exist"],
                    failure_modes=["No animation data"],
                    recovery_actions=[]
                ),
                
                "generate_sprite_sheet": CommandSpec(
                    name="generate_sprite_sheet",
                    description="Combine frames into sprite sheet",
                    inputs={
                        "input_frames": {"type": "array", "items": "string", "required": True},
                        "output_path": {"type": "string", "required": True},
                        "columns": {"type": "integer", "default": 8},
                        "frame_width": {"type": "integer", "required": True},
                        "frame_height": {"type": "integer", "required": True},
                        "padding": {"type": "integer", "default": 0}
                    },
                    outputs={"spritesheet_path": "string", "dimensions": "array"},
                    preconditions=["Input frames must exist"],
                    failure_modes=["Missing frames", "Inconsistent sizes"],
                    recovery_actions=["Skip missing frames"]
                ),
                
                "generate_turntable": CommandSpec(
                    name="generate_turntable",
                    description="Generate turntable rotation sequence",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "output_dir": {"type": "string", "required": True},
                        "frame_count": {"type": "integer", "default": 36, "description": "Frames for 360 degrees"},
                        "resolution": {"type": "integer", "default": 512},
                        "elevation": {"type": "float", "default": 30.0},
                        "distance": {"type": "float", "default": 5.0},
                        "export_gif": {"type": "boolean", "default": True}
                    },
                    outputs={"frames": "array", "gif_path": "string"},
                    preconditions=["Object must exist"],
                    failure_modes=["Object not found"],
                    recovery_actions=[]
                ),
                
                "capture_with_variations": CommandSpec(
                    name="capture_with_variations",
                    description="Capture with lighting/material variations for data augmentation",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "output_dir": {"type": "string", "required": True},
                        "variations": {"type": "array", "items": "object", "required": True,
                                      "description": "List of variation configs"},
                        "base_camera": {"type": "string", "required": False}
                    },
                    outputs={"variation_count": "integer", "files": "array"},
                    preconditions=["Object must exist"],
                    failure_modes=["Invalid variation config"],
                    recovery_actions=["Skip invalid variations"]
                ),
                
                "export_metadata": CommandSpec(
                    name="export_metadata",
                    description="Export dataset metadata as JSON",
                    inputs={
                        "output_path": {"type": "string", "required": True},
                        "include_scene": {"type": "boolean", "default": True},
                        "include_objects": {"type": "boolean", "default": True},
                        "include_render_settings": {"type": "boolean", "default": True},
                        "custom_data": {"type": "object", "required": False}
                    },
                    outputs={"metadata_path": "string"},
                    preconditions=[],
                    failure_modes=["Write permission denied"],
                    recovery_actions=[]
                )
            }
        )
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        """Execute a dataset command"""
        params = context.parameters
        
        if command == "generate_pose_dataset":
            return self._generate_pose_dataset(params)
        elif command == "generate_animation_dataset":
            return self._generate_animation_dataset(params)
        elif command == "generate_sprite_sheet":
            return self._generate_sprite_sheet(params)
        elif command == "generate_turntable":
            return self._generate_turntable(params)
        elif command == "capture_with_variations":
            return self._capture_with_variations(params)
        elif command == "export_metadata":
            return self._export_metadata(params)
        else:
            raise ValueError(f"Unknown command: {command}")
    
    def _generate_pose_dataset(self, params: Dict) -> Dict:
        """Generate pose dataset"""
        object_name = params["object_name"]
        output_dir = params["output_dir"].replace('\\', '/')
        poses = params.get("poses", [])
        camera_preset = params.get("camera_preset", "ISOMETRIC_8")
        resolution = params.get("resolution", 512)
        format = params.get("format", "PNG")
        armature_name = params.get("armature_name")
        
        # Camera preset angles
        preset_angles = {
            "ISOMETRIC_8": [(45, i * 45) for i in range(8)],
            "SPRITE_4": [(30, i * 90) for i in range(4)],
            "SPRITE_8": [(30, i * 45) for i in range(8)],
            "TOP_DOWN": [(90, 0)],
        }
        
        angles = preset_angles.get(camera_preset, preset_angles["ISOMETRIC_8"])
        
        script = f'''
import bpy
import json
import os
import math
from mathutils import Vector, Euler

# Setup
obj = bpy.data.objects.get("{object_name}")
if not obj:
    raise ValueError("Object not found: {object_name}")

output_dir = r"{output_dir}"
os.makedirs(output_dir, exist_ok=True)

poses = {json.dumps(poses)}
angles = {angles}
resolution = {resolution}
format_ext = "{format.lower()}"

# Configure render
scene = bpy.context.scene
render = scene.render
render.resolution_x = resolution
render.resolution_y = resolution
render.resolution_percentage = 100
render.film_transparent = True
render.image_settings.file_format = "{format}"
render.image_settings.color_mode = 'RGBA'

# Create temporary camera
cam_data = bpy.data.cameras.new(name="_DatasetCam")
cam_data.type = 'PERSP'
cam_data.lens = 50
cam_obj = bpy.data.objects.new(name="_DatasetCam", object_data=cam_data)
bpy.context.collection.objects.link(cam_obj)
scene.camera = cam_obj

# Calculate camera distance based on object size
bounds = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
size = max((max(b[i] for b in bounds) - min(b[i] for b in bounds)) for i in range(3))
distance = size * 2.5

output_files = []
metadata = {{"poses": [], "cameras": [], "files": []}}

armature = bpy.data.objects.get("{armature_name}") if "{armature_name}" else None

for pose_idx, pose in enumerate(poses):
    pose_name = pose.get("name", f"pose_{{pose_idx:03d}}")
    
    # Apply pose (if transforms provided)
    if "transforms" in pose:
        transforms = pose["transforms"]
        if "location" in transforms:
            obj.location = Vector(transforms["location"])
        if "rotation" in transforms:
            obj.rotation_euler = Euler(transforms["rotation"])
        if "scale" in transforms:
            obj.scale = Vector(transforms["scale"])
    
    # Apply armature pose if provided
    if armature and "bone_rotations" in pose:
        for bone_name, rotation in pose["bone_rotations"].items():
            if bone_name in armature.pose.bones:
                armature.pose.bones[bone_name].rotation_euler = Euler(rotation)
    
    for angle_idx, (elevation, azimuth) in enumerate(angles):
        # Position camera
        elev_rad = math.radians(elevation)
        azim_rad = math.radians(azimuth)
        
        target = obj.location
        x = target.x + distance * math.cos(elev_rad) * math.sin(azim_rad)
        y = target.y - distance * math.cos(elev_rad) * math.cos(azim_rad)
        z = target.z + distance * math.sin(elev_rad)
        
        cam_obj.location = Vector((x, y, z))
        direction = target - cam_obj.location
        rot_quat = direction.to_track_quat('-Z', 'Y')
        cam_obj.rotation_euler = rot_quat.to_euler()
        
        # Generate filename
        filename = f"{{pose_name}}_e{{int(elevation)}}_a{{int(azimuth)}}.{{format_ext}}"
        filepath = os.path.join(output_dir, filename)
        render.filepath = filepath
        
        # Render
        bpy.ops.render.render(write_still=True)
        output_files.append(filepath)
        
        metadata["files"].append({{
            "path": filename,
            "pose": pose_name,
            "elevation": elevation,
            "azimuth": azimuth,
            "camera_location": [x, y, z]
        }})

# Cleanup
bpy.data.objects.remove(cam_obj, do_unlink=True)
bpy.data.cameras.remove(cam_data)

# Save metadata
metadata_path = os.path.join(output_dir, "metadata.json")
with open(metadata_path, 'w') as f:
    json.dump(metadata, f, indent=2)

result = {{
    "image_count": len(output_files),
    "metadata_file": metadata_path,
    "output_files": output_files
}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _generate_animation_dataset(self, params: Dict) -> Dict:
        """Generate animation dataset"""
        object_name = params["object_name"]
        action_name = params.get("action_name")
        output_dir = params["output_dir"].replace('\\', '/')
        frame_start = params["frame_start"]
        frame_end = params["frame_end"]
        frame_step = params.get("frame_step", 1)
        camera_preset = params.get("camera_preset", "SPRITE_8")
        resolution = params.get("resolution", 256)
        export_gif = params.get("export_gif", True)
        export_spritesheet = params.get("export_spritesheet", True)
        
        preset_angles = {
            "SPRITE_4": [(30, i * 90) for i in range(4)],
            "SPRITE_8": [(30, i * 45) for i in range(8)],
            "SIDE": [(0, 90)],
        }
        angles = preset_angles.get(camera_preset, preset_angles["SPRITE_8"])
        
        script = f'''
import bpy
import json
import os
import math
from mathutils import Vector, Euler

obj = bpy.data.objects.get("{object_name}")
if not obj:
    raise ValueError("Object not found: {object_name}")

output_dir = r"{output_dir}"
os.makedirs(output_dir, exist_ok=True)

angles = {angles}
resolution = {resolution}
frame_start = {frame_start}
frame_end = {frame_end}
frame_step = {frame_step}

# Setup render
scene = bpy.context.scene
render = scene.render
render.resolution_x = resolution
render.resolution_y = resolution
render.resolution_percentage = 100
render.film_transparent = True
render.image_settings.file_format = 'PNG'
render.image_settings.color_mode = 'RGBA'

# Assign action if specified
{f'''
if obj.animation_data is None:
    obj.animation_data_create()
action = bpy.data.actions.get("{action_name}")
if action:
    obj.animation_data.action = action
''' if action_name else ''}

# Create camera
cam_data = bpy.data.cameras.new(name="_AnimCam")
cam_obj = bpy.data.objects.new(name="_AnimCam", object_data=cam_data)
bpy.context.collection.objects.link(cam_obj)
scene.camera = cam_obj

# Calculate distance
bounds = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
size = max((max(b[i] for b in bounds) - min(b[i] for b in bounds)) for i in range(3))
distance = size * 2.5

animations = {{}}

for angle_idx, (elevation, azimuth) in enumerate(angles):
    angle_name = f"e{{int(elevation)}}_a{{int(azimuth)}}"
    angle_dir = os.path.join(output_dir, angle_name)
    os.makedirs(angle_dir, exist_ok=True)
    
    # Position camera
    elev_rad = math.radians(elevation)
    azim_rad = math.radians(azimuth)
    target = obj.location
    x = target.x + distance * math.cos(elev_rad) * math.sin(azim_rad)
    y = target.y - distance * math.cos(elev_rad) * math.cos(azim_rad)
    z = target.z + distance * math.sin(elev_rad)
    
    cam_obj.location = Vector((x, y, z))
    direction = target - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    
    frames = []
    for frame in range(frame_start, frame_end + 1, frame_step):
        scene.frame_set(frame)
        filename = f"frame_{{frame:04d}}.png"
        filepath = os.path.join(angle_dir, filename)
        render.filepath = filepath
        bpy.ops.render.render(write_still=True)
        frames.append(filepath)
    
    animations[angle_name] = {{"frames": frames, "frame_count": len(frames)}}

# Cleanup
bpy.data.objects.remove(cam_obj, do_unlink=True)
bpy.data.cameras.remove(cam_data)

result = {{
    "frame_count": len(range(frame_start, frame_end + 1, frame_step)),
    "animations": animations
}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _generate_sprite_sheet(self, params: Dict) -> Dict:
        """Generate sprite sheet from frames"""
        input_frames = params["input_frames"]
        output_path = params["output_path"].replace('\\', '/')
        columns = params.get("columns", 8)
        frame_width = params["frame_width"]
        frame_height = params["frame_height"]
        padding = params.get("padding", 0)
        
        # This requires PIL/Pillow - delegate to Blender's compositor or Python script
        script = f'''
import bpy
import json
import os

# Sprite sheet generation using Blender's compositor would go here
# For now, we output the metadata for external processing

input_frames = {json.dumps(input_frames)}
output_path = r"{output_path}"
columns = {columns}
frame_width = {frame_width}
frame_height = {frame_height}
padding = {padding}

rows = (len(input_frames) + columns - 1) // columns
sheet_width = columns * (frame_width + padding) - padding
sheet_height = rows * (frame_height + padding) - padding

# Note: Actual compositing would use Blender's image operations
# This returns specifications for external processing

result = {{
    "spritesheet_path": output_path,
    "dimensions": [sheet_width, sheet_height],
    "frame_count": len(input_frames),
    "grid": [columns, rows],
    "frame_size": [frame_width, frame_height],
    "requires_external_processing": True
}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _generate_turntable(self, params: Dict) -> Dict:
        """Generate turntable sequence"""
        object_name = params["object_name"]
        output_dir = params["output_dir"].replace('\\', '/')
        frame_count = params.get("frame_count", 36)
        resolution = params.get("resolution", 512)
        elevation = params.get("elevation", 30.0)
        distance = params.get("distance", 5.0)
        
        script = f'''
import bpy
import json
import os
import math
from mathutils import Vector, Euler

obj = bpy.data.objects.get("{object_name}")
if not obj:
    raise ValueError("Object not found: {object_name}")

output_dir = r"{output_dir}"
os.makedirs(output_dir, exist_ok=True)

frame_count = {frame_count}
resolution = {resolution}
elevation = {elevation}
distance = {distance}

# Setup render
scene = bpy.context.scene
render = scene.render
render.resolution_x = resolution
render.resolution_y = resolution
render.resolution_percentage = 100
render.film_transparent = True
render.image_settings.file_format = 'PNG'
render.image_settings.color_mode = 'RGBA'

# Create camera
cam_data = bpy.data.cameras.new(name="_TurntableCam")
cam_obj = bpy.data.objects.new(name="_TurntableCam", object_data=cam_data)
bpy.context.collection.objects.link(cam_obj)
scene.camera = cam_obj

target = obj.location
elev_rad = math.radians(elevation)

frames = []

for i in range(frame_count):
    azimuth = (i / frame_count) * 360
    azim_rad = math.radians(azimuth)
    
    x = target.x + distance * math.cos(elev_rad) * math.sin(azim_rad)
    y = target.y - distance * math.cos(elev_rad) * math.cos(azim_rad)
    z = target.z + distance * math.sin(elev_rad)
    
    cam_obj.location = Vector((x, y, z))
    direction = target - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    
    filename = f"turntable_{{i:04d}}.png"
    filepath = os.path.join(output_dir, filename)
    render.filepath = filepath
    bpy.ops.render.render(write_still=True)
    frames.append(filepath)

# Cleanup
bpy.data.objects.remove(cam_obj, do_unlink=True)
bpy.data.cameras.remove(cam_data)

result = {{
    "frames": frames,
    "frame_count": len(frames),
    "gif_path": None  # Would need external tool or Blender VSE
}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _capture_with_variations(self, params: Dict) -> Dict:
        """Capture with lighting/material variations"""
        object_name = params["object_name"]
        output_dir = params["output_dir"].replace('\\', '/')
        variations = params.get("variations", [])
        base_camera = params.get("base_camera")
        
        script = f'''
import bpy
import json
import os

obj = bpy.data.objects.get("{object_name}")
if not obj:
    raise ValueError("Object not found: {object_name}")

output_dir = r"{output_dir}"
os.makedirs(output_dir, exist_ok=True)

variations = {json.dumps(variations)}
files = []

scene = bpy.context.scene
render = scene.render
render.image_settings.file_format = 'PNG'
render.image_settings.color_mode = 'RGBA'

{f'scene.camera = bpy.data.objects.get("{base_camera}")' if base_camera else ''}

for var_idx, variation in enumerate(variations):
    var_name = variation.get("name", f"var_{{var_idx:03d}}")
    
    # Apply lighting variation
    if "lighting" in variation:
        lighting = variation["lighting"]
        if "energy" in lighting and scene.world:
            # Adjust world lighting
            pass
    
    # Apply material variation
    if "color_shift" in variation:
        # Would modify material colors
        pass
    
    filename = f"{{var_name}}.png"
    filepath = os.path.join(output_dir, filename)
    render.filepath = filepath
    bpy.ops.render.render(write_still=True)
    files.append(filepath)

result = {{
    "variation_count": len(files),
    "files": files
}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _export_metadata(self, params: Dict) -> Dict:
        """Export dataset metadata"""
        output_path = params["output_path"].replace('\\', '/')
        include_scene = params.get("include_scene", True)
        include_objects = params.get("include_objects", True)
        include_render = params.get("include_render_settings", True)
        custom_data = params.get("custom_data", {})
        
        script = f'''
import bpy
import json
import os
from datetime import datetime

output_path = r"{output_path}"
os.makedirs(os.path.dirname(output_path), exist_ok=True)

metadata = {{
    "generated_at": datetime.utcnow().isoformat(),
    "blender_version": bpy.app.version_string
}}

{"""
scene = bpy.context.scene
metadata["scene"] = {
    "name": scene.name,
    "frame_start": scene.frame_start,
    "frame_end": scene.frame_end,
    "fps": scene.render.fps
}
""" if include_scene else ""}

{"""
metadata["objects"] = []
for obj in bpy.data.objects:
    metadata["objects"].append({
        "name": obj.name,
        "type": obj.type,
        "location": list(obj.location),
        "rotation": list(obj.rotation_euler),
        "scale": list(obj.scale)
    })
""" if include_objects else ""}

{"""
render = bpy.context.scene.render
metadata["render_settings"] = {
    "engine": render.engine,
    "resolution_x": render.resolution_x,
    "resolution_y": render.resolution_y,
    "film_transparent": render.film_transparent,
    "file_format": render.image_settings.file_format
}
""" if include_render else ""}

custom = {json.dumps(custom_data)}
metadata["custom"] = custom

with open(output_path, 'w') as f:
    json.dump(metadata, f, indent=2)

result = {{"metadata_path": output_path}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _parse_result(self, output: str) -> Dict:
        """Parse __RESULT__ from output"""
        import json
        for line in output.split('\n'):
            if line.startswith('__RESULT__'):
                return json.loads(line[10:])
        return {"raw_output": output}


__all__ = ['DatasetCaptureModule']
