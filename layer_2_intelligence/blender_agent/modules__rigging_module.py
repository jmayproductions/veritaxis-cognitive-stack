"""
RiggingModule - Armature and Rigging
=====================================

Basic armature creation and rigging operations.
"""

from typing import Dict, Any
from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


class RiggingModule(BaseModule):
    """Rigging and armature module."""
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="rigging",
            version="1.0.0",
            category=ModuleCategory.RIGGING,
            description="Armature creation and rigging",
            commands={
                "create_armature": CommandSpec(
                    name="create_armature",
                    description="Create an armature with bones",
                    inputs={
                        "name": {"type": "string", "required": True},
                        "bones": {"type": "array", "items": "object", "required": True,
                                 "description": "Array of bone definitions: {name, head, tail, parent?}"},
                        "location": {"type": "array", "length": 3, "default": [0, 0, 0]}
                    },
                    outputs={"armature_name": "string", "bone_count": "integer"},
                    preconditions=[],
                    failure_modes=[],
                    recovery_actions=[]
                ),
                
                "parent_mesh_to_armature": CommandSpec(
                    name="parent_mesh_to_armature",
                    description="Parent mesh to armature with automatic weights",
                    inputs={
                        "mesh_name": {"type": "string", "required": True},
                        "armature_name": {"type": "string", "required": True},
                        "mode": {"type": "string", "default": "AUTOMATIC",
                                "enum": ["AUTOMATIC", "ENVELOPE", "EMPTY_GROUPS"]}
                    },
                    outputs={"success": "boolean"},
                    preconditions=["Mesh must exist", "Armature must exist"],
                    failure_modes=["Object not found"],
                    recovery_actions=[]
                ),
                
                "pose_bone": CommandSpec(
                    name="pose_bone",
                    description="Set bone pose",
                    inputs={
                        "armature_name": {"type": "string", "required": True},
                        "bone_name": {"type": "string", "required": True},
                        "location": {"type": "array", "length": 3, "required": False},
                        "rotation": {"type": "array", "length": 3, "required": False},
                        "scale": {"type": "array", "length": 3, "required": False}
                    },
                    outputs={"success": "boolean"},
                    preconditions=["Armature must exist", "Bone must exist"],
                    failure_modes=["Armature not found", "Bone not found"],
                    recovery_actions=[]
                )
            }
        )
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        params = context.parameters
        
        if command == "create_armature":
            return self._create_armature(params)
        elif command == "parent_mesh_to_armature":
            return self._parent_mesh_to_armature(params)
        elif command == "pose_bone":
            return self._pose_bone(params)
        else:
            raise ValueError(f"Unknown command: {command}")
    
    def _create_armature(self, params: Dict) -> Dict:
        name = params["name"]
        bones = params["bones"]
        location = params.get("location", [0, 0, 0])
        
        script = f'''
import bpy
import json
from mathutils import Vector

# Create armature
armature = bpy.data.armatures.new("{name}")
armature_obj = bpy.data.objects.new("{name}", armature)
bpy.context.scene.collection.objects.link(armature_obj)
armature_obj.location = {location}

# Enter edit mode
bpy.context.view_layer.objects.active = armature_obj
bpy.ops.object.mode_set(mode='EDIT')

bones_def = {bones}
bone_map = {{}}

for bone_def in bones_def:
    bone = armature.edit_bones.new(bone_def["name"])
    bone.head = Vector(bone_def["head"])
    bone.tail = Vector(bone_def["tail"])
    bone_map[bone_def["name"]] = bone
    
    if "parent" in bone_def and bone_def["parent"] in bone_map:
        bone.parent = bone_map[bone_def["parent"]]

bpy.ops.object.mode_set(mode='OBJECT')

result = {{"armature_name": armature_obj.name, "bone_count": len(bones_def)}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _parent_mesh_to_armature(self, params: Dict) -> Dict:
        mesh_name = params["mesh_name"]
        armature_name = params["armature_name"]
        mode = params.get("mode", "AUTOMATIC")
        
        script = f'''
import bpy
import json

mesh = bpy.data.objects.get("{mesh_name}")
armature = bpy.data.objects.get("{armature_name}")

if not mesh:
    raise ValueError("Mesh not found: {mesh_name}")
if not armature:
    raise ValueError("Armature not found: {armature_name}")

# Select mesh, set armature active
bpy.ops.object.select_all(action='DESELECT')
mesh.select_set(True)
armature.select_set(True)
bpy.context.view_layer.objects.active = armature

# Parent with automatic weights
mode_map = {{
    "AUTOMATIC": "ARMATURE_AUTO",
    "ENVELOPE": "ARMATURE_ENVELOPE",
    "EMPTY_GROUPS": "ARMATURE_NAME"
}}

bpy.ops.object.parent_set(type=mode_map["{mode}"])

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _pose_bone(self, params: Dict) -> Dict:
        armature_name = params["armature_name"]
        bone_name = params["bone_name"]
        location = params.get("location")
        rotation = params.get("rotation")
        scale = params.get("scale")
        
        script = f'''
import bpy
import json
from math import radians

armature = bpy.data.objects.get("{armature_name}")
if not armature:
    raise ValueError("Armature not found: {armature_name}")

bpy.context.view_layer.objects.active = armature
bpy.ops.object.mode_set(mode='POSE')

bone = armature.pose.bones.get("{bone_name}")
if not bone:
    raise ValueError("Bone not found: {bone_name}")

{f"bone.location = {location}" if location else ""}
{f"bone.rotation_euler = tuple(radians(r) for r in {rotation})" if rotation else ""}
{f"bone.scale = {scale}" if scale else ""}

bpy.ops.object.mode_set(mode='OBJECT')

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


__all__ = ['RiggingModule']
