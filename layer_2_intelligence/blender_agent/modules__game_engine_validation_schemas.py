"""
Game Engine Validation Schemas
===============================

JSON schemas and data models for GameEngineValidationAgent.

Defines:
- Input validation request schema
- Output validation report schema
- Engine profile schema
- Validation rule schema
- Result aggregation models

Author: MaySkull Systems
Version: 1.0.0
Date: January 2026
"""

from typing import List, Dict, Optional, Literal, Any
from dataclasses import dataclass, field, asdict
from enum import Enum
from datetime import datetime
import json


# ============================================================================
# ENUMS
# ============================================================================

class EngineType(str, Enum):
    """Supported target engines."""
    UNITY = "unity"
    GODOT = "godot"
    UNREAL = "unreal"
    GAMEMAKER = "gamemaker"


class ValidationSeverity(str, Enum):
    """Rule severity levels."""
    FAIL = "FAIL"  # Blocks export
    WARN = "WARN"  # Non-blocking warning
    INFO = "INFO"  # Informational only


class ValidationStatus(str, Enum):
    """Validation result status."""
    PASS = "PASS"
    WARN = "WARN"
    FAIL = "FAIL"


class StrictnessLevel(str, Enum):
    """Validation strictness modes."""
    DEV = "dev"          # Relaxed, many warnings allowed
    RELEASE = "release"  # Strict, minimal warnings
    CI = "ci"            # Maximum strictness for automated builds


class AssetType(str, Enum):
    """Blender asset types."""
    MESH = "MESH"
    ARMATURE = "ARMATURE"
    CAMERA = "CAMERA"
    LIGHT = "LIGHT"
    EMPTY = "EMPTY"
    CURVE = "CURVE"
    SURFACE = "SURFACE"
    META = "META"
    FONT = "FONT"
    LATTICE = "LATTICE"
    SPRITE = "SPRITE"  # Virtual type for 2D workflows


# ============================================================================
# VALIDATION REQUEST SCHEMA
# ============================================================================

@dataclass
class ValidationRequest:
    """
    Input schema for validation requests.
    
    Defines what to validate and how strict to be.
    """
    engine: EngineType
    asset_identifiers: List[str]  # Blender object names or patterns
    strictness: StrictnessLevel = StrictnessLevel.RELEASE
    auto_fix_enabled: bool = False
    pixelsynth_mode: bool = False  # Enable sprite-specific rules
    sprite_first_mode: bool = False  # Assume 2D workflow
    output_verbosity: Literal["minimal", "normal", "verbose"] = "normal"
    
    # Optional filters
    include_shared_rules: bool = True
    include_performance_rules: bool = True
    custom_rules: List[str] = field(default_factory=list)  # Custom rule IDs
    
    # Context
    blend_file_path: Optional[str] = None
    export_target_path: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        data = asdict(self)
        data['engine'] = self.engine.value
        data['strictness'] = self.strictness.value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ValidationRequest':
        """Create from dictionary."""
        data['engine'] = EngineType(data['engine'])
        data['strictness'] = StrictnessLevel(data['strictness'])
        return cls(**data)
    
    def to_json(self, indent: int = 2) -> str:
        """Serialize to JSON string."""
        return json.dumps(self.to_dict(), indent=indent)


# ============================================================================
# VALIDATION RULE RESULT
# ============================================================================

@dataclass
class ValidationRuleResult:
    """Result of a single validation rule check."""
    category: str  # E.g., "scale", "armature", "sprite"
    rule_id: str  # E.g., "unity.scale.unit_scale"
    severity: ValidationSeverity
    status: ValidationStatus
    message: str
    
    # Optional details
    auto_fixable: bool = False
    fix_hint: Optional[str] = None
    affected_objects: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Documentation
    documentation_url: Optional[str] = None
    engine_reference: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['severity'] = self.severity.value
        data['status'] = self.status.value
        return data


# ============================================================================
# ASSET VALIDATION RESULT
# ============================================================================

@dataclass
class AssetValidationResult:
    """Validation results for a single asset."""
    asset_name: str
    asset_type: AssetType
    risk_score: int  # 0-100
    export_ready: bool
    
    # Rule statistics
    rules_checked: int
    passed: int
    warnings: int
    failures: int
    
    # Detailed results
    rules: List[ValidationRuleResult] = field(default_factory=list)
    
    # Timing
    validation_duration_ms: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['asset_type'] = self.asset_type.value
        data['rules'] = [r.to_dict() for r in self.rules]
        return data
    
    def get_blocking_issues(self) -> List[ValidationRuleResult]:
        """Get all FAIL rules that block export."""
        return [r for r in self.rules if r.status == ValidationStatus.FAIL]
    
    def get_warnings(self) -> List[ValidationRuleResult]:
        """Get all WARN rules."""
        return [r for r in self.rules if r.status == ValidationStatus.WARN]


# ============================================================================
# VALIDATION REPORT
# ============================================================================

@dataclass
class ValidationSummary:
    """Aggregate summary of validation results."""
    total_assets: int
    total_rules: int
    passed: int
    warnings: int
    failures: int
    export_ready: bool
    blocking_issues: List[str] = field(default_factory=list)
    
    # Risk aggregation
    average_risk_score: float = 0.0
    max_risk_score: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class ValidationReport:
    """
    Complete validation report output.
    
    Machine-readable and human-readable results.
    """
    validation_id: str  # UUID for tracking
    timestamp: str  # ISO 8601 format
    engine: EngineType
    strictness: StrictnessLevel
    
    # Asset results
    asset_count: int
    results: List[AssetValidationResult] = field(default_factory=list)
    
    # Summary
    summary: Optional[ValidationSummary] = None
    
    # Metadata
    blend_file_path: Optional[str] = None
    validator_version: str = "1.0.0"
    execution_time_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        data = asdict(self)
        data['engine'] = self.engine.value
        data['strictness'] = self.strictness.value
        data['results'] = [r.to_dict() for r in self.results]
        if self.summary:
            data['summary'] = self.summary.to_dict()
        return data
    
    def to_json(self, indent: int = 2) -> str:
        """Serialize to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, default=str)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ValidationReport':
        """Create from dictionary."""
        data['engine'] = EngineType(data['engine'])
        data['strictness'] = StrictnessLevel(data['strictness'])
        
        # Reconstruct results
        results = []
        for result_data in data.get('results', []):
            asset_type = AssetType(result_data['asset_type'])
            rules = []
            for rule_data in result_data.get('rules', []):
                rule = ValidationRuleResult(
                    category=rule_data['category'],
                    rule_id=rule_data['rule_id'],
                    severity=ValidationSeverity(rule_data['severity']),
                    status=ValidationStatus(rule_data['status']),
                    message=rule_data['message'],
                    auto_fixable=rule_data.get('auto_fixable', False),
                    fix_hint=rule_data.get('fix_hint'),
                    affected_objects=rule_data.get('affected_objects', []),
                    metadata=rule_data.get('metadata', {}),
                    documentation_url=rule_data.get('documentation_url'),
                    engine_reference=rule_data.get('engine_reference')
                )
                rules.append(rule)
            
            asset_result = AssetValidationResult(
                asset_name=result_data['asset_name'],
                asset_type=asset_type,
                risk_score=result_data['risk_score'],
                export_ready=result_data['export_ready'],
                rules_checked=result_data['rules_checked'],
                passed=result_data['passed'],
                warnings=result_data['warnings'],
                failures=result_data['failures'],
                rules=rules,
                validation_duration_ms=result_data.get('validation_duration_ms', 0.0)
            )
            results.append(asset_result)
        
        data['results'] = results
        
        # Reconstruct summary
        if 'summary' in data and data['summary']:
            data['summary'] = ValidationSummary(**data['summary'])
        
        return cls(**data)
    
    def save_to_file(self, filepath: str):
        """Save report to JSON file."""
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(self.to_json())
    
    @classmethod
    def load_from_file(cls, filepath: str) -> 'ValidationReport':
        """Load report from JSON file."""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return cls.from_dict(data)


# ============================================================================
# ENGINE PROFILE SCHEMA
# ============================================================================

@dataclass
class CoordinateSystem:
    """Coordinate system definition."""
    handedness: Literal["right", "left"]
    up_axis: Literal["X", "Y", "Z", "-X", "-Y", "-Z"]
    forward_axis: Literal["X", "Y", "Z", "-X", "-Y", "-Z"]


@dataclass
class EngineProfile:
    """
    Engine-specific validation profile.
    
    Defines all constraints and assumptions for a target engine.
    """
    engine: EngineType
    display_name: str
    version: str
    
    # Scale
    unit_scale: float  # 1.0 = meters, 0.01 = centimeters
    coordinate_system: CoordinateSystem
    
    # Constraints
    max_material_slots: Optional[int] = None
    max_bone_count: Optional[int] = None
    max_texture_size: int = 8192
    max_triangle_count: Optional[int] = None
    
    # Feature flags
    supports_skeletal_animation: bool = True
    supports_blend_shapes: bool = True
    supports_vertex_colors: bool = True
    supports_custom_normals: bool = True
    
    # Preferred formats
    preferred_mesh_format: str = "FBX"  # FBX, glTF, OBJ, etc.
    preferred_texture_format: str = "PNG"
    
    # Naming conventions
    reserved_keywords: List[str] = field(default_factory=list)
    special_char_whitelist: str = "_-."
    
    # Rule categories to enable
    enabled_categories: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['engine'] = self.engine.value
        data['coordinate_system'] = asdict(self.coordinate_system)
        return data


# ============================================================================
# VALIDATION RULE SCHEMA
# ============================================================================

@dataclass
class ValidationRuleDefinition:
    """
    Defines a single validation rule.
    
    Used for rule registration and documentation.
    """
    rule_id: str  # E.g., "unity.scale.unit_scale"
    engine: EngineType
    category: str
    severity: ValidationSeverity
    
    # Description
    title: str
    description: str
    rationale: str
    
    # Behavior
    auto_fixable: bool = False
    fix_hint: Optional[str] = None
    
    # Documentation
    documentation_url: Optional[str] = None
    engine_reference: Optional[str] = None
    
    # Dependencies
    requires_rules: List[str] = field(default_factory=list)  # Other rules that must pass first
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['engine'] = self.engine.value
        data['severity'] = self.severity.value
        return data


# ============================================================================
# JSON SCHEMA EXPORTS (for documentation)
# ============================================================================

def get_json_schema_validation_request() -> Dict[str, Any]:
    """Get JSON schema for ValidationRequest."""
    return {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "ValidationRequest",
        "type": "object",
        "required": ["engine", "asset_identifiers"],
        "properties": {
            "engine": {
                "type": "string",
                "enum": ["unity", "godot", "unreal", "gamemaker"]
            },
            "asset_identifiers": {
                "type": "array",
                "items": {"type": "string"},
                "minItems": 1
            },
            "strictness": {
                "type": "string",
                "enum": ["dev", "release", "ci"],
                "default": "release"
            },
            "auto_fix_enabled": {
                "type": "boolean",
                "default": False
            },
            "pixelsynth_mode": {
                "type": "boolean",
                "default": False
            },
            "sprite_first_mode": {
                "type": "boolean",
                "default": False
            },
            "output_verbosity": {
                "type": "string",
                "enum": ["minimal", "normal", "verbose"],
                "default": "normal"
            },
            "include_shared_rules": {
                "type": "boolean",
                "default": True
            },
            "include_performance_rules": {
                "type": "boolean",
                "default": True
            },
            "custom_rules": {
                "type": "array",
                "items": {"type": "string"}
            },
            "blend_file_path": {"type": ["string", "null"]},
            "export_target_path": {"type": ["string", "null"]},
            "metadata": {"type": "object"}
        }
    }


def get_json_schema_validation_report() -> Dict[str, Any]:
    """Get JSON schema for ValidationReport."""
    return {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "ValidationReport",
        "type": "object",
        "required": ["validation_id", "timestamp", "engine", "asset_count", "results", "summary"],
        "properties": {
            "validation_id": {"type": "string", "format": "uuid"},
            "timestamp": {"type": "string", "format": "date-time"},
            "engine": {
                "type": "string",
                "enum": ["unity", "godot", "unreal", "gamemaker"]
            },
            "strictness": {
                "type": "string",
                "enum": ["dev", "release", "ci"]
            },
            "asset_count": {"type": "integer", "minimum": 0},
            "results": {
                "type": "array",
                "items": {"$ref": "#/definitions/AssetValidationResult"}
            },
            "summary": {"$ref": "#/definitions/ValidationSummary"},
            "blend_file_path": {"type": ["string", "null"]},
            "validator_version": {"type": "string"},
            "execution_time_ms": {"type": "number"},
            "metadata": {"type": "object"}
        },
        "definitions": {
            "AssetValidationResult": {
                "type": "object",
                "required": ["asset_name", "asset_type", "risk_score", "export_ready"],
                "properties": {
                    "asset_name": {"type": "string"},
                    "asset_type": {"type": "string"},
                    "risk_score": {"type": "integer", "minimum": 0, "maximum": 100},
                    "export_ready": {"type": "boolean"},
                    "rules_checked": {"type": "integer"},
                    "passed": {"type": "integer"},
                    "warnings": {"type": "integer"},
                    "failures": {"type": "integer"},
                    "rules": {
                        "type": "array",
                        "items": {"$ref": "#/definitions/ValidationRuleResult"}
                    }
                }
            },
            "ValidationRuleResult": {
                "type": "object",
                "required": ["category", "rule_id", "severity", "status", "message"],
                "properties": {
                    "category": {"type": "string"},
                    "rule_id": {"type": "string"},
                    "severity": {"type": "string", "enum": ["FAIL", "WARN", "INFO"]},
                    "status": {"type": "string", "enum": ["PASS", "WARN", "FAIL"]},
                    "message": {"type": "string"},
                    "auto_fixable": {"type": "boolean"},
                    "fix_hint": {"type": ["string", "null"]},
                    "affected_objects": {
                        "type": "array",
                        "items": {"type": "string"}
                    },
                    "metadata": {"type": "object"},
                    "documentation_url": {"type": ["string", "null"]},
                    "engine_reference": {"type": ["string", "null"]}
                }
            },
            "ValidationSummary": {
                "type": "object",
                "required": ["total_assets", "total_rules", "passed", "warnings", "failures", "export_ready"],
                "properties": {
                    "total_assets": {"type": "integer"},
                    "total_rules": {"type": "integer"},
                    "passed": {"type": "integer"},
                    "warnings": {"type": "integer"},
                    "failures": {"type": "integer"},
                    "export_ready": {"type": "boolean"},
                    "blocking_issues": {
                        "type": "array",
                        "items": {"type": "string"}
                    },
                    "average_risk_score": {"type": "number"},
                    "max_risk_score": {"type": "integer"}
                }
            }
        }
    }


# ============================================================================
# EXPORT SCHEMAS
# ============================================================================

def export_schemas_to_json(output_dir: str):
    """Export all JSON schemas to files for documentation."""
    import os
    os.makedirs(output_dir, exist_ok=True)
    
    schemas = {
        "validation_request_schema.json": get_json_schema_validation_request(),
        "validation_report_schema.json": get_json_schema_validation_report()
    }
    
    for filename, schema in schemas.items():
        filepath = os.path.join(output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(schema, f, indent=2)
        print(f"Exported: {filepath}")


if __name__ == "__main__":
    # Example usage
    print("GameEngineValidationAgent Schemas")
    print("=" * 50)
    
    # Create example request
    request = ValidationRequest(
        engine=EngineType.UNITY,
        asset_identifiers=["Character_Rig", "Weapon_Mesh"],
        strictness=StrictnessLevel.RELEASE,
        auto_fix_enabled=True,
        pixelsynth_mode=False
    )
    
    print("\nExample ValidationRequest:")
    print(request.to_json())
    
    # Create example result
    rule_result = ValidationRuleResult(
        category="scale",
        rule_id="unity.scale.unit_scale",
        severity=ValidationSeverity.FAIL,
        status=ValidationStatus.PASS,
        message="Unit scale is 1.0 (meters)",
        auto_fixable=True
    )
    
    asset_result = AssetValidationResult(
        asset_name="Character_Rig",
        asset_type=AssetType.ARMATURE,
        risk_score=15,
        export_ready=True,
        rules_checked=42,
        passed=38,
        warnings=4,
        failures=0,
        rules=[rule_result]
    )
    
    summary = ValidationSummary(
        total_assets=1,
        total_rules=42,
        passed=38,
        warnings=4,
        failures=0,
        export_ready=True,
        average_risk_score=15.0,
        max_risk_score=15
    )
    
    report = ValidationReport(
        validation_id="550e8400-e29b-41d4-a716-446655440000",
        timestamp=datetime.utcnow().isoformat() + "Z",
        engine=EngineType.UNITY,
        strictness=StrictnessLevel.RELEASE,
        asset_count=1,
        results=[asset_result],
        summary=summary,
        validator_version="1.0.0",
        execution_time_ms=125.5
    )
    
    print("\nExample ValidationReport:")
    print(report.to_json())
