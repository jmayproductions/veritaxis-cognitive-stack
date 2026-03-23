# -*- coding: utf-8 -*-
"""
═══════════════════════════════════════════════════════════════════════════════
 HARDENING UTILITIES - Phase 1 Security Fixes
═══════════════════════════════════════════════════════════════════════════════
 Production-grade security, validation, and resource management utilities.
 Addresses 8 HIGH-priority security items from hardening analysis.
"""

import os
import re
import json
import subprocess
import signal
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from abc import ABC, abstractmethod
from datetime import datetime
from collections import defaultdict
from time import time


# ═══════════════════════════════════════════════════════════════════════════════
# 1. PATH VALIDATION & TRAVERSAL PROTECTION
# ═══════════════════════════════════════════════════════════════════════════════

class SecurePathValidator:
    """Validates and sanitizes file paths against traversal attacks."""
    
    def __init__(self, allowed_roots: Optional[List[str]] = None):
        """
        Initialize path validator.
        
        Args:
            allowed_roots: List of allowed root directories. If None, uses current directory.
        """
        self.allowed_roots = [Path(r).resolve() for r in (allowed_roots or ["."])]
        self.max_path_length = 4096  # Prevent overly long paths
    
    def validate_export_path(self, path: str) -> Path:
        """
        Validate export path is safe and within allowed directories.
        
        Args:
            path: Path to validate
            
        Returns:
            Validated Path object
            
        Raises:
            ValueError: If path is unsafe or outside allowed directories
        """
        if not path or not isinstance(path, str):
            raise ValueError(f"Invalid export path: {path!r}")
        
        if len(path) > self.max_path_length:
            raise ValueError(f"Path exceeds max length ({len(path)} > {self.max_path_length})")
        
        try:
            # Normalize and resolve to absolute path
            safe_path = Path(path).expanduser().resolve()
        except (ValueError, OSError, RuntimeError) as e:
            raise ValueError(f"Cannot resolve path {path!r}: {e}")
        
        # Check path is within allowed roots
        is_within_allowed = any(
            self._is_relative_to(safe_path, root)
            for root in self.allowed_roots
        )
        
        if not is_within_allowed:
            raise ValueError(
                f"Export path {safe_path} outside allowed directories: "
                f"{self.allowed_roots}"
            )
        
        # Check for suspicious patterns
        if any(pattern in safe_path.name for pattern in ["..", "~", "$", "`", ";"]):
            raise ValueError(f"Suspicious characters in path: {safe_path}")
        
        return safe_path
    
    def validate_import_path(self, path: str) -> Path:
        """
        Validate import path exists and is readable.
        
        Args:
            path: Path to validate
            
        Returns:
            Validated Path object
            
        Raises:
            ValueError: If path doesn't exist or isn't readable
        """
        safe_path = self.validate_export_path(path)  # Reuse traversal checks
        
        if not safe_path.exists():
            raise ValueError(f"Path does not exist: {safe_path}")
        
        if not os.access(safe_path, os.R_OK):
            raise ValueError(f"Path is not readable: {safe_path}")
        
        return safe_path
    
    @staticmethod
    def _is_relative_to(path: Path, root: Path) -> bool:
        """Check if path is relative to root (Python 3.9 compat)."""
        try:
            path.relative_to(root)
            return True
        except ValueError:
            return False


# ═══════════════════════════════════════════════════════════════════════════════
# 2. SUBPROCESS CODE INJECTION PROTECTION
# ═══════════════════════════════════════════════════════════════════════════════

class SafeScriptGenerator:
    """Generates subprocess scripts safely using JSON for data passing."""
    
    @staticmethod
    def generate_blender_script(commands: List[Dict], script_name: str = "blender_task") -> str:
        """
        Generate safe Blender Python script using JSON data.
        
        Uses JSON serialization instead of string interpolation to prevent
        code injection attacks.
        
        Args:
            commands: List of command dicts with blender operations
            script_name: Name for the script
            
        Returns:
            Safe Python script as string
        """
        # Serialize commands to JSON (safe from injection)
        commands_json = json.dumps(commands, indent=2, default=str)
        
        # Quote JSON to embed in Python string
        json_literal = json.dumps(commands_json)
        
        script = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Blender automation script: {script_name}
Auto-generated - DO NOT EDIT
"""

import json
import sys

try:
    import bpy
except ImportError:
    print("ERROR: Blender Python API not available", file=sys.stderr)
    sys.exit(1)

# All data passed safely via JSON (no string interpolation)
COMMANDS = json.loads({json_literal})

def execute_commands():
    """Execute all commands safely."""
    for i, cmd in enumerate(COMMANDS):
        try:
            cmd_type = cmd.get('type', 'unknown')
            
            if cmd_type == 'create_object':
                obj_type = cmd.get('object_type', '')
                name = cmd.get('name', f'Object_{{i}}')
                # Safe: all data from JSON, not interpolated
                bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
                context = bpy.context
                if context.object:
                    context.object.name = name
            
            elif cmd_type == 'load_file':
                filepath = cmd.get('filepath', '')
                if filepath:
                    bpy.ops.wm.open_mainfile(filepath=filepath)
            
            elif cmd_type == 'export':
                export_format = cmd.get('format', 'fbx')
                output_path = cmd.get('output_path', '')
                if output_path and export_format == 'fbx':
                    bpy.ops.export_scene.fbx(filepath=output_path)
            
            else:
                print(f"Unknown command type: {{cmd_type}}", file=sys.stderr)
        
        except Exception as e:
            print(f"ERROR executing command {{i}}: {{e}}", file=sys.stderr)
            sys.exit(1)

if __name__ == '__main__':
    execute_commands()
    print("SUCCESS", file=sys.stdout)
'''
        return script
    
    @staticmethod
    def generate_blender_export_script(export_data: Dict[str, Any]) -> str:
        """
        Generate safe Blender FBX export script.
        
        Args:
            export_data: Dict with object_names, output_path, settings, etc.
            
        Returns:
            Safe Blender Python export script
        """
        # Serialize all data to JSON (safe from injection)
        export_json = json.dumps(export_data, indent=2, default=str)
        json_literal = json.dumps(export_json)
        
        script = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Blender Unreal Engine FBX export
Auto-generated - DO NOT EDIT
"""

import json
import os
import sys

try:
    import bpy
except ImportError:
    print("ERROR: Blender Python API not available", file=sys.stderr)
    sys.exit(1)

# All export data passed safely via JSON (no string interpolation)
EXPORT_DATA = json.loads({json_literal})

def perform_export():
    """Execute FBX export with validated parameters."""
    object_names = EXPORT_DATA.get('object_names', [])
    output_path = EXPORT_DATA.get('output_path', '')
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Deselect all
    bpy.ops.object.select_all(action='DESELECT')
    
    # Select target objects
    for obj_name in object_names:
        obj = bpy.data.objects.get(obj_name)
        if obj:
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            
            # Also select armature if skeletal
            if obj.parent and obj.parent.type == 'ARMATURE':
                obj.parent.select_set(True)
                bpy.context.view_layer.objects.active = obj.parent
    
    # Build export parameters from validated data
    export_params = {{
        'filepath': output_path,
        'check_existing': False,
        'use_selection': True,
        'use_active_collection': False,
        
        # Scale and Transform
        'global_scale': EXPORT_DATA.get('global_scale', 1.0),
        'apply_unit_scale': EXPORT_DATA.get('apply_unit_scale', True),
        'apply_scale_options': EXPORT_DATA.get('apply_scale_options', 'FBX_ALL'),
        'use_space_transform': EXPORT_DATA.get('use_space_transform', False),
        'bake_space_transform': EXPORT_DATA.get('bake_space_transform', False),
        'axis_forward': EXPORT_DATA.get('axis_forward', '-Y'),
        'axis_up': EXPORT_DATA.get('axis_up', 'Z'),
        
        # Mesh Options
        'use_mesh_modifiers': EXPORT_DATA.get('use_mesh_modifiers', True),
        'use_mesh_modifiers_render': EXPORT_DATA.get('use_mesh_modifiers_render', True),
        'mesh_smooth_type': EXPORT_DATA.get('mesh_smooth_type', 'FACE'),
        'use_subsurf': EXPORT_DATA.get('use_subsurf', False),
        'use_mesh_edges': EXPORT_DATA.get('use_mesh_edges', False),
        'use_tspace': EXPORT_DATA.get('use_tspace', True),
        'use_triangles': EXPORT_DATA.get('use_triangles', False),
        
        # Armature Options
        'add_leaf_bones': EXPORT_DATA.get('add_leaf_bones', False),
        'primary_bone_axis': EXPORT_DATA.get('primary_bone_axis', 'Y'),
        'secondary_bone_axis': EXPORT_DATA.get('secondary_bone_axis', 'X'),
        'use_armature_deform_only': EXPORT_DATA.get('use_armature_deform_only', False),
        'armature_nodetype': 'NULL',
        
        # Animation
        'bake_anim': EXPORT_DATA.get('bake_anim', False),
        'bake_anim_use_all_bones': EXPORT_DATA.get('bake_anim_use_all_bones', True),
        'bake_anim_use_nla_strips': False,
        'bake_anim_use_all_actions': False,
        'bake_anim_force_startend_keying': True,
        'bake_anim_step': EXPORT_DATA.get('bake_anim_step', 1),
        'bake_anim_simplify_factor': EXPORT_DATA.get('bake_anim_simplify_factor', 0.0),
        
        # Other
        'use_custom_props': True,
        'path_mode': 'AUTO',
        'embed_textures': False,
        'batch_mode': 'OFF',
        'use_metadata': True,
        'object_types': set(EXPORT_DATA.get('object_types', ['MESH'])),
    }}
    
    # Version-specific params
    if bpy.app.version >= (3, 4, 0):
        export_params['colors_type'] = 'SRGB'
    
    if bpy.app.version >= (3, 5, 0):
        export_params['prioritize_active_color'] = False
    
    # Execute export
    try:
        bpy.ops.export_scene.fbx(**export_params)
        
        result = {{
            "status": "success",
            "output_path": output_path,
            "exported_objects": object_names,
            "preset": EXPORT_DATA.get('preset', 'ue5_standard'),
            "asset_type": EXPORT_DATA.get('asset_type', 'static_mesh'),
            "file_size_bytes": os.path.getsize(output_path) if os.path.exists(output_path) else 0
        }}
    except Exception as e:
        result = {{
            "status": "error",
            "error": str(e),
            "output_path": output_path
        }}
    
    print("UNREAL_EXPORT_RESULT:" + json.dumps(result))

if __name__ == '__main__':
    perform_export()
'''
        return script

    @staticmethod
    def generate_unreal_script(imports):
        """
        Generate safe Unreal Python script.
        
        Args:
            imports: List of asset import specs
            
        Returns:
            Safe UE Python script
        """
        imports_json = json.dumps(imports, indent=2, default=str)
        json_literal = json.dumps(imports_json)
        
        script = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unreal Engine asset import script
Auto-generated - DO NOT EDIT
"""

import json

try:
    import unreal
except ImportError:
    print("ERROR: Unreal Python API not available")
    exit(1)

# All asset data passed safely via JSON
ASSET_IMPORTS = json.loads({json_literal})

def import_assets():
    """Import all assets safely."""
    lib = unreal.EditorAssetLibrary()
    
    for import_spec in ASSET_IMPORTS:
        asset_path = import_spec.get('asset_path', '')
        if not asset_path:
            continue
        
        try:
            # All data from JSON, not interpolated
            loaded = lib.load_asset(asset_path)
            if loaded:
                print(f"Imported: {{asset_path}}")
        except Exception as e:
            print(f"Failed to import {{asset_path}}: {{e}}")

if __name__ == '__main__':
    import_assets()
'''
        return script


# ═══════════════════════════════════════════════════════════════════════════════
# 3. PARAMETER BOUNDS & RESOURCE EXHAUSTION PROTECTION
# ═══════════════════════════════════════════════════════════════════════════════

class BoundedParameterValidator:
    """Validates parameters against bounds to prevent resource exhaustion."""
    
    # Define resource bounds
    BOUNDS = {
        # Terrain generation
        "subdivisions": {"min": 32, "max": 1024, "type": int},
        "octaves": {"min": 1, "max": 8, "type": int},
        "amplitude": {"min": 0.01, "max": 10.0, "type": float},
        "frequency": {"min": 0.1, "max": 10.0, "type": float},
        
        # Mesh operations
        "decimate_ratio": {"min": 0.01, "max": 1.0, "type": float},
        "voxel_size": {"min": 0.001, "max": 10.0, "type": float},
        
        # Export settings
        "global_scale": {"min": 0.001, "max": 100.0, "type": float},
        "lod_count": {"min": 1, "max": 5, "type": int},
        "uv_margin": {"min": 0.0, "max": 1.0, "type": float},
        
        # Counts and iterations
        "count": {"min": 1, "max": 10000, "type": int},
        "iterations": {"min": 1, "max": 1000, "type": int},
        "samples": {"min": 1, "max": 10000, "type": int},
    }
    
    @classmethod
    def validate_parameter(cls, param_name: str, value: Any) -> Any:
        """
        Validate single parameter against bounds.
        
        Args:
            param_name: Parameter name
            value: Parameter value
            
        Returns:
            Validated (potentially adjusted) value
            
        Raises:
            ValueError: If value is out of bounds
        """
        if param_name not in cls.BOUNDS:
            return value  # No bounds defined, pass through
        
        bounds = cls.BOUNDS[param_name]
        expected_type = bounds.get("type", type(value))
        
        # Type check
        if not isinstance(value, expected_type):
            try:
                value = expected_type(value)
            except (ValueError, TypeError) as e:
                raise ValueError(
                    f"Parameter {param_name} cannot convert {value!r} "
                    f"to {expected_type.__name__}: {e}"
                )
        
        # Bounds check
        min_val = bounds.get("min")
        max_val = bounds.get("max")
        
        if min_val is not None and value < min_val:
            raise ValueError(
                f"Parameter {param_name}={value} below minimum {min_val}"
            )
        
        if max_val is not None and value > max_val:
            raise ValueError(
                f"Parameter {param_name}={value} exceeds maximum {max_val}"
            )
        
        return value
    
    @classmethod
    def validate_parameters(cls, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate all parameters in dictionary.
        
        Args:
            params: Parameter dictionary
            
        Returns:
            Validated parameters
            
        Raises:
            ValueError: If any parameter is invalid
        """
        validated = {}
        errors = []
        
        for param_name, value in params.items():
            try:
                validated[param_name] = cls.validate_parameter(param_name, value)
            except ValueError as e:
                errors.append(str(e))
        
        if errors:
            raise ValueError(f"Parameter validation failed:\n" + "\n".join(errors))
        
        return validated
    
    @classmethod
    def estimate_memory_usage(cls, params: Dict[str, Any]) -> float:
        """
        Estimate memory usage for operation based on parameters.
        
        Args:
            params: Operation parameters
            
        Returns:
            Estimated memory in MB
        """
        # Estimate for terrain generation
        if "subdivisions" in params and "octaves" in params:
            subdiv = params["subdivisions"]
            octaves = params["octaves"]
            
            # Each vertex: 4 floats (x,y,z,h) = 16 bytes
            # Times octaves for multi-scale storage
            bytes_per_vertex = 16 * octaves
            total_bytes = (subdiv ** 2) * bytes_per_vertex
            
            return total_bytes / (1024 * 1024)  # Convert to MB
        
        return 0.0


# ═══════════════════════════════════════════════════════════════════════════════
# 4. UNIFIED INPUT VALIDATION FOR MESH OPERATIONS
# ═══════════════════════════════════════════════════════════════════════════════

class MeshObjectValidator:
    """Validates mesh objects before operations."""
    
    @staticmethod
    def validate_mesh_object(obj_name: str) -> Dict[str, Any]:
        """
        Validate mesh object exists and is valid.
        
        Args:
            obj_name: Object name to validate
            
        Returns:
            Validation result dict with object reference
            
        Raises:
            ValueError: If object is invalid
        """
        # Check name is valid string
        if not obj_name or not isinstance(obj_name, str):
            raise ValueError(
                f"Invalid object name: {obj_name!r} (must be non-empty string)"
            )
        
        if len(obj_name) > 64:
            raise ValueError(f"Object name too long: {len(obj_name)} chars")
        
        try:
            import bpy
        except ImportError:
            raise RuntimeError("Blender Python API not available")
        
        # Check object exists
        if obj_name not in bpy.data.objects:
            available = list(bpy.data.objects.keys())[:5]
            raise ValueError(
                f"Object '{obj_name}' not found. "
                f"Available objects: {available}..."
            )
        
        obj = bpy.data.objects[obj_name]
        
        # Check is mesh
        if not hasattr(obj, "data") or not isinstance(obj.data, bpy.types.Mesh):
            raise TypeError(
                f"Object '{obj_name}' is not a mesh (type: {type(obj.data).__name__})"
            )
        
        # Check mesh has data
        mesh = obj.data
        if len(mesh.vertices) == 0:
            raise ValueError(f"Mesh '{obj_name}' has no vertices")
        
        if len(mesh.polygons) == 0:
            raise ValueError(f"Mesh '{obj_name}' has no faces")
        
        return {
            "object": obj,
            "mesh": mesh,
            "vertex_count": len(mesh.vertices),
            "face_count": len(mesh.polygons),
            "valid": True
        }
    
    @staticmethod
    def validate_mesh_list(object_names: List[str], max_count: int = 100) -> List[Dict]:
        """
        Validate multiple mesh objects.
        
        Args:
            object_names: List of object names
            max_count: Maximum meshes to validate
            
        Returns:
            List of validation results
            
        Raises:
            ValueError: If validation fails
        """
        if not isinstance(object_names, list):
            raise ValueError(f"Expected list of names, got {type(object_names)}")
        
        if len(object_names) > max_count:
            raise ValueError(
                f"Too many objects: {len(object_names)} > {max_count} max"
            )
        
        results = []
        errors = []
        
        for obj_name in object_names:
            try:
                result = MeshObjectValidator.validate_mesh_object(obj_name)
                results.append(result)
            except (ValueError, TypeError) as e:
                errors.append((obj_name, str(e)))
        
        if errors:
            error_msg = "\n".join(f"  {name}: {err}" for name, err in errors)
            raise ValueError(f"Mesh validation failed:\n{error_msg}")
        
        return results


# ═══════════════════════════════════════════════════════════════════════════════
# 5. RATE LIMITING & THROTTLING
# ═══════════════════════════════════════════════════════════════════════════════

class RateLimiter:
    """Rate limiting for operations to prevent resource exhaustion."""
    
    def __init__(self, max_per_second: float = 10.0):
        """
        Initialize rate limiter.
        
        Args:
            max_per_second: Maximum operations per second
        """
        self.max_per_second = max_per_second
        self.min_interval = 1.0 / max_per_second
        self.user_timestamps = defaultdict(list)  # user_id -> [timestamps]
        self.window_size = 60  # 60 second rolling window
    
    def check_rate_limit(self, user_id: str = "default") -> Tuple[bool, Optional[str]]:
        """
        Check if operation is within rate limit.
        
        Args:
            user_id: User identifier for rate limiting
            
        Returns:
            Tuple of (allowed, error_message)
        """
        now = time()
        timestamps = self.user_timestamps[user_id]
        
        # Remove old timestamps outside window
        self.user_timestamps[user_id] = [
            ts for ts in timestamps 
            if now - ts < self.window_size
        ]
        
        # Check count in window
        recent_count = len(self.user_timestamps[user_id])
        max_in_window = int(self.max_per_second * self.window_size)
        
        if recent_count >= max_in_window:
            # Calculate retry time
            oldest = min(self.user_timestamps[user_id])
            retry_time = oldest + self.window_size - now
            
            return False, (
                f"Rate limit exceeded ({recent_count}/{max_in_window} ops). "
                f"Retry after {retry_time:.1f}s"
            )
        
        # Record this operation
        self.user_timestamps[user_id].append(now)
        return True, None


# ═══════════════════════════════════════════════════════════════════════════════
# 6. CRS CODE VALIDATION FOR GIS OPERATIONS
# ═══════════════════════════════════════════════════════════════════════════════

class GISCoordinateValidator:
    """Validates GIS coordinate systems and CRS codes."""
    
    # Whitelist of valid EPSG codes
    VALID_EPSG_CODES = {
        4326, 3857,  # WGS84, Web Mercator
        32633, 32634, 32635,  # UTM zones
        25832, 25833,  # ETRS89
    }
    
    # Common projection aliases (keys must be uppercase for .upper() lookup)
    PROJECTION_ALIASES = {
        "WGS84": "EPSG:4326",
        "WEBMERCATOR": "EPSG:3857",
        "UTM33N": "EPSG:32633",
        "ETRS89": "EPSG:25832",
    }
    
    @classmethod
    def validate_crs_code(cls, crs_code: str) -> str:
        """
        Validate CRS code is safe and valid.
        
        Args:
            crs_code: CRS code to validate (e.g., "EPSG:4326")
            
        Returns:
            Validated CRS code
            
        Raises:
            ValueError: If CRS code is invalid
        """
        if not crs_code or not isinstance(crs_code, str):
            raise ValueError(f"Invalid CRS code: {crs_code!r}")
        
        crs_code = str(crs_code).strip().upper()
        
        # Check aliases first
        if crs_code in cls.PROJECTION_ALIASES:
            return cls.PROJECTION_ALIASES[crs_code]
        
        # Validate EPSG format: "EPSG:####"
        epsg_pattern = re.compile(r'^EPSG:(\d{4,6})$')
        match = epsg_pattern.match(crs_code)
        
        if not match:
            raise ValueError(
                f"Invalid CRS format: {crs_code}. "
                f"Must be EPSG:#### or known projection"
            )
        
        epsg_num = int(match.group(1))
        
        # Check EPSG number is in valid range
        if epsg_num < 1000 or epsg_num > 999999:
            raise ValueError(f"EPSG code {epsg_num} out of valid range (1000-999999)")
        
        return crs_code
    
    @staticmethod
    def validate_coordinates(lat: float, lon: float) -> Tuple[float, float]:
        """
        Validate latitude/longitude coordinates.
        
        Args:
            lat: Latitude
            lon: Longitude
            
        Returns:
            Tuple of validated (lat, lon)
            
        Raises:
            ValueError: If coordinates are invalid
        """
        try:
            lat = float(lat)
            lon = float(lon)
        except (ValueError, TypeError) as e:
            raise ValueError(f"Invalid coordinates: {e}")
        
        if not (-90 <= lat <= 90):
            raise ValueError(f"Latitude {lat} out of range [-90, 90]")
        
        if not (-180 <= lon <= 180):
            raise ValueError(f"Longitude {lon} out of range [-180, 180]")
        
        return lat, lon


# ═══════════════════════════════════════════════════════════════════════════════
# 7. SUBPROCESS TIMEOUT PROTECTION
# ═══════════════════════════════════════════════════════════════════════════════

class SafeSubprocessExecutor:
    """Executes subprocesses with timeout and resource protection."""
    
    DEFAULT_TIMEOUT = 300.0  # 5 minutes
    MAX_TIMEOUT = 3600.0  # 1 hour
    
    @classmethod
    def execute_with_timeout(
        cls,
        command: List[str],
        timeout_seconds: float = DEFAULT_TIMEOUT,
        capture_output: bool = True,
        env: Optional[Dict] = None
    ) -> Tuple[str, str, int]:
        """
        Execute subprocess with timeout protection.
        
        Args:
            command: Command and arguments as list
            timeout_seconds: Execution timeout in seconds
            capture_output: Capture stdout/stderr
            env: Environment variables
            
        Returns:
            Tuple of (stdout, stderr, returncode)
            
        Raises:
            ValueError: If timeout is invalid
            RuntimeError: If execution fails or times out
        """
        # Validate timeout
        if timeout_seconds <= 0:
            raise ValueError(f"Timeout must be positive, got {timeout_seconds}")
        
        if timeout_seconds > cls.MAX_TIMEOUT:
            raise ValueError(
                f"Timeout {timeout_seconds}s exceeds max {cls.MAX_TIMEOUT}s"
            )
        
        # Validate command
        if not command or not isinstance(command, list):
            raise ValueError(f"Invalid command: {command}")
        
        try:
            proc = subprocess.Popen(
                command,
                stdout=subprocess.PIPE if capture_output else None,
                stderr=subprocess.PIPE if capture_output else None,
                text=True,
                env=env
            )
            
            try:
                stdout, stderr = proc.communicate(timeout=timeout_seconds)
                return stdout or "", stderr or "", proc.returncode
            
            except subprocess.TimeoutExpired:
                # Kill process on timeout
                proc.kill()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    # Force kill if necessary
                    if hasattr(signal, 'SIGKILL'):
                        os.kill(proc.pid, signal.SIGKILL)
                
                raise RuntimeError(
                    f"Subprocess timeout after {timeout_seconds}s. "
                    f"Command: {command[0]}"
                )
        
        except Exception as e:
            raise RuntimeError(f"Subprocess execution failed: {e}")


# ═══════════════════════════════════════════════════════════════════════════════
# 8. COMPREHENSIVE HARDENING WRAPPER
# ═══════════════════════════════════════════════════════════════════════════════

class HardeningManager:
    """
    Central hardening manager combining all security checks.
    
    Provides unified interface for all Phase 1 hardening features.
    """
    
    def __init__(self, allowed_roots: Optional[List[str]] = None):
        """Initialize hardening manager."""
        self.path_validator = SecurePathValidator(allowed_roots)
        self.param_validator = BoundedParameterValidator()
        self.rate_limiter = RateLimiter()
        self.gis_validator = GISCoordinateValidator()
    
    def validate_export_operation(
        self,
        output_path: str,
        params: Dict[str, Any],
        user_id: str = "default"
    ) -> Tuple[bool, str]:
        """
        Validate complete export operation.
        
        Performs:
        1. Rate limiting
        2. Path validation
        3. Parameter bounds checking
        4. Memory estimation
        
        Args:
            output_path: Export destination path
            params: Operation parameters
            user_id: User identifier for rate limiting
            
        Returns:
            Tuple of (valid, message)
        """
        # Check rate limit
        allowed, error = self.rate_limiter.check_rate_limit(user_id)
        if not allowed:
            return False, error
        
        # Validate path
        try:
            self.path_validator.validate_export_path(output_path)
        except ValueError as e:
            return False, f"Path validation failed: {e}"
        
        # Validate parameters
        try:
            self.param_validator.validate_parameters(params)
        except ValueError as e:
            return False, f"Parameter validation failed: {e}"
        
        # Estimate memory
        estimated_mb = self.param_validator.estimate_memory_usage(params)
        if estimated_mb > 2000:  # 2GB limit
            return False, f"Estimated memory usage {estimated_mb:.0f}MB exceeds 2GB limit"
        
        return True, "All validations passed"


# Export for use in modules
__all__ = [
    "SecurePathValidator",
    "SafeScriptGenerator",
    "BoundedParameterValidator",
    "MeshObjectValidator",
    "RateLimiter",
    "GISCoordinateValidator",
    "SafeSubprocessExecutor",
    "HardeningManager",
]
