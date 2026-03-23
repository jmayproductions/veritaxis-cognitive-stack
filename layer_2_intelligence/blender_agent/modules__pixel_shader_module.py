"""
PixelShaderModule - Pixel Art Rendering
=========================================

Specialized pixel art rendering configurations.
"""

from typing import Dict, Any
from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


class PixelShaderModule(BaseModule):
    """Pixel art shader and rendering module."""
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="pixel_shader",
            version="1.0.0",
            category=ModuleCategory.RENDER,
            description="Pixel art rendering and shaders",
            commands={
                "create_pixel_material": CommandSpec(
                    name="create_pixel_material",
                    description="Create a pixel art friendly material",
                    inputs={
                        "name": {"type": "string", "required": True},
                        "base_color": {"type": "array", "length": 4, "default": [0.8, 0.8, 0.8, 1.0]},
                        "flat_shading": {"type": "boolean", "default": True},
                        "posterize_levels": {"type": "integer", "default": 4, "min": 2, "max": 16}
                    },
                    outputs={"material_name": "string"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "setup_pixel_scene": CommandSpec(
                    name="setup_pixel_scene",
                    description="Configure scene for pixel art rendering",
                    inputs={
                        "resolution": {"type": "array", "length": 2, "default": [64, 64]},
                        "scale_factor": {"type": "integer", "default": 4},
                        "palette_size": {"type": "integer", "default": 16},
                        "outline": {"type": "boolean", "default": False},
                        "outline_color": {"type": "array", "length": 4, "default": [0, 0, 0, 1]}
                    },
                    outputs={"success": "boolean"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "create_color_palette": CommandSpec(
                    name="create_color_palette",
                    description="Create a color palette for pixel art",
                    inputs={
                        "name": {"type": "string", "required": True},
                        "colors": {"type": "array", "items": "array", "required": True,
                                  "description": "Array of RGBA colors"},
                        "generate_materials": {"type": "boolean", "default": True}
                    },
                    outputs={"palette_name": "string", "materials_created": "array"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                )
            }
        )
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        params = context.parameters
        
        if command == "create_pixel_material":
            return self._create_pixel_material(params)
        elif command == "setup_pixel_scene":
            return self._setup_pixel_scene(params)
        elif command == "create_color_palette":
            return self._create_color_palette(params)
        else:
            raise ValueError(f"Unknown command: {command}")
    
    def _create_pixel_material(self, params: Dict) -> Dict:
        name = params["name"]
        base_color = params.get("base_color", [0.8, 0.8, 0.8, 1.0])
        flat_shading = params.get("flat_shading", True)
        posterize_levels = params.get("posterize_levels", 4)
        
        script = f'''
import bpy
import json

mat = bpy.data.materials.new(name="{name}")
mat.use_nodes = True

nodes = mat.node_tree.nodes
links = mat.node_tree.links

# Clear default nodes
nodes.clear()

# Create nodes
output = nodes.new('ShaderNodeOutputMaterial')
output.location = (400, 0)

bsdf = nodes.new('ShaderNodeBsdfPrincipled')
bsdf.location = (0, 0)
bsdf.inputs['Base Color'].default_value = {base_color}
bsdf.inputs['Roughness'].default_value = 1.0  # No specular for pixel art
bsdf.inputs['Metallic'].default_value = 0.0

links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])

# For posterize effect (optional with compositor)
mat.use_nodes = True

result = {{"material_name": mat.name}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _setup_pixel_scene(self, params: Dict) -> Dict:
        resolution = params.get("resolution", [64, 64])
        scale_factor = params.get("scale_factor", 4)
        palette_size = params.get("palette_size", 16)
        outline = params.get("outline", False)
        outline_color = params.get("outline_color", [0, 0, 0, 1])
        
        script = f'''
import bpy
import json

scene = bpy.context.scene
render = scene.render

# Set internal resolution
render.resolution_x = {resolution[0]}
render.resolution_y = {resolution[1]}
render.resolution_percentage = {scale_factor * 100}

# Configure for crisp pixels
render.filter_size = 0.0  # No anti-aliasing
render.film_transparent = True

# Use EEVEE for fast, clean renders
render.engine = 'BLENDER_EEVEE'
if hasattr(scene.eevee, 'use_soft_shadows'):
    scene.eevee.use_soft_shadows = False

# Set orthographic camera if one exists
if scene.camera and scene.camera.data.type == 'ORTHO':
    scene.camera.data.clip_start = 0.01
    scene.camera.data.clip_end = 1000

# Color management for clean colors
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'

{f'''
# Setup outline via freestyle
scene.render.use_freestyle = True
render.line_thickness = 1.0
''' if outline else ''}

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _create_color_palette(self, params: Dict) -> Dict:
        name = params["name"]
        colors = params["colors"]
        generate_materials = params.get("generate_materials", True)
        
        script = f'''
import bpy
import json

colors = {colors}
materials_created = []

{f'''
# Create materials for each color
for i, color in enumerate(colors):
    mat_name = "{name}_" + str(i).zfill(2)
    mat = bpy.data.materials.new(name=mat_name)
    mat.use_nodes = True
    
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color if len(color) == 4 else color + [1.0]
        bsdf.inputs["Roughness"].default_value = 1.0
    
    materials_created.append(mat_name)
''' if generate_materials else ''}

result = {{
    "palette_name": "{name}",
    "materials_created": materials_created
}}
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


__all__ = ['PixelShaderModule']
