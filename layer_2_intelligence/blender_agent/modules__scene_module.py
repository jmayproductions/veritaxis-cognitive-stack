"""
SceneModule - Scene and Object Management
==========================================

Provides scene creation, object manipulation, and hierarchy management.

Commands:
- create_scene: Create new scene with optional cleanup
- set_scene_units: Configure scene unit system
- create_primitive: Create basic geometry primitives
- transform_object: Move, rotate, scale objects
- delete_object: Remove objects from scene
- query_scene: Get scene information
- query_object: Get object details
"""

from typing import Dict, Any, List
from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


class SceneModule(BaseModule):
    """
    Scene and object management module.
    
    This is the foundational module for creating and manipulating
    Blender scenes and objects.
    """
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="scene",
            version="1.0.0",
            category=ModuleCategory.SCENE,
            description="Scene creation, object manipulation, and hierarchy management",
            commands={
                "create_scene": CommandSpec(
                    name="create_scene",
                    description="Create a new scene with optional cleanup of existing content",
                    inputs={
                        "name": {"type": "string", "required": True, "description": "Scene name"},
                        "clear_existing": {"type": "boolean", "default": True, "description": "Clear existing objects"},
                        "world_color": {"type": "array", "length": 4, "required": False, "description": "RGBA world background"}
                    },
                    outputs={"scene_name": "string", "object_count": "integer"},
                    preconditions=[],
                    failure_modes=["Scene already exists", "Invalid name characters"],
                    recovery_actions=["Rename scene", "Force overwrite"]
                ),
                
                "set_scene_units": CommandSpec(
                    name="set_scene_units",
                    description="Configure scene unit system (metric, imperial, etc.)",
                    inputs={
                        "unit_system": {"type": "string", "enum": ["METRIC", "IMPERIAL", "NONE"], "default": "METRIC"},
                        "length_unit": {"type": "string", "default": "METERS"},
                        "scale_length": {"type": "float", "default": 1.0}
                    },
                    outputs={"unit_system": "string"},
                    preconditions=["Scene must exist"],
                    failure_modes=["Invalid unit type"],
                    recovery_actions=["Reset to defaults"]
                ),
                
                "create_primitive": CommandSpec(
                    name="create_primitive",
                    description="Create a basic geometry primitive (cube, sphere, cylinder, etc.)",
                    inputs={
                        "primitive_type": {"type": "string", "required": True, 
                                          "enum": ["CUBE", "SPHERE", "CYLINDER", "CONE", "TORUS", "PLANE", "CIRCLE", "GRID"]},
                        "name": {"type": "string", "required": False, "description": "Object name (auto-generated if omitted)"},
                        "location": {"type": "array", "length": 3, "default": [0, 0, 0]},
                        "rotation": {"type": "array", "length": 3, "default": [0, 0, 0], "description": "Euler rotation in radians"},
                        "scale": {"type": "array", "length": 3, "default": [1, 1, 1]},
                        "size": {"type": "float", "default": 1.0, "description": "Base size of primitive"}
                    },
                    outputs={"object_name": "string", "object_id": "string"},
                    preconditions=["Scene must exist"],
                    failure_modes=["Invalid primitive type", "Name collision"],
                    recovery_actions=["Auto-rename", "Delete existing"]
                ),
                
                "transform_object": CommandSpec(
                    name="transform_object",
                    description="Transform an object (move, rotate, scale)",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "location": {"type": "array", "length": 3, "required": False},
                        "rotation": {"type": "array", "length": 3, "required": False},
                        "scale": {"type": "array", "length": 3, "required": False},
                        "relative": {"type": "boolean", "default": False, "description": "Apply relative to current transform"}
                    },
                    outputs={"success": "boolean", "new_transform": "object"},
                    preconditions=["Object must exist"],
                    failure_modes=["Object not found"],
                    recovery_actions=["Search by partial name", "List available objects"]
                ),
                
                "delete_object": CommandSpec(
                    name="delete_object",
                    description="Delete an object from the scene",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "delete_children": {"type": "boolean", "default": True}
                    },
                    outputs={"deleted_count": "integer"},
                    preconditions=["Object must exist"],
                    failure_modes=["Object not found", "Object protected"],
                    recovery_actions=["Skip if not found"]
                ),
                
                "query_scene": CommandSpec(
                    name="query_scene",
                    description="Get information about the current scene",
                    inputs={
                        "include_objects": {"type": "boolean", "default": True},
                        "include_materials": {"type": "boolean", "default": True},
                        "include_cameras": {"type": "boolean", "default": True}
                    },
                    outputs={"scene_data": "object"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "query_object": CommandSpec(
                    name="query_object",
                    description="Get detailed information about a specific object",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "include_mesh_stats": {"type": "boolean", "default": False},
                        "include_modifiers": {"type": "boolean", "default": True}
                    },
                    outputs={"object_data": "object"},
                    preconditions=["Object must exist"],
                    failure_modes=["Object not found"],
                    recovery_actions=["Return null with warning"]
                )
            }
        )
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        """Execute a scene command"""
        params = context.parameters
        
        if command == "create_scene":
            return self._create_scene(params)
        elif command == "set_scene_units":
            return self._set_scene_units(params)
        elif command == "create_primitive":
            return self._create_primitive(params)
        elif command == "transform_object":
            return self._transform_object(params)
        elif command == "delete_object":
            return self._delete_object(params)
        elif command == "query_scene":
            return self._query_scene(params)
        elif command == "query_object":
            return self._query_object(params)
        else:
            raise ValueError(f"Unknown command: {command}")
    
    def _create_scene(self, params: Dict) -> Dict:
        """Generate and execute create_scene script"""
        name = params.get("name", "Scene")
        clear_existing = params.get("clear_existing", True)
        world_color = params.get("world_color")
        
        script = f'''
import bpy
import json

# {"Clear existing scene" if clear_existing else "Keep existing objects"}
{"bpy.ops.object.select_all(action='SELECT')" if clear_existing else "pass"}
{"bpy.ops.object.delete(use_global=False)" if clear_existing else "pass"}

# Set scene name
scene = bpy.context.scene
scene.name = "{name}"

# Set world color if specified
{"" if not world_color else f"""
if scene.world is None:
    scene.world = bpy.data.worlds.new(name="{name}_World")
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes.get('Background')
if bg:
    bg.inputs[0].default_value = {world_color}
"""}

# Output result
result = {{
    "scene_name": scene.name,
    "object_count": len(bpy.data.objects)
}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _set_scene_units(self, params: Dict) -> Dict:
        """Set scene units"""
        unit_system = params.get("unit_system", "METRIC")
        length_unit = params.get("length_unit", "METERS")
        scale_length = params.get("scale_length", 1.0)
        
        script = f'''
import bpy
import json

scene = bpy.context.scene
scene.unit_settings.system = '{unit_system}'
scene.unit_settings.length_unit = '{length_unit}'
scene.unit_settings.scale_length = {scale_length}

result = {{"unit_system": scene.unit_settings.system}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _create_primitive(self, params: Dict) -> Dict:
        """Create a primitive object"""
        ptype = params.get("primitive_type", "CUBE")
        name = params.get("name", "")
        location = params.get("location", [0, 0, 0])
        rotation = params.get("rotation", [0, 0, 0])
        scale = params.get("scale", [1, 1, 1])
        size = params.get("size", 1.0)
        
        # Map primitive type to operator
        ops_map = {
            "CUBE": f"bpy.ops.mesh.primitive_cube_add(size={size})",
            "SPHERE": f"bpy.ops.mesh.primitive_uv_sphere_add(radius={size/2})",
            "CYLINDER": f"bpy.ops.mesh.primitive_cylinder_add(radius={size/2}, depth={size})",
            "CONE": f"bpy.ops.mesh.primitive_cone_add(radius1={size/2}, depth={size})",
            "TORUS": f"bpy.ops.mesh.primitive_torus_add(major_radius={size}, minor_radius={size/4})",
            "PLANE": f"bpy.ops.mesh.primitive_plane_add(size={size})",
            "CIRCLE": f"bpy.ops.mesh.primitive_circle_add(radius={size/2})",
            "GRID": f"bpy.ops.mesh.primitive_grid_add(size={size})"
        }
        
        op_call = ops_map.get(ptype, ops_map["CUBE"])
        
        script = f'''
import bpy
import json
from mathutils import Vector, Euler

# Create primitive
{op_call}

# Get the new object
obj = bpy.context.active_object

# Apply transforms
obj.location = Vector({location})
obj.rotation_euler = Euler({rotation})
obj.scale = Vector({scale})

# Rename if specified
{f'obj.name = "{name}"' if name else 'pass'}

result = {{
    "object_name": obj.name,
    "object_id": str(obj.as_pointer())
}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _transform_object(self, params: Dict) -> Dict:
        """Transform an object"""
        obj_name = params["object_name"]
        location = params.get("location")
        rotation = params.get("rotation")
        scale = params.get("scale")
        relative = params.get("relative", False)
        
        script = f'''
import bpy
import json
from mathutils import Vector, Euler

obj = bpy.data.objects.get("{obj_name}")
if not obj:
    raise ValueError("Object not found: {obj_name}")

relative = {relative}

{f"""
if relative:
    obj.location += Vector({location})
else:
    obj.location = Vector({location})
""" if location else "pass"}

{f"""
if relative:
    obj.rotation_euler.x += {rotation[0]}
    obj.rotation_euler.y += {rotation[1]}
    obj.rotation_euler.z += {rotation[2]}
else:
    obj.rotation_euler = Euler({rotation})
""" if rotation else "pass"}

{f"""
if relative:
    obj.scale.x *= {scale[0]}
    obj.scale.y *= {scale[1]}
    obj.scale.z *= {scale[2]}
else:
    obj.scale = Vector({scale})
""" if scale else "pass"}

result = {{
    "success": True,
    "new_transform": {{
        "location": list(obj.location),
        "rotation": list(obj.rotation_euler),
        "scale": list(obj.scale)
    }}
}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _delete_object(self, params: Dict) -> Dict:
        """Delete an object"""
        obj_name = params["object_name"]
        delete_children = params.get("delete_children", True)
        
        script = f'''
import bpy
import json

obj = bpy.data.objects.get("{obj_name}")
deleted = 0

if obj:
    # Collect objects to delete
    to_delete = [obj]
    
    if {delete_children}:
        # Recursively find children
        def get_children(parent):
            children = []
            for o in bpy.data.objects:
                if o.parent == parent:
                    children.append(o)
                    children.extend(get_children(o))
            return children
        to_delete.extend(get_children(obj))
    
    # Delete all
    for o in to_delete:
        bpy.data.objects.remove(o, do_unlink=True)
        deleted += 1

result = {{"deleted_count": deleted}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _query_scene(self, params: Dict) -> Dict:
        """Query scene information"""
        include_objects = params.get("include_objects", True)
        include_materials = params.get("include_materials", True)
        include_cameras = params.get("include_cameras", True)
        
        script = f'''
import bpy
import json

scene = bpy.context.scene
result = {{
    "name": scene.name,
    "frame_start": scene.frame_start,
    "frame_end": scene.frame_end,
    "frame_current": scene.frame_current,
    "fps": scene.render.fps
}}

{"""
result["objects"] = []
for obj in bpy.data.objects:
    result["objects"].append({
        "name": obj.name,
        "type": obj.type,
        "location": list(obj.location),
        "visible": obj.visible_get()
    })
""" if include_objects else ""}

{"""
result["materials"] = []
for mat in bpy.data.materials:
    result["materials"].append({
        "name": mat.name,
        "users": mat.users
    })
""" if include_materials else ""}

{"""
result["cameras"] = []
for cam in bpy.data.cameras:
    obj = None
    for o in bpy.data.objects:
        if o.data == cam:
            obj = o
            break
    result["cameras"].append({
        "name": cam.name,
        "object": obj.name if obj else None,
        "lens": cam.lens,
        "is_active": obj == scene.camera if obj else False
    })
""" if include_cameras else ""}

print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return {"scene_data": self._parse_result(output)}
    
    def _query_object(self, params: Dict) -> Dict:
        """Query object information"""
        obj_name = params["object_name"]
        include_mesh_stats = params.get("include_mesh_stats", False)
        include_modifiers = params.get("include_modifiers", True)
        
        script = f'''
import bpy
import json

obj = bpy.data.objects.get("{obj_name}")
if not obj:
    print("__RESULT__" + json.dumps({{"error": "Object not found"}}))
else:
    result = {{
        "name": obj.name,
        "type": obj.type,
        "location": list(obj.location),
        "rotation": list(obj.rotation_euler),
        "scale": list(obj.scale),
        "visible": obj.visible_get(),
        "parent": obj.parent.name if obj.parent else None
    }}
    
    {"""
    if obj.type == 'MESH' and obj.data:
        mesh = obj.data
        result["mesh_stats"] = {
            "vertices": len(mesh.vertices),
            "edges": len(mesh.edges),
            "polygons": len(mesh.polygons),
            "has_uv": len(mesh.uv_layers) > 0
        }
    """ if include_mesh_stats else ""}
    
    {"""
    result["modifiers"] = []
    for mod in obj.modifiers:
        result["modifiers"].append({
            "name": mod.name,
            "type": mod.type,
            "show_viewport": mod.show_viewport,
            "show_render": mod.show_render
        })
    """ if include_modifiers else ""}
    
    print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return {"object_data": self._parse_result(output)}
    
    def _parse_result(self, output: str) -> Dict:
        """Parse __RESULT__ from Blender output"""
        import json
        for line in output.split('\n'):
            if line.startswith('__RESULT__'):
                return json.loads(line[10:])
        return {"raw_output": output}
    
    def recover(self, context, error: Exception) -> bool:
        """Attempt recovery from failure"""
        # Scene module is foundational - limited recovery options
        return False


# Export
__all__ = ['SceneModule']
