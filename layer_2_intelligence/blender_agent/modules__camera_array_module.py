"""
CameraArrayModule - Camera Management and Arrays
=================================================

Provides camera creation, camera arrays for dataset generation,
and camera animation.

Commands:
- create_camera: Create single camera
- create_camera_array: Create camera grid/array
- set_active_camera: Set active scene camera
- animate_camera: Create camera animation
- create_orbital_rig: Create orbital camera rig
"""

from typing import Dict, Any, List
import math
from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


class CameraArrayModule(BaseModule):
    """
    Camera management and array generation module.
    
    Specialized for creating camera arrays for ML dataset generation,
    sprite rendering, and multi-angle captures.
    """
    
    # Preset camera array configurations
    CAMERA_PRESETS = {
        "ISOMETRIC_8": {
            "description": "8-direction isometric views",
            "angles": [(45, i * 45) for i in range(8)],  # (elevation, azimuth)
            "distance": 10.0
        },
        "ISOMETRIC_16": {
            "description": "16-direction isometric views",
            "angles": [(45, i * 22.5) for i in range(16)],
            "distance": 10.0
        },
        "TOP_DOWN": {
            "description": "Single top-down orthographic view",
            "angles": [(90, 0)],
            "distance": 10.0,
            "orthographic": True
        },
        "SIDE_SCROLL": {
            "description": "Side view for 2D games",
            "angles": [(0, 90)],
            "distance": 10.0,
            "orthographic": True
        },
        "ORBITAL_32": {
            "description": "32 orbital positions for 3D reconstruction",
            "angles": [(elev, azim) for elev in [15, 45, 75] for azim in range(0, 360, 30)] + [(90, 0)],
            "distance": 10.0
        },
        "SPRITE_4": {
            "description": "4-direction sprite views",
            "angles": [(30, i * 90) for i in range(4)],
            "distance": 10.0
        },
        "SPRITE_8": {
            "description": "8-direction sprite views",
            "angles": [(30, i * 45) for i in range(8)],
            "distance": 10.0
        }
    }
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="camera_array",
            version="1.0.0",
            category=ModuleCategory.CAMERA,
            description="Camera creation and array generation for dataset capture",
            commands={
                "create_camera": CommandSpec(
                    name="create_camera",
                    description="Create a single camera",
                    inputs={
                        "name": {"type": "string", "default": "Camera"},
                        "location": {"type": "array", "length": 3, "default": [0, -10, 5]},
                        "rotation": {"type": "array", "length": 3, "default": [1.1, 0, 0]},
                        "lens": {"type": "float", "default": 50.0, "description": "Focal length in mm"},
                        "sensor_width": {"type": "float", "default": 36.0},
                        "clip_start": {"type": "float", "default": 0.1},
                        "clip_end": {"type": "float", "default": 1000.0},
                        "orthographic": {"type": "boolean", "default": False},
                        "ortho_scale": {"type": "float", "default": 6.0}
                    },
                    outputs={"camera_name": "string", "object_name": "string"},
                    preconditions=[],
                    failure_modes=["Name collision"],
                    recovery_actions=["Auto-rename"]
                ),
                
                "create_camera_array": CommandSpec(
                    name="create_camera_array",
                    description="Create a grid of cameras for multi-angle capture",
                    inputs={
                        "preset": {"type": "string", "required": True,
                                  "enum": list(CAMERA_PRESETS.keys()) + ["CUSTOM"]},
                        "target": {"type": "array", "length": 3, "default": [0, 0, 0],
                                  "description": "Point all cameras look at"},
                        "distance": {"type": "float", "default": 10.0},
                        "custom_angles": {"type": "array", "items": "object", "required": False,
                                         "description": "For CUSTOM preset: list of {elevation, azimuth}"},
                        "orthographic": {"type": "boolean", "default": False},
                        "lens": {"type": "float", "default": 50.0},
                        "naming_prefix": {"type": "string", "default": "CamArray"}
                    },
                    outputs={"camera_names": "array", "camera_count": "integer"},
                    preconditions=[],
                    failure_modes=["Invalid preset"],
                    recovery_actions=["Fallback to ISOMETRIC_8"]
                ),
                
                "set_active_camera": CommandSpec(
                    name="set_active_camera",
                    description="Set the active camera for rendering",
                    inputs={
                        "camera_name": {"type": "string", "required": True}
                    },
                    outputs={"success": "boolean"},
                    preconditions=["Camera must exist"],
                    failure_modes=["Camera not found"],
                    recovery_actions=["List available cameras"]
                ),
                
                "point_camera_at": CommandSpec(
                    name="point_camera_at",
                    description="Point a camera at a specific location or object",
                    inputs={
                        "camera_name": {"type": "string", "required": True},
                        "target": {"type": "any", "required": True,
                                  "description": "Location [x,y,z] or object name"},
                        "track_axis": {"type": "string", "enum": ["-Z", "-Y", "Z", "Y"], "default": "-Z"},
                        "up_axis": {"type": "string", "enum": ["Y", "Z", "X"], "default": "Y"}
                    },
                    outputs={"success": "boolean"},
                    preconditions=["Camera must exist"],
                    failure_modes=["Camera not found", "Target not found"],
                    recovery_actions=[]
                ),
                
                "create_orbital_rig": CommandSpec(
                    name="create_orbital_rig",
                    description="Create an animated orbital camera rig",
                    inputs={
                        "name": {"type": "string", "default": "OrbitalRig"},
                        "target": {"type": "array", "length": 3, "default": [0, 0, 0]},
                        "distance": {"type": "float", "default": 10.0},
                        "elevation": {"type": "float", "default": 30.0, "description": "Degrees above horizon"},
                        "frames": {"type": "integer", "default": 120, "description": "Frames for full rotation"},
                        "animate": {"type": "boolean", "default": True}
                    },
                    outputs={"rig_name": "string", "camera_name": "string"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "lock_camera": CommandSpec(
                    name="lock_camera",
                    description="Lock camera transform to prevent drift",
                    inputs={
                        "camera_name": {"type": "string", "required": True}
                    },
                    outputs={"locked": "boolean"},
                    preconditions=["Camera must exist"],
                    failure_modes=["Camera not found"],
                    recovery_actions=[]
                ),
                
                "list_cameras": CommandSpec(
                    name="list_cameras",
                    description="List all cameras in scene",
                    inputs={},
                    outputs={"cameras": "array"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                )
            }
        )
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        """Execute a camera command"""
        params = context.parameters
        
        if command == "create_camera":
            return self._create_camera(params)
        elif command == "create_camera_array":
            return self._create_camera_array(params)
        elif command == "set_active_camera":
            return self._set_active_camera(params)
        elif command == "point_camera_at":
            return self._point_camera_at(params)
        elif command == "create_orbital_rig":
            return self._create_orbital_rig(params)
        elif command == "lock_camera":
            return self._lock_camera(params)
        elif command == "list_cameras":
            return self._list_cameras(params)
        else:
            raise ValueError(f"Unknown command: {command}")
    
    def _create_camera(self, params: Dict) -> Dict:
        """Create a single camera"""
        name = params.get("name", "Camera")
        location = params.get("location", [0, -10, 5])
        rotation = params.get("rotation", [1.1, 0, 0])
        lens = params.get("lens", 50.0)
        sensor_width = params.get("sensor_width", 36.0)
        clip_start = params.get("clip_start", 0.1)
        clip_end = params.get("clip_end", 1000.0)
        orthographic = params.get("orthographic", False)
        ortho_scale = params.get("ortho_scale", 6.0)
        
        script = f'''
import bpy
import json
from mathutils import Vector, Euler

# Create camera data
cam_data = bpy.data.cameras.new(name="{name}")
cam_data.lens = {lens}
cam_data.sensor_width = {sensor_width}
cam_data.clip_start = {clip_start}
cam_data.clip_end = {clip_end}

# Set type
cam_data.type = "{'ORTHO' if orthographic else 'PERSP'}"
{f"cam_data.ortho_scale = {ortho_scale}" if orthographic else ""}

# Create camera object
cam_obj = bpy.data.objects.new(name="{name}", object_data=cam_data)
bpy.context.collection.objects.link(cam_obj)

# Set transform
cam_obj.location = Vector({location})
cam_obj.rotation_euler = Euler({rotation})

result = {{"camera_name": cam_data.name, "object_name": cam_obj.name}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _create_camera_array(self, params: Dict) -> Dict:
        """Create a camera array"""
        preset = params["preset"]
        target = params.get("target", [0, 0, 0])
        distance = params.get("distance", 10.0)
        custom_angles = params.get("custom_angles", [])
        orthographic = params.get("orthographic", False)
        lens = params.get("lens", 50.0)
        naming_prefix = params.get("naming_prefix", "CamArray")
        
        # Get angles from preset or custom
        if preset == "CUSTOM":
            angles = [(a["elevation"], a["azimuth"]) for a in custom_angles]
            use_ortho = orthographic
        else:
            preset_config = self.CAMERA_PRESETS.get(preset, self.CAMERA_PRESETS["ISOMETRIC_8"])
            angles = preset_config["angles"]
            distance = params.get("distance", preset_config.get("distance", 10.0))
            use_ortho = preset_config.get("orthographic", orthographic)
        
        script = f'''
import bpy
import json
import math
from mathutils import Vector, Euler

target = Vector({target})
distance = {distance}
angles = {angles}
use_ortho = {use_ortho}
lens = {lens}
prefix = "{naming_prefix}"

camera_names = []

for i, (elevation, azimuth) in enumerate(angles):
    # Convert to radians
    elev_rad = math.radians(elevation)
    azim_rad = math.radians(azimuth)
    
    # Calculate position on sphere around target
    x = target.x + distance * math.cos(elev_rad) * math.sin(azim_rad)
    y = target.y - distance * math.cos(elev_rad) * math.cos(azim_rad)
    z = target.z + distance * math.sin(elev_rad)
    
    # Create camera data
    cam_name = f"{{prefix}}_{{i:03d}}_e{{int(elevation)}}_a{{int(azimuth)}}"
    cam_data = bpy.data.cameras.new(name=cam_name)
    cam_data.lens = lens
    cam_data.type = 'ORTHO' if use_ortho else 'PERSP'
    if use_ortho:
        cam_data.ortho_scale = distance / 2
    
    # Create camera object
    cam_obj = bpy.data.objects.new(name=cam_name, object_data=cam_data)
    bpy.context.collection.objects.link(cam_obj)
    
    # Position camera
    cam_obj.location = Vector((x, y, z))
    
    # Point at target using track constraint
    constraint = cam_obj.constraints.new(type='TRACK_TO')
    constraint.target = None  # We'll use empty as target
    
    # Calculate rotation to look at target
    direction = target - cam_obj.location
    rot_quat = direction.to_track_quat('-Z', 'Y')
    cam_obj.rotation_euler = rot_quat.to_euler()
    
    camera_names.append(cam_name)

# Create collection for cameras
if "CameraArray" not in bpy.data.collections:
    cam_collection = bpy.data.collections.new("CameraArray")
    bpy.context.scene.collection.children.link(cam_collection)
else:
    cam_collection = bpy.data.collections["CameraArray"]

# Move cameras to collection
for name in camera_names:
    obj = bpy.data.objects[name]
    for coll in obj.users_collection:
        coll.objects.unlink(obj)
    cam_collection.objects.link(obj)

result = {{"camera_names": camera_names, "camera_count": len(camera_names)}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _set_active_camera(self, params: Dict) -> Dict:
        """Set active scene camera"""
        camera_name = params["camera_name"]
        
        script = f'''
import bpy
import json

cam_obj = bpy.data.objects.get("{camera_name}")
if not cam_obj:
    raise ValueError("Camera not found: {camera_name}")

if cam_obj.type != 'CAMERA':
    raise ValueError("Object is not a camera: {camera_name}")

bpy.context.scene.camera = cam_obj

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _point_camera_at(self, params: Dict) -> Dict:
        """Point camera at target"""
        camera_name = params["camera_name"]
        target = params["target"]
        track_axis = params.get("track_axis", "-Z")
        up_axis = params.get("up_axis", "Y")
        
        # Determine if target is location or object name
        if isinstance(target, list):
            target_script = f"target_loc = Vector({target})"
        else:
            target_script = f'''
target_obj = bpy.data.objects.get("{target}")
if not target_obj:
    raise ValueError("Target object not found: {target}")
target_loc = target_obj.location
'''
        
        script = f'''
import bpy
import json
from mathutils import Vector

cam_obj = bpy.data.objects.get("{camera_name}")
if not cam_obj:
    raise ValueError("Camera not found: {camera_name}")

{target_script}

# Calculate rotation
direction = target_loc - cam_obj.location
rot_quat = direction.to_track_quat('{track_axis}', '{up_axis}')
cam_obj.rotation_euler = rot_quat.to_euler()

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _create_orbital_rig(self, params: Dict) -> Dict:
        """Create orbital camera rig"""
        name = params.get("name", "OrbitalRig")
        target = params.get("target", [0, 0, 0])
        distance = params.get("distance", 10.0)
        elevation = params.get("elevation", 30.0)
        frames = params.get("frames", 120)
        animate = params.get("animate", True)
        
        script = f'''
import bpy
import json
import math
from mathutils import Vector, Euler

name = "{name}"
target = Vector({target})
distance = {distance}
elevation = math.radians({elevation})
frames = {frames}
animate = {animate}

# Create empty at target for rotation
pivot = bpy.data.objects.new(name + "_Pivot", None)
pivot.location = target
bpy.context.collection.objects.link(pivot)

# Create camera
cam_data = bpy.data.cameras.new(name=name + "_Camera")
cam_data.lens = 50

cam_obj = bpy.data.objects.new(name=name + "_Camera", object_data=cam_data)
bpy.context.collection.objects.link(cam_obj)

# Position camera
cam_obj.location = Vector((
    target.x,
    target.y - distance * math.cos(elevation),
    target.z + distance * math.sin(elevation)
))

# Parent to pivot
cam_obj.parent = pivot

# Add track constraint
constraint = cam_obj.constraints.new(type='TRACK_TO')
constraint.target = pivot
constraint.track_axis = 'TRACK_NEGATIVE_Z'
constraint.up_axis = 'UP_Y'

# Animate if requested
if animate:
    pivot.rotation_euler = (0, 0, 0)
    pivot.keyframe_insert(data_path="rotation_euler", frame=1)
    
    pivot.rotation_euler = (0, 0, math.radians(360))
    pivot.keyframe_insert(data_path="rotation_euler", frame=frames)
    
    # Set linear interpolation for constant speed
    if pivot.animation_data and pivot.animation_data.action:
        for fcurve in pivot.animation_data.action.fcurves:
            for kf in fcurve.keyframe_points:
                kf.interpolation = 'LINEAR'

result = {{"rig_name": pivot.name, "camera_name": cam_obj.name}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _lock_camera(self, params: Dict) -> Dict:
        """Lock camera transform"""
        camera_name = params["camera_name"]
        
        script = f'''
import bpy
import json

cam_obj = bpy.data.objects.get("{camera_name}")
if not cam_obj:
    raise ValueError("Camera not found: {camera_name}")

# Lock all transforms
cam_obj.lock_location = (True, True, True)
cam_obj.lock_rotation = (True, True, True)
cam_obj.lock_scale = (True, True, True)

# Add custom property to indicate locked
cam_obj["_locked"] = True

result = {{"locked": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _list_cameras(self, params: Dict) -> Dict:
        """List all cameras"""
        script = '''
import bpy
import json

cameras = []
for obj in bpy.data.objects:
    if obj.type == 'CAMERA':
        is_active = obj == bpy.context.scene.camera
        cameras.append({
            "name": obj.name,
            "location": list(obj.location),
            "is_active": is_active,
            "type": obj.data.type,
            "lens": obj.data.lens if obj.data.type == 'PERSP' else None,
            "ortho_scale": obj.data.ortho_scale if obj.data.type == 'ORTHO' else None
        })

result = {"cameras": cameras}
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


__all__ = ['CameraArrayModule']
