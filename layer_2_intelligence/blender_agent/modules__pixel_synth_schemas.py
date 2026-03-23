"""
PixelSynth JSON Schema & Input Validation
==========================================

Strict JSON schemas for input validation and output metadata contracts.

Schemas:
• PixelPipelineConfigSchema - Pipeline configuration
• CameraRigDefinitionSchema - Camera rig specification
• AnimationCaptureSchema - Animation capture request
• SpriteSheetRequestSchema - Sprite sheet generation
• DatasetGenerationSchema - Full dataset generation
• MetadataOutputSchema - Output metadata format
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum
import jsonschema


# ═══════════════════════════════════════════════════════════════════════════
# INPUT SCHEMAS
# ═══════════════════════════════════════════════════════════════════════════

PIXEL_PIPELINE_CONFIG_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "PixelPipelineConfiguration",
    "description": "Configuration for pixel-perfect rendering pipeline",
    "type": "object",
    "required": ["resolution_x", "resolution_y"],
    "properties": {
        "resolution_x": {
            "type": "integer",
            "minimum": 16,
            "maximum": 4096,
            "description": "Output width in pixels (pre-scale)"
        },
        "resolution_y": {
            "type": "integer",
            "minimum": 16,
            "maximum": 4096,
            "description": "Output height in pixels (pre-scale)"
        },
        "pixel_scale": {
            "type": "integer",
            "minimum": 1,
            "maximum": 16,
            "default": 1,
            "description": "Integer upscale factor (final resolution = resolution * pixel_scale)"
        },
        "disable_antialiasing": {
            "type": "boolean",
            "default": True,
            "description": "Force disable all anti-aliasing"
        },
        "disable_motion_blur": {
            "type": "boolean",
            "default": True,
            "description": "Disable motion blur"
        },
        "disable_dof": {
            "type": "boolean",
            "default": True,
            "description": "Disable depth of field"
        },
        "integer_scaling_only": {
            "type": "boolean",
            "default": True,
            "description": "Enforce integer-only scaling operations"
        },
        "background_mode": {
            "type": "string",
            "enum": ["transparent", "solid_color", "checkboard"],
            "default": "transparent",
            "description": "Background rendering mode"
        },
        "background_color": {
            "type": "array",
            "items": {"type": "number", "minimum": 0.0, "maximum": 1.0},
            "minItems": 3,
            "maxItems": 3,
            "default": [0.0, 0.0, 0.0],
            "description": "RGB background color (0.0-1.0)"
        },
        "fixed_palette": {
            "type": "array",
            "items": {
                "type": "array",
                "items": {"type": "number", "minimum": 0.0, "maximum": 1.0},
                "minItems": 3,
                "maxItems": 3
            },
            "description": "Optional fixed color palette [[r,g,b], ...]"
        },
        "render_engine": {
            "type": "string",
            "enum": ["BLENDER_WORKBENCH", "BLENDER_EEVEE"],
            "default": "BLENDER_WORKBENCH",
            "description": "Blender render engine (Cycles not supported for pixel art)"
        }
    },
    "additionalProperties": False
}


CAMERA_RIG_DEFINITION_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "CameraRigDefinition",
    "description": "Camera rig specification (preset or custom)",
    "type": "object",
    "required": ["rig_name", "target_object"],
    "properties": {
        "rig_name": {
            "type": "string",
            "pattern": "^[a-zA-Z0-9_-]+$",
            "description": "Unique rig identifier (alphanumeric, underscore, hyphen)"
        },
        "preset": {
            "type": "string",
            "enum": [
                "side_scroller_lr",
                "top_down",
                "isometric_true",
                "isometric_faux",
                "eight_direction",
                "sixteen_direction",
                "orbital_turntable"
            ],
            "description": "Predefined camera rig preset"
        },
        "custom_cameras": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["name", "location", "rotation"],
                "properties": {
                    "name": {
                        "type": "string",
                        "pattern": "^[a-zA-Z0-9_-]+$",
                        "description": "Camera name (unique within rig)"
                    },
                    "location": {
                        "type": "array",
                        "items": {"type": "number"},
                        "minItems": 3,
                        "maxItems": 3,
                        "description": "Camera location [x, y, z]"
                    },
                    "rotation": {
                        "type": "array",
                        "items": {"type": "number"},
                        "minItems": 3,
                        "maxItems": 3,
                        "description": "Camera rotation (Euler angles) [x, y, z]"
                    },
                    "orthographic": {
                        "type": "boolean",
                        "default": True,
                        "description": "Use orthographic projection"
                    },
                    "ortho_scale": {
                        "type": "number",
                        "minimum": 0.1,
                        "maximum": 1000.0,
                        "default": 10.0,
                        "description": "Orthographic scale"
                    },
                    "focal_length": {
                        "type": "number",
                        "minimum": 1.0,
                        "maximum": 500.0,
                        "default": 50.0,
                        "description": "Focal length (perspective only)"
                    }
                },
                "additionalProperties": False
            },
            "description": "Custom camera definitions (use instead of preset)"
        },
        "target_object": {
            "type": "string",
            "description": "Blender object name to target/frame"
        },
        "distance": {
            "type": "number",
            "minimum": 0.1,
            "maximum": 1000.0,
            "default": 10.0,
            "description": "Camera distance from target"
        },
        "lock_cameras": {
            "type": "boolean",
            "default": True,
            "description": "Lock camera transforms after creation"
        }
    },
    "oneOf": [
        {"required": ["preset"]},
        {"required": ["custom_cameras"]}
    ],
    "additionalProperties": False
}


ANIMATION_CAPTURE_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "AnimationCaptureRequest",
    "description": "Single animation capture specification",
    "type": "object",
    "required": ["action_name", "frame_start", "frame_end"],
    "properties": {
        "action_name": {
            "type": "string",
            "description": "Blender action/animation name"
        },
        "frame_start": {
            "type": "integer",
            "minimum": 0,
            "description": "First frame to capture"
        },
        "frame_end": {
            "type": "integer",
            "minimum": 0,
            "description": "Last frame to capture"
        },
        "frame_step": {
            "type": "integer",
            "minimum": 1,
            "default": 1,
            "description": "Frame step (1 = every frame, 2 = every other frame)"
        },
        "validate_loop": {
            "type": "boolean",
            "default": True,
            "description": "Validate animation loops back to start"
        },
        "loop_tolerance": {
            "type": "number",
            "minimum": 0.0,
            "default": 0.001,
            "description": "Maximum position delta for loop validation"
        },
        "label": {
            "type": "string",
            "description": "Human-readable label (idle, walk, attack, etc.)"
        }
    },
    "additionalProperties": False
}


SPRITE_SHEET_REQUEST_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "SpriteSheetGenerationRequest",
    "description": "Sprite sheet generation specification",
    "type": "object",
    "required": ["object_name", "action_name", "rig_name", "output_dir", "frame_start", "frame_end"],
    "properties": {
        "object_name": {
            "type": "string",
            "description": "Blender object to capture"
        },
        "action_name": {
            "type": "string",
            "description": "Animation action name"
        },
        "rig_name": {
            "type": "string",
            "description": "Camera rig name (must be built first)"
        },
        "output_dir": {
            "type": "string",
            "description": "Output directory path"
        },
        "frame_start": {
            "type": "integer",
            "minimum": 0
        },
        "frame_end": {
            "type": "integer",
            "minimum": 0
        },
        "frame_step": {
            "type": "integer",
            "minimum": 1,
            "default": 1
        },
        "validate_loop": {
            "type": "boolean",
            "default": True
        },
        "columns": {
            "type": "integer",
            "minimum": 1,
            "maximum": 64,
            "default": 8,
            "description": "Frames per row in sprite sheet"
        },
        "padding": {
            "type": "integer",
            "minimum": 0,
            "maximum": 32,
            "default": 0,
            "description": "Pixel padding between frames"
        },
        "generate_individual_frames": {
            "type": "boolean",
            "default": False,
            "description": "Also save individual frame images"
        },
        "generate_gif": {
            "type": "boolean",
            "default": True,
            "description": "Generate animated GIF"
        },
        "gif_frame_duration_ms": {
            "type": "integer",
            "minimum": 10,
            "maximum": 1000,
            "default": 100,
            "description": "GIF frame duration in milliseconds"
        },
        "metadata_verbosity": {
            "type": "string",
            "enum": ["minimal", "standard", "full"],
            "default": "standard",
            "description": "Metadata detail level"
        }
    },
    "additionalProperties": False
}


DATASET_GENERATION_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "DatasetGenerationRequest",
    "description": "Full ML dataset generation specification",
    "type": "object",
    "required": ["asset_id", "object_name", "animations", "camera_rig_preset", "output_root", "pipeline_config"],
    "properties": {
        "asset_id": {
            "type": "string",
            "pattern": "^[a-zA-Z0-9_-]+$",
            "description": "Unique asset identifier for dataset"
        },
        "object_name": {
            "type": "string",
            "description": "Blender object name"
        },
        "animations": {
            "type": "array",
            "items": {"$ref": "#/definitions/animation_spec"},
            "minItems": 1,
            "description": "List of animations to capture"
        },
        "camera_rig_preset": {
            "type": "string",
            "enum": [
                "side_scroller_lr",
                "top_down",
                "isometric_true",
                "isometric_faux",
                "eight_direction",
                "sixteen_direction",
                "orbital_turntable"
            ],
            "description": "Camera rig preset to use"
        },
        "output_root": {
            "type": "string",
            "description": "Root output directory"
        },
        "pipeline_config": {
            "$ref": "#/definitions/pipeline_config",
            "description": "Pixel pipeline configuration"
        },
        "validate_all_loops": {
            "type": "boolean",
            "default": True,
            "description": "Validate all animations as loops"
        },
        "generate_sprite_sheets": {
            "type": "boolean",
            "default": True
        },
        "generate_gifs": {
            "type": "boolean",
            "default": True
        },
        "generate_turntable_mp4": {
            "type": "boolean",
            "default": False,
            "description": "Generate MP4 turntable (orbital rig only)"
        },
        "abort_on_validation_failure": {
            "type": "boolean",
            "default": False,
            "description": "Abort entire dataset if any animation fails validation"
        },
        "include_bone_transforms": {
            "type": "boolean",
            "default": False,
            "description": "Include bone transform data in metadata"
        },
        "metadata_verbosity": {
            "type": "string",
            "enum": ["minimal", "standard", "full"],
            "default": "standard"
        }
    },
    "definitions": {
        "animation_spec": {
            "type": "object",
            "required": ["action_name", "frame_start", "frame_end"],
            "properties": {
                "action_name": {"type": "string"},
                "frame_start": {"type": "integer", "minimum": 0},
                "frame_end": {"type": "integer", "minimum": 0},
                "frame_step": {"type": "integer", "minimum": 1, "default": 1},
                "label": {"type": "string"}
            }
        },
        "pipeline_config": {
            "type": "object",
            "required": ["resolution_x", "resolution_y"],
            "properties": {
                "resolution_x": {"type": "integer", "minimum": 16, "maximum": 4096},
                "resolution_y": {"type": "integer", "minimum": 16, "maximum": 4096},
                "pixel_scale": {"type": "integer", "minimum": 1, "maximum": 16, "default": 1},
                "background_mode": {"type": "string", "enum": ["transparent", "solid_color", "checkboard"]}
            }
        }
    },
    "additionalProperties": False
}


# ═══════════════════════════════════════════════════════════════════════════
# OUTPUT METADATA SCHEMA
# ═══════════════════════════════════════════════════════════════════════════

METADATA_OUTPUT_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "PixelSynthOutputMetadata",
    "description": "Output metadata sidecar format",
    "type": "object",
    "required": ["version", "generated_at", "dataset", "frames"],
    "properties": {
        "version": {
            "type": "string",
            "pattern": "^\\d+\\.\\d+$",
            "description": "Metadata schema version"
        },
        "generated_at": {
            "type": "string",
            "format": "date-time",
            "description": "ISO 8601 timestamp"
        },
        "dataset": {
            "type": "object",
            "required": ["asset_id", "animation"],
            "properties": {
                "asset_id": {"type": "string"},
                "animation": {"type": "string"},
                "camera_rig": {"type": "string"},
                "frame_range": {
                    "type": "array",
                    "items": {"type": "integer"},
                    "minItems": 2,
                    "maxItems": 2
                }
            }
        },
        "frames": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["frame_index", "camera_name", "output_path"],
                "properties": {
                    "frame_index": {"type": "integer", "minimum": 0},
                    "camera_name": {"type": "string"},
                    "camera_matrix": {
                        "type": "array",
                        "items": {
                            "type": "array",
                            "items": {"type": "number"},
                            "minItems": 4,
                            "maxItems": 4
                        },
                        "minItems": 4,
                        "maxItems": 4
                    },
                    "output_path": {"type": "string"},
                    "content_hash": {"type": "string", "pattern": "^[a-f0-9]{64}$"},
                    "pose_name": {"type": "string"},
                    "bone_transforms": {"type": "object"}
                }
            }
        },
        "pipeline_config": {
            "type": "object",
            "description": "Pipeline configuration used for generation"
        },
        "integrity": {
            "type": "object",
            "properties": {
                "frame_count": {"type": "integer"},
                "content_hashes": {
                    "type": "array",
                    "items": {"type": "string"}
                }
            }
        }
    },
    "additionalProperties": True
}


# ═══════════════════════════════════════════════════════════════════════════
# VALIDATION UTILITIES
# ═══════════════════════════════════════════════════════════════════════════

class SchemaValidator:
    """JSON Schema validation wrapper"""
    
    @staticmethod
    def validate_pipeline_config(data: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """Validate pixel pipeline configuration"""
        try:
            jsonschema.validate(instance=data, schema=PIXEL_PIPELINE_CONFIG_SCHEMA)
            return True, None
        except jsonschema.ValidationError as e:
            return False, str(e)
    
    @staticmethod
    def validate_camera_rig(data: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """Validate camera rig definition"""
        try:
            jsonschema.validate(instance=data, schema=CAMERA_RIG_DEFINITION_SCHEMA)
            return True, None
        except jsonschema.ValidationError as e:
            return False, str(e)
    
    @staticmethod
    def validate_sprite_sheet_request(data: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """Validate sprite sheet request"""
        try:
            jsonschema.validate(instance=data, schema=SPRITE_SHEET_REQUEST_SCHEMA)
            return True, None
        except jsonschema.ValidationError as e:
            return False, str(e)
    
    @staticmethod
    def validate_dataset_request(data: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """Validate full dataset generation request"""
        try:
            jsonschema.validate(instance=data, schema=DATASET_GENERATION_SCHEMA)
            return True, None
        except jsonschema.ValidationError as e:
            return False, str(e)
    
    @staticmethod
    def validate_metadata_output(data: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """Validate output metadata format"""
        try:
            jsonschema.validate(instance=data, schema=METADATA_OUTPUT_SCHEMA)
            return True, None
        except jsonschema.ValidationError as e:
            return False, str(e)


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE REQUESTS (For Documentation/Testing)
# ═══════════════════════════════════════════════════════════════════════════

EXAMPLE_PIPELINE_CONFIG = {
    "resolution_x": 256,
    "resolution_y": 256,
    "pixel_scale": 2,
    "disable_antialiasing": True,
    "disable_motion_blur": True,
    "disable_dof": True,
    "integer_scaling_only": True,
    "background_mode": "transparent",
    "render_engine": "BLENDER_WORKBENCH"
}

EXAMPLE_CAMERA_RIG_PRESET = {
    "rig_name": "sprite_rig_001",
    "preset": "eight_direction",
    "target_object": "Character",
    "distance": 8.0,
    "lock_cameras": True
}

EXAMPLE_CAMERA_RIG_CUSTOM = {
    "rig_name": "custom_rig_001",
    "target_object": "Character",
    "distance": 10.0,
    "lock_cameras": True,
    "custom_cameras": [
        {
            "name": "cam_front",
            "location": [0.0, -10.0, 0.0],
            "rotation": [1.5708, 0.0, 0.0],
            "orthographic": True,
            "ortho_scale": 10.0
        },
        {
            "name": "cam_back",
            "location": [0.0, 10.0, 0.0],
            "rotation": [1.5708, 0.0, 3.14159],
            "orthographic": True,
            "ortho_scale": 10.0
        }
    ]
}

EXAMPLE_DATASET_REQUEST = {
    "asset_id": "character_hero_001",
    "object_name": "Hero_Armature",
    "animations": [
        {
            "action_name": "Idle",
            "frame_start": 1,
            "frame_end": 24,
            "frame_step": 1,
            "label": "idle"
        },
        {
            "action_name": "Walk",
            "frame_start": 1,
            "frame_end": 16,
            "frame_step": 1,
            "label": "walk"
        },
        {
            "action_name": "Attack",
            "frame_start": 1,
            "frame_end": 12,
            "frame_step": 1,
            "label": "attack"
        }
    ],
    "camera_rig_preset": "eight_direction",
    "output_root": "S:/Output/Datasets/hero_001",
    "pipeline_config": EXAMPLE_PIPELINE_CONFIG,
    "validate_all_loops": True,
    "generate_sprite_sheets": True,
    "generate_gifs": True,
    "metadata_verbosity": "full"
}


# ═══════════════════════════════════════════════════════════════════════════
# EXPORTS
# ═══════════════════════════════════════════════════════════════════════════

__all__ = [
    'PIXEL_PIPELINE_CONFIG_SCHEMA',
    'CAMERA_RIG_DEFINITION_SCHEMA',
    'ANIMATION_CAPTURE_SCHEMA',
    'SPRITE_SHEET_REQUEST_SCHEMA',
    'DATASET_GENERATION_SCHEMA',
    'METADATA_OUTPUT_SCHEMA',
    'SchemaValidator',
    'EXAMPLE_PIPELINE_CONFIG',
    'EXAMPLE_CAMERA_RIG_PRESET',
    'EXAMPLE_CAMERA_RIG_CUSTOM',
    'EXAMPLE_DATASET_REQUEST',
]
