"""
RecoveryModule - Error Recovery & Self-Healing
===============================================

Provides automated recovery from common failures.
"""

from typing import Dict, Any
from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


class RecoveryModule(BaseModule):
    """Error recovery and self-healing module."""
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="recovery",
            version="1.0.0",
            category=ModuleCategory.UTILITY,
            description="Automated error recovery and scene repair",
            commands={
                "auto_recover": CommandSpec(
                    name="auto_recover",
                    description="Attempt automatic recovery from detected issues",
                    inputs={
                        "issues": {"type": "array", "items": "object", "required": True},
                        "aggressive": {"type": "boolean", "default": False}
                    },
                    outputs={"recovered": "array", "failed": "array"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "reset_scene": CommandSpec(
                    name="reset_scene",
                    description="Reset scene to clean state",
                    inputs={
                        "preserve_cameras": {"type": "boolean", "default": True},
                        "preserve_lights": {"type": "boolean", "default": True}
                    },
                    outputs={"success": "boolean"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "reload_resources": CommandSpec(
                    name="reload_resources",
                    description="Reload missing textures and linked resources",
                    inputs={
                        "search_paths": {"type": "array", "items": "string", "default": []},
                        "repack": {"type": "boolean", "default": False}
                    },
                    outputs={"reloaded": "array", "still_missing": "array"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                )
            }
        )
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        params = context.parameters
        
        if command == "auto_recover":
            return self._auto_recover(params)
        elif command == "reset_scene":
            return self._reset_scene(params)
        elif command == "reload_resources":
            return self._reload_resources(params)
        else:
            raise ValueError(f"Unknown command: {command}")
    
    def _auto_recover(self, params: Dict) -> Dict:
        issues = params["issues"]
        aggressive = params.get("aggressive", False)
        
        script = f'''
import bpy
import json

issues = {issues}
recovered = []
failed = []

for issue in issues:
    issue_type = issue.get("type", "")
    
    try:
        if issue_type == "missing_data":
            # Remove objects with missing data
            obj_name = issue.get("object")
            obj = bpy.data.objects.get(obj_name)
            if obj:
                bpy.data.objects.remove(obj)
                recovered.append({{"type": issue_type, "action": "removed_object", "object": obj_name}})
        
        elif issue_type == "orphaned_material":
            mat_name = issue.get("material")
            mat = bpy.data.materials.get(mat_name)
            if mat:
                bpy.data.materials.remove(mat)
                recovered.append({{"type": issue_type, "action": "removed_material", "material": mat_name}})
        
        elif issue_type == "no_camera":
            # Create default camera
            camera_data = bpy.data.cameras.new("Camera")
            camera = bpy.data.objects.new("Camera", camera_data)
            bpy.context.scene.collection.objects.link(camera)
            bpy.context.scene.camera = camera
            camera.location = (7, -7, 5)
            camera.rotation_euler = (1.1, 0, 0.8)
            recovered.append({{"type": issue_type, "action": "created_camera"}})
        
        else:
            failed.append({{"issue": issue, "reason": "unknown_issue_type"}})
    
    except Exception as e:
        failed.append({{"issue": issue, "reason": str(e)}})

result = {{"recovered": recovered, "failed": failed}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _reset_scene(self, params: Dict) -> Dict:
        preserve_cameras = params.get("preserve_cameras", True)
        preserve_lights = params.get("preserve_lights", True)
        
        script = f'''
import bpy
import json

# Store objects to preserve
cameras = []
lights = []

{"""
for obj in bpy.data.objects:
    if obj.type == 'CAMERA':
        cameras.append(obj.name)
""" if preserve_cameras else ""}

{"""
for obj in bpy.data.objects:
    if obj.type == 'LIGHT':
        lights.append(obj.name)
""" if preserve_lights else ""}

preserve_names = set(cameras + lights)

# Delete all other objects
for obj in list(bpy.data.objects):
    if obj.name not in preserve_names:
        bpy.data.objects.remove(obj)

# Purge orphan data
bpy.ops.outliner.orphans_purge(do_recursive=True)

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _reload_resources(self, params: Dict) -> Dict:
        search_paths = params.get("search_paths", [])
        repack = params.get("repack", False)
        
        script = f'''
import bpy
import json
import os

search_paths = {search_paths}
reloaded = []
still_missing = []

for img in bpy.data.images:
    if img.source != 'FILE':
        continue
    
    if img.packed_file:
        continue
    
    current_path = bpy.path.abspath(img.filepath)
    
    if os.path.isfile(current_path):
        img.reload()
        reloaded.append({{"image": img.name, "path": current_path}})
        continue
    
    # Try search paths
    filename = os.path.basename(current_path)
    found = False
    
    for search_path in search_paths:
        test_path = os.path.join(search_path, filename)
        if os.path.isfile(test_path):
            img.filepath = test_path
            img.reload()
            reloaded.append({{"image": img.name, "path": test_path}})
            found = True
            break
    
    if not found:
        still_missing.append({{"image": img.name, "original_path": current_path}})

{"""
# Repack all images
bpy.ops.file.pack_all()
""" if repack else ""}

result = {{"reloaded": reloaded, "still_missing": still_missing}}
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


__all__ = ['RecoveryModule']
