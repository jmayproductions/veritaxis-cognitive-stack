"""
AssetQALintModule - JSON Schemas & Policy Definitions
====================================================

Input/output schemas for QA validation requests and reports.
"""

from typing import Dict, Any

# ═══════════════════════════════════════════════════════════════════════════
# INPUT SCHEMAS
# ═══════════════════════════════════════════════════════════════════════════

QA_REQUEST_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "QA Validation Request",
    "description": "Request schema for asset QA validation",
    "type": "object",
    "properties": {
        "asset_id": {
            "type": "string",
            "description": "Unique asset identifier",
            "minLength": 1
        },
        "profile": {
            "type": "string",
            "enum": ["pixel", "game", "ml", "cinematic", "strict", "permissive"],
            "description": "Predefined validation profile"
        },
        "categories": {
            "type": "array",
            "items": {
                "type": "string",
                "enum": [
                    "scene_integrity", "geometry", "materials",
                    "rigging", "animation", "camera", "naming", "performance"
                ]
            },
            "description": "Validation categories to run (omit for all)",
            "uniqueItems": True
        },
        "target_objects": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Specific objects to validate (omit for all)"
        },
        "policy": {
            "$ref": "#/definitions/QAPolicy"
        },
        "auto_fix": {
            "type": "object",
            "properties": {
                "enabled": {"type": "boolean", "default": False},
                "categories": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "dry_run": {"type": "boolean", "default": False}
            }
        },
        "output_path": {
            "type": "string",
            "description": "Path to write QA report JSON"
        }
    },
    "required": ["asset_id"],
    "definitions": {
        "QAPolicy": {
            "type": "object",
            "properties": {
                "profile": {
                    "type": "string",
                    "enum": ["pixel", "game", "ml", "cinematic", "strict", "permissive"]
                },
                "poly_count_max": {
                    "type": "integer",
                    "minimum": 100,
                    "maximum": 1000000
                },
                "texture_resolution_max": {
                    "type": "integer",
                    "enum": [512, 1024, 2048, 4096, 8192]
                },
                "allowed_shader_nodes": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "enforce_manifold": {"type": "boolean"},
                "enforce_unit_scale": {"type": "boolean"},
                "allow_ngons": {"type": "boolean"},
                "animation_loop_tolerance": {
                    "type": "number",
                    "minimum": 0.0,
                    "maximum": 1.0
                },
                "auto_fix_enabled": {"type": "boolean"},
                "auto_fix_categories": {
                    "type": "array",
                    "items": {"type": "string"}
                }
            }
        }
    }
}


QA_POLICY_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "QA Policy Configuration",
    "description": "Configurable QA policy with rule severity overrides",
    "type": "object",
    "properties": {
        "profile": {
            "type": "string",
            "enum": ["pixel", "game", "ml", "cinematic", "strict", "permissive", "custom"]
        },
        "name": {
            "type": "string",
            "description": "Human-readable policy name"
        },
        "description": {
            "type": "string"
        },
        "poly_budgets": {
            "type": "object",
            "properties": {
                "character": {"type": "integer"},
                "prop": {"type": "integer"},
                "environment": {"type": "integer"}
            }
        },
        "material_rules": {
            "type": "object",
            "properties": {
                "max_texture_resolution": {"type": "integer"},
                "allowed_shader_nodes": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "require_pbr": {"type": "boolean"}
            }
        },
        "rigging_rules": {
            "type": "object",
            "properties": {
                "max_bone_count": {"type": "integer"},
                "enforce_uniform_scale": {"type": "boolean"},
                "require_deform_bones": {"type": "boolean"}
            }
        },
        "animation_rules": {
            "type": "object",
            "properties": {
                "loop_tolerance": {"type": "number"},
                "max_frame_count": {"type": "integer"},
                "enforce_naming_convention": {"type": "boolean"}
            }
        },
        "rule_severity_overrides": {
            "type": "object",
            "description": "Override default severity for specific rules",
            "additionalProperties": {
                "type": "string",
                "enum": ["pass", "info", "warn", "fail"]
            }
        },
        "auto_fix": {
            "type": "object",
            "properties": {
                "enabled": {"type": "boolean"},
                "allowed_categories": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "max_iterations": {"type": "integer", "default": 3}
            }
        }
    },
    "required": ["profile"]
}


# ═══════════════════════════════════════════════════════════════════════════
# OUTPUT SCHEMAS
# ═══════════════════════════════════════════════════════════════════════════

QA_REPORT_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "QA Validation Report",
    "description": "Complete QA validation report output",
    "type": "object",
    "properties": {
        "asset_id": {"type": "string"},
        "timestamp": {"type": "string", "format": "date-time"},
        "profile": {"type": "string"},
        "overall_status": {
            "type": "string",
            "enum": ["pass", "warn", "fail", "info"]
        },
        "health_score": {
            "type": "number",
            "minimum": 0.0,
            "maximum": 100.0
        },
        "total_checks": {"type": "integer"},
        "passed": {"type": "integer"},
        "warnings": {"type": "integer"},
        "failures": {"type": "integer"},
        "execution_time_seconds": {"type": "number"},
        "auto_fixes_applied": {"type": "integer", "default": 0},
        "results": {
            "type": "array",
            "items": {
                "$ref": "#/definitions/ValidationResult"
            }
        },
        "summary_by_category": {
            "type": "object",
            "additionalProperties": {
                "type": "object",
                "properties": {
                    "passed": {"type": "integer"},
                    "warnings": {"type": "integer"},
                    "failures": {"type": "integer"}
                }
            }
        },
        "affected_objects": {
            "type": "array",
            "items": {"type": "string"}
        },
        "recommendations": {
            "type": "array",
            "items": {"type": "string"}
        }
    },
    "required": [
        "asset_id", "timestamp", "overall_status", "health_score",
        "total_checks", "passed", "warnings", "failures", "results"
    ],
    "definitions": {
        "ValidationResult": {
            "type": "object",
            "properties": {
                "rule_id": {"type": "string"},
                "severity": {
                    "type": "string",
                    "enum": ["pass", "info", "warn", "fail"]
                },
                "passed": {"type": "boolean"},
                "message": {"type": "string"},
                "details": {"type": "object"},
                "auto_fix_available": {"type": "boolean"},
                "auto_fix_applied": {"type": "boolean"},
                "affected_objects": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "timestamp": {"type": "string"}
            },
            "required": ["rule_id", "severity", "passed", "message"]
        }
    }
}


# ═══════════════════════════════════════════════════════════════════════════
# VALIDATION RULE METADATA SCHEMA
# ═══════════════════════════════════════════════════════════════════════════

VALIDATION_RULE_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "Validation Rule Definition",
    "description": "Schema for defining custom validation rules",
    "type": "object",
    "properties": {
        "rule_id": {
            "type": "string",
            "pattern": "^[A-Z]+[0-9]{3}$"
        },
        "category": {
            "type": "string",
            "enum": [
                "scene_integrity", "geometry", "materials",
                "rigging", "animation", "camera", "naming", "performance"
            ]
        },
        "name": {"type": "string"},
        "description": {"type": "string"},
        "severity": {
            "type": "string",
            "enum": ["pass", "info", "warn", "fail"]
        },
        "auto_fixable": {"type": "boolean", "default": False},
        "enabled": {"type": "boolean", "default": True},
        "implementation": {
            "type": "object",
            "properties": {
                "type": {
                    "type": "string",
                    "enum": ["builtin", "python", "custom"]
                },
                "code": {"type": "string"},
                "dependencies": {
                    "type": "array",
                    "items": {"type": "string"}
                }
            }
        }
    },
    "required": ["rule_id", "category", "name", "severity"]
}


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE REQUESTS
# ═══════════════════════════════════════════════════════════════════════════

EXAMPLE_QA_REQUEST_PIXEL_ART = {
    "asset_id": "character_warrior_001",
    "profile": "pixel",
    "categories": ["scene_integrity", "geometry", "materials", "rigging", "animation"],
    "target_objects": ["Armature", "Body_Mesh", "Weapon_Mesh"],
    "auto_fix": {
        "enabled": True,
        "categories": ["geometry", "naming"],
        "dry_run": False
    },
    "output_path": "qa_reports/warrior_001_qa.json"
}


EXAMPLE_QA_REQUEST_GAME_ASSET = {
    "asset_id": "prop_crate_rusty_01",
    "profile": "game",
    "policy": {
        "profile": "game",
        "poly_count_max": 5000,
        "texture_resolution_max": 1024,
        "allowed_shader_nodes": [
            "ShaderNodeBsdfPrincipled",
            "ShaderNodeTexImage",
            "ShaderNodeOutputMaterial",
            "ShaderNodeNormalMap"
        ],
        "enforce_manifold": True,
        "allow_ngons": False
    },
    "auto_fix": {
        "enabled": False
    }
}


EXAMPLE_QA_REQUEST_ML_DATASET = {
    "asset_id": "ml_pose_dataset_batch_01",
    "profile": "ml",
    "categories": ["geometry", "rigging", "animation"],
    "auto_fix": {
        "enabled": False
    },
    "output_path": "ml_datasets/batch_01_qa.json"
}


EXAMPLE_QA_REQUEST_STRICT = {
    "asset_id": "cinematic_hero_closeup",
    "profile": "strict",
    "policy": {
        "profile": "strict",
        "poly_count_max": 50000,
        "texture_resolution_max": 4096,
        "enforce_manifold": True,
        "enforce_unit_scale": True,
        "allow_ngons": False,
        "animation_loop_tolerance": 0.0001
    }
}


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE POLICIES
# ═══════════════════════════════════════════════════════════════════════════

EXAMPLE_POLICY_UNITY_PIXEL = {
    "profile": "custom",
    "name": "Unity Pixel Art Pipeline",
    "description": "QA policy for Unity pixel-art game exports",
    "poly_budgets": {
        "character": 8000,
        "prop": 2000,
        "environment": 50000
    },
    "material_rules": {
        "max_texture_resolution": 1024,
        "allowed_shader_nodes": [
            "ShaderNodeBsdfPrincipled",
            "ShaderNodeTexImage",
            "ShaderNodeOutputMaterial"
        ],
        "require_pbr": False
    },
    "rigging_rules": {
        "max_bone_count": 50,
        "enforce_uniform_scale": True,
        "require_deform_bones": True
    },
    "animation_rules": {
        "loop_tolerance": 0.0001,
        "max_frame_count": 120,
        "enforce_naming_convention": True
    },
    "rule_severity_overrides": {
        "GEO005": "fail",  # No ngons for pixel art
        "CAM003": "fail",  # PixelSynth compatibility required
        "ANIM002": "warn"  # Loop validation is warning, not fail
    },
    "auto_fix": {
        "enabled": True,
        "allowed_categories": ["geometry", "naming"],
        "max_iterations": 3
    }
}


EXAMPLE_POLICY_GODOT = {
    "profile": "custom",
    "name": "Godot 4.x Export",
    "description": "QA policy for Godot 4.x GLTF exports",
    "poly_budgets": {
        "character": 15000,
        "prop": 5000,
        "environment": 100000
    },
    "material_rules": {
        "max_texture_resolution": 2048,
        "allowed_shader_nodes": [
            "ShaderNodeBsdfPrincipled",
            "ShaderNodeTexImage",
            "ShaderNodeOutputMaterial",
            "ShaderNodeNormalMap",
            "ShaderNodeMixRGB"
        ],
        "require_pbr": True
    },
    "rule_severity_overrides": {
        "MAT001": "warn",  # Godot supports more shader nodes
        "GEO005": "warn"   # Ngons are OK for Godot
    }
}


EXAMPLE_POLICY_UNREAL = {
    "profile": "custom",
    "name": "Unreal Engine 5 Export",
    "description": "QA policy for UE5 FBX exports",
    "poly_budgets": {
        "character": 50000,
        "prop": 10000,
        "environment": 500000
    },
    "material_rules": {
        "max_texture_resolution": 4096,
        "require_pbr": True
    },
    "rigging_rules": {
        "max_bone_count": 100,
        "enforce_uniform_scale": True
    },
    "rule_severity_overrides": {
        "GEO004": "warn",  # Higher poly counts OK for Unreal
        "MAT002": "warn"   # Higher texture res OK
    }
}


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE REPORTS
# ═══════════════════════════════════════════════════════════════════════════

EXAMPLE_QA_REPORT_PASS = {
    "asset_id": "character_warrior_001",
    "timestamp": "2024-01-15T10:30:00Z",
    "profile": "pixel",
    "overall_status": "pass",
    "health_score": 98.5,
    "total_checks": 25,
    "passed": 24,
    "warnings": 1,
    "failures": 0,
    "execution_time_seconds": 2.34,
    "auto_fixes_applied": 0,
    "results": [
        {
            "rule_id": "SI002",
            "severity": "pass",
            "passed": True,
            "message": "Unit system correct",
            "details": {},
            "auto_fix_available": False,
            "auto_fix_applied": False,
            "affected_objects": []
        },
        {
            "rule_id": "GEO004",
            "severity": "pass",
            "passed": True,
            "message": "Poly count OK: 7842/10000",
            "details": {"poly_count": 7842, "limit": 10000},
            "auto_fix_available": False,
            "auto_fix_applied": False,
            "affected_objects": ["Body_Mesh"]
        },
        {
            "rule_id": "ANIM001",
            "severity": "warn",
            "passed": False,
            "message": "1 action(s) with invalid names",
            "details": {"invalid_names": ["idle"]},
            "auto_fix_available": True,
            "auto_fix_applied": False,
            "affected_objects": []
        }
    ],
    "summary_by_category": {
        "scene_integrity": {"passed": 4, "warnings": 0, "failures": 0},
        "geometry": {"passed": 6, "warnings": 0, "failures": 0},
        "materials": {"passed": 4, "warnings": 0, "failures": 0},
        "rigging": {"passed": 5, "warnings": 0, "failures": 0},
        "animation": {"passed": 5, "warnings": 1, "failures": 0}
    },
    "affected_objects": ["Body_Mesh", "Armature"],
    "recommendations": [
        "Rename action 'idle' to 'Idle' to match naming convention",
        "All critical checks passed - asset is production-ready"
    ]
}


EXAMPLE_QA_REPORT_FAIL = {
    "asset_id": "prop_broken_mesh",
    "timestamp": "2024-01-15T11:45:00Z",
    "profile": "game",
    "overall_status": "fail",
    "health_score": 45.2,
    "total_checks": 20,
    "passed": 12,
    "warnings": 3,
    "failures": 5,
    "execution_time_seconds": 1.87,
    "auto_fixes_applied": 2,
    "results": [
        {
            "rule_id": "GEO001",
            "severity": "fail",
            "passed": False,
            "message": "Mesh 'Crate_Mesh' has 14 non-manifold edges",
            "details": {"edge_count": 14},
            "auto_fix_available": True,
            "auto_fix_applied": True,
            "affected_objects": ["Crate_Mesh"]
        },
        {
            "rule_id": "GEO004",
            "severity": "fail",
            "passed": False,
            "message": "Mesh 'Crate_Mesh' has 12543 polygons (limit: 5000)",
            "details": {"poly_count": 12543, "limit": 5000},
            "auto_fix_available": False,
            "auto_fix_applied": False,
            "affected_objects": ["Crate_Mesh"]
        },
        {
            "rule_id": "MAT003",
            "severity": "fail",
            "passed": False,
            "message": "Material 'RustyMetal' has missing textures",
            "details": {"missing_textures": ["rust_normal.png", "rust_roughness.png"]},
            "auto_fix_available": False,
            "auto_fix_applied": False,
            "affected_objects": []
        }
    ],
    "summary_by_category": {
        "geometry": {"passed": 2, "warnings": 1, "failures": 3},
        "materials": {"passed": 1, "warnings": 1, "failures": 2},
        "scene_integrity": {"passed": 9, "warnings": 1, "failures": 0}
    },
    "affected_objects": ["Crate_Mesh"],
    "recommendations": [
        "CRITICAL: Reduce poly count from 12543 to under 5000",
        "CRITICAL: Fix missing texture files for Material 'RustyMetal'",
        "Non-manifold geometry was auto-fixed",
        "Asset FAILED validation - DO NOT export to production pipeline"
    ]
}


# ═══════════════════════════════════════════════════════════════════════════
# SCHEMA VALIDATOR
# ═══════════════════════════════════════════════════════════════════════════

class QASchemaValidator:
    """Validate QA requests and reports against schemas"""
    
    def __init__(self):
        try:
            import jsonschema
            self.jsonschema = jsonschema
            self.validator_available = True
        except ImportError:
            self.validator_available = False
    
    def validate_request(self, request: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """
        Validate QA request against schema
        
        Returns:
            (is_valid, error_message)
        """
        if not self.validator_available:
            return True, None
        
        try:
            self.jsonschema.validate(instance=request, schema=QA_REQUEST_SCHEMA)
            return True, None
        except self.jsonschema.ValidationError as e:
            return False, str(e)
    
    def validate_policy(self, policy: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """Validate QA policy against schema"""
        if not self.validator_available:
            return True, None
        
        try:
            self.jsonschema.validate(instance=policy, schema=QA_POLICY_SCHEMA)
            return True, None
        except self.jsonschema.ValidationError as e:
            return False, str(e)
    
    def validate_report(self, report: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """Validate QA report against schema"""
        if not self.validator_available:
            return True, None
        
        try:
            self.jsonschema.validate(instance=report, schema=QA_REPORT_SCHEMA)
            return True, None
        except self.jsonschema.ValidationError as e:
            return False, str(e)


__all__ = [
    'QA_REQUEST_SCHEMA',
    'QA_POLICY_SCHEMA',
    'QA_REPORT_SCHEMA',
    'VALIDATION_RULE_SCHEMA',
    'EXAMPLE_QA_REQUEST_PIXEL_ART',
    'EXAMPLE_QA_REQUEST_GAME_ASSET',
    'EXAMPLE_QA_REQUEST_ML_DATASET',
    'EXAMPLE_QA_REQUEST_STRICT',
    'EXAMPLE_POLICY_UNITY_PIXEL',
    'EXAMPLE_POLICY_GODOT',
    'EXAMPLE_POLICY_UNREAL',
    'EXAMPLE_QA_REPORT_PASS',
    'EXAMPLE_QA_REPORT_FAIL',
    'QASchemaValidator',
]
