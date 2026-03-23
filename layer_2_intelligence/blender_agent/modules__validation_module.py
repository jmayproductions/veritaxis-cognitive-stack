"""
ValidationModule - Scene Validation
=====================================

Provides validation commands for scenes, renders, and animations.
"""

from typing import Dict, Any
from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


class ValidationModule(BaseModule):
    """Scene and render validation module."""
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="validation",
            version="1.0.0",
            category=ModuleCategory.VALIDATION,
            description="Scene, render, and animation validation",
            commands={
                "validate_scene": CommandSpec(
                    name="validate_scene",
                    description="Validate scene for common issues",
                    inputs={
                        "checks": {"type": "array", "items": "string", 
                                  "default": ["all"],
                                  "enum": ["all", "objects", "materials", "textures", "animations", "cameras"]}
                    },
                    outputs={"validation_results": "object", "issues": "array", "warnings": "array"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "validate_render": CommandSpec(
                    name="validate_render",
                    description="Validate render output image",
                    inputs={
                        "image_path": {"type": "string", "required": True},
                        "expected_resolution": {"type": "array", "length": 2, "required": False},
                        "check_transparency": {"type": "boolean", "default": False},
                        "check_not_empty": {"type": "boolean", "default": True}
                    },
                    outputs={"valid": "boolean", "issues": "array"},
                    preconditions=["Image must exist"],
                    failure_modes=["Image not found"],
                    recovery_actions=[]
                ),
                
                "validate_animation": CommandSpec(
                    name="validate_animation",
                    description="Validate animation for consistency issues",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "frame_start": {"type": "integer", "required": True},
                        "frame_end": {"type": "integer", "required": True},
                        "check_continuity": {"type": "boolean", "default": True}
                    },
                    outputs={"valid": "boolean", "issues": "array"},
                    preconditions=["Object must exist"],
                    failure_modes=["Object not found"],
                    recovery_actions=[]
                )
            }
        )
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        params = context.parameters
        
        if command == "validate_scene":
            return self._validate_scene(params)
        elif command == "validate_render":
            return self._validate_render(params)
        elif command == "validate_animation":
            return self._validate_animation(params)
        else:
            raise ValueError(f"Unknown command: {command}")
    
    def _validate_scene(self, params: Dict) -> Dict:
        checks = params.get("checks", ["all"])
        
        script = '''
import bpy
import json
import os

issues = []
warnings = []

# Check for objects without mesh data
for obj in bpy.data.objects:
    if obj.type == 'MESH' and obj.data is None:
        issues.append({
            "type": "missing_data",
            "object": obj.name,
            "message": f"Object '{obj.name}' has no mesh data"
        })

# Check for missing textures
for img in bpy.data.images:
    if img.source == 'FILE' and not img.packed_file:
        if not os.path.isfile(bpy.path.abspath(img.filepath)):
            issues.append({
                "type": "missing_texture",
                "image": img.name,
                "path": img.filepath
            })

# Check for orphaned materials
for mat in bpy.data.materials:
    if mat.users == 0:
        warnings.append({
            "type": "orphaned_material",
            "material": mat.name
        })

# Check for active camera
if bpy.context.scene.camera is None:
    warnings.append({
        "type": "no_camera",
        "message": "No active camera in scene"
    })

result = {
    "validation_results": {
        "object_count": len(bpy.data.objects),
        "material_count": len(bpy.data.materials),
        "issue_count": len(issues),
        "warning_count": len(warnings)
    },
    "issues": issues,
    "warnings": warnings
}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _validate_render(self, params: Dict) -> Dict:
        image_path = params["image_path"].replace('\\', '/')
        expected_res = params.get("expected_resolution")
        check_transparency = params.get("check_transparency", False)
        check_not_empty = params.get("check_not_empty", True)
        
        script = f'''
import bpy
import json
import os

image_path = r"{image_path}"
issues = []

if not os.path.isfile(image_path):
    issues.append({{"type": "file_not_found", "path": image_path}})
else:
    # Load image to check
    img = bpy.data.images.load(image_path)
    
    width, height = img.size
    
    {f"""
    expected = {expected_res}
    if [width, height] != expected:
        issues.append({{
            "type": "resolution_mismatch",
            "expected": expected,
            "actual": [width, height]
        }})
    """ if expected_res else ""}
    
    {"""
    # Check for transparency
    if img.channels < 4:
        issues.append({
            "type": "no_alpha_channel",
            "channels": img.channels
        })
    """ if check_transparency else ""}
    
    # Cleanup
    bpy.data.images.remove(img)

result = {{
    "valid": len(issues) == 0,
    "issues": issues
}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _validate_animation(self, params: Dict) -> Dict:
        object_name = params["object_name"]
        frame_start = params["frame_start"]
        frame_end = params["frame_end"]
        
        script = f'''
import bpy
import json

obj = bpy.data.objects.get("{object_name}")
if not obj:
    raise ValueError("Object not found: {object_name}")

issues = []

if not obj.animation_data or not obj.animation_data.action:
    issues.append({{"type": "no_animation", "object": "{object_name}"}})
else:
    action = obj.animation_data.action
    
    # Check frame range
    action_start, action_end = action.frame_range
    if action_start > {frame_start} or action_end < {frame_end}:
        issues.append({{
            "type": "frame_range_mismatch",
            "action_range": [action_start, action_end],
            "requested_range": [{frame_start}, {frame_end}]
        }})
    
    # Check for discontinuities
    for fcurve in action.fcurves:
        keyframes = [kf.co[0] for kf in fcurve.keyframe_points]
        for i in range(len(keyframes) - 1):
            gap = keyframes[i+1] - keyframes[i]
            if gap > 50:  # Large gap
                issues.append({{
                    "type": "keyframe_gap",
                    "data_path": fcurve.data_path,
                    "frames": [keyframes[i], keyframes[i+1]]
                }})

result = {{
    "valid": len(issues) == 0,
    "issues": issues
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


__all__ = ['ValidationModule']
