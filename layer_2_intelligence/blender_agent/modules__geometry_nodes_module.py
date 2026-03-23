"""
GeometryNodesModule - Geometry Nodes Management
=================================================

Provides geometry node tree creation and manipulation.

Commands:
- create_geometry_node_tree: Create new geometry node modifier
- add_geometry_node: Add node to tree
- connect_geometry_nodes: Connect nodes
- apply_geometry_nodes: Apply modifier to mesh
"""

from typing import Dict, Any, List
from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


class GeometryNodesModule(BaseModule):
    """
    Geometry nodes management module.
    
    Handles procedural geometry generation through Blender's
    geometry nodes system.
    """
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="geometry_nodes",
            version="1.0.0",
            category=ModuleCategory.GEOMETRY,
            description="Geometry node tree creation and procedural geometry",
            commands={
                "create_geometry_node_tree": CommandSpec(
                    name="create_geometry_node_tree",
                    description="Create a geometry nodes modifier on an object",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "tree_name": {"type": "string", "required": True},
                        "preset": {"type": "string", "required": False,
                                  "enum": ["EMPTY", "SCATTER", "ARRAY", "SUBDIV", "EXTRUDE"]}
                    },
                    outputs={"tree_name": "string", "modifier_name": "string"},
                    preconditions=["Object must exist", "Object must be mesh type"],
                    failure_modes=["Object not found", "Wrong object type"],
                    recovery_actions=["Create default cube"]
                ),
                
                "add_geometry_node": CommandSpec(
                    name="add_geometry_node",
                    description="Add a node to geometry node tree",
                    inputs={
                        "tree_name": {"type": "string", "required": True},
                        "node_type": {"type": "string", "required": True},
                        "name": {"type": "string", "required": False},
                        "location": {"type": "array", "length": 2, "default": [0, 0]},
                        "inputs": {"type": "object", "required": False}
                    },
                    outputs={"node_name": "string"},
                    preconditions=["Tree must exist"],
                    failure_modes=["Invalid node type", "Tree not found"],
                    recovery_actions=["List available node types"]
                ),
                
                "connect_geometry_nodes": CommandSpec(
                    name="connect_geometry_nodes",
                    description="Connect two geometry nodes",
                    inputs={
                        "tree_name": {"type": "string", "required": True},
                        "from_node": {"type": "string", "required": True},
                        "from_socket": {"type": "string", "required": True},
                        "to_node": {"type": "string", "required": True},
                        "to_socket": {"type": "string", "required": True}
                    },
                    outputs={"success": "boolean"},
                    preconditions=["Nodes must exist"],
                    failure_modes=["Node not found", "Incompatible sockets"],
                    recovery_actions=["List available sockets"]
                ),
                
                "set_geometry_node_input": CommandSpec(
                    name="set_geometry_node_input",
                    description="Set input value on geometry node tree (exposed input)",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "modifier_name": {"type": "string", "required": True},
                        "input_name": {"type": "string", "required": True},
                        "value": {"type": "any", "required": True}
                    },
                    outputs={"success": "boolean"},
                    preconditions=["Modifier must exist"],
                    failure_modes=["Input not found"],
                    recovery_actions=["List available inputs"]
                ),
                
                "apply_geometry_nodes": CommandSpec(
                    name="apply_geometry_nodes",
                    description="Apply geometry nodes modifier to mesh",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "modifier_name": {"type": "string", "required": False, 
                                         "description": "Apply specific modifier or all if omitted"}
                    },
                    outputs={"success": "boolean", "vertex_count": "integer"},
                    preconditions=["Object must exist"],
                    failure_modes=["Modifier not found"],
                    recovery_actions=[]
                )
            }
        )
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        """Execute a geometry nodes command"""
        params = context.parameters
        
        if command == "create_geometry_node_tree":
            return self._create_geometry_node_tree(params)
        elif command == "add_geometry_node":
            return self._add_geometry_node(params)
        elif command == "connect_geometry_nodes":
            return self._connect_geometry_nodes(params)
        elif command == "set_geometry_node_input":
            return self._set_geometry_node_input(params)
        elif command == "apply_geometry_nodes":
            return self._apply_geometry_nodes(params)
        else:
            raise ValueError(f"Unknown command: {command}")
    
    def _create_geometry_node_tree(self, params: Dict) -> Dict:
        """Create geometry node tree"""
        object_name = params["object_name"]
        tree_name = params["tree_name"]
        preset = params.get("preset", "EMPTY")
        
        script = f'''
import bpy
import json

obj = bpy.data.objects.get("{object_name}")
if not obj:
    raise ValueError("Object not found: {object_name}")

if obj.type != 'MESH':
    raise ValueError("Object must be mesh type")

# Create node tree
tree = bpy.data.node_groups.new(name="{tree_name}", type='GeometryNodeTree')

# Add input/output nodes
input_node = tree.nodes.new('NodeGroupInput')
input_node.location = (-300, 0)

output_node = tree.nodes.new('NodeGroupOutput')
output_node.location = (300, 0)

# Create geometry input/output sockets
tree.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
tree.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')

# Connect input to output (passthrough)
tree.links.new(input_node.outputs[0], output_node.inputs[0])

# Add modifier
modifier = obj.modifiers.new(name="{tree_name}", type='NODES')
modifier.node_group = tree

# Apply preset
preset = "{preset}"
if preset == "SUBDIV":
    subdiv = tree.nodes.new('GeometryNodeSubdivisionSurface')
    subdiv.location = (0, 0)
    tree.links.new(input_node.outputs[0], subdiv.inputs[0])
    tree.links.new(subdiv.outputs[0], output_node.inputs[0])
elif preset == "EXTRUDE":
    extrude = tree.nodes.new('GeometryNodeExtrudeMesh')
    extrude.location = (0, 0)
    tree.links.new(input_node.outputs[0], extrude.inputs[0])
    tree.links.new(extrude.outputs[0], output_node.inputs[0])

result = {{"tree_name": tree.name, "modifier_name": modifier.name}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _add_geometry_node(self, params: Dict) -> Dict:
        """Add node to geometry tree"""
        tree_name = params["tree_name"]
        node_type = params["node_type"]
        node_name = params.get("name", "")
        location = params.get("location", [0, 0])
        inputs = params.get("inputs", {})
        
        inputs_script = ""
        for key, value in inputs.items():
            if isinstance(value, str):
                inputs_script += f'\n    node.inputs["{key}"].default_value = "{value}"'
            else:
                inputs_script += f'\n    node.inputs["{key}"].default_value = {value}'
        
        script = f'''
import bpy
import json

tree = bpy.data.node_groups.get("{tree_name}")
if not tree:
    raise ValueError("Node tree not found: {tree_name}")

node = tree.nodes.new(type="{node_type}")
node.location = {location}
{f'node.name = "{node_name}"' if node_name else ''}
{inputs_script}

result = {{"node_name": node.name}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _connect_geometry_nodes(self, params: Dict) -> Dict:
        """Connect geometry nodes"""
        tree_name = params["tree_name"]
        from_node = params["from_node"]
        from_socket = params["from_socket"]
        to_node = params["to_node"]
        to_socket = params["to_socket"]
        
        script = f'''
import bpy
import json

tree = bpy.data.node_groups.get("{tree_name}")
if not tree:
    raise ValueError("Node tree not found: {tree_name}")

node1 = tree.nodes.get("{from_node}")
node2 = tree.nodes.get("{to_node}")

if not node1:
    raise ValueError("From node not found: {from_node}")
if not node2:
    raise ValueError("To node not found: {to_node}")

output = node1.outputs.get("{from_socket}") or node1.outputs[int("{from_socket}") if "{from_socket}".isdigit() else 0]
input = node2.inputs.get("{to_socket}") or node2.inputs[int("{to_socket}") if "{to_socket}".isdigit() else 0]

tree.links.new(output, input)

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _set_geometry_node_input(self, params: Dict) -> Dict:
        """Set geometry node modifier input"""
        object_name = params["object_name"]
        modifier_name = params["modifier_name"]
        input_name = params["input_name"]
        value = params["value"]
        
        script = f'''
import bpy
import json

obj = bpy.data.objects.get("{object_name}")
if not obj:
    raise ValueError("Object not found: {object_name}")

modifier = obj.modifiers.get("{modifier_name}")
if not modifier:
    raise ValueError("Modifier not found: {modifier_name}")

# Set the input value
value = {value}
modifier["{input_name}"] = value

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _apply_geometry_nodes(self, params: Dict) -> Dict:
        """Apply geometry nodes modifier"""
        object_name = params["object_name"]
        modifier_name = params.get("modifier_name")
        
        script = f'''
import bpy
import json

obj = bpy.data.objects.get("{object_name}")
if not obj:
    raise ValueError("Object not found: {object_name}")

# Select and set active
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active = obj

modifier_name = "{modifier_name}" if "{modifier_name}" else None

if modifier_name:
    bpy.ops.object.modifier_apply(modifier=modifier_name)
else:
    # Apply all geometry node modifiers
    for mod in obj.modifiers:
        if mod.type == 'NODES':
            bpy.ops.object.modifier_apply(modifier=mod.name)

vertex_count = len(obj.data.vertices) if obj.data else 0

result = {{"success": True, "vertex_count": vertex_count}}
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


__all__ = ['GeometryNodesModule']
