"""
ExportModule - Asset Export Management
=======================================

Provides export capabilities for various formats.

Commands:
- export_scene: Export entire scene
- export_object: Export specific object
- export_spritesheet: Create sprite sheet from frames
- export_animation_clips: Export animation data
"""

from typing import Dict, Any, List
from pathlib import Path
from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


class ExportModule(BaseModule):
    """
    Asset export management module.
    
    Handles export to various formats including FBX, glTF, OBJ,
    USD, and custom sprite/animation formats.
    """
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="export",
            version="1.0.0",
            category=ModuleCategory.EXPORT,
            description="Asset export to multiple formats",
            commands={
                "export_scene": CommandSpec(
                    name="export_scene",
                    description="Export entire scene to file",
                    inputs={
                        "output_path": {"type": "string", "required": True},
                        "format": {"type": "string", "required": True,
                                  "enum": ["FBX", "GLTF", "GLB", "OBJ", "USD", "ABC", "STL", "PLY", "DAE"]},
                        "selection_only": {"type": "boolean", "default": False},
                        "apply_modifiers": {"type": "boolean", "default": True},
                        "include_animations": {"type": "boolean", "default": True},
                        "embed_textures": {"type": "boolean", "default": True}
                    },
                    outputs={"output_file": "string", "file_size": "integer"},
                    preconditions=[],
                    failure_modes=["Invalid format", "Write permission denied"],
                    recovery_actions=["Try alternate path"]
                ),
                
                "export_object": CommandSpec(
                    name="export_object",
                    description="Export a specific object",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "output_path": {"type": "string", "required": True},
                        "format": {"type": "string", "default": "GLB"},
                        "apply_modifiers": {"type": "boolean", "default": True}
                    },
                    outputs={"output_file": "string"},
                    preconditions=["Object must exist"],
                    failure_modes=["Object not found"],
                    recovery_actions=[]
                ),
                
                "export_blend": CommandSpec(
                    name="export_blend",
                    description="Save scene as .blend file",
                    inputs={
                        "output_path": {"type": "string", "required": True},
                        "compress": {"type": "boolean", "default": True},
                        "pack_resources": {"type": "boolean", "default": True}
                    },
                    outputs={"output_file": "string"},
                    preconditions=[],
                    failure_modes=["Write permission denied"],
                    recovery_actions=[]
                ),
                
                "export_animation_data": CommandSpec(
                    name="export_animation_data",
                    description="Export animation data as JSON",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "output_path": {"type": "string", "required": True},
                        "action_name": {"type": "string", "required": False},
                        "frame_start": {"type": "integer", "required": False},
                        "frame_end": {"type": "integer", "required": False}
                    },
                    outputs={"output_file": "string", "keyframe_count": "integer"},
                    preconditions=["Object must exist", "Object must have animation data"],
                    failure_modes=["No animation data"],
                    recovery_actions=[]
                ),
                
                "batch_export": CommandSpec(
                    name="batch_export",
                    description="Export multiple objects individually",
                    inputs={
                        "object_names": {"type": "array", "items": "string", "required": True},
                        "output_dir": {"type": "string", "required": True},
                        "format": {"type": "string", "default": "GLB"},
                        "naming_template": {"type": "string", "default": "{name}"}
                    },
                    outputs={"output_files": "array", "export_count": "integer"},
                    preconditions=[],
                    failure_modes=["Object not found"],
                    recovery_actions=["Skip missing objects"]
                )
            }
        )
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        """Execute an export command"""
        params = context.parameters
        
        if command == "export_scene":
            return self._export_scene(params)
        elif command == "export_object":
            return self._export_object(params)
        elif command == "export_blend":
            return self._export_blend(params)
        elif command == "export_animation_data":
            return self._export_animation_data(params)
        elif command == "batch_export":
            return self._batch_export(params)
        else:
            raise ValueError(f"Unknown command: {command}")
    
    def _export_scene(self, params: Dict) -> Dict:
        """Export entire scene"""
        output_path = params["output_path"].replace('\\', '/')
        format = params["format"]
        selection_only = params.get("selection_only", False)
        apply_modifiers = params.get("apply_modifiers", True)
        include_animations = params.get("include_animations", True)
        embed_textures = params.get("embed_textures", True)
        
        # Map format to export operator
        export_ops = {
            "FBX": f'''bpy.ops.export_scene.fbx(
                filepath=output_path,
                use_selection={selection_only},
                apply_modifiers={apply_modifiers},
                bake_anim={include_animations},
                embed_textures={embed_textures}
            )''',
            "GLTF": f'''bpy.ops.export_scene.gltf(
                filepath=output_path,
                use_selection={selection_only},
                export_apply={apply_modifiers},
                export_animations={include_animations}
            )''',
            "GLB": f'''bpy.ops.export_scene.gltf(
                filepath=output_path,
                export_format='GLB',
                use_selection={selection_only},
                export_apply={apply_modifiers},
                export_animations={include_animations}
            )''',
            "OBJ": f'''bpy.ops.wm.obj_export(
                filepath=output_path,
                export_selected_objects={selection_only},
                apply_modifiers={apply_modifiers}
            )''',
            "STL": f'''bpy.ops.export_mesh.stl(
                filepath=output_path,
                use_selection={selection_only},
                use_mesh_modifiers={apply_modifiers}
            )''',
            "PLY": f'''bpy.ops.export_mesh.ply(
                filepath=output_path,
                use_selection={selection_only}
            )''',
            "DAE": f'''bpy.ops.wm.collada_export(
                filepath=output_path,
                selected={selection_only},
                apply_modifiers={apply_modifiers}
            )''',
        }
        
        export_call = export_ops.get(format, export_ops["GLB"])
        
        script = f'''
import bpy
import json
import os

output_path = r"{output_path}"
os.makedirs(os.path.dirname(output_path), exist_ok=True)

{export_call}

file_size = os.path.getsize(output_path) if os.path.exists(output_path) else 0

result = {{"output_file": output_path, "file_size": file_size}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _export_object(self, params: Dict) -> Dict:
        """Export specific object"""
        object_name = params["object_name"]
        output_path = params["output_path"].replace('\\', '/')
        format = params.get("format", "GLB")
        apply_modifiers = params.get("apply_modifiers", True)
        
        script = f'''
import bpy
import json
import os

obj = bpy.data.objects.get("{object_name}")
if not obj:
    raise ValueError("Object not found: {object_name}")

output_path = r"{output_path}"
os.makedirs(os.path.dirname(output_path), exist_ok=True)

# Select only this object
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active = obj

# Export with selection only
bpy.ops.export_scene.gltf(
    filepath=output_path,
    export_format='{"GLB" if format == "GLB" else "GLTF_SEPARATE"}',
    use_selection=True,
    export_apply={apply_modifiers}
)

result = {{"output_file": output_path}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _export_blend(self, params: Dict) -> Dict:
        """Save as .blend file"""
        output_path = params["output_path"].replace('\\', '/')
        compress = params.get("compress", True)
        pack_resources = params.get("pack_resources", True)
        
        script = f'''
import bpy
import json
import os

output_path = r"{output_path}"
os.makedirs(os.path.dirname(output_path), exist_ok=True)

# Pack resources if requested
{f"bpy.ops.file.pack_all()" if pack_resources else ""}

# Save
bpy.ops.wm.save_as_mainfile(
    filepath=output_path,
    compress={compress}
)

result = {{"output_file": output_path}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _export_animation_data(self, params: Dict) -> Dict:
        """Export animation data as JSON"""
        object_name = params["object_name"]
        output_path = params["output_path"].replace('\\', '/')
        action_name = params.get("action_name")
        frame_start = params.get("frame_start")
        frame_end = params.get("frame_end")
        
        script = f'''
import bpy
import json
import os

obj = bpy.data.objects.get("{object_name}")
if not obj:
    raise ValueError("Object not found: {object_name}")

if not obj.animation_data:
    raise ValueError("Object has no animation data")

output_path = r"{output_path}"
os.makedirs(os.path.dirname(output_path), exist_ok=True)

action = None
{f'action = bpy.data.actions.get("{action_name}")' if action_name else 'action = obj.animation_data.action'}

if not action:
    raise ValueError("No action found")

frame_start = {frame_start if frame_start else 'int(action.frame_range[0])'}
frame_end = {frame_end if frame_end else 'int(action.frame_range[1])'}

animation_data = {{
    "object": obj.name,
    "action": action.name,
    "frame_range": [frame_start, frame_end],
    "fcurves": []
}}

keyframe_count = 0
for fcurve in action.fcurves:
    curve_data = {{
        "data_path": fcurve.data_path,
        "array_index": fcurve.array_index,
        "keyframes": []
    }}
    
    for kf in fcurve.keyframe_points:
        if frame_start <= kf.co[0] <= frame_end:
            curve_data["keyframes"].append({{
                "frame": kf.co[0],
                "value": kf.co[1],
                "interpolation": kf.interpolation,
                "handle_left": list(kf.handle_left),
                "handle_right": list(kf.handle_right)
            }})
            keyframe_count += 1
    
    animation_data["fcurves"].append(curve_data)

with open(output_path, 'w') as f:
    json.dump(animation_data, f, indent=2)

result = {{"output_file": output_path, "keyframe_count": keyframe_count}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _batch_export(self, params: Dict) -> Dict:
        """Batch export objects"""
        object_names = params["object_names"]
        output_dir = params["output_dir"].replace('\\', '/')
        format = params.get("format", "GLB")
        naming_template = params.get("naming_template", "{name}")
        
        script = f'''
import bpy
import json
import os

output_dir = r"{output_dir}"
os.makedirs(output_dir, exist_ok=True)

object_names = {object_names}
output_files = []

for obj_name in object_names:
    obj = bpy.data.objects.get(obj_name)
    if not obj:
        continue
    
    # Select only this object
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    
    # Generate filename
    filename = "{naming_template}".replace("{{name}}", obj_name)
    ext = "{format.lower()}" if "{format}" != "GLTF" else "gltf"
    filepath = os.path.join(output_dir, f"{{filename}}.{{ext}}")
    
    # Export
    if "{format}" in ["GLB", "GLTF"]:
        bpy.ops.export_scene.gltf(
            filepath=filepath,
            export_format='{"GLB" if format == "GLB" else "GLTF_SEPARATE"}',
            use_selection=True,
            export_apply=True
        )
    elif "{format}" == "FBX":
        bpy.ops.export_scene.fbx(
            filepath=filepath,
            use_selection=True
        )
    
    output_files.append(filepath)

result = {{"output_files": output_files, "export_count": len(output_files)}}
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


__all__ = ['ExportModule']
