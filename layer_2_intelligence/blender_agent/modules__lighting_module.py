"""
LightingModule - Advanced Lighting & Studio Setups
===================================================

Professional lighting rigs for consistent rendering.
"""

from typing import Dict, Any, List
from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


class LightingModule(BaseModule):
    """Advanced lighting and studio setup module."""
    
    # Lighting presets
    LIGHTING_PRESETS = {
        'THREE_POINT': {
            'lights': [
                {'name': 'Key', 'type': 'AREA', 'power': 500, 'location': [4, -4, 6], 'rotation': [50, 0, 45]},
                {'name': 'Fill', 'type': 'AREA', 'power': 200, 'location': [-4, -3, 4], 'rotation': [40, 0, -30]},
                {'name': 'Rim', 'type': 'SPOT', 'power': 300, 'location': [-2, 4, 5], 'rotation': [45, 0, -140]}
            ]
        },
        'STUDIO': {
            'lights': [
                {'name': 'Key', 'type': 'AREA', 'power': 800, 'size': 3.0, 'location': [5, -5, 8]},
                {'name': 'Fill', 'type': 'AREA', 'power': 300, 'size': 4.0, 'location': [-4, -4, 6]},
                {'name': 'Back', 'type': 'AREA', 'power': 400, 'size': 2.0, 'location': [0, 5, 7]},
                {'name': 'Bounce', 'type': 'AREA', 'power': 100, 'size': 8.0, 'location': [0, 0, -1]}
            ]
        },
        'DRAMATIC': {
            'lights': [
                {'name': 'Main', 'type': 'SPOT', 'power': 1000, 'location': [3, -6, 8], 'spot_size': 45},
                {'name': 'Accent', 'type': 'POINT', 'power': 200, 'location': [-3, 2, 5]}
            ]
        },
        'NATURAL': {
            'lights': [
                {'name': 'Sun', 'type': 'SUN', 'power': 3.0, 'rotation': [60, 0, 45], 'color': [1.0, 0.95, 0.8]},
                {'name': 'Sky', 'type': 'AREA', 'power': 150, 'size': 10.0, 'location': [0, 0, 10], 'color': [0.5, 0.7, 1.0]}
            ]
        },
        'PRODUCT': {
            'lights': [
                {'name': 'Key', 'type': 'AREA', 'power': 600, 'size': 2.5, 'location': [4, -3, 5]},
                {'name': 'Fill', 'type': 'AREA', 'power': 250, 'size': 3.0, 'location': [-3, -3, 4]},
                {'name': 'Top', 'type': 'AREA', 'power': 300, 'size': 2.0, 'location': [0, -1, 7]},
                {'name': 'Rim', 'type': 'AREA', 'power': 350, 'size': 1.5, 'location': [0, 4, 3]}
            ]
        },
        'PIXEL_ART': {
            'lights': [
                {'name': 'Ambient', 'type': 'AREA', 'power': 100, 'size': 10.0, 'location': [0, 0, 10]},
                {'name': 'Directional', 'type': 'SUN', 'power': 2.0, 'rotation': [45, 0, 45]}
            ]
        }
    }
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="lighting",
            version="1.0.0",
            category=ModuleCategory.SCENE,
            description="Advanced lighting and studio setups",
            commands={
                "create_light": CommandSpec(
                    name="create_light",
                    description="Create a light source",
                    inputs={
                        "name": {"type": "string", "required": True},
                        "light_type": {"type": "string", "required": True,
                                      "enum": ["POINT", "SUN", "SPOT", "AREA"]},
                        "power": {"type": "number", "default": 100},
                        "color": {"type": "array", "length": 3, "default": [1.0, 1.0, 1.0]},
                        "location": {"type": "array", "length": 3, "default": [0, 0, 5]},
                        "rotation": {"type": "array", "length": 3, "default": [0, 0, 0]},
                        "size": {"type": "number", "default": 1.0, "description": "For AREA lights"},
                        "spot_size": {"type": "number", "default": 45, "description": "For SPOT lights (degrees)"}
                    },
                    outputs={"light_name": "string"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "setup_lighting_preset": CommandSpec(
                    name="setup_lighting_preset",
                    description="Setup a professional lighting preset",
                    inputs={
                        "preset": {"type": "string", "required": True,
                                  "enum": ["THREE_POINT", "STUDIO", "DRAMATIC", "NATURAL", "PRODUCT", "PIXEL_ART"]},
                        "target": {"type": "string", "required": False,
                                  "description": "Object to point lights at"},
                        "scale": {"type": "number", "default": 1.0,
                                 "description": "Scale light distances"}
                    },
                    outputs={"lights_created": "array"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "create_hdri_environment": CommandSpec(
                    name="create_hdri_environment",
                    description="Setup HDRI environment lighting",
                    inputs={
                        "hdri_path": {"type": "string", "required": True},
                        "strength": {"type": "number", "default": 1.0},
                        "rotation": {"type": "number", "default": 0.0,
                                    "description": "Rotation in degrees"}
                    },
                    outputs={"success": "boolean"},
                    preconditions=["HDRI file must exist"],
                    failure_modes=["File not found"],
                    recovery_actions=["Use default sky"]
                ),
                
                "create_light_portal": CommandSpec(
                    name="create_light_portal",
                    description="Create light portal for interior rendering",
                    inputs={
                        "name": {"type": "string", "required": True},
                        "location": {"type": "array", "length": 3, "required": True},
                        "size": {"type": "array", "length": 2, "default": [2.0, 2.0]},
                        "rotation": {"type": "array", "length": 3, "default": [0, 0, 0]}
                    },
                    outputs={"portal_name": "string"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "setup_volumetric_lighting": CommandSpec(
                    name="setup_volumetric_lighting",
                    description="Setup volumetric fog/atmosphere",
                    inputs={
                        "density": {"type": "number", "default": 0.01},
                        "anisotropy": {"type": "number", "default": 0.0},
                        "color": {"type": "array", "length": 3, "default": [1.0, 1.0, 1.0]}
                    },
                    outputs={"success": "boolean"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "point_light_at": CommandSpec(
                    name="point_light_at",
                    description="Point light at target object",
                    inputs={
                        "light_name": {"type": "string", "required": True},
                        "target_name": {"type": "string", "required": True}
                    },
                    outputs={"success": "boolean"},
                    preconditions=["Light must exist", "Target must exist"],
                    failure_modes=["Object not found"],
                    recovery_actions=[]
                )
            }
        )
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        params = context.parameters
        
        if command == "create_light":
            return self._create_light(params)
        elif command == "setup_lighting_preset":
            return self._setup_lighting_preset(params)
        elif command == "create_hdri_environment":
            return self._create_hdri_environment(params)
        elif command == "create_light_portal":
            return self._create_light_portal(params)
        elif command == "setup_volumetric_lighting":
            return self._setup_volumetric_lighting(params)
        elif command == "point_light_at":
            return self._point_light_at(params)
        else:
            raise ValueError(f"Unknown command: {command}")
    
    def _create_light(self, params: Dict) -> Dict:
        name = params["name"]
        light_type = params["light_type"]
        power = params.get("power", 100)
        color = params.get("color", [1.0, 1.0, 1.0])
        location = params.get("location", [0, 0, 5])
        rotation = params.get("rotation", [0, 0, 0])
        size = params.get("size", 1.0)
        spot_size = params.get("spot_size", 45)
        
        script = f'''
import bpy
import json
from math import radians

light_data = bpy.data.lights.new(name="{name}", type="{light_type}")
light_data.energy = {power}
light_data.color = {color}

if "{light_type}" == "AREA":
    light_data.size = {size}
elif "{light_type}" == "SPOT":
    light_data.spot_size = radians({spot_size})

light_obj = bpy.data.objects.new(name="{name}", object_data=light_data)
bpy.context.scene.collection.objects.link(light_obj)

light_obj.location = {location}
light_obj.rotation_euler = tuple(radians(r) for r in {rotation})

result = {{"light_name": light_obj.name}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _setup_lighting_preset(self, params: Dict) -> Dict:
        preset = params["preset"]
        target = params.get("target", "")
        scale = params.get("scale", 1.0)
        
        if preset not in self.LIGHTING_PRESETS:
            return {"error": f"Unknown preset: {preset}"}
        
        preset_data = self.LIGHTING_PRESETS[preset]
        lights_config = preset_data['lights']
        
        script = f'''
import bpy
import json
from math import radians

lights_created = []
target_obj = bpy.data.objects.get("{target}") if "{target}" else None

for light_cfg in {lights_config}:
    light_data = bpy.data.lights.new(name=light_cfg["name"], type=light_cfg["type"])
    light_data.energy = light_cfg.get("power", 100)
    
    if "color" in light_cfg:
        light_data.color = light_cfg["color"]
    
    if light_cfg["type"] == "AREA" and "size" in light_cfg:
        light_data.size = light_cfg["size"]
    
    if light_cfg["type"] == "SPOT" and "spot_size" in light_cfg:
        light_data.spot_size = radians(light_cfg["spot_size"])
    
    light_obj = bpy.data.objects.new(name=light_cfg["name"], object_data=light_data)
    bpy.context.scene.collection.objects.link(light_obj)
    
    if "location" in light_cfg:
        loc = light_cfg["location"]
        light_obj.location = (loc[0] * {scale}, loc[1] * {scale}, loc[2] * {scale})
    
    if "rotation" in light_cfg:
        light_obj.rotation_euler = tuple(radians(r) for r in light_cfg["rotation"])
    
    # Point at target if specified
    if target_obj and light_obj.type == 'LIGHT':
        constraint = light_obj.constraints.new('TRACK_TO')
        constraint.target = target_obj
        constraint.track_axis = 'TRACK_NEGATIVE_Z'
        constraint.up_axis = 'UP_Y'
    
    lights_created.append(light_obj.name)

result = {{"lights_created": lights_created}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _create_hdri_environment(self, params: Dict) -> Dict:
        hdri_path = params["hdri_path"].replace('\\', '/')
        strength = params.get("strength", 1.0)
        rotation = params.get("rotation", 0.0)
        
        script = f'''
import bpy
import json
from math import radians

world = bpy.context.scene.world
world.use_nodes = True

nodes = world.node_tree.nodes
links = world.node_tree.links

nodes.clear()

# Environment texture
env_tex = nodes.new('ShaderNodeTexEnvironment')
env_tex.location = (-300, 300)
env_tex.image = bpy.data.images.load(r"{hdri_path}")

# Mapping for rotation
mapping = nodes.new('ShaderNodeMapping')
mapping.location = (-600, 300)
mapping.inputs['Rotation'].default_value[2] = radians({rotation})

# Texture coordinate
tex_coord = nodes.new('ShaderNodeTexCoord')
tex_coord.location = (-900, 300)

# Background
background = nodes.new('ShaderNodeBackground')
background.location = (0, 300)
background.inputs['Strength'].default_value = {strength}

# Output
output = nodes.new('ShaderNodeOutputWorld')
output.location = (300, 300)

# Connect nodes
links.new(tex_coord.outputs['Generated'], mapping.inputs['Vector'])
links.new(mapping.outputs['Vector'], env_tex.inputs['Vector'])
links.new(env_tex.outputs['Color'], background.inputs['Color'])
links.new(background.outputs['Background'], output.inputs['Surface'])

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _create_light_portal(self, params: Dict) -> Dict:
        name = params["name"]
        location = params["location"]
        size = params.get("size", [2.0, 2.0])
        rotation = params.get("rotation", [0, 0, 0])
        
        script = f'''
import bpy
import json
from math import radians

light_data = bpy.data.lights.new(name="{name}", type="AREA")
light_data.energy = 100
light_data.size = {size[0]}
light_data.size_y = {size[1]}

# Enable light portal
light_data.cycles.is_portal = True

light_obj = bpy.data.objects.new(name="{name}", object_data=light_data)
bpy.context.scene.collection.objects.link(light_obj)

light_obj.location = {location}
light_obj.rotation_euler = tuple(radians(r) for r in {rotation})

result = {{"portal_name": light_obj.name}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _setup_volumetric_lighting(self, params: Dict) -> Dict:
        density = params.get("density", 0.01)
        anisotropy = params.get("anisotropy", 0.0)
        color = params.get("color", [1.0, 1.0, 1.0])
        
        script = f'''
import bpy
import json

world = bpy.context.scene.world
world.use_nodes = True

nodes = world.node_tree.nodes

# Add volume scatter
vol_scatter = None
for node in nodes:
    if node.type == 'VOLUME_SCATTER':
        vol_scatter = node
        break

if not vol_scatter:
    vol_scatter = nodes.new('ShaderNodeVolumeScatter')
    vol_scatter.location = (0, 0)

vol_scatter.inputs['Density'].default_value = {density}
vol_scatter.inputs['Anisotropy'].default_value = {anisotropy}
vol_scatter.inputs['Color'].default_value = {color + [1.0]}

# Connect to output
output = None
for node in nodes:
    if node.type == 'OUTPUT_WORLD':
        output = node
        break

if output:
    world.node_tree.links.new(vol_scatter.outputs['Volume'], output.inputs['Volume'])

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _point_light_at(self, params: Dict) -> Dict:
        light_name = params["light_name"]
        target_name = params["target_name"]
        
        script = f'''
import bpy
import json

light = bpy.data.objects.get("{light_name}")
target = bpy.data.objects.get("{target_name}")

if not light:
    raise ValueError("Light not found: {light_name}")
if not target:
    raise ValueError("Target not found: {target_name}")

constraint = light.constraints.new('TRACK_TO')
constraint.target = target
constraint.track_axis = 'TRACK_NEGATIVE_Z'
constraint.up_axis = 'UP_Y'

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _parse_result(self, output: str) -> Dict:
        import json
        for line in output.split('\n'):
            if line.startswith('__RESULT__'):
                return json.loads(line[10:])
        return {"raw_output": output}


__all__ = ['LightingModule']
