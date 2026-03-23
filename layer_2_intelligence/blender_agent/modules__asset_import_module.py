"""
AssetImportModule - Asset Import Management
============================================

Import external assets (FBX, glTF, OBJ, images).
"""

from typing import Dict, Any
from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


class AssetImportModule(BaseModule):
    """Asset import module."""
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="asset_import",
            version="1.0.0",
            category=ModuleCategory.UTILITY,
            description="Import external assets",
            commands={
                "import_model": CommandSpec(
                    name="import_model",
                    description="Import 3D model file",
                    inputs={
                        "file_path": {"type": "string", "required": True},
                        "format": {"type": "string", "required": False,
                                  "enum": ["FBX", "GLTF", "OBJ", "STL", "PLY", "DAE"],
                                  "description": "Auto-detected from extension if not provided"},
                        "scale": {"type": "number", "default": 1.0}
                    },
                    outputs={"imported_objects": "array"},
                    preconditions=["File must exist"],
                    failure_modes=["File not found", "Unsupported format"],
                    recovery_actions=[]
                ),
                
                "import_image": CommandSpec(
                    name="import_image",
                    description="Import image as reference or texture",
                    inputs={
                        "file_path": {"type": "string", "required": True},
                        "as_reference": {"type": "boolean", "default": False}
                    },
                    outputs={"image_name": "string"},
                    preconditions=["File must exist"],
                    failure_modes=["File not found"],
                    recovery_actions=[]
                )
            }
        )
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        params = context.parameters
        
        if command == "import_model":
            return self._import_model(params)
        elif command == "import_image":
            return self._import_image(params)
        else:
            raise ValueError(f"Unknown command: {command}")
    
    def _import_model(self, params: Dict) -> Dict:
        file_path = params["file_path"].replace('\\', '/')
        format = params.get("format", "").upper()
        scale = params.get("scale", 1.0)
        
        script = f'''
import bpy
import json
import os

file_path = r"{file_path}"
if not os.path.isfile(file_path):
    raise ValueError(f"File not found: {{file_path}}")

# Detect format from extension
ext = os.path.splitext(file_path)[1].lower()
format_map = {{
    ".fbx": "FBX",
    ".gltf": "GLTF",
    ".glb": "GLTF",
    ".obj": "OBJ",
    ".stl": "STL",
    ".ply": "PLY",
    ".dae": "DAE"
}}

format = "{format}" if "{format}" else format_map.get(ext, "OBJ")

# Track objects before import
before = set(bpy.data.objects.keys())

# Import based on format
if format == "FBX":
    bpy.ops.import_scene.fbx(filepath=file_path, global_scale={scale})
elif format == "GLTF":
    bpy.ops.import_scene.gltf(filepath=file_path)
elif format == "OBJ":
    bpy.ops.wm.obj_import(filepath=file_path, global_scale={scale})
elif format == "STL":
    bpy.ops.import_mesh.stl(filepath=file_path, global_scale={scale})
elif format == "PLY":
    bpy.ops.import_mesh.ply(filepath=file_path)
elif format == "DAE":
    bpy.ops.wm.collada_import(filepath=file_path)

# Find imported objects
after = set(bpy.data.objects.keys())
imported = list(after - before)

result = {{"imported_objects": imported}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _import_image(self, params: Dict) -> Dict:
        file_path = params["file_path"].replace('\\', '/')
        as_reference = params.get("as_reference", False)
        
        script = f'''
import bpy
import json
import os

file_path = r"{file_path}"
if not os.path.isfile(file_path):
    raise ValueError(f"File not found: {{file_path}}")

{"""
# Import as reference image
bpy.ops.object.load_reference_image(filepath=file_path)
image_name = os.path.basename(file_path)
""" if as_reference else """
# Import as texture
img = bpy.data.images.load(file_path)
image_name = img.name
"""}

result = {{"image_name": image_name}}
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


__all__ = ['AssetImportModule']
