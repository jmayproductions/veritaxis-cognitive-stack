"""
MaterialModule - Material and Shader Management
=================================================

Provides material creation, shader node management, and texture handling.

Commands:
- create_material: Create new material with basic properties
- assign_material: Assign material to object
- create_shader_node: Add node to material node tree
- connect_nodes: Connect shader nodes
- create_procedural_material: Generate procedural materials
"""

from typing import Dict, Any, List
from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


class MaterialModule(BaseModule):
    """
    Material and shader management module.
    
    Handles material creation, node-based shaders, textures,
    and material assignment to objects.
    """
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="material",
            version="1.0.0",
            category=ModuleCategory.MATERIAL,
            description="Material creation, shader nodes, and texture management",
            commands={
                "create_material": CommandSpec(
                    name="create_material",
                    description="Create a new material with Principled BSDF",
                    inputs={
                        "name": {"type": "string", "required": True},
                        "base_color": {"type": "array", "length": 4, "default": [0.8, 0.8, 0.8, 1.0]},
                        "metallic": {"type": "float", "min": 0, "max": 1, "default": 0.0},
                        "roughness": {"type": "float", "min": 0, "max": 1, "default": 0.5},
                        "emission": {"type": "array", "length": 4, "required": False},
                        "emission_strength": {"type": "float", "default": 1.0},
                        "use_nodes": {"type": "boolean", "default": True},
                        "alpha": {"type": "float", "min": 0, "max": 1, "default": 1.0},
                        "blend_mode": {"type": "string", "enum": ["OPAQUE", "CLIP", "HASHED", "BLEND"], "default": "OPAQUE"}
                    },
                    outputs={"material_name": "string"},
                    preconditions=[],
                    failure_modes=["Name already exists"],
                    recovery_actions=["Auto-rename", "Overwrite existing"]
                ),
                
                "assign_material": CommandSpec(
                    name="assign_material",
                    description="Assign a material to an object",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "material_name": {"type": "string", "required": True},
                        "slot_index": {"type": "integer", "default": 0}
                    },
                    outputs={"success": "boolean"},
                    preconditions=["Object must exist", "Material must exist"],
                    failure_modes=["Object not found", "Material not found"],
                    recovery_actions=["Create default material"]
                ),
                
                "create_shader_node": CommandSpec(
                    name="create_shader_node",
                    description="Add a shader node to material node tree",
                    inputs={
                        "material_name": {"type": "string", "required": True},
                        "node_type": {"type": "string", "required": True},
                        "name": {"type": "string", "required": False},
                        "location": {"type": "array", "length": 2, "default": [0, 0]},
                        "properties": {"type": "object", "required": False}
                    },
                    outputs={"node_name": "string"},
                    preconditions=["Material must exist", "Material must use nodes"],
                    failure_modes=["Invalid node type", "Material not found"],
                    recovery_actions=["Enable use_nodes"]
                ),
                
                "connect_nodes": CommandSpec(
                    name="connect_nodes",
                    description="Connect two shader nodes",
                    inputs={
                        "material_name": {"type": "string", "required": True},
                        "from_node": {"type": "string", "required": True},
                        "from_socket": {"type": "string", "required": True},
                        "to_node": {"type": "string", "required": True},
                        "to_socket": {"type": "string", "required": True}
                    },
                    outputs={"success": "boolean"},
                    preconditions=["Nodes must exist", "Sockets must be compatible"],
                    failure_modes=["Node not found", "Socket not found", "Type mismatch"],
                    recovery_actions=["List available sockets"]
                ),
                
                "create_procedural_material": CommandSpec(
                    name="create_procedural_material",
                    description="Create a complete procedural material from preset",
                    inputs={
                        "name": {"type": "string", "required": True},
                        "preset": {"type": "string", "required": True,
                                  "enum": ["BRICK", "CHECKER", "WOOD", "MARBLE", "METAL", "FABRIC", "NOISE", "GRADIENT"]},
                        "scale": {"type": "float", "default": 1.0},
                        "colors": {"type": "array", "items": "array", "required": False}
                    },
                    outputs={"material_name": "string", "node_count": "integer"},
                    preconditions=[],
                    failure_modes=["Unknown preset"],
                    recovery_actions=["Fallback to basic material"]
                ),
                
                "lock_material": CommandSpec(
                    name="lock_material",
                    description="Lock material to prevent modifications (for consistency)",
                    inputs={
                        "material_name": {"type": "string", "required": True}
                    },
                    outputs={"locked": "boolean"},
                    preconditions=["Material must exist"],
                    failure_modes=["Material not found"],
                    recovery_actions=[]
                )
            }
        )
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        """Execute a material command"""
        params = context.parameters
        
        if command == "create_material":
            return self._create_material(params)
        elif command == "assign_material":
            return self._assign_material(params)
        elif command == "create_shader_node":
            return self._create_shader_node(params)
        elif command == "connect_nodes":
            return self._connect_nodes(params)
        elif command == "create_procedural_material":
            return self._create_procedural_material(params)
        elif command == "lock_material":
            return self._lock_material(params)
        else:
            raise ValueError(f"Unknown command: {command}")
    
    def _create_material(self, params: Dict) -> Dict:
        """Create a new material"""
        name = params["name"]
        base_color = params.get("base_color", [0.8, 0.8, 0.8, 1.0])
        metallic = params.get("metallic", 0.0)
        roughness = params.get("roughness", 0.5)
        emission = params.get("emission")
        emission_strength = params.get("emission_strength", 1.0)
        use_nodes = params.get("use_nodes", True)
        alpha = params.get("alpha", 1.0)
        blend_mode = params.get("blend_mode", "OPAQUE")
        
        script = f'''
import bpy
import json

# Create material
mat = bpy.data.materials.new(name="{name}")
mat.use_nodes = {use_nodes}

if {use_nodes}:
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    
    # Get Principled BSDF (created by default)
    bsdf = nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = {base_color}
        bsdf.inputs["Metallic"].default_value = {metallic}
        bsdf.inputs["Roughness"].default_value = {roughness}
        bsdf.inputs["Alpha"].default_value = {alpha}
        
        {f'''
        bsdf.inputs["Emission Color"].default_value = {emission}
        bsdf.inputs["Emission Strength"].default_value = {emission_strength}
        ''' if emission else ''}

# Set blend mode
mat.blend_method = "{blend_mode}"
if "{blend_mode}" != "OPAQUE":
    mat.shadow_method = "CLIP"

result = {{"material_name": mat.name}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _assign_material(self, params: Dict) -> Dict:
        """Assign material to object"""
        obj_name = params["object_name"]
        mat_name = params["material_name"]
        slot_index = params.get("slot_index", 0)
        
        script = f'''
import bpy
import json

obj = bpy.data.objects.get("{obj_name}")
mat = bpy.data.materials.get("{mat_name}")

if not obj:
    raise ValueError("Object not found: {obj_name}")
if not mat:
    raise ValueError("Material not found: {mat_name}")

# Ensure object has material slots
while len(obj.material_slots) <= {slot_index}:
    obj.data.materials.append(None)

# Assign material
obj.material_slots[{slot_index}].material = mat

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _create_shader_node(self, params: Dict) -> Dict:
        """Create a shader node"""
        mat_name = params["material_name"]
        node_type = params["node_type"]
        node_name = params.get("name", "")
        location = params.get("location", [0, 0])
        properties = params.get("properties", {})
        
        # Build properties string
        props_str = ""
        for key, value in properties.items():
            if isinstance(value, str):
                props_str += f'\n    node.{key} = "{value}"'
            else:
                props_str += f'\n    node.{key} = {value}'
        
        script = f'''
import bpy
import json

mat = bpy.data.materials.get("{mat_name}")
if not mat:
    raise ValueError("Material not found: {mat_name}")

if not mat.use_nodes:
    mat.use_nodes = True

nodes = mat.node_tree.nodes

# Create node
node = nodes.new(type="{node_type}")
node.location = {location}
{f'node.name = "{node_name}"' if node_name else ''}
{props_str}

result = {{"node_name": node.name}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _connect_nodes(self, params: Dict) -> Dict:
        """Connect two shader nodes"""
        mat_name = params["material_name"]
        from_node = params["from_node"]
        from_socket = params["from_socket"]
        to_node = params["to_node"]
        to_socket = params["to_socket"]
        
        script = f'''
import bpy
import json

mat = bpy.data.materials.get("{mat_name}")
if not mat:
    raise ValueError("Material not found: {mat_name}")

nodes = mat.node_tree.nodes
links = mat.node_tree.links

node1 = nodes.get("{from_node}")
node2 = nodes.get("{to_node}")

if not node1:
    raise ValueError("From node not found: {from_node}")
if not node2:
    raise ValueError("To node not found: {to_node}")

output = node1.outputs.get("{from_socket}")
input = node2.inputs.get("{to_socket}")

if not output:
    # Try by index
    try:
        output = node1.outputs[int("{from_socket}")]
    except:
        raise ValueError("From socket not found: {from_socket}")

if not input:
    try:
        input = node2.inputs[int("{to_socket}")]
    except:
        raise ValueError("To socket not found: {to_socket}")

links.new(output, input)

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _create_procedural_material(self, params: Dict) -> Dict:
        """Create a procedural material from preset"""
        name = params["name"]
        preset = params["preset"]
        scale = params.get("scale", 1.0)
        colors = params.get("colors")
        
        # Preset definitions
        presets = {
            "CHECKER": self._checker_preset(scale, colors),
            "BRICK": self._brick_preset(scale, colors),
            "NOISE": self._noise_preset(scale),
            "GRADIENT": self._gradient_preset(colors)
        }
        
        preset_script = presets.get(preset, presets["NOISE"])
        
        script = f'''
import bpy
import json

# Create material
mat = bpy.data.materials.new(name="{name}")
mat.use_nodes = True
nodes = mat.node_tree.nodes
links = mat.node_tree.links

# Clear default nodes
for node in nodes:
    nodes.remove(node)

# Create output
output = nodes.new(type='ShaderNodeOutputMaterial')
output.location = (300, 0)

# Create Principled BSDF
bsdf = nodes.new(type='ShaderNodeBsdfPrincipled')
bsdf.location = (0, 0)
links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])

# Preset-specific nodes
{preset_script}

result = {{"material_name": mat.name, "node_count": len(nodes)}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _checker_preset(self, scale: float, colors) -> str:
        c1 = colors[0] if colors and len(colors) > 0 else [0.8, 0.8, 0.8, 1.0]
        c2 = colors[1] if colors and len(colors) > 1 else [0.1, 0.1, 0.1, 1.0]
        return f'''
# Checker pattern
tex_coord = nodes.new(type='ShaderNodeTexCoord')
tex_coord.location = (-600, 0)

checker = nodes.new(type='ShaderNodeTexChecker')
checker.location = (-300, 0)
checker.inputs["Scale"].default_value = {scale * 5}
checker.inputs["Color1"].default_value = {c1}
checker.inputs["Color2"].default_value = {c2}

links.new(tex_coord.outputs["UV"], checker.inputs["Vector"])
links.new(checker.outputs["Color"], bsdf.inputs["Base Color"])
'''
    
    def _brick_preset(self, scale: float, colors) -> str:
        c1 = colors[0] if colors and len(colors) > 0 else [0.5, 0.2, 0.1, 1.0]
        c2 = colors[1] if colors and len(colors) > 1 else [0.6, 0.6, 0.5, 1.0]
        return f'''
# Brick pattern
tex_coord = nodes.new(type='ShaderNodeTexCoord')
tex_coord.location = (-600, 0)

brick = nodes.new(type='ShaderNodeTexBrick')
brick.location = (-300, 0)
brick.inputs["Scale"].default_value = {scale * 3}
brick.inputs["Color1"].default_value = {c1}
brick.inputs["Color2"].default_value = {c2}

links.new(tex_coord.outputs["UV"], brick.inputs["Vector"])
links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
'''
    
    def _noise_preset(self, scale: float) -> str:
        return f'''
# Noise pattern
tex_coord = nodes.new(type='ShaderNodeTexCoord')
tex_coord.location = (-600, 0)

noise = nodes.new(type='ShaderNodeTexNoise')
noise.location = (-300, 0)
noise.inputs["Scale"].default_value = {scale * 5}

color_ramp = nodes.new(type='ShaderNodeValToRGB')
color_ramp.location = (-100, 0)

links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
links.new(noise.outputs["Fac"], color_ramp.inputs["Fac"])
links.new(color_ramp.outputs["Color"], bsdf.inputs["Base Color"])
'''
    
    def _gradient_preset(self, colors) -> str:
        return '''
# Gradient
tex_coord = nodes.new(type='ShaderNodeTexCoord')
tex_coord.location = (-600, 0)

gradient = nodes.new(type='ShaderNodeTexGradient')
gradient.location = (-300, 0)

color_ramp = nodes.new(type='ShaderNodeValToRGB')
color_ramp.location = (-100, 0)

links.new(tex_coord.outputs["UV"], gradient.inputs["Vector"])
links.new(gradient.outputs["Fac"], color_ramp.inputs["Fac"])
links.new(color_ramp.outputs["Color"], bsdf.inputs["Base Color"])
'''
    
    def _lock_material(self, params: Dict) -> Dict:
        """Lock material from modifications"""
        mat_name = params["material_name"]
        
        script = f'''
import bpy
import json

mat = bpy.data.materials.get("{mat_name}")
if not mat:
    raise ValueError("Material not found: {mat_name}")

# Mark as fake user to prevent accidental deletion
mat.use_fake_user = True

# Add custom property to indicate locked state
mat["_locked"] = True

result = {{"locked": True}}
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


__all__ = ['MaterialModule']
