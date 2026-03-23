"""
AnimationModule - Animation and Keyframe Management
=====================================================

Provides animation creation, keyframe management, and action handling.

Commands:
- set_keyframe: Set keyframe for object property
- create_action: Create new animation action
- bake_animation: Bake animation to keyframes
- set_frame_range: Set scene frame range
- create_animation_loop: Create looping animation
"""

from typing import Dict, Any, List
from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


class AnimationModule(BaseModule):
    """
    Animation and keyframe management module.
    
    Handles animation actions, keyframes, NLA tracks,
    and animation baking for export.
    """
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="animation",
            version="1.0.0",
            category=ModuleCategory.ANIMATION,
            description="Animation creation, keyframes, and action management",
            commands={
                "set_keyframe": CommandSpec(
                    name="set_keyframe",
                    description="Set a keyframe for an object property",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "frame": {"type": "integer", "required": True},
                        "data_path": {"type": "string", "required": True, 
                                     "description": "Property path (location, rotation_euler, scale, etc.)"},
                        "value": {"type": "any", "required": True},
                        "index": {"type": "integer", "required": False, "description": "Array index (-1 for all)"},
                        "interpolation": {"type": "string", "enum": ["CONSTANT", "LINEAR", "BEZIER"], "default": "BEZIER"}
                    },
                    outputs={"success": "boolean", "keyframe_count": "integer"},
                    preconditions=["Object must exist"],
                    failure_modes=["Invalid data path", "Object not found"],
                    recovery_actions=["List valid data paths"]
                ),
                
                "create_action": CommandSpec(
                    name="create_action",
                    description="Create a new animation action",
                    inputs={
                        "name": {"type": "string", "required": True},
                        "frame_start": {"type": "integer", "default": 1},
                        "frame_end": {"type": "integer", "default": 250},
                        "loop": {"type": "boolean", "default": False}
                    },
                    outputs={"action_name": "string"},
                    preconditions=[],
                    failure_modes=["Name already exists"],
                    recovery_actions=["Auto-rename"]
                ),
                
                "assign_action": CommandSpec(
                    name="assign_action",
                    description="Assign an action to an object",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "action_name": {"type": "string", "required": True}
                    },
                    outputs={"success": "boolean"},
                    preconditions=["Object must exist", "Action must exist"],
                    failure_modes=["Object not found", "Action not found"],
                    recovery_actions=["Create empty action"]
                ),
                
                "bake_animation": CommandSpec(
                    name="bake_animation",
                    description="Bake animation to keyframes (for constraints, physics, etc.)",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "frame_start": {"type": "integer", "required": True},
                        "frame_end": {"type": "integer", "required": True},
                        "step": {"type": "integer", "default": 1},
                        "only_selected": {"type": "boolean", "default": False},
                        "visual_keying": {"type": "boolean", "default": True},
                        "clear_constraints": {"type": "boolean", "default": False}
                    },
                    outputs={"keyframe_count": "integer"},
                    preconditions=["Object must exist"],
                    failure_modes=["Object not found", "No animation data"],
                    recovery_actions=[]
                ),
                
                "set_frame_range": CommandSpec(
                    name="set_frame_range",
                    description="Set scene frame range",
                    inputs={
                        "frame_start": {"type": "integer", "required": True},
                        "frame_end": {"type": "integer", "required": True},
                        "frame_current": {"type": "integer", "required": False}
                    },
                    outputs={"success": "boolean"},
                    preconditions=[],
                    failure_modes=["Invalid range"],
                    recovery_actions=["Swap start/end if inverted"]
                ),
                
                "create_animation_loop": CommandSpec(
                    name="create_animation_loop",
                    description="Create a looping animation with frame-perfect continuity",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "action_name": {"type": "string", "required": True},
                        "frame_count": {"type": "integer", "required": True},
                        "animation_type": {"type": "string", "required": True,
                                          "enum": ["ROTATION", "BOUNCE", "FLOAT", "PULSE", "CUSTOM"]},
                        "amplitude": {"type": "float", "default": 1.0},
                        "axis": {"type": "string", "enum": ["X", "Y", "Z"], "default": "Z"}
                    },
                    outputs={"action_name": "string", "frame_count": "integer"},
                    preconditions=["Object must exist"],
                    failure_modes=["Object not found"],
                    recovery_actions=[]
                ),
                
                "query_animation": CommandSpec(
                    name="query_animation",
                    description="Get animation information for an object",
                    inputs={
                        "object_name": {"type": "string", "required": True}
                    },
                    outputs={"animation_data": "object"},
                    preconditions=["Object must exist"],
                    failure_modes=["Object not found"],
                    recovery_actions=[]
                )
            }
        )
    
    def execute(self, command: str, context) -> Dict[str, Any]:
        """Execute an animation command"""
        params = context.parameters
        
        if command == "set_keyframe":
            return self._set_keyframe(params)
        elif command == "create_action":
            return self._create_action(params)
        elif command == "assign_action":
            return self._assign_action(params)
        elif command == "bake_animation":
            return self._bake_animation(params)
        elif command == "set_frame_range":
            return self._set_frame_range(params)
        elif command == "create_animation_loop":
            return self._create_animation_loop(params)
        elif command == "query_animation":
            return self._query_animation(params)
        else:
            raise ValueError(f"Unknown command: {command}")
    
    def _set_keyframe(self, params: Dict) -> Dict:
        """Set a keyframe"""
        obj_name = params["object_name"]
        frame = params["frame"]
        data_path = params["data_path"]
        value = params["value"]
        index = params.get("index", -1)
        interpolation = params.get("interpolation", "BEZIER")
        
        script = f'''
import bpy
import json

obj = bpy.data.objects.get("{obj_name}")
if not obj:
    raise ValueError("Object not found: {obj_name}")

# Set frame
bpy.context.scene.frame_set({frame})

# Set value
value = {value}
data_path = "{data_path}"
index = {index}

# Handle different data paths
if data_path == "location":
    if index == -1:
        obj.location = value
    else:
        obj.location[index] = value
elif data_path == "rotation_euler":
    if index == -1:
        obj.rotation_euler = value
    else:
        obj.rotation_euler[index] = value
elif data_path == "scale":
    if index == -1:
        obj.scale = value
    else:
        obj.scale[index] = value
else:
    # Generic path
    exec(f"obj.{{data_path}} = {{value}}")

# Insert keyframe
if index == -1:
    obj.keyframe_insert(data_path=data_path)
else:
    obj.keyframe_insert(data_path=data_path, index=index)

# Set interpolation
if obj.animation_data and obj.animation_data.action:
    for fcurve in obj.animation_data.action.fcurves:
        if fcurve.data_path == data_path:
            for kf in fcurve.keyframe_points:
                if kf.co[0] == {frame}:
                    kf.interpolation = "{interpolation}"

result = {{"success": True, "keyframe_count": 1}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _create_action(self, params: Dict) -> Dict:
        """Create a new action"""
        name = params["name"]
        frame_start = params.get("frame_start", 1)
        frame_end = params.get("frame_end", 250)
        loop = params.get("loop", False)
        
        script = f'''
import bpy
import json

# Create action
action = bpy.data.actions.new(name="{name}")
action.frame_start = {frame_start}
action.frame_end = {frame_end}
action.use_frame_range = True

# Set loop flag via custom property
action["loop"] = {loop}

result = {{"action_name": action.name}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _assign_action(self, params: Dict) -> Dict:
        """Assign action to object"""
        obj_name = params["object_name"]
        action_name = params["action_name"]
        
        script = f'''
import bpy
import json

obj = bpy.data.objects.get("{obj_name}")
if not obj:
    raise ValueError("Object not found: {obj_name}")

action = bpy.data.actions.get("{action_name}")
if not action:
    raise ValueError("Action not found: {action_name}")

# Ensure animation data exists
if not obj.animation_data:
    obj.animation_data_create()

obj.animation_data.action = action

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _bake_animation(self, params: Dict) -> Dict:
        """Bake animation to keyframes"""
        obj_name = params["object_name"]
        frame_start = params["frame_start"]
        frame_end = params["frame_end"]
        step = params.get("step", 1)
        visual_keying = params.get("visual_keying", True)
        clear_constraints = params.get("clear_constraints", False)
        
        script = f'''
import bpy
import json

obj = bpy.data.objects.get("{obj_name}")
if not obj:
    raise ValueError("Object not found: {obj_name}")

# Select object
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active = obj

# Bake animation
bpy.ops.nla.bake(
    frame_start={frame_start},
    frame_end={frame_end},
    step={step},
    only_selected=True,
    visual_keying={visual_keying},
    clear_constraints={clear_constraints},
    bake_types={{'OBJECT'}}
)

# Count keyframes
keyframe_count = 0
if obj.animation_data and obj.animation_data.action:
    for fcurve in obj.animation_data.action.fcurves:
        keyframe_count += len(fcurve.keyframe_points)

result = {{"keyframe_count": keyframe_count}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _set_frame_range(self, params: Dict) -> Dict:
        """Set scene frame range"""
        frame_start = params["frame_start"]
        frame_end = params["frame_end"]
        frame_current = params.get("frame_current")
        
        script = f'''
import bpy
import json

scene = bpy.context.scene
scene.frame_start = {frame_start}
scene.frame_end = {frame_end}
{f"scene.frame_set({frame_current})" if frame_current else ""}

result = {{"success": True}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _create_animation_loop(self, params: Dict) -> Dict:
        """Create a looping animation"""
        obj_name = params["object_name"]
        action_name = params["action_name"]
        frame_count = params["frame_count"]
        anim_type = params["animation_type"]
        amplitude = params.get("amplitude", 1.0)
        axis = params.get("axis", "Z")
        
        axis_index = {"X": 0, "Y": 1, "Z": 2}[axis]
        
        # Generate keyframe script based on animation type
        if anim_type == "ROTATION":
            anim_script = f'''
# Full rotation loop
import math
for i in range({frame_count} + 1):
    t = i / {frame_count}
    angle = t * 2 * math.pi * {amplitude}
    bpy.context.scene.frame_set(i + 1)
    obj.rotation_euler[{axis_index}] = angle
    obj.keyframe_insert(data_path="rotation_euler", index={axis_index})
'''
        elif anim_type == "BOUNCE":
            anim_script = f'''
# Bounce loop
import math
for i in range({frame_count} + 1):
    t = i / {frame_count}
    # Sine wave for smooth bounce
    offset = math.sin(t * 2 * math.pi) * {amplitude}
    bpy.context.scene.frame_set(i + 1)
    obj.location[{axis_index}] = base_loc[{axis_index}] + offset
    obj.keyframe_insert(data_path="location", index={axis_index})
'''
        elif anim_type == "FLOAT":
            anim_script = f'''
# Floating motion
import math
for i in range({frame_count} + 1):
    t = i / {frame_count}
    offset = math.sin(t * 2 * math.pi) * {amplitude} * 0.5
    bpy.context.scene.frame_set(i + 1)
    obj.location[{axis_index}] = base_loc[{axis_index}] + offset
    obj.keyframe_insert(data_path="location", index={axis_index})
'''
        elif anim_type == "PULSE":
            anim_script = f'''
# Pulse/scale animation
import math
for i in range({frame_count} + 1):
    t = i / {frame_count}
    scale = 1.0 + math.sin(t * 2 * math.pi) * {amplitude} * 0.2
    bpy.context.scene.frame_set(i + 1)
    obj.scale = (scale, scale, scale)
    obj.keyframe_insert(data_path="scale")
'''
        else:
            anim_script = "# Custom animation - implement via separate keyframe calls"
        
        script = f'''
import bpy
import json

obj = bpy.data.objects.get("{obj_name}")
if not obj:
    raise ValueError("Object not found: {obj_name}")

# Store base location
base_loc = obj.location.copy()

# Create action
action = bpy.data.actions.new(name="{action_name}")

# Assign to object
if not obj.animation_data:
    obj.animation_data_create()
obj.animation_data.action = action

# Generate keyframes
{anim_script}

# Set FCurve interpolation for smooth loops
for fcurve in action.fcurves:
    # Make loop seamless
    fcurve.modifiers.new(type='CYCLES')
    for kf in fcurve.keyframe_points:
        kf.interpolation = 'BEZIER'

# Set action frame range
action.frame_start = 1
action.frame_end = {frame_count}
action.use_frame_range = True

result = {{"action_name": action.name, "frame_count": {frame_count}}}
print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return self._parse_result(output)
    
    def _query_animation(self, params: Dict) -> Dict:
        """Query animation data"""
        obj_name = params["object_name"]
        
        script = f'''
import bpy
import json

obj = bpy.data.objects.get("{obj_name}")
if not obj:
    raise ValueError("Object not found: {obj_name}")

result = {{
    "has_animation_data": obj.animation_data is not None,
    "action": None,
    "fcurves": [],
    "nla_tracks": []
}}

if obj.animation_data:
    if obj.animation_data.action:
        action = obj.animation_data.action
        result["action"] = {{
            "name": action.name,
            "frame_start": action.frame_start,
            "frame_end": action.frame_end,
            "fcurve_count": len(action.fcurves)
        }}
        
        for fc in action.fcurves:
            result["fcurves"].append({{
                "data_path": fc.data_path,
                "array_index": fc.array_index,
                "keyframe_count": len(fc.keyframe_points),
                "is_valid": fc.is_valid
            }})
    
    for track in obj.animation_data.nla_tracks:
        result["nla_tracks"].append({{
            "name": track.name,
            "strip_count": len(track.strips),
            "mute": track.mute
        }})

print("__RESULT__" + json.dumps(result))
'''
        
        output = self.agent._run_blender_script(script)
        return {"animation_data": self._parse_result(output)}
    
    def _parse_result(self, output: str) -> Dict:
        """Parse __RESULT__ from output"""
        import json
        for line in output.split('\n'):
            if line.startswith('__RESULT__'):
                return json.loads(line[10:])
        return {"raw_output": output}


__all__ = ['AnimationModule']
