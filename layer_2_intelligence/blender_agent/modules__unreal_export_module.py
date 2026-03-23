# -*- coding: utf-8 -*-
"""
═══════════════════════════════════════════════════════════════════════════════
 UNREAL ENGINE EXPORT MODULE - Game-Ready Asset Pipeline
 Sourced from Blender-For-UnrealEngine-Addons (Xavier Loux/BleuRaven)
═══════════════════════════════════════════════════════════════════════════════
 Production-grade export system for Unreal Engine 4/5 compatible assets.
 Handles FBX export with proper bone alignment, scale, and UE conventions.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Set
from enum import Enum
import json

from ..core.protocol import BaseModule, CommandSpec, ParamSpec
from ..core.hardening import SecurePathValidator, BoundedParameterValidator, SafeScriptGenerator


class UnrealAssetType(Enum):
    """Unreal Engine asset types."""
    STATIC_MESH = "static_mesh"
    SKELETAL_MESH = "skeletal_mesh"
    ANIMATION = "animation"
    ALEMBIC = "alembic"
    CAMERA = "camera"
    GROOM = "groom"


class UnrealExportPreset(Enum):
    """Pre-configured export presets for Unreal Engine."""
    UE5_STANDARD = "ue5_standard"
    UE5_NANITE = "ue5_nanite"
    UE5_LUMEN = "ue5_lumen"
    UE4_STANDARD = "ue4_standard"
    UE_MANNEQUIN = "ue_mannequin"
    UE_METAHUMAN = "ue_metahuman"
    UE_VEHICLE = "ue_vehicle"
    UE_WEAPON = "ue_weapon"


class CollisionType(Enum):
    """Collision mesh types for Unreal."""
    NONE = "none"
    CONVEX = "convex"
    BOX = "box"
    SPHERE = "sphere"
    CAPSULE = "capsule"
    UCX = "ucx"  # Unreal Convex
    UBX = "ubx"  # Unreal Box
    USP = "usp"  # Unreal Sphere
    UCP = "ucp"  # Unreal Capsule


class SocketType(Enum):
    """Socket types for Unreal."""
    WEAPON = "weapon"
    ATTACHMENT = "attachment"
    VFX = "vfx"
    PICKUP = "pickup"
    CUSTOM = "custom"


@dataclass
class UnrealExportSettings:
    """Comprehensive export settings for Unreal Engine."""
    # Scale and transform
    global_scale: float = 1.0
    apply_unit_scale: bool = True
    apply_scale_options: str = "FBX_SCALE_NONE"
    use_space_transform: bool = True
    bake_space_transform: bool = False
    axis_forward: str = "-Z"
    axis_up: str = "Y"
    
    # Mesh options
    use_mesh_modifiers: bool = True
    mesh_smooth_type: str = "FACE"  # OFF, FACE, EDGE
    use_subsurf: bool = False
    use_mesh_edges: bool = False
    use_tspace: bool = True
    use_triangles: bool = False
    
    # Armature/Animation
    add_leaf_bones: bool = False
    primary_bone_axis: str = "Y"
    secondary_bone_axis: str = "X"
    use_armature_deform_only: bool = False
    bake_anim: bool = True
    bake_anim_use_all_bones: bool = True
    bake_anim_step: float = 1.0
    bake_anim_simplify_factor: float = 1.0
    
    # UE-specific
    use_ue_mannequin_bone_alignment: bool = False
    mirror_symmetry_right_side_bones: bool = False
    disable_free_scale_animation: bool = False
    

class UnrealExportModule(BaseModule):
    """
    Unreal Engine export module based on Blender-For-UnrealEngine-Addons.
    
    Provides comprehensive FBX/glTF export with Unreal Engine conventions:
    - Proper bone alignment for UE Mannequin/MetaHuman
    - Scale and axis correction
    - Collision mesh generation (UCX, UBX, USP, UCP prefixes)
    - Socket creation with proper naming
    - LOD mesh organization
    - Material slot naming conventions
    - Animation export with proper settings
    
    Commands:
        export_for_unreal - Export with full UE settings
        setup_collision - Generate collision meshes
        create_socket - Add socket empties
        setup_lods - Configure LOD meshes
        export_animation - Export animation only
        validate_for_unreal - Validate UE compatibility
        batch_export_unreal - Batch export multiple assets
        generate_import_script - Create UE Python import script
    """
    
    MODULE_ID = "unreal_export"
    MODULE_VERSION = "2.0.0"
    MODULE_CATEGORY = "EXPORT"
    
    # Preset configurations (from Blender-For-UnrealEngine)
    PRESETS = {
        "ue5_standard": UnrealExportSettings(
            global_scale=1.0,
            use_tspace=True,
            add_leaf_bones=False,
            mesh_smooth_type="FACE",
        ),
        "ue5_nanite": UnrealExportSettings(
            global_scale=1.0,
            use_tspace=True,
            use_triangles=True,  # Nanite prefers triangles
            mesh_smooth_type="OFF",
        ),
        "ue_mannequin": UnrealExportSettings(
            global_scale=1.0,
            use_ue_mannequin_bone_alignment=True,
            primary_bone_axis="Y",
            secondary_bone_axis="X",
            add_leaf_bones=False,
        ),
        "ue_metahuman": UnrealExportSettings(
            global_scale=1.0,
            use_ue_mannequin_bone_alignment=True,
            use_tspace=True,
            mesh_smooth_type="FACE",
        ),
    }
    
    def __init__(self):
        super().__init__()
        # Initialize hardening validators
        self.path_validator = SecurePathValidator(
            allowed_roots=[
                r"C:\Users",
                r"C:\Projects",
                r"C:\Temp",
                r"/home",
                r"/tmp",
                r"/projects",
            ]
        )
        self.param_validator = BoundedParameterValidator()
        self.script_generator = SafeScriptGenerator()
        self._register_commands()
    
    def _register_commands(self):
        """Register all Unreal export commands."""
        
        # Export for Unreal
        self.register_command(CommandSpec(
            name="export_for_unreal",
            description="Export mesh/skeletal mesh with full Unreal Engine settings",
            category="EXPORT",
            params=[
                ParamSpec("object_names", "array", "Object names to export", required=True),
                ParamSpec("output_path", "string", "Output file path (.fbx)", required=True),
                ParamSpec("preset", "string", "Export preset: ue5_standard, ue5_nanite, ue_mannequin, ue_metahuman",
                         required=False, default="ue5_standard"),
                ParamSpec("asset_type", "string", "Asset type: static_mesh, skeletal_mesh",
                         required=False, default="static_mesh"),
                ParamSpec("include_armature", "boolean", "Include armature in export",
                         required=False, default=True),
                ParamSpec("include_animations", "boolean", "Include animations",
                         required=False, default=True),
                ParamSpec("global_scale", "number", "Global scale multiplier",
                         required=False, default=1.0),
                ParamSpec("apply_modifiers", "boolean", "Apply modifiers before export",
                         required=False, default=True),
            ],
            handler=self._handle_export_for_unreal
        ))
        
        # Setup Collision
        self.register_command(CommandSpec(
            name="setup_collision",
            description="Generate Unreal-compatible collision meshes (UCX_, UBX_, USP_, UCP_)",
            category="EXPORT",
            params=[
                ParamSpec("object_name", "string", "Base mesh object name", required=True),
                ParamSpec("collision_type", "string", "Collision type: convex, box, sphere, capsule",
                         required=False, default="convex"),
                ParamSpec("convex_count", "integer", "Number of convex hulls for complex shapes",
                         required=False, default=1),
                ParamSpec("auto_generate", "boolean", "Auto-generate collision from mesh",
                         required=False, default=True),
            ],
            handler=self._handle_setup_collision
        ))
        
        # Create Socket
        self.register_command(CommandSpec(
            name="create_socket",
            description="Create socket empty with Unreal naming convention (SOCKET_)",
            category="EXPORT",
            params=[
                ParamSpec("parent_object", "string", "Parent mesh/bone name", required=True),
                ParamSpec("socket_name", "string", "Socket name (SOCKET_ prefix added)", required=True),
                ParamSpec("location", "array", "Socket location [x, y, z]",
                         required=False, default=[0, 0, 0]),
                ParamSpec("rotation", "array", "Socket rotation [x, y, z] degrees",
                         required=False, default=[0, 0, 0]),
                ParamSpec("socket_type", "string", "Socket type hint: weapon, attachment, vfx",
                         required=False, default="custom"),
            ],
            handler=self._handle_create_socket
        ))
        
        # Setup LODs
        self.register_command(CommandSpec(
            name="setup_lods",
            description="Configure LOD mesh hierarchy for Unreal",
            category="EXPORT",
            params=[
                ParamSpec("base_object", "string", "LOD0 base mesh name", required=True),
                ParamSpec("lod_objects", "array", "List of LOD mesh names in order",
                         required=False, default=[]),
                ParamSpec("auto_generate", "boolean", "Auto-generate LODs via decimation",
                         required=False, default=False),
                ParamSpec("lod_ratios", "array", "Decimation ratios for auto LODs",
                         required=False, default=[0.5, 0.25, 0.125]),
            ],
            handler=self._handle_setup_lods
        ))
        
        # Export Animation
        self.register_command(CommandSpec(
            name="export_animation",
            description="Export animation-only FBX for Unreal",
            category="EXPORT",
            params=[
                ParamSpec("armature_name", "string", "Armature object name", required=True),
                ParamSpec("output_path", "string", "Output file path (.fbx)", required=True),
                ParamSpec("action_name", "string", "Action to export (None = all)",
                         required=False, default=None),
                ParamSpec("frame_start", "integer", "Start frame", required=False, default=None),
                ParamSpec("frame_end", "integer", "End frame", required=False, default=None),
                ParamSpec("bake_step", "number", "Bake sample step", required=False, default=1.0),
                ParamSpec("simplify_factor", "number", "Keyframe simplification",
                         required=False, default=0.0),
            ],
            handler=self._handle_export_animation
        ))
        
        # Validate for Unreal
        self.register_command(CommandSpec(
            name="validate_for_unreal",
            description="Validate object for Unreal Engine compatibility",
            category="EXPORT",
            params=[
                ParamSpec("object_name", "string", "Object to validate", required=True),
                ParamSpec("asset_type", "string", "Expected asset type",
                         required=False, default="static_mesh"),
                ParamSpec("check_materials", "boolean", "Validate material setup",
                         required=False, default=True),
                ParamSpec("check_uvs", "boolean", "Validate UV channels",
                         required=False, default=True),
                ParamSpec("check_scale", "boolean", "Validate scale",
                         required=False, default=True),
            ],
            handler=self._handle_validate_for_unreal
        ))
        
        # Batch Export
        self.register_command(CommandSpec(
            name="batch_export_unreal",
            description="Batch export multiple assets for Unreal Engine",
            category="EXPORT",
            params=[
                ParamSpec("export_list", "array", "List of {object_names, output_path, asset_type}",
                         required=True),
                ParamSpec("preset", "string", "Export preset to use",
                         required=False, default="ue5_standard"),
                ParamSpec("output_directory", "string", "Base output directory",
                         required=False, default="//exports/"),
            ],
            handler=self._handle_batch_export_unreal
        ))
        
        # Generate Import Script
        self.register_command(CommandSpec(
            name="generate_import_script",
            description="Generate Unreal Engine Python import script",
            category="EXPORT",
            params=[
                ParamSpec("fbx_paths", "array", "List of FBX file paths", required=True),
                ParamSpec("ue_destination", "string", "Unreal content browser path",
                         required=False, default="/Game/Imports/"),
                ParamSpec("import_settings", "object", "Import settings override",
                         required=False, default={}),
            ],
            handler=self._handle_generate_import_script
        ))
    
    def _handle_export_for_unreal(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate Unreal-ready FBX export script."""
        object_names = params["object_names"]
        output_path = params["output_path"]
        
        # HIGH #1 FIX: Validate output path to prevent path traversal/injection
        try:
            output_path = self.path_validator.validate_and_resolve_path(output_path)
        except ValueError as e:
            return {
                "success": False,
                "error": f"Invalid output path: {str(e)}",
                "error_type": "path_validation_failed"
            }
        
        preset = params.get("preset", "ue5_standard")
        asset_type = params.get("asset_type", "static_mesh")
        include_armature = params.get("include_armature", True)
        include_animations = params.get("include_animations", True)
        global_scale = params.get("global_scale", 1.0)
        apply_modifiers = params.get("apply_modifiers", True)
        
        # Get preset settings
        settings = self.PRESETS.get(preset, self.PRESETS["ue5_standard"])
        
        # Build object types set
        object_types = ["MESH"]
        if include_armature:
            object_types.append("ARMATURE")
        if asset_type == "camera":
            object_types = ["CAMERA"]
        
        obj_types_str = str(set(object_types))
        obj_names_list = json.dumps(object_names)
        
        # HIGH #2 FIX: Use SafeScriptGenerator to prevent code injection
        script_data = {
            "object_names": object_names,
            "output_path": output_path,
            "global_scale": global_scale * settings.global_scale,
            "apply_unit_scale": settings.apply_unit_scale,
            "apply_scale_options": settings.apply_scale_options,
            "use_space_transform": settings.use_space_transform,
            "bake_space_transform": settings.bake_space_transform,
            "axis_forward": settings.axis_forward,
            "axis_up": settings.axis_up,
            "use_mesh_modifiers": apply_modifiers,
            "use_mesh_modifiers_render": apply_modifiers,
            "mesh_smooth_type": settings.mesh_smooth_type,
            "use_subsurf": settings.use_subsurf,
            "use_mesh_edges": settings.use_mesh_edges,
            "use_tspace": settings.use_tspace,
            "use_triangles": settings.use_triangles,
            "add_leaf_bones": settings.add_leaf_bones,
            "primary_bone_axis": settings.primary_bone_axis,
            "secondary_bone_axis": settings.secondary_bone_axis,
            "use_armature_deform_only": settings.use_armature_deform_only,
            "bake_anim": include_animations and settings.bake_anim,
            "bake_anim_use_all_bones": settings.bake_anim_use_all_bones,
            "bake_anim_step": settings.bake_anim_step,
            "bake_anim_simplify_factor": settings.bake_anim_simplify_factor,
            "object_types": object_types,
            "preset": preset,
            "asset_type": asset_type,
        }
        
        script = self.script_generator.generate_blender_export_script(script_data)
        
        return {
            "status": "success",
            "script": script,
            "description": f"Export {', '.join(object_names)} to Unreal FBX"
        }
    
    def _handle_setup_collision(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate collision mesh setup script."""
        object_name = params["object_name"]
        collision_type = params.get("collision_type", "convex")
        convex_count = params.get("convex_count", 1)
        auto_generate = params.get("auto_generate", True)
        
        # Unreal collision prefixes
        prefix_map = {
            "convex": "UCX",
            "box": "UBX", 
            "sphere": "USP",
            "capsule": "UCP"
        }
        prefix = prefix_map.get(collision_type, "UCX")
        
        script = f'''
import bpy
import json
from mathutils import Vector

obj = bpy.data.objects.get("{object_name}")
if not obj or obj.type != 'MESH':
    raise ValueError("Object '{object_name}' not found or not a mesh")

collision_objects = []

if {auto_generate}:
    if "{collision_type}" == "box":
        # Create box collision from bounds
        bpy.ops.mesh.primitive_cube_add()
        collision = bpy.context.active_object
        collision.name = "{prefix}_{object_name}"
        
        # Match bounds
        collision.location = obj.location
        collision.dimensions = obj.dimensions
        collision.parent = obj
        collision_objects.append(collision.name)
        
    elif "{collision_type}" == "sphere":
        # Create sphere collision
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8)
        collision = bpy.context.active_object
        collision.name = "{prefix}_{object_name}"
        
        # Match bounds with radius
        collision.location = obj.location
        max_dim = max(obj.dimensions)
        collision.scale = (max_dim/2, max_dim/2, max_dim/2)
        collision.parent = obj
        collision_objects.append(collision.name)
        
    elif "{collision_type}" == "capsule":
        # Create capsule (cylinder with hemispheres)
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=1, depth=2)
        collision = bpy.context.active_object
        collision.name = "{prefix}_{object_name}"
        
        collision.location = obj.location
        collision.dimensions = (
            max(obj.dimensions[0], obj.dimensions[1]),
            max(obj.dimensions[0], obj.dimensions[1]),
            obj.dimensions[2]
        )
        collision.parent = obj
        collision_objects.append(collision.name)
        
    elif "{collision_type}" == "convex":
        # Create convex hull(s)
        for i in range({convex_count}):
            # Duplicate and create convex hull
            new_mesh = obj.data.copy()
            collision = bpy.data.objects.new(f"{prefix}_{object_name}_{{i:02d}}", new_mesh)
            bpy.context.collection.objects.link(collision)
            
            bpy.context.view_layer.objects.active = collision
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.mesh.convex_hull()
            bpy.ops.object.mode_set(mode='OBJECT')
            
            collision.parent = obj
            collision_objects.append(collision.name)

# Set collision objects to wireframe display
for coll_name in collision_objects:
    coll = bpy.data.objects.get(coll_name)
    if coll:
        coll.display_type = 'WIRE'
        coll.hide_render = True

result = {{
    "object_name": "{object_name}",
    "collision_type": "{collision_type}",
    "collision_objects": collision_objects,
    "prefix": "{prefix}",
    "ue_convention": "Collision meshes use Unreal naming: {prefix}_<MeshName>_##"
}}

print("COLLISION_SETUP_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Setup {collision_type} collision for {object_name}"
        }
    
    def _handle_create_socket(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate socket creation script."""
        parent_object = params["parent_object"]
        socket_name = params["socket_name"]
        location = params.get("location", [0, 0, 0])
        rotation = params.get("rotation", [0, 0, 0])
        socket_type = params.get("socket_type", "custom")
        
        # Ensure SOCKET_ prefix
        full_socket_name = socket_name if socket_name.startswith("SOCKET_") else f"SOCKET_{socket_name}"
        
        script = f'''
import bpy
import json
from math import radians

parent = bpy.data.objects.get("{parent_object}")
if not parent:
    raise ValueError("Parent object '{parent_object}' not found")

# Create socket empty
bpy.ops.object.empty_add(type='ARROWS', location=({location[0]}, {location[1]}, {location[2]}))
socket = bpy.context.active_object
socket.name = "{full_socket_name}"

# Apply rotation
socket.rotation_euler = (radians({rotation[0]}), radians({rotation[1]}), radians({rotation[2]}))

# Parent to object
socket.parent = parent

# If parent is armature, try to parent to bone
if parent.type == 'ARMATURE':
    # Find nearest bone
    armature = parent.data
    if armature.bones:
        socket.parent = parent
        socket.parent_type = 'BONE'
        socket.parent_bone = armature.bones[0].name  # Default to first bone

# Mark as socket (custom property for identification)
socket["ue_socket_type"] = "{socket_type}"
socket["is_ue_socket"] = True

# Visual settings
socket.empty_display_size = 0.1
socket.show_in_front = True

result = {{
    "socket_name": "{full_socket_name}",
    "parent_object": "{parent_object}",
    "socket_type": "{socket_type}",
    "location": {location},
    "rotation": {rotation},
    "ue_convention": "Socket empties named SOCKET_<Name> are imported as sockets in Unreal"
}}

print("SOCKET_CREATE_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Create socket {full_socket_name} on {parent_object}"
        }
    
    def _handle_setup_lods(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate LOD setup script."""
        base_object = params["base_object"]
        lod_objects = params.get("lod_objects", [])
        auto_generate = params.get("auto_generate", False)
        lod_ratios = params.get("lod_ratios", [0.5, 0.25, 0.125])
        
        # HIGH #7 FIX: Validate parameter bounds
        try:
            # Validate LOD count (max 5 LODs per Unreal Engine best practices)
            lod_count = len(lod_objects) if not auto_generate else len(lod_ratios)
            if lod_count > 5:
                raise ValueError(f"LOD count {lod_count} exceeds maximum of 5")
            
            # Validate decimate ratios are within bounds
            for ratio in lod_ratios:
                ratio = self.param_validator.validate_and_bound("decimate_ratio", ratio)
        except ValueError as e:
            return {
                "success": False,
                "error": f"Invalid LOD parameters: {str(e)}",
                "error_type": "parameter_validation_failed"
            }
        
        script_data = {
            "base_object": base_object,
            "lod_objects": lod_objects,
            "auto_generate": auto_generate,
            "lod_ratios": lod_ratios,
        }
        
        script = self._generate_lod_setup_script(script_data)
        
        return {
            "status": "success",
            "script": script,
            "description": f"Setup LODs for {base_object}"
        }
    
    def _generate_lod_setup_script(self, script_data: Dict[str, Any]) -> str:
        """Generate safe LOD setup script with bounded parameters."""
        # Serialize data to JSON
        script_json = json.dumps(script_data, indent=2, default=str)
        json_literal = json.dumps(script_json)
        
        script = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Blender LOD setup script
Auto-generated - DO NOT EDIT
"""

import json
import sys

try:
    import bpy
except ImportError:
    print("ERROR: Blender Python API not available", file=sys.stderr)
    sys.exit(1)

# All LOD data passed safely via JSON
LOD_DATA = json.loads({json_literal})

base_object = LOD_DATA.get('base_object', '')
lod_objects = LOD_DATA.get('lod_objects', [])
auto_generate = LOD_DATA.get('auto_generate', False)
lod_ratios = LOD_DATA.get('lod_ratios', [0.5, 0.25, 0.125])

base = bpy.data.objects.get(base_object)
if not base or base.type != 'MESH':
    raise ValueError(f"Base object '{{base_object}}' not found or not a mesh")

lod_hierarchy = []

# Rename base to LOD0
base.name = f"{{base_object}}_LOD0"
lod_hierarchy.append({{
    "name": base.name,
    "lod_level": 0,
    "vertices": len(base.data.vertices),
    "faces": len(base.data.polygons)
}})

if auto_generate:
    # Auto-generate LODs via decimation
    for i, ratio in enumerate(lod_ratios):
        lod_level = i + 1
        
        # Duplicate base mesh
        new_mesh = base.data.copy()
        lod_obj = bpy.data.objects.new(f"{{base_object}}_LOD{{lod_level}}", new_mesh)
        bpy.context.collection.objects.link(lod_obj)
        
        # Apply decimate modifier
        bpy.context.view_layer.objects.active = lod_obj
        mod = lod_obj.modifiers.new(name="Decimate", type='DECIMATE')
        mod.ratio = ratio
        bpy.ops.object.modifier_apply(modifier="Decimate")
        
        # Parent to base
        lod_obj.parent = base
        lod_obj.location = (0, 0, 0)
        
        lod_hierarchy.append({{
            "name": lod_obj.name,
            "lod_level": lod_level,
            "ratio": ratio,
            "vertices": len(lod_obj.data.vertices),
            "faces": len(lod_obj.data.polygons)
        }})
else:
    # Use provided LOD objects
    for i, lod_name in enumerate(lod_objects):
        lod_level = i + 1
        lod_obj = bpy.data.objects.get(lod_name)
        
        if lod_obj:
            # Rename to LOD convention
            lod_obj.name = f"{{base_object}}_LOD{{lod_level}}"
            lod_obj.parent = base
            
            lod_hierarchy.append({{
                "name": lod_obj.name,
                "lod_level": lod_level,
                "vertices": len(lod_obj.data.vertices),
                "faces": len(lod_obj.data.polygons)
            }})

result = {{
    "base_object": base_object,
    "lod_count": len(lod_hierarchy),
    "lods": lod_hierarchy,
    "auto_generated": auto_generate,
    "ue_convention": "LOD meshes named <MeshName>_LOD# are auto-imported as LOD levels in Unreal"
}}

print("LOD_SETUP_RESULT:" + json.dumps(result))
'''
        return script
    
    def _handle_export_animation(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate animation-only export script."""
        armature_name = params["armature_name"]
        output_path = params["output_path"]
        action_name = params.get("action_name")
        frame_start = params.get("frame_start")
        frame_end = params.get("frame_end")
        bake_step = params.get("bake_step", 1.0)
        simplify_factor = params.get("simplify_factor", 0.0)
        
        action_code = f'armature.animation_data.action = bpy.data.actions["{action_name}"]' if action_name else ""
        frame_range_code = ""
        if frame_start is not None and frame_end is not None:
            frame_range_code = f'''
bpy.context.scene.frame_start = {frame_start}
bpy.context.scene.frame_end = {frame_end}
'''
        
        script = f'''
import bpy
import os
import json

armature = bpy.data.objects.get("{armature_name}")
if not armature or armature.type != 'ARMATURE':
    raise ValueError("Armature '{armature_name}' not found")

output_path = r"{output_path}"
os.makedirs(os.path.dirname(output_path), exist_ok=True)

# Set action if specified
{action_code}

# Set frame range if specified
{frame_range_code}

# Deselect all, select armature
bpy.ops.object.select_all(action='DESELECT')
armature.select_set(True)
bpy.context.view_layer.objects.active = armature

# Animation-only export params
export_params = {{
    'filepath': output_path,
    'check_existing': False,
    'use_selection': True,
    
    # Only armature
    'object_types': {{'ARMATURE'}},
    
    # Scale
    'global_scale': 1.0,
    'apply_unit_scale': True,
    'apply_scale_options': 'FBX_SCALE_NONE',
    'axis_forward': '-Z',
    'axis_up': 'Y',
    
    # Armature
    'add_leaf_bones': False,
    'primary_bone_axis': 'Y',
    'secondary_bone_axis': 'X',
    'use_armature_deform_only': False,
    
    # Animation (key settings)
    'bake_anim': True,
    'bake_anim_use_all_bones': True,
    'bake_anim_use_nla_strips': False,
    'bake_anim_use_all_actions': {'not action_name'.lower()},
    'bake_anim_force_startend_keying': True,
    'bake_anim_step': {bake_step},
    'bake_anim_simplify_factor': {simplify_factor},
    
    # Other
    'use_custom_props': False,
    'path_mode': 'AUTO',
}}

try:
    bpy.ops.export_scene.fbx(**export_params)
    
    result = {{
        "status": "success",
        "output_path": output_path,
        "armature": "{armature_name}",
        "action": "{action_name}" if "{action_name}" else "all_actions",
        "frame_range": [bpy.context.scene.frame_start, bpy.context.scene.frame_end]
    }}
except Exception as e:
    result = {{
        "status": "error",
        "error": str(e)
    }}

print("ANIM_EXPORT_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Export animation from {armature_name}"
        }
    
    def _handle_validate_for_unreal(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate Unreal validation script."""
        object_name = params["object_name"]
        asset_type = params.get("asset_type", "static_mesh")
        check_materials = params.get("check_materials", True)
        check_uvs = params.get("check_uvs", True)
        check_scale = params.get("check_scale", True)
        
        script = f'''
import bpy
import json

obj = bpy.data.objects.get("{object_name}")
if not obj:
    raise ValueError("Object '{object_name}' not found")

issues = []
warnings = []
info = []

# Scale check (Unreal expects 1 unit = 1cm typically)
if {check_scale}:
    scale = obj.scale
    if any(abs(s - 1.0) > 0.001 for s in scale):
        issues.append({{
            "type": "scale",
            "message": f"Non-uniform scale detected: {{tuple(scale)}}",
            "fix": "Apply scale with Ctrl+A > Scale"
        }})
    
    # Check dimensions (typical game asset range)
    dims = obj.dimensions
    if any(d > 10000 for d in dims):
        warnings.append({{
            "type": "size",
            "message": f"Very large dimensions: {{tuple(round(d, 2) for d in dims)}}",
            "note": "Consider if scale matches Unreal units (1 unit = 1cm)"
        }})

# UV check
if {check_uvs} and obj.type == 'MESH':
    mesh = obj.data
    uv_count = len(mesh.uv_layers)
    
    if uv_count == 0:
        issues.append({{
            "type": "uv",
            "message": "No UV layers found",
            "fix": "Add UV map for texturing"
        }})
    
    if uv_count == 1 and "{asset_type}" == "static_mesh":
        warnings.append({{
            "type": "uv",
            "message": "Only 1 UV channel - lightmap will share with diffuse",
            "note": "Add second UV for dedicated lightmap in Unreal"
        }})
    
    info.append(f"UV Layers: {{uv_count}} - {{[uv.name for uv in mesh.uv_layers]}}")

# Material check
if {check_materials} and obj.type == 'MESH':
    mesh = obj.data
    mat_count = len(mesh.materials)
    
    if mat_count == 0:
        warnings.append({{
            "type": "material",
            "message": "No materials assigned",
            "note": "Object will import with default material"
        }})
    
    empty_slots = [i for i, m in enumerate(mesh.materials) if m is None]
    if empty_slots:
        issues.append({{
            "type": "material",
            "message": f"Empty material slots: {{empty_slots}}",
            "fix": "Assign materials to all slots"
        }})
    
    info.append(f"Materials: {{mat_count}}")

# Skeletal mesh specific
if "{asset_type}" == "skeletal_mesh":
    armature = obj.find_armature() if hasattr(obj, 'find_armature') else None
    if not armature:
        for mod in obj.modifiers:
            if mod.type == 'ARMATURE' and mod.object:
                armature = mod.object
                break
    
    if not armature:
        issues.append({{
            "type": "armature",
            "message": "No armature found for skeletal mesh",
            "fix": "Parent mesh to armature or add Armature modifier"
        }})
    else:
        bone_count = len(armature.data.bones)
        info.append(f"Armature: {{armature.name}} ({{bone_count}} bones)")
        
        # Check bone names for spaces (Unreal doesn't like them)
        bad_bones = [b.name for b in armature.data.bones if ' ' in b.name]
        if bad_bones:
            warnings.append({{
                "type": "bones",
                "message": f"Bone names with spaces: {{bad_bones[:5]}}...",
                "note": "Consider renaming bones without spaces"
            }})

# Mesh topology
if obj.type == 'MESH':
    mesh = obj.data
    ngons = sum(1 for p in mesh.polygons if len(p.vertices) > 4)
    if ngons > 0:
        warnings.append({{
            "type": "topology",
            "message": f"{{ngons}} n-gon faces found",
            "note": "N-gons will be triangulated on import"
        }})

result = {{
    "object_name": "{object_name}",
    "asset_type": "{asset_type}",
    "is_valid": len(issues) == 0,
    "issues": issues,
    "warnings": warnings,
    "info": info
}}

print("VALIDATE_UE_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Validate {object_name} for Unreal Engine"
        }
    
    def _handle_batch_export_unreal(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate batch export script."""
        export_list = params["export_list"]
        preset = params.get("preset", "ue5_standard")
        output_directory = params.get("output_directory", "//exports/")
        
        exports_json = json.dumps(export_list)
        
        script = f'''
import bpy
import os
import json

export_list = {exports_json}
output_directory = bpy.path.abspath(r"{output_directory}")
os.makedirs(output_directory, exist_ok=True)

results = []

for export_item in export_list:
    obj_names = export_item.get("object_names", [export_item.get("object_name")])
    output_name = export_item.get("output_path", obj_names[0] + ".fbx")
    asset_type = export_item.get("asset_type", "static_mesh")
    
    output_path = os.path.join(output_directory, output_name)
    
    # Deselect all
    bpy.ops.object.select_all(action='DESELECT')
    
    # Select objects
    valid_objects = []
    for obj_name in obj_names:
        obj = bpy.data.objects.get(obj_name)
        if obj:
            obj.select_set(True)
            valid_objects.append(obj_name)
            bpy.context.view_layer.objects.active = obj
    
    if not valid_objects:
        results.append({{
            "output_path": output_path,
            "status": "error",
            "error": f"No valid objects found: {{obj_names}}"
        }})
        continue
    
    try:
        bpy.ops.export_scene.fbx(
            filepath=output_path,
            check_existing=False,
            use_selection=True,
            global_scale=1.0,
            apply_unit_scale=True,
            axis_forward='-Z',
            axis_up='Y',
            use_mesh_modifiers=True,
            mesh_smooth_type='FACE',
            use_tspace=True,
            add_leaf_bones=False
        )
        
        results.append({{
            "output_path": output_path,
            "status": "success",
            "objects": valid_objects,
            "file_size": os.path.getsize(output_path)
        }})
    except Exception as e:
        results.append({{
            "output_path": output_path,
            "status": "error",
            "error": str(e)
        }})

result = {{
    "preset": "{preset}",
    "output_directory": output_directory,
    "total_exports": len(export_list),
    "successful": sum(1 for r in results if r["status"] == "success"),
    "failed": sum(1 for r in results if r["status"] == "error"),
    "results": results
}}

print("BATCH_EXPORT_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Batch export {len(export_list)} assets for Unreal"
        }
    
    def _handle_generate_import_script(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate Unreal Engine Python import script."""
        fbx_paths = params["fbx_paths"]
        ue_destination = params.get("ue_destination", "/Game/Imports/")
        import_settings = params.get("import_settings", {})
        
        # Generate Unreal Python import script
        ue_script = f'''# Unreal Engine Python Import Script
# Run this in Unreal Editor's Python console
# Generated by Blender Agent

import unreal

fbx_paths = {json.dumps(fbx_paths)}
destination_path = "{ue_destination}"

# Asset import factory
fbx_factory = unreal.FbxFactory()
fbx_factory.set_editor_property('automated_import_should_detect_type', True)

# Import options
import_options = unreal.FbxImportUI()
import_options.set_editor_property('import_mesh', True)
import_options.set_editor_property('import_materials', True)
import_options.set_editor_property('import_textures', True)
import_options.set_editor_property('import_as_skeletal', {import_settings.get('skeletal', False)})
import_options.set_editor_property('import_animations', {import_settings.get('animations', True)})

# Static mesh settings
sm_options = import_options.static_mesh_import_data
sm_options.set_editor_property('combine_meshes', {import_settings.get('combine_meshes', False)})
sm_options.set_editor_property('generate_lightmap_u_vs', True)
sm_options.set_editor_property('auto_generate_collision', True)

# Skeletal mesh settings
sk_options = import_options.skeletal_mesh_import_data
sk_options.set_editor_property('import_morph_targets', True)

fbx_factory.set_editor_property('import_ui', import_options)

# Import task helper
def import_fbx(fbx_path, dest_path):
    task = unreal.AssetImportTask()
    task.set_editor_property('filename', fbx_path)
    task.set_editor_property('destination_path', dest_path)
    task.set_editor_property('automated', True)
    task.set_editor_property('save', True)
    task.set_editor_property('factory', fbx_factory)
    task.set_editor_property('options', import_options)
    
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    
    if task.get_editor_property('imported_object_paths'):
        return task.get_editor_property('imported_object_paths')
    return None

# Execute imports
results = []
for fbx_path in fbx_paths:
    imported = import_fbx(fbx_path, destination_path)
    results.append({{"path": fbx_path, "imported": imported}})

print(f"Imported {{len(results)}} assets to {{destination_path}}")
'''
        
        return {
            "status": "success",
            "ue_import_script": ue_script,
            "description": f"Generated UE5 Python import script for {len(fbx_paths)} FBX files",
            "usage": "Run in Unreal Editor Python console or as startup script"
        }
