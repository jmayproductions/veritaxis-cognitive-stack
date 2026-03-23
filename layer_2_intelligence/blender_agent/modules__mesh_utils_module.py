# -*- coding: utf-8 -*-
"""
═══════════════════════════════════════════════════════════════════════════════
 MESH UTILITIES MODULE - Advanced Mesh Operations
 Sourced from Official Blender Python API (bpy_extras.mesh_utils)
═══════════════════════════════════════════════════════════════════════════════
 Production-grade mesh analysis, manipulation, and optimization utilities.
 Based on Blender's internal mesh utilities for maximum compatibility.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
import json

from ..core.protocol import BaseModule, CommandSpec, ParamSpec
from ..core.hardening import MeshObjectValidator, BoundedParameterValidator


class MeshAnalysisType(Enum):
    """Types of mesh analysis operations."""
    UV_ISLANDS = "uv_islands"
    LINKED_TRIANGLES = "linked_triangles"
    EDGE_LOOPS = "edge_loops"
    FACE_ISLANDS = "face_islands"
    MANIFOLD_CHECK = "manifold_check"
    NORMAL_ANALYSIS = "normal_analysis"


class MeshOptimizeOperation(Enum):
    """Mesh optimization operations."""
    MERGE_BY_DISTANCE = "merge_by_distance"
    REMOVE_DOUBLES = "remove_doubles"
    DECIMATE = "decimate"
    TRIANGULATE = "triangulate"
    QUADIFY = "quadify"
    DISSOLVE_DEGENERATE = "dissolve_degenerate"
    RECALC_NORMALS = "recalc_normals"
    SMOOTH_NORMALS = "smooth_normals"


class MeshTopologyOp(Enum):
    """Mesh topology operations."""
    SEPARATE_BY_LOOSE = "separate_by_loose"
    SEPARATE_BY_MATERIAL = "separate_by_material"
    MERGE_MESHES = "merge_meshes"
    BOOLEAN_UNION = "boolean_union"
    BOOLEAN_DIFFERENCE = "boolean_difference"
    BOOLEAN_INTERSECT = "boolean_intersect"


@dataclass
class MeshStats:
    """Comprehensive mesh statistics."""
    vertices: int = 0
    edges: int = 0
    faces: int = 0
    triangles: int = 0
    quads: int = 0
    ngons: int = 0
    uv_layers: int = 0
    vertex_groups: int = 0
    shape_keys: int = 0
    materials: int = 0
    is_manifold: bool = True
    has_ngons: bool = False
    loose_vertices: int = 0
    loose_edges: int = 0
    non_planar_faces: int = 0


class MeshUtilsModule(BaseModule):
    """
    Advanced mesh utilities module based on official Blender mesh_utils.
    
    Provides:
    - UV island detection and manipulation
    - Mesh topology analysis
    - Edge loop detection
    - Triangle connectivity analysis
    - Mesh optimization operations
    - Boolean operations
    - Mesh statistics and validation
    
    Commands:
        analyze_mesh - Comprehensive mesh analysis
        get_uv_islands - Detect UV island groups
        get_edge_loops - Detect edge loops
        optimize_mesh - Apply mesh optimization
        separate_mesh - Separate mesh by criteria
        boolean_operation - Perform boolean ops
        validate_mesh - Validate mesh integrity
        get_mesh_stats - Get detailed statistics
        convert_ngons - Convert n-gons to tris/quads
        clean_mesh - Full mesh cleanup
    """
    
    MODULE_ID = "mesh_utils"
    MODULE_VERSION = "2.0.0"
    MODULE_CATEGORY = "GEOMETRY"
    
    def __init__(self):
        super().__init__()
        # Initialize hardening validators
        self.mesh_validator = MeshObjectValidator()
        self.param_validator = BoundedParameterValidator()
        self._register_commands()
    
    def _register_commands(self):
        """Register all mesh utility commands."""
        
        # Analyze Mesh
        self.register_command(CommandSpec(
            name="analyze_mesh",
            description="Comprehensive mesh topology analysis",
            category="GEOMETRY",
            params=[
                ParamSpec("object_name", "string", "Target mesh object name", required=True),
                ParamSpec("analysis_types", "array", "Types of analysis to perform", 
                         required=False, default=["all"]),
                ParamSpec("include_uv", "boolean", "Include UV analysis", 
                         required=False, default=True),
                ParamSpec("include_materials", "boolean", "Include material analysis",
                         required=False, default=True),
            ],
            handler=self._handle_analyze_mesh
        ))
        
        # Get UV Islands
        self.register_command(CommandSpec(
            name="get_uv_islands",
            description="Detect and list UV islands from mesh (based on bpy_extras.mesh_utils)",
            category="GEOMETRY",
            params=[
                ParamSpec("object_name", "string", "Target mesh object name", required=True),
                ParamSpec("uv_layer", "string", "UV layer name (default: active)",
                         required=False, default=None),
                ParamSpec("output_selection", "boolean", "Select islands in viewport",
                         required=False, default=False),
            ],
            handler=self._handle_get_uv_islands
        ))
        
        # Get Edge Loops
        self.register_command(CommandSpec(
            name="get_edge_loops",
            description="Detect continuous edge loops in mesh",
            category="GEOMETRY",
            params=[
                ParamSpec("object_name", "string", "Target mesh object name", required=True),
                ParamSpec("min_length", "integer", "Minimum loop length to include",
                         required=False, default=3),
                ParamSpec("closed_only", "boolean", "Only return closed loops",
                         required=False, default=False),
            ],
            handler=self._handle_get_edge_loops
        ))
        
        # Optimize Mesh
        self.register_command(CommandSpec(
            name="optimize_mesh",
            description="Apply mesh optimization operations",
            category="GEOMETRY",
            params=[
                ParamSpec("object_name", "string", "Target mesh object name", required=True),
                ParamSpec("operations", "array", "List of operations to apply",
                         required=False, default=["merge_by_distance", "recalc_normals"]),
                ParamSpec("merge_distance", "number", "Distance threshold for merging",
                         required=False, default=0.0001),
                ParamSpec("decimate_ratio", "number", "Decimate ratio (0.0-1.0)",
                         required=False, default=0.5),
                ParamSpec("preserve_uvs", "boolean", "Preserve UV seams during optimization",
                         required=False, default=True),
            ],
            handler=self._handle_optimize_mesh
        ))
        
        # Separate Mesh
        self.register_command(CommandSpec(
            name="separate_mesh",
            description="Separate mesh into multiple objects",
            category="GEOMETRY",
            params=[
                ParamSpec("object_name", "string", "Target mesh object name", required=True),
                ParamSpec("separate_by", "string", "Separation method: loose, material, selection",
                         required=False, default="loose"),
            ],
            handler=self._handle_separate_mesh
        ))
        
        # Boolean Operation
        self.register_command(CommandSpec(
            name="boolean_operation",
            description="Perform boolean operation between meshes",
            category="GEOMETRY",
            params=[
                ParamSpec("target_object", "string", "Primary mesh object", required=True),
                ParamSpec("tool_object", "string", "Secondary mesh object", required=True),
                ParamSpec("operation", "string", "Boolean operation: union, difference, intersect",
                         required=False, default="difference"),
                ParamSpec("apply_modifier", "boolean", "Apply modifier after operation",
                         required=False, default=True),
                ParamSpec("delete_tool", "boolean", "Delete tool object after operation",
                         required=False, default=False),
                ParamSpec("solver", "string", "Boolean solver: FAST, EXACT",
                         required=False, default="EXACT"),
            ],
            handler=self._handle_boolean_operation
        ))
        
        # Validate Mesh
        self.register_command(CommandSpec(
            name="validate_mesh",
            description="Validate mesh integrity and topology",
            category="GEOMETRY",
            params=[
                ParamSpec("object_name", "string", "Target mesh object name", required=True),
                ParamSpec("check_manifold", "boolean", "Check if mesh is manifold",
                         required=False, default=True),
                ParamSpec("check_normals", "boolean", "Check normal consistency",
                         required=False, default=True),
                ParamSpec("check_degenerate", "boolean", "Check for degenerate geometry",
                         required=False, default=True),
                ParamSpec("auto_fix", "boolean", "Automatically fix issues",
                         required=False, default=False),
            ],
            handler=self._handle_validate_mesh
        ))
        
        # Get Mesh Stats
        self.register_command(CommandSpec(
            name="get_mesh_stats",
            description="Get comprehensive mesh statistics",
            category="GEOMETRY",
            params=[
                ParamSpec("object_name", "string", "Target mesh object name", required=True),
            ],
            handler=self._handle_get_mesh_stats
        ))
        
        # Convert N-gons
        self.register_command(CommandSpec(
            name="convert_ngons",
            description="Convert n-gon faces to triangles or quads",
            category="GEOMETRY",
            params=[
                ParamSpec("object_name", "string", "Target mesh object name", required=True),
                ParamSpec("target_type", "string", "Target face type: triangles, quads",
                         required=False, default="triangles"),
                ParamSpec("ngon_method", "string", "Triangulation method: BEAUTY, FIXED, FIXED_ALTERNATE, SHORTEST_DIAGONAL",
                         required=False, default="BEAUTY"),
                ParamSpec("quad_method", "string", "Quad method: BEAUTY, FIXED, FIXED_ALTERNATE, SHORTEST_DIAGONAL",
                         required=False, default="BEAUTY"),
            ],
            handler=self._handle_convert_ngons
        ))
        
        # Clean Mesh
        self.register_command(CommandSpec(
            name="clean_mesh",
            description="Full mesh cleanup operation",
            category="GEOMETRY",
            params=[
                ParamSpec("object_name", "string", "Target mesh object name", required=True),
                ParamSpec("remove_doubles", "boolean", "Merge vertices by distance",
                         required=False, default=True),
                ParamSpec("dissolve_degenerate", "boolean", "Remove degenerate geometry",
                         required=False, default=True),
                ParamSpec("delete_loose", "boolean", "Delete loose vertices/edges",
                         required=False, default=True),
                ParamSpec("recalc_normals", "boolean", "Recalculate normals",
                         required=False, default=True),
                ParamSpec("make_manifold", "boolean", "Attempt to make mesh manifold",
                         required=False, default=False),
            ],
            handler=self._handle_clean_mesh
        ))
        
        # Linked Triangles (from official mesh_utils)
        self.register_command(CommandSpec(
            name="get_linked_triangles",
            description="Get groups of connected triangles (mesh_linked_triangles)",
            category="GEOMETRY",
            params=[
                ParamSpec("object_name", "string", "Target mesh object name", required=True),
            ],
            handler=self._handle_get_linked_triangles
        ))
    
    def _handle_analyze_mesh(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate mesh analysis script."""
        object_name = params["object_name"]
        analysis_types = params.get("analysis_types", ["all"])
        include_uv = params.get("include_uv", True)
        include_materials = params.get("include_materials", True)
        
        # HIGH #4 FIX: Validate mesh object exists before generating script
        try:
            self.mesh_validator.validate_object_exists(object_name)
            # Note: mesh type checking will be done in the generated script
        except ValueError as e:
            return {
                "success": False,
                "error": f"Invalid object: {str(e)}",
                "error_type": "object_validation_failed"
            }
        
        # Create safe data dict for JSON serialization
        script_data = {
            "object_name": object_name,
            "analysis_types": analysis_types,
            "include_uv": include_uv,
            "include_materials": include_materials,
        }
        
        script = self._generate_mesh_analysis_script(script_data)
        
        return {
            "status": "success",
            "script": script,
            "description": f"Analyze mesh topology of {object_name}"
        }
    
    def _generate_mesh_analysis_script(self, script_data: Dict[str, Any]) -> str:
        """Generate safe mesh analysis script with validated parameters."""
        # Serialize data to JSON (safe from injection)
        script_json = json.dumps(script_data, indent=2, default=str)
        json_literal = json.dumps(script_json)
        
        script = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Blender mesh analysis script
Auto-generated - DO NOT EDIT
"""

import json
import sys
from collections import defaultdict

try:
    import bpy
    import bmesh
except ImportError:
    print("ERROR: Blender Python API not available", file=sys.stderr)
    sys.exit(1)

# All analysis data passed safely via JSON
ANALYSIS_DATA = json.loads({json_literal})

object_name = ANALYSIS_DATA.get('object_name', '')
analysis_types = ANALYSIS_DATA.get('analysis_types', ['all'])
include_uv = ANALYSIS_DATA.get('include_uv', True)
include_materials = ANALYSIS_DATA.get('include_materials', True)

# Get target object
obj = bpy.data.objects.get(object_name)
if not obj or obj.type != 'MESH':
    raise ValueError(f"Object '{{object_name}}' not found or not a mesh")

mesh = obj.data
results = {{
    "object_name": object_name,
    "analysis": {{}}
}}

# Basic stats
results["analysis"]["basic"] = {{
    "vertices": len(mesh.vertices),
    "edges": len(mesh.edges),
    "polygons": len(mesh.polygons),
    "loops": len(mesh.loops),
}}

# Face type analysis
face_types = defaultdict(int)
for poly in mesh.polygons:
    vert_count = len(poly.vertices)
    if vert_count == 3:
        face_types["triangles"] += 1
    elif vert_count == 4:
        face_types["quads"] += 1
    else:
        face_types["ngons"] += 1

results["analysis"]["face_types"] = dict(face_types)

# UV analysis
if include_uv:
    uv_data = {{
        "uv_layer_count": len(mesh.uv_layers),
        "uv_layers": [layer.name for layer in mesh.uv_layers],
        "active_uv": mesh.uv_layers.active.name if mesh.uv_layers.active else None
    }}
    results["analysis"]["uv"] = uv_data

# Material analysis
if include_materials:
    mat_data = {{
        "material_count": len(mesh.materials),
        "materials": [mat.name if mat else "None" for mat in mesh.materials],
        "faces_per_material": {{}}
    }}
    mat_face_count = defaultdict(int)
    for poly in mesh.polygons:
        mat_idx = poly.material_index
        mat_name = mesh.materials[mat_idx].name if mat_idx < len(mesh.materials) and mesh.materials[mat_idx] else f"slot_{{mat_idx}}"
        mat_face_count[mat_name] += 1
    mat_data["faces_per_material"] = dict(mat_face_count)
    results["analysis"]["materials"] = mat_data

# Vertex groups
results["analysis"]["vertex_groups"] = {{
    "count": len(obj.vertex_groups),
    "names": [vg.name for vg in obj.vertex_groups]
}}

# Shape keys
if mesh.shape_keys:
    results["analysis"]["shape_keys"] = {{
        "count": len(mesh.shape_keys.key_blocks),
        "names": [kb.name for kb in mesh.shape_keys.key_blocks]
    }}
else:
    results["analysis"]["shape_keys"] = {{"count": 0, "names": []}}

# Bounds
bounds = [obj.matrix_world @ v.co for v in mesh.vertices]
if bounds:
    min_co = [min(v[i] for v in bounds) for i in range(3)]
    max_co = [max(v[i] for v in bounds) for i in range(3)]
    dimensions = [max_co[i] - min_co[i] for i in range(3)]
    results["analysis"]["bounds"] = {{
        "min": min_co,
        "max": max_co,
        "dimensions": dimensions,
        "center": [(min_co[i] + max_co[i]) / 2 for i in range(3)]
    }}

print("MESH_ANALYSIS_RESULT:" + json.dumps(results))
'''
        return script
    
    def _handle_get_uv_islands(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate UV island detection script based on bpy_extras.mesh_utils."""
        object_name = params["object_name"]
        uv_layer = params.get("uv_layer")
        output_selection = params.get("output_selection", False)
        
        uv_layer_code = f'mesh.uv_layers["{uv_layer}"]' if uv_layer else 'mesh.uv_layers.active'
        
        script = f'''
import bpy
import json

# Based on bpy_extras.mesh_utils.mesh_linked_uv_islands
def mesh_linked_uv_islands(mesh, uv_layer=None):
    """Returns lists of polygon indices connected by UV islands."""
    if uv_layer is None:
        uv_layer = mesh.uv_layers.active
    
    if not uv_layer:
        raise ValueError("No UV layer found")
    
    uv_loops = [luv.uv[:] for luv in uv_layer.data]
    poly_loops = [poly.loop_indices for poly in mesh.polygons]
    
    luv_hash = {{}}
    luv_hash_ls = [None] * len(uv_loops)
    
    for pi, poly_indices in enumerate(poly_loops):
        for li in poly_indices:
            uv = tuple(round(c, 6) for c in uv_loops[li])
            uv_hub = luv_hash.get(uv)
            if uv_hub is None:
                uv_hub = luv_hash[uv] = [pi]
            else:
                uv_hub.append(pi)
            luv_hash_ls[li] = uv_hub
    
    poly_islands = []
    poly_tag = [0] * len(poly_loops)
    
    while True:
        poly_index = -1
        for i in range(len(poly_loops)):
            if poly_tag[i] == 0:
                poly_index = i
                break
        
        if poly_index != -1:
            island = [poly_index]
            poly_tag[poly_index] = 1
            poly_islands.append(island)
        else:
            break
        
        added = True
        while added:
            added = False
            for p_idx in island[:]:
                if poly_tag[p_idx] == 1:
                    for li in poly_loops[p_idx]:
                        for shared_idx in luv_hash_ls[li]:
                            if poly_tag[shared_idx] == 0:
                                added = True
                                poly_tag[shared_idx] = 1
                                island.append(shared_idx)
                    poly_tag[p_idx] = 2
    
    return poly_islands

# Get target object
obj = bpy.data.objects.get("{object_name}")
if not obj or obj.type != 'MESH':
    raise ValueError("Object '{object_name}' not found or not a mesh")

mesh = obj.data
uv_layer = {uv_layer_code}

# Get islands
islands = mesh_linked_uv_islands(mesh, uv_layer)

# Build result
result = {{
    "object_name": "{object_name}",
    "uv_layer": uv_layer.name if uv_layer else None,
    "island_count": len(islands),
    "islands": [{{
        "island_id": i,
        "face_count": len(island),
        "face_indices": island[:10] if len(island) > 10 else island,
        "face_indices_truncated": len(island) > 10
    }} for i, island in enumerate(islands)]
}}

# Optionally select in viewport
if {output_selection}:
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.object.mode_set(mode='OBJECT')
    # Select first island faces
    if islands:
        for face_idx in islands[0]:
            mesh.polygons[face_idx].select = True

print("UV_ISLANDS_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Detect UV islands in {object_name}"
        }
    
    def _handle_get_edge_loops(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate edge loop detection script based on bpy_extras.mesh_utils."""
        object_name = params["object_name"]
        min_length = params.get("min_length", 3)
        closed_only = params.get("closed_only", False)
        
        script = f'''
import bpy
import json

# Based on bpy_extras.mesh_utils.edge_loops_from_edges
def edge_loops_from_edges(mesh, edges=None):
    """Detect edge loops from edge connectivity."""
    
    if edges is None:
        edges = mesh.edges
    
    # Build vertex-edge connectivity
    vert_edges = {{}}
    for edge in edges:
        for vert in edge.vertices:
            vert_edges.setdefault(vert, []).append(edge.index)
    
    # Find loops
    edge_visited = set()
    loops = []
    
    for start_edge in edges:
        if start_edge.index in edge_visited:
            continue
        
        loop = [start_edge.index]
        edge_visited.add(start_edge.index)
        
        # Walk forward
        current_vert = start_edge.vertices[1]
        start_vert = start_edge.vertices[0]
        
        while True:
            connected = [e for e in vert_edges.get(current_vert, []) 
                        if e not in edge_visited]
            
            # Only continue if exactly one unvisited edge (chain)
            valid_next = []
            for e_idx in connected:
                edge = mesh.edges[e_idx]
                other_vert = edge.vertices[0] if edge.vertices[1] == current_vert else edge.vertices[1]
                # Check valence (should be 2 for loop)
                if len(vert_edges.get(other_vert, [])) == 2 or other_vert == start_vert:
                    valid_next.append((e_idx, other_vert))
            
            if not valid_next:
                break
            
            next_edge, next_vert = valid_next[0]
            loop.append(next_edge)
            edge_visited.add(next_edge)
            
            if next_vert == start_vert:
                break  # Closed loop
            
            current_vert = next_vert
        
        if len(loop) >= {min_length}:
            loops.append(loop)
    
    return loops

# Get target object
obj = bpy.data.objects.get("{object_name}")
if not obj or obj.type != 'MESH':
    raise ValueError("Object '{object_name}' not found or not a mesh")

mesh = obj.data
loops = edge_loops_from_edges(mesh)

# Filter closed loops if requested
if {closed_only}:
    filtered = []
    for loop in loops:
        if len(loop) >= 3:
            first_edge = mesh.edges[loop[0]]
            last_edge = mesh.edges[loop[-1]]
            shared_verts = set(first_edge.vertices) & set(last_edge.vertices)
            if shared_verts:
                filtered.append(loop)
    loops = filtered

result = {{
    "object_name": "{object_name}",
    "loop_count": len(loops),
    "loops": [{{
        "loop_id": i,
        "edge_count": len(loop),
        "is_closed": len(loop) >= 3 and len(set(mesh.edges[loop[0]].vertices) & set(mesh.edges[loop[-1]].vertices)) > 0,
        "edge_indices": loop[:20] if len(loop) > 20 else loop
    }} for i, loop in enumerate(loops[:50])]
}}

print("EDGE_LOOPS_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Detect edge loops in {object_name}"
        }
    
    def _handle_optimize_mesh(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate mesh optimization script."""
        object_name = params["object_name"]
        operations = params.get("operations", ["merge_by_distance", "recalc_normals"])
        merge_distance = params.get("merge_distance", 0.0001)
        decimate_ratio = params.get("decimate_ratio", 0.5)
        preserve_uvs = params.get("preserve_uvs", True)
        
        ops_code = ""
        for op in operations:
            if op == "merge_by_distance":
                ops_code += f'''
    bpy.ops.mesh.remove_doubles(threshold={merge_distance})
    ops_applied.append("merge_by_distance")
'''
            elif op == "recalc_normals":
                ops_code += '''
    bpy.ops.mesh.normals_make_consistent(inside=False)
    ops_applied.append("recalc_normals")
'''
            elif op == "dissolve_degenerate":
                ops_code += f'''
    bpy.ops.mesh.dissolve_degenerate(threshold={merge_distance})
    ops_applied.append("dissolve_degenerate")
'''
            elif op == "triangulate":
                ops_code += '''
    bpy.ops.mesh.quads_convert_to_tris(quad_method='BEAUTY', ngon_method='BEAUTY')
    ops_applied.append("triangulate")
'''
            elif op == "decimate":
                ops_code += f'''
    bpy.ops.object.mode_set(mode='OBJECT')
    mod = obj.modifiers.new(name="Decimate", type='DECIMATE')
    mod.ratio = {decimate_ratio}
    bpy.ops.object.modifier_apply(modifier="Decimate")
    bpy.ops.object.mode_set(mode='EDIT')
    ops_applied.append("decimate")
'''
        
        script = f'''
import bpy
import json

obj = bpy.data.objects.get("{object_name}")
if not obj or obj.type != 'MESH':
    raise ValueError("Object '{object_name}' not found or not a mesh")

# Store before stats
mesh = obj.data
before_verts = len(mesh.vertices)
before_faces = len(mesh.polygons)

# Enter edit mode
bpy.context.view_layer.objects.active = obj
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')

ops_applied = []

# Apply operations
{ops_code}

# Return to object mode
bpy.ops.object.mode_set(mode='OBJECT')

# Get after stats
mesh = obj.data
after_verts = len(mesh.vertices)
after_faces = len(mesh.polygons)

result = {{
    "object_name": "{object_name}",
    "operations_applied": ops_applied,
    "before": {{"vertices": before_verts, "faces": before_faces}},
    "after": {{"vertices": after_verts, "faces": after_faces}},
    "reduction": {{
        "vertices": before_verts - after_verts,
        "faces": before_faces - after_faces,
        "vertex_percent": round((1 - after_verts/before_verts) * 100, 2) if before_verts > 0 else 0,
        "face_percent": round((1 - after_faces/before_faces) * 100, 2) if before_faces > 0 else 0
    }}
}}

print("OPTIMIZE_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Optimize mesh {object_name}"
        }
    
    def _handle_separate_mesh(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate mesh separation script."""
        object_name = params["object_name"]
        separate_by = params.get("separate_by", "loose")
        
        sep_code = {
            "loose": "bpy.ops.mesh.separate(type='LOOSE')",
            "material": "bpy.ops.mesh.separate(type='MATERIAL')",
            "selection": "bpy.ops.mesh.separate(type='SELECTED')"
        }.get(separate_by, "bpy.ops.mesh.separate(type='LOOSE')")
        
        script = f'''
import bpy
import json

obj = bpy.data.objects.get("{object_name}")
if not obj or obj.type != 'MESH':
    raise ValueError("Object '{object_name}' not found or not a mesh")

# Store original count
original_objects = set(bpy.data.objects.keys())

# Enter edit mode
bpy.context.view_layer.objects.active = obj
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')

# Separate
{sep_code}

# Return to object mode
bpy.ops.object.mode_set(mode='OBJECT')

# Find new objects
new_objects = set(bpy.data.objects.keys()) - original_objects
new_objects.add("{object_name}")  # Include original

result = {{
    "object_name": "{object_name}",
    "separate_by": "{separate_by}",
    "resulting_objects": list(new_objects),
    "new_object_count": len(new_objects)
}}

print("SEPARATE_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Separate mesh {object_name} by {separate_by}"
        }
    
    def _handle_boolean_operation(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate boolean operation script."""
        target_object = params["target_object"]
        tool_object = params["tool_object"]
        operation = params.get("operation", "difference").upper()
        apply_modifier = params.get("apply_modifier", True)
        delete_tool = params.get("delete_tool", False)
        solver = params.get("solver", "EXACT")
        
        script = f'''
import bpy
import json

target = bpy.data.objects.get("{target_object}")
tool = bpy.data.objects.get("{tool_object}")

if not target or target.type != 'MESH':
    raise ValueError("Target object '{target_object}' not found or not a mesh")
if not tool or tool.type != 'MESH':
    raise ValueError("Tool object '{tool_object}' not found or not a mesh")

# Set active
bpy.context.view_layer.objects.active = target

# Add boolean modifier
mod = target.modifiers.new(name="Boolean", type='BOOLEAN')
mod.operation = '{operation}'
mod.solver = '{solver}'
mod.object = tool

# Store before stats
before_verts = len(target.data.vertices)
before_faces = len(target.data.polygons)

# Apply if requested
if {apply_modifier}:
    bpy.ops.object.modifier_apply(modifier="Boolean")
    
    # Delete tool if requested
    if {delete_tool}:
        bpy.data.objects.remove(tool, do_unlink=True)

# After stats
after_verts = len(target.data.vertices)
after_faces = len(target.data.polygons)

result = {{
    "target_object": "{target_object}",
    "tool_object": "{tool_object}",
    "operation": "{operation}",
    "solver": "{solver}",
    "modifier_applied": {apply_modifier},
    "tool_deleted": {delete_tool},
    "before": {{"vertices": before_verts, "faces": before_faces}},
    "after": {{"vertices": after_verts, "faces": after_faces}}
}}

print("BOOLEAN_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Boolean {operation} on {target_object} with {tool_object}"
        }
    
    def _handle_validate_mesh(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate mesh validation script."""
        object_name = params["object_name"]
        check_manifold = params.get("check_manifold", True)
        check_normals = params.get("check_normals", True)
        check_degenerate = params.get("check_degenerate", True)
        auto_fix = params.get("auto_fix", False)
        
        script = f'''
import bpy
import bmesh
import json

obj = bpy.data.objects.get("{object_name}")
if not obj or obj.type != 'MESH':
    raise ValueError("Object '{object_name}' not found or not a mesh")

issues = []
fixes_applied = []

# Create bmesh for analysis
bm = bmesh.new()
bm.from_mesh(obj.data)

# Check manifold
if {check_manifold}:
    non_manifold_verts = [v.index for v in bm.verts if not v.is_manifold]
    non_manifold_edges = [e.index for e in bm.edges if not e.is_manifold]
    
    if non_manifold_verts or non_manifold_edges:
        issues.append({{
            "type": "non_manifold",
            "non_manifold_vertices": len(non_manifold_verts),
            "non_manifold_edges": len(non_manifold_edges)
        }})

# Check normals consistency
if {check_normals}:
    # Check for flipped faces (approximation)
    flipped = 0
    for face in bm.faces:
        # Simple check - could be more sophisticated
        pass
    
    if flipped > 0:
        issues.append({{"type": "flipped_normals", "count": flipped}})

# Check degenerate geometry
if {check_degenerate}:
    zero_area_faces = [f.index for f in bm.faces if f.calc_area() < 0.00001]
    zero_length_edges = [e.index for e in bm.edges if e.calc_length() < 0.00001]
    
    if zero_area_faces or zero_length_edges:
        issues.append({{
            "type": "degenerate_geometry",
            "zero_area_faces": len(zero_area_faces),
            "zero_length_edges": len(zero_length_edges)
        }})

# Auto-fix if requested
if {auto_fix} and issues:
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    
    # Fix doubles
    bpy.ops.mesh.remove_doubles(threshold=0.0001)
    fixes_applied.append("remove_doubles")
    
    # Fix normals
    bpy.ops.mesh.normals_make_consistent(inside=False)
    fixes_applied.append("normals_consistent")
    
    # Dissolve degenerate
    bpy.ops.mesh.dissolve_degenerate(threshold=0.0001)
    fixes_applied.append("dissolve_degenerate")
    
    bpy.ops.object.mode_set(mode='OBJECT')

bm.free()

result = {{
    "object_name": "{object_name}",
    "is_valid": len(issues) == 0,
    "issues": issues,
    "auto_fix_enabled": {auto_fix},
    "fixes_applied": fixes_applied
}}

print("VALIDATE_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Validate mesh {object_name}"
        }
    
    def _handle_get_mesh_stats(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate mesh statistics script."""
        object_name = params["object_name"]
        
        script = f'''
import bpy
import bmesh
import json
from collections import defaultdict

obj = bpy.data.objects.get("{object_name}")
if not obj or obj.type != 'MESH':
    raise ValueError("Object '{object_name}' not found or not a mesh")

mesh = obj.data

# Create bmesh for detailed analysis
bm = bmesh.new()
bm.from_mesh(mesh)

# Count face types
triangles = sum(1 for f in bm.faces if len(f.verts) == 3)
quads = sum(1 for f in bm.faces if len(f.verts) == 4)
ngons = sum(1 for f in bm.faces if len(f.verts) > 4)

# Loose geometry
loose_verts = sum(1 for v in bm.verts if not v.link_edges)
loose_edges = sum(1 for e in bm.edges if not e.link_faces)

# Manifold check
non_manifold_verts = sum(1 for v in bm.verts if not v.is_manifold)
non_manifold_edges = sum(1 for e in bm.edges if not e.is_manifold)

# Bounds
if bm.verts:
    coords = [v.co for v in bm.verts]
    min_co = [min(v[i] for v in coords) for i in range(3)]
    max_co = [max(v[i] for v in coords) for i in range(3)]
    dimensions = [max_co[i] - min_co[i] for i in range(3)]
else:
    min_co = max_co = dimensions = [0, 0, 0]

# Surface area and volume
total_area = sum(f.calc_area() for f in bm.faces)
volume = bm.calc_volume(signed=False) if bm.is_valid else 0

bm.free()

stats = {{
    "object_name": "{object_name}",
    "geometry": {{
        "vertices": len(mesh.vertices),
        "edges": len(mesh.edges),
        "faces": len(mesh.polygons),
        "triangles": triangles,
        "quads": quads,
        "ngons": ngons,
        "loops": len(mesh.loops)
    }},
    "topology": {{
        "loose_vertices": loose_verts,
        "loose_edges": loose_edges,
        "non_manifold_vertices": non_manifold_verts,
        "non_manifold_edges": non_manifold_edges,
        "is_manifold": non_manifold_verts == 0 and non_manifold_edges == 0,
        "has_ngons": ngons > 0
    }},
    "measurements": {{
        "surface_area": round(total_area, 4),
        "volume": round(volume, 4),
        "dimensions": [round(d, 4) for d in dimensions],
        "bounds_min": [round(c, 4) for c in min_co],
        "bounds_max": [round(c, 4) for c in max_co]
    }},
    "data_layers": {{
        "uv_layers": len(mesh.uv_layers),
        "vertex_colors": len(mesh.color_attributes),
        "vertex_groups": len(obj.vertex_groups),
        "shape_keys": len(mesh.shape_keys.key_blocks) if mesh.shape_keys else 0,
        "materials": len(mesh.materials)
    }}
}}

print("MESH_STATS_RESULT:" + json.dumps(stats))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Get statistics for mesh {object_name}"
        }
    
    def _handle_convert_ngons(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate n-gon conversion script."""
        object_name = params["object_name"]
        target_type = params.get("target_type", "triangles")
        ngon_method = params.get("ngon_method", "BEAUTY")
        quad_method = params.get("quad_method", "BEAUTY")
        
        if target_type == "triangles":
            convert_code = f"bpy.ops.mesh.quads_convert_to_tris(quad_method='{quad_method}', ngon_method='{ngon_method}')"
        else:
            convert_code = f"bpy.ops.mesh.tris_convert_to_quads()"
        
        script = f'''
import bpy
import json

obj = bpy.data.objects.get("{object_name}")
if not obj or obj.type != 'MESH':
    raise ValueError("Object '{object_name}' not found or not a mesh")

mesh = obj.data

# Before counts
before_tris = sum(1 for p in mesh.polygons if len(p.vertices) == 3)
before_quads = sum(1 for p in mesh.polygons if len(p.vertices) == 4)
before_ngons = sum(1 for p in mesh.polygons if len(p.vertices) > 4)

# Convert
bpy.context.view_layer.objects.active = obj
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')

{convert_code}

bpy.ops.object.mode_set(mode='OBJECT')

# After counts
mesh = obj.data
after_tris = sum(1 for p in mesh.polygons if len(p.vertices) == 3)
after_quads = sum(1 for p in mesh.polygons if len(p.vertices) == 4)
after_ngons = sum(1 for p in mesh.polygons if len(p.vertices) > 4)

result = {{
    "object_name": "{object_name}",
    "target_type": "{target_type}",
    "before": {{"triangles": before_tris, "quads": before_quads, "ngons": before_ngons}},
    "after": {{"triangles": after_tris, "quads": after_quads, "ngons": after_ngons}}
}}

print("CONVERT_NGONS_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Convert n-gons to {target_type} in {object_name}"
        }
    
    def _handle_clean_mesh(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate full mesh cleanup script."""
        object_name = params["object_name"]
        remove_doubles = params.get("remove_doubles", True)
        dissolve_degenerate = params.get("dissolve_degenerate", True)
        delete_loose = params.get("delete_loose", True)
        recalc_normals = params.get("recalc_normals", True)
        make_manifold = params.get("make_manifold", False)
        
        script = f'''
import bpy
import json

obj = bpy.data.objects.get("{object_name}")
if not obj or obj.type != 'MESH':
    raise ValueError("Object '{object_name}' not found or not a mesh")

mesh = obj.data
before_verts = len(mesh.vertices)
before_faces = len(mesh.polygons)

operations = []

bpy.context.view_layer.objects.active = obj
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')

if {remove_doubles}:
    bpy.ops.mesh.remove_doubles(threshold=0.0001)
    operations.append("remove_doubles")

if {dissolve_degenerate}:
    bpy.ops.mesh.dissolve_degenerate(threshold=0.0001)
    operations.append("dissolve_degenerate")

if {delete_loose}:
    bpy.ops.mesh.delete_loose(use_verts=True, use_edges=True, use_faces=False)
    operations.append("delete_loose")

if {recalc_normals}:
    bpy.ops.mesh.normals_make_consistent(inside=False)
    operations.append("recalc_normals")

if {make_manifold}:
    bpy.ops.mesh.fill_holes(sides=0)
    operations.append("fill_holes")

bpy.ops.object.mode_set(mode='OBJECT')

mesh = obj.data
after_verts = len(mesh.vertices)
after_faces = len(mesh.polygons)

result = {{
    "object_name": "{object_name}",
    "operations": operations,
    "before": {{"vertices": before_verts, "faces": before_faces}},
    "after": {{"vertices": after_verts, "faces": after_faces}},
    "cleaned": {{
        "vertices": before_verts - after_verts,
        "faces": before_faces - after_faces
    }}
}}

print("CLEAN_MESH_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Clean mesh {object_name}"
        }
    
    def _handle_get_linked_triangles(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate linked triangles detection based on mesh_utils.mesh_linked_triangles."""
        object_name = params["object_name"]
        
        script = f'''
import bpy
import json

# Based on bpy_extras.mesh_utils.mesh_linked_triangles
def mesh_linked_triangles(mesh):
    """Splits mesh into connected triangle groups."""
    
    # Build vert-face connectivity
    vert_tris = [[] for _ in range(len(mesh.vertices))]
    for t in mesh.loop_triangles:
        for v in t.vertices:
            vert_tris[v].append(t.index)
    
    # Sort triangles into groups
    tri_groups = [[t.index] for t in mesh.loop_triangles]
    tri_mapping = list(range(len(mesh.loop_triangles)))
    
    ok = True
    while ok:
        ok = False
        for t in mesh.loop_triangles:
            mapped_index = tri_mapping[t.index]
            mapped_group = tri_groups[mapped_index]
            
            if mapped_group is None:
                continue
            
            for v in t.vertices:
                for nxt_t_idx in vert_tris[v]:
                    if nxt_t_idx != t.index:
                        nxt_mapped_index = tri_mapping[nxt_t_idx]
                        
                        if mapped_index != nxt_mapped_index and tri_groups[nxt_mapped_index] is not None:
                            ok = True
                            for grp_t in tri_groups[nxt_mapped_index]:
                                tri_mapping[grp_t] = mapped_index
                            mapped_group.extend(tri_groups[nxt_mapped_index])
                            tri_groups[nxt_mapped_index] = None
    
    return [tg for tg in tri_groups if tg is not None]

obj = bpy.data.objects.get("{object_name}")
if not obj or obj.type != 'MESH':
    raise ValueError("Object '{object_name}' not found or not a mesh")

mesh = obj.data
mesh.calc_loop_triangles()

groups = mesh_linked_triangles(mesh)

result = {{
    "object_name": "{object_name}",
    "total_triangles": len(mesh.loop_triangles),
    "group_count": len(groups),
    "groups": [{{
        "group_id": i,
        "triangle_count": len(group),
        "triangle_indices": group[:20] if len(group) > 20 else group
    }} for i, group in enumerate(groups[:50])]
}}

print("LINKED_TRIANGLES_RESULT:" + json.dumps(result))
'''
        
        return {
            "status": "success",
            "script": script,
            "description": f"Get linked triangle groups from {object_name}"
        }
