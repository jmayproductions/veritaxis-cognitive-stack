"""
CommandProtocol - MaySkull ↔ Blender Agent Communication
=========================================================

Defines the structured communication protocol between MaySkull LLM
orchestration layer and the Blender Agent.

All commands use JSON-serializable dictionaries.
"""

import json
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, field, asdict
from enum import Enum
from datetime import datetime


class CommandType(Enum):
    """Categories of commands"""
    SCENE = "scene"
    OBJECT = "object"
    GEOMETRY = "geometry"
    MATERIAL = "material"
    ANIMATION = "animation"
    CAMERA = "camera"
    RENDER = "render"
    EXPORT = "export"
    DATASET = "dataset"
    QUERY = "query"
    SYSTEM = "system"


class Priority(Enum):
    """Command execution priority"""
    LOW = 0
    NORMAL = 1
    HIGH = 2
    CRITICAL = 3


@dataclass
class CommandEnvelope:
    """
    Standard envelope for all MaySkull → Blender commands.
    
    This is the primary data structure for LLM-to-agent communication.
    """
    # Required fields
    command: str                    # Command name (e.g., "create_cube", "render_frame")
    module: str                     # Target module (e.g., "scene", "render")
    params: Dict[str, Any]          # Command-specific parameters
    
    # Optional fields
    command_id: Optional[str] = None          # Unique ID (auto-generated if None)
    session_id: Optional[str] = None          # Session for grouping related commands
    priority: Priority = Priority.NORMAL
    timeout_ms: int = 300000                  # 5 minute default
    retry_count: int = 0                      # Number of retries on failure
    
    # Context
    blend_file: Optional[str] = None          # .blend file to operate on
    parent_command: Optional[str] = None      # For chained commands
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    
    def to_dict(self) -> Dict:
        """Convert to JSON-serializable dict"""
        d = asdict(self)
        d['priority'] = self.priority.value
        return d
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'CommandEnvelope':
        """Create from dict"""
        if 'priority' in data:
            data['priority'] = Priority(data['priority'])
        return cls(**data)
    
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), indent=2)


@dataclass
class ResponseEnvelope:
    """
    Standard envelope for Blender → MaySkull responses.
    """
    # Required fields
    command_id: str
    success: bool
    
    # Result data
    result: Optional[Any] = None
    error: Optional[str] = None
    error_code: Optional[str] = None
    
    # Artifacts produced
    artifacts: List[str] = field(default_factory=list)
    
    # Performance metrics
    duration_ms: float = 0.0
    memory_mb: float = 0.0
    
    # State after execution
    scene_state: Optional[Dict] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ResponseEnvelope':
        return cls(**data)
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2)


class CommandProtocol:
    """
    Protocol handler for command validation and transformation.
    """
    
    # Command schema registry
    COMMAND_SCHEMAS: Dict[str, Dict] = {
        # ═══════════════════════════════════════════════════════════════
        # SCENE COMMANDS
        # ═══════════════════════════════════════════════════════════════
        "create_scene": {
            "module": "scene",
            "params": {
                "name": {"type": "string", "required": True},
                "clear_existing": {"type": "boolean", "default": True},
                "world_color": {"type": "array", "items": "float", "length": 4, "required": False},
            },
            "outputs": ["scene_name", "object_count"]
        },
        
        "set_scene_units": {
            "module": "scene",
            "params": {
                "unit_system": {"type": "string", "enum": ["METRIC", "IMPERIAL", "NONE"], "default": "METRIC"},
                "length_unit": {"type": "string", "default": "METERS"},
                "scale_length": {"type": "float", "default": 1.0}
            }
        },
        
        # ═══════════════════════════════════════════════════════════════
        # OBJECT COMMANDS
        # ═══════════════════════════════════════════════════════════════
        "create_primitive": {
            "module": "scene",
            "params": {
                "primitive_type": {"type": "string", "enum": ["CUBE", "SPHERE", "CYLINDER", "CONE", "TORUS", "PLANE", "CIRCLE", "GRID"], "required": True},
                "name": {"type": "string", "required": False},
                "location": {"type": "array", "items": "float", "length": 3, "default": [0, 0, 0]},
                "rotation": {"type": "array", "items": "float", "length": 3, "default": [0, 0, 0]},
                "scale": {"type": "array", "items": "float", "length": 3, "default": [1, 1, 1]},
                "size": {"type": "float", "default": 1.0}
            },
            "outputs": ["object_name", "object_id"]
        },
        
        "transform_object": {
            "module": "scene",
            "params": {
                "object_name": {"type": "string", "required": True},
                "location": {"type": "array", "items": "float", "length": 3, "required": False},
                "rotation": {"type": "array", "items": "float", "length": 3, "required": False},
                "scale": {"type": "array", "items": "float", "length": 3, "required": False},
                "relative": {"type": "boolean", "default": False}
            }
        },
        
        "delete_object": {
            "module": "scene",
            "params": {
                "object_name": {"type": "string", "required": True},
                "delete_children": {"type": "boolean", "default": True}
            }
        },
        
        # ═══════════════════════════════════════════════════════════════
        # GEOMETRY NODES COMMANDS
        # ═══════════════════════════════════════════════════════════════
        "create_geometry_node_tree": {
            "module": "geometry_nodes",
            "params": {
                "name": {"type": "string", "required": True},
                "target_object": {"type": "string", "required": True},
                "nodes": {"type": "array", "items": "object", "required": True}
            }
        },
        
        "add_geometry_node": {
            "module": "geometry_nodes",
            "params": {
                "tree_name": {"type": "string", "required": True},
                "node_type": {"type": "string", "required": True},
                "name": {"type": "string", "required": False},
                "location": {"type": "array", "items": "float", "length": 2, "default": [0, 0]},
                "inputs": {"type": "object", "required": False},
            }
        },
        
        # ═══════════════════════════════════════════════════════════════
        # MATERIAL COMMANDS
        # ═══════════════════════════════════════════════════════════════
        "create_material": {
            "module": "material",
            "params": {
                "name": {"type": "string", "required": True},
                "base_color": {"type": "array", "items": "float", "length": 4, "default": [0.8, 0.8, 0.8, 1.0]},
                "metallic": {"type": "float", "min": 0, "max": 1, "default": 0.0},
                "roughness": {"type": "float", "min": 0, "max": 1, "default": 0.5},
                "emission": {"type": "array", "items": "float", "length": 4, "required": False},
                "use_nodes": {"type": "boolean", "default": True}
            },
            "outputs": ["material_name"]
        },
        
        "assign_material": {
            "module": "material",
            "params": {
                "object_name": {"type": "string", "required": True},
                "material_name": {"type": "string", "required": True},
                "slot_index": {"type": "integer", "default": 0}
            }
        },
        
        "create_shader_node": {
            "module": "material",
            "params": {
                "material_name": {"type": "string", "required": True},
                "node_type": {"type": "string", "required": True},
                "name": {"type": "string", "required": False},
                "location": {"type": "array", "items": "float", "length": 2, "default": [0, 0]},
                "properties": {"type": "object", "required": False}
            }
        },
        
        # ═══════════════════════════════════════════════════════════════
        # ANIMATION COMMANDS
        # ═══════════════════════════════════════════════════════════════
        "set_keyframe": {
            "module": "animation",
            "params": {
                "object_name": {"type": "string", "required": True},
                "frame": {"type": "integer", "required": True},
                "data_path": {"type": "string", "required": True},
                "value": {"type": "any", "required": True},
                "interpolation": {"type": "string", "enum": ["CONSTANT", "LINEAR", "BEZIER"], "default": "BEZIER"}
            }
        },
        
        "create_action": {
            "module": "animation",
            "params": {
                "name": {"type": "string", "required": True},
                "frame_start": {"type": "integer", "default": 1},
                "frame_end": {"type": "integer", "default": 250},
                "loop": {"type": "boolean", "default": False}
            }
        },
        
        "bake_animation": {
            "module": "animation",
            "params": {
                "object_name": {"type": "string", "required": True},
                "frame_start": {"type": "integer", "required": True},
                "frame_end": {"type": "integer", "required": True},
                "step": {"type": "integer", "default": 1}
            }
        },
        
        # ═══════════════════════════════════════════════════════════════
        # CAMERA COMMANDS
        # ═══════════════════════════════════════════════════════════════
        "create_camera": {
            "module": "camera_array",
            "params": {
                "name": {"type": "string", "default": "Camera"},
                "location": {"type": "array", "items": "float", "length": 3, "default": [0, -10, 5]},
                "rotation": {"type": "array", "items": "float", "length": 3, "default": [1.1, 0, 0]},
                "lens": {"type": "float", "default": 50.0},
                "sensor_width": {"type": "float", "default": 36.0},
                "clip_start": {"type": "float", "default": 0.1},
                "clip_end": {"type": "float", "default": 1000.0}
            }
        },
        
        "create_camera_array": {
            "module": "camera_array",
            "params": {
                "preset": {"type": "string", "enum": ["ISOMETRIC_8", "ISOMETRIC_16", "TOP_DOWN", "SIDE_SCROLL", "ORBITAL_32", "CUSTOM"], "required": True},
                "target": {"type": "array", "items": "float", "length": 3, "default": [0, 0, 0]},
                "distance": {"type": "float", "default": 10.0},
                "custom_angles": {"type": "array", "items": "object", "required": False}
            },
            "outputs": ["camera_names", "camera_count"]
        },
        
        "set_active_camera": {
            "module": "camera_array",
            "params": {
                "camera_name": {"type": "string", "required": True}
            }
        },
        
        # ═══════════════════════════════════════════════════════════════
        # RENDER COMMANDS
        # ═══════════════════════════════════════════════════════════════
        "configure_render": {
            "module": "render",
            "params": {
                "engine": {"type": "string", "enum": ["CYCLES", "EEVEE", "WORKBENCH"], "default": "CYCLES"},
                "device": {"type": "string", "enum": ["GPU", "CPU"], "default": "GPU"},
                "samples": {"type": "integer", "default": 128},
                "resolution_x": {"type": "integer", "default": 1920},
                "resolution_y": {"type": "integer", "default": 1080},
                "resolution_percentage": {"type": "integer", "min": 1, "max": 100, "default": 100},
                "film_transparent": {"type": "boolean", "default": True}
            }
        },
        
        "render_frame": {
            "module": "render",
            "params": {
                "output_path": {"type": "string", "required": True},
                "frame": {"type": "integer", "default": 1},
                "format": {"type": "string", "enum": ["PNG", "JPEG", "TIFF", "EXR", "BMP"], "default": "PNG"},
                "color_depth": {"type": "integer", "enum": [8, 16, 32], "default": 8}
            },
            "outputs": ["output_file", "render_time_seconds"]
        },
        
        "render_animation": {
            "module": "render",
            "params": {
                "output_dir": {"type": "string", "required": True},
                "frame_start": {"type": "integer", "required": True},
                "frame_end": {"type": "integer", "required": True},
                "format": {"type": "string", "enum": ["PNG", "JPEG", "FFMPEG"], "default": "PNG"},
                "fps": {"type": "integer", "default": 24}
            },
            "outputs": ["output_files", "frame_count", "total_time_seconds"]
        },
        
        # ═══════════════════════════════════════════════════════════════
        # EXPORT COMMANDS
        # ═══════════════════════════════════════════════════════════════
        "export_scene": {
            "module": "export",
            "params": {
                "output_path": {"type": "string", "required": True},
                "format": {"type": "string", "enum": ["FBX", "GLTF", "OBJ", "USD", "ABC", "STL"], "required": True},
                "selection_only": {"type": "boolean", "default": False},
                "apply_modifiers": {"type": "boolean", "default": True}
            }
        },
        
        "export_spritesheet": {
            "module": "export",
            "params": {
                "output_path": {"type": "string", "required": True},
                "columns": {"type": "integer", "default": 8},
                "frame_width": {"type": "integer", "required": True},
                "frame_height": {"type": "integer", "required": True},
                "frames": {"type": "array", "items": "string", "required": True}
            }
        },
        
        # ═══════════════════════════════════════════════════════════════
        # DATASET COMMANDS
        # ═══════════════════════════════════════════════════════════════
        "generate_pose_dataset": {
            "module": "dataset_capture",
            "params": {
                "armature_name": {"type": "string", "required": True},
                "output_dir": {"type": "string", "required": True},
                "poses": {"type": "array", "items": "object", "required": True},
                "camera_angles": {"type": "array", "items": "object", "required": True},
                "render_settings": {"type": "object", "required": False}
            },
            "outputs": ["image_count", "metadata_file", "output_files"]
        },
        
        "generate_animation_dataset": {
            "module": "dataset_capture",
            "params": {
                "action_name": {"type": "string", "required": True},
                "output_dir": {"type": "string", "required": True},
                "frame_start": {"type": "integer", "required": True},
                "frame_end": {"type": "integer", "required": True},
                "camera_angles": {"type": "array", "items": "object", "required": True},
                "export_formats": {"type": "array", "items": "string", "default": ["PNG", "GIF"]}
            }
        },
        
        # ═══════════════════════════════════════════════════════════════
        # QUERY COMMANDS
        # ═══════════════════════════════════════════════════════════════
        "query_scene": {
            "module": "scene",
            "params": {
                "include_objects": {"type": "boolean", "default": True},
                "include_materials": {"type": "boolean", "default": True},
                "include_cameras": {"type": "boolean", "default": True}
            },
            "outputs": ["scene_data"]
        },
        
        "query_object": {
            "module": "scene",
            "params": {
                "object_name": {"type": "string", "required": True},
                "include_mesh_stats": {"type": "boolean", "default": False},
                "include_modifiers": {"type": "boolean", "default": True}
            },
            "outputs": ["object_data"]
        },
        
        # ═══════════════════════════════════════════════════════════════
        # VALIDATION COMMANDS
        # ═══════════════════════════════════════════════════════════════
        "validate_scene": {
            "module": "validation",
            "params": {
                "checks": {"type": "array", "items": "string", "default": ["all"]}
            },
            "outputs": ["validation_results", "issues", "warnings"]
        },
        
        "validate_render": {
            "module": "validation",
            "params": {
                "image_path": {"type": "string", "required": True},
                "expected_resolution": {"type": "array", "items": "integer", "length": 2, "required": False},
                "check_transparency": {"type": "boolean", "default": False}
            }
        }
    }
    
    @classmethod
    def validate_command(cls, envelope: Union[Dict, CommandEnvelope]) -> Dict:
        """
        Validate a command against its schema.
        
        Args:
            envelope: Command envelope to validate
            
        Returns:
            Dict with 'valid' bool and 'errors' list
        """
        if isinstance(envelope, CommandEnvelope):
            envelope = envelope.to_dict()
        
        errors = []
        
        # Check required top-level fields
        if 'command' not in envelope:
            errors.append("Missing required field: 'command'")
        if 'module' not in envelope:
            errors.append("Missing required field: 'module'")
        if 'params' not in envelope:
            errors.append("Missing required field: 'params'")
            
        if errors:
            return {"valid": False, "errors": errors}
        
        command = envelope['command']
        
        # Check if command is known
        if command not in cls.COMMAND_SCHEMAS:
            return {"valid": True, "warnings": [f"Unknown command: {command} (will attempt execution)"]}
        
        schema = cls.COMMAND_SCHEMAS[command]
        params = envelope.get('params', {})
        
        # Validate parameters
        for param_name, param_spec in schema.get('params', {}).items():
            if param_spec.get('required', False) and param_name not in params:
                errors.append(f"Missing required parameter: {param_name}")
                continue
            
            if param_name in params:
                value = params[param_name]
                
                # Type validation
                expected_type = param_spec.get('type')
                if expected_type == 'string' and not isinstance(value, str):
                    errors.append(f"Parameter '{param_name}' must be string")
                elif expected_type == 'integer' and not isinstance(value, int):
                    errors.append(f"Parameter '{param_name}' must be integer")
                elif expected_type == 'float' and not isinstance(value, (int, float)):
                    errors.append(f"Parameter '{param_name}' must be float")
                elif expected_type == 'boolean' and not isinstance(value, bool):
                    errors.append(f"Parameter '{param_name}' must be boolean")
                elif expected_type == 'array' and not isinstance(value, list):
                    errors.append(f"Parameter '{param_name}' must be array")
                elif expected_type == 'object' and not isinstance(value, dict):
                    errors.append(f"Parameter '{param_name}' must be object")
                
                # Enum validation
                if 'enum' in param_spec and value not in param_spec['enum']:
                    errors.append(f"Parameter '{param_name}' must be one of: {param_spec['enum']}")
                
                # Range validation
                if 'min' in param_spec and value < param_spec['min']:
                    errors.append(f"Parameter '{param_name}' must be >= {param_spec['min']}")
                if 'max' in param_spec and value > param_spec['max']:
                    errors.append(f"Parameter '{param_name}' must be <= {param_spec['max']}")
        
        return {"valid": len(errors) == 0, "errors": errors}
    
    @classmethod
    def get_command_help(cls, command: str) -> Optional[Dict]:
        """Get help information for a command"""
        if command not in cls.COMMAND_SCHEMAS:
            return None
        return cls.COMMAND_SCHEMAS[command]
    
    @classmethod
    def list_commands(cls, module: Optional[str] = None) -> List[str]:
        """List all available commands, optionally filtered by module"""
        if module:
            return [cmd for cmd, schema in cls.COMMAND_SCHEMAS.items() 
                    if schema.get('module') == module]
        return list(cls.COMMAND_SCHEMAS.keys())
    
    @classmethod
    def create_command(
        cls,
        command: str,
        params: Dict[str, Any],
        **kwargs
    ) -> CommandEnvelope:
        """
        Create a properly formatted command envelope.
        
        Args:
            command: Command name
            params: Command parameters
            **kwargs: Additional envelope fields
            
        Returns:
            CommandEnvelope ready for execution
        """
        schema = cls.COMMAND_SCHEMAS.get(command, {})
        module = schema.get('module', kwargs.get('module', 'unknown'))
        
        # Apply defaults for missing parameters
        final_params = {}
        for param_name, param_spec in schema.get('params', {}).items():
            if param_name in params:
                final_params[param_name] = params[param_name]
            elif 'default' in param_spec:
                final_params[param_name] = param_spec['default']
        
        # Add any extra params not in schema
        for key, value in params.items():
            if key not in final_params:
                final_params[key] = value
        
        return CommandEnvelope(
            command=command,
            module=module,
            params=final_params,
            **kwargs
        )


# Export
__all__ = [
    'CommandType',
    'Priority',
    'CommandEnvelope',
    'ResponseEnvelope',
    'CommandProtocol'
]
