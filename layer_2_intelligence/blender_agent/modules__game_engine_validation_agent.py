"""
Game Engine Validation Agent - Core Module
==========================================

Production-grade Blender asset validation system for multi-engine pipelines.

This is NOT an exporter. This is an ENGINE-AWARE LINTER.

Validates Blender assets against engine-specific constraints BEFORE export.
Prevents broken assets, animation drift, scale errors, rig incompatibilities,
sprite misalignment, and metadata loss.

Supported Engines:
- Unity (3D, meters, Humanoid rigs)
- Godot (glTF-native, flexible)
- Unreal Engine (centimeters, strict FBX)
- GameMaker Studio (sprite-first, pixel-perfect)

Author: MaySkull Systems
Version: 1.0.0
Date: January 2026
"""

import bpy
from typing import List, Dict, Optional, Callable, Any
from abc import ABC, abstractmethod
from datetime import datetime
import uuid
import time
from pathlib import Path

from .game_engine_validation_schemas import (
    ValidationRequest,
    ValidationReport,
    AssetValidationResult,
    ValidationRuleResult,
    ValidationSummary,
    EngineType,
    ValidationSeverity,
    ValidationStatus,
    StrictnessLevel,
    AssetType,
    EngineProfile,
    CoordinateSystem,
    ValidationRuleDefinition
)


# ============================================================================
# BASE VALIDATION RULE
# ============================================================================

class ValidationRule(ABC):
    """
    Base class for all validation rules.
    
    Each rule must implement:
    - validate(): Check if asset meets criteria
    - auto_fix(): Optional automatic correction
    """
    
    def __init__(self, definition: ValidationRuleDefinition):
        self.definition = definition
    
    @abstractmethod
    def validate(self, obj: bpy.types.Object, context: Dict[str, Any]) -> ValidationRuleResult:
        """
        Validate an asset against this rule.
        
        Args:
            obj: Blender object to validate
            context: Validation context (engine profile, strictness, etc.)
        
        Returns:
            ValidationRuleResult with pass/warn/fail status
        """
        pass
    
    def auto_fix(self, obj: bpy.types.Object, context: Dict[str, Any]) -> bool:
        """
        Attempt to automatically fix the issue.
        
        Args:
            obj: Blender object to fix
            context: Validation context
        
        Returns:
            True if fix was successful, False otherwise
        """
        raise NotImplementedError(f"Auto-fix not implemented for {self.definition.rule_id}")
    
    def _create_result(
        self,
        status: ValidationStatus,
        message: str,
        affected_objects: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> ValidationRuleResult:
        """Helper to create ValidationRuleResult."""
        return ValidationRuleResult(
            category=self.definition.category,
            rule_id=self.definition.rule_id,
            severity=self.definition.severity,
            status=status,
            message=message,
            auto_fixable=self.definition.auto_fixable,
            fix_hint=self.definition.fix_hint,
            affected_objects=affected_objects or [],
            metadata=metadata or {},
            documentation_url=self.definition.documentation_url,
            engine_reference=self.definition.engine_reference
        )


# ============================================================================
# RULE REGISTRY
# ============================================================================

class ValidationRuleRegistry:
    """
    Centralized registry for all validation rules.
    
    Supports:
    - Rule registration by engine and category
    - Rule lookup and filtering
    - Custom rule injection
    """
    
    def __init__(self):
        self._rules: Dict[EngineType, Dict[str, List[ValidationRule]]] = {
            engine: {} for engine in EngineType
        }
        self._rule_index: Dict[str, ValidationRule] = {}
    
    def register(self, rule: ValidationRule):
        """Register a validation rule."""
        engine = rule.definition.engine
        category = rule.definition.category
        rule_id = rule.definition.rule_id
        
        if engine not in self._rules:
            self._rules[engine] = {}
        
        if category not in self._rules[engine]:
            self._rules[engine][category] = []
        
        self._rules[engine][category].append(rule)
        self._rule_index[rule_id] = rule
    
    def get_rules_for_engine(
        self,
        engine: EngineType,
        categories: Optional[List[str]] = None,
        severity_filter: Optional[List[ValidationSeverity]] = None
    ) -> List[ValidationRule]:
        """
        Get all rules for a specific engine.
        
        Args:
            engine: Target engine
            categories: Optional list of categories to include
            severity_filter: Optional severity levels to include
        
        Returns:
            List of ValidationRule objects
        """
        if engine not in self._rules:
            return []
        
        rules = []
        for category, category_rules in self._rules[engine].items():
            if categories and category not in categories:
                continue
            
            for rule in category_rules:
                if severity_filter and rule.definition.severity not in severity_filter:
                    continue
                rules.append(rule)
        
        return rules
    
    def get_rule_by_id(self, rule_id: str) -> Optional[ValidationRule]:
        """Get a specific rule by ID."""
        return self._rule_index.get(rule_id)
    
    def get_all_categories(self, engine: EngineType) -> List[str]:
        """Get all categories for an engine."""
        return list(self._rules.get(engine, {}).keys())


# Global registry instance
RULE_REGISTRY = ValidationRuleRegistry()


def register_rule(definition: ValidationRuleDefinition):
    """Decorator to register a validation rule."""
    def decorator(rule_class):
        rule_instance = rule_class(definition)
        RULE_REGISTRY.register(rule_instance)
        return rule_class
    return decorator


# ============================================================================
# ENGINE PROFILES
# ============================================================================

class EngineProfiles:
    """Predefined engine validation profiles."""
    
    @staticmethod
    def get_unity_profile() -> EngineProfile:
        """Unity validation profile."""
        return EngineProfile(
            engine=EngineType.UNITY,
            display_name="Unity",
            version="2022.3 LTS+",
            unit_scale=1.0,  # Meters
            coordinate_system=CoordinateSystem(
                handedness="right",
                up_axis="Y",
                forward_axis="-Z"
            ),
            max_material_slots=8,  # Standard renderer limit
            max_bone_count=256,
            max_texture_size=8192,
            max_triangle_count=100000,  # Desktop budget
            supports_skeletal_animation=True,
            supports_blend_shapes=True,
            supports_vertex_colors=True,
            supports_custom_normals=True,
            preferred_mesh_format="FBX",
            preferred_texture_format="PNG",
            reserved_keywords=[
                "GameObject", "Transform", "Component", "MonoBehaviour",
                "Rigidbody", "Collider", "Camera", "Light"
            ],
            special_char_whitelist="_-.",
            enabled_categories=[
                "scale", "transform", "armature", "animation",
                "geometry", "materials", "sprite", "naming"
            ]
        )
    
    @staticmethod
    def get_godot_profile() -> EngineProfile:
        """Godot validation profile."""
        return EngineProfile(
            engine=EngineType.GODOT,
            display_name="Godot",
            version="4.x",
            unit_scale=1.0,  # Flexible, but meters is common
            coordinate_system=CoordinateSystem(
                handedness="right",
                up_axis="Y",
                forward_axis="-Z"
            ),
            max_material_slots=None,  # No hard limit
            max_bone_count=None,  # Flexible
            max_texture_size=16384,
            max_triangle_count=None,
            supports_skeletal_animation=True,
            supports_blend_shapes=True,
            supports_vertex_colors=True,
            supports_custom_normals=True,
            preferred_mesh_format="glTF",
            preferred_texture_format="PNG",
            reserved_keywords=[
                "Node", "Node2D", "Node3D", "Resource", "Object",
                "AnimationPlayer", "Skeleton3D", "MeshInstance3D"
            ],
            special_char_whitelist="_-.",
            enabled_categories=[
                "scale", "transform", "skeleton", "animation",
                "geometry", "materials", "scene", "naming"
            ]
        )
    
    @staticmethod
    def get_unreal_profile() -> EngineProfile:
        """Unreal Engine validation profile."""
        return EngineProfile(
            engine=EngineType.UNREAL,
            display_name="Unreal Engine",
            version="5.3+",
            unit_scale=0.01,  # Centimeters
            coordinate_system=CoordinateSystem(
                handedness="left",  # Converted from Blender's right-handed
                up_axis="Z",
                forward_axis="X"
            ),
            max_material_slots=64,  # Practical limit
            max_bone_count=65536,  # Theoretical limit, practical ~300
            max_texture_size=8192,
            max_triangle_count=64000,  # Nanite threshold
            supports_skeletal_animation=True,
            supports_blend_shapes=True,
            supports_vertex_colors=True,
            supports_custom_normals=True,
            preferred_mesh_format="FBX",
            preferred_texture_format="TGA",
            reserved_keywords=[
                "Actor", "Component", "SceneComponent", "StaticMesh",
                "SkeletalMesh", "AnimSequence", "Material"
            ],
            special_char_whitelist="_-",
            enabled_categories=[
                "scale", "transform", "skeleton", "animation",
                "geometry", "materials", "uv", "naming"
            ]
        )
    
    @staticmethod
    def get_gamemaker_profile() -> EngineProfile:
        """GameMaker Studio validation profile."""
        return EngineProfile(
            engine=EngineType.GAMEMAKER,
            display_name="GameMaker Studio",
            version="2023.x+",
            unit_scale=1.0,  # Pixels (sprite-first)
            coordinate_system=CoordinateSystem(
                handedness="right",
                up_axis="Y",
                forward_axis="X"  # 2D conventions
            ),
            max_material_slots=None,  # Not applicable for 2D
            max_bone_count=None,  # No skeletal animation at runtime
            max_texture_size=4096,  # Texture page limit
            max_triangle_count=None,  # 2D sprites
            supports_skeletal_animation=False,  # Frame-based only
            supports_blend_shapes=False,
            supports_vertex_colors=False,
            supports_custom_normals=False,
            preferred_mesh_format="PNG",  # Sprite sheets
            preferred_texture_format="PNG",
            reserved_keywords=[
                "sprite", "object", "instance", "room", "sound",
                "font", "path", "timeline", "shader"
            ],
            special_char_whitelist="_-",
            enabled_categories=[
                "sprite", "pixel", "origin", "animation",
                "directional", "alpha", "bbox", "texpage", "naming"
            ]
        )
    
    @staticmethod
    def get_profile(engine: EngineType) -> EngineProfile:
        """Get profile for specified engine."""
        profiles = {
            EngineType.UNITY: EngineProfiles.get_unity_profile,
            EngineType.GODOT: EngineProfiles.get_godot_profile,
            EngineType.UNREAL: EngineProfiles.get_unreal_profile,
            EngineType.GAMEMAKER: EngineProfiles.get_gamemaker_profile
        }
        return profiles[engine]()


# ============================================================================
# VALIDATION CONTEXT
# ============================================================================

class ValidationContext:
    """
    Context object passed to all validators.
    
    Contains:
    - Engine profile
    - Validation request settings
    - Shared state
    """
    
    def __init__(self, request: ValidationRequest, profile: EngineProfile):
        self.request = request
        self.profile = profile
        self.strictness = request.strictness
        self.auto_fix_enabled = request.auto_fix_enabled
        self.pixelsynth_mode = request.pixelsynth_mode
        self.sprite_first_mode = request.sprite_first_mode
        
        # Shared state
        self.shared_data: Dict[str, Any] = {}
        self.errors: List[str] = []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for passing to rules."""
        return {
            'engine': self.profile.engine,
            'profile': self.profile,
            'strictness': self.strictness,
            'auto_fix_enabled': self.auto_fix_enabled,
            'pixelsynth_mode': self.pixelsynth_mode,
            'sprite_first_mode': self.sprite_first_mode,
            'shared_data': self.shared_data
        }


# ============================================================================
# RISK SCORE CALCULATOR
# ============================================================================

class RiskScoreCalculator:
    """Calculates risk scores for validation results."""
    
    # Severity weights
    WEIGHTS = {
        ValidationSeverity.FAIL: 10,
        ValidationSeverity.WARN: 3,
        ValidationSeverity.INFO: 0
    }
    
    @staticmethod
    def calculate_asset_risk(rules: List[ValidationRuleResult]) -> int:
        """
        Calculate risk score for a single asset.
        
        Returns: 0-100 risk score
        """
        score = 0
        for rule in rules:
            if rule.status in [ValidationStatus.WARN, ValidationStatus.FAIL]:
                score += RiskScoreCalculator.WEIGHTS.get(rule.severity, 0)
        
        return min(100, score)
    
    @staticmethod
    def is_export_ready(rules: List[ValidationRuleResult]) -> bool:
        """Determine if asset is ready for export (no blocking failures)."""
        for rule in rules:
            if rule.status == ValidationStatus.FAIL:
                return False
        return True


# ============================================================================
# ASSET VALIDATOR
# ============================================================================

class AssetValidator:
    """Validates a single Blender asset against engine rules."""
    
    def __init__(self, context: ValidationContext):
        self.context = context
        self.rules = RULE_REGISTRY.get_rules_for_engine(context.profile.engine)
    
    def validate(self, obj: bpy.types.Object) -> AssetValidationResult:
        """
        Validate a single asset.
        
        Args:
            obj: Blender object to validate
        
        Returns:
            AssetValidationResult with all rule results
        """
        start_time = time.time()
        
        rule_results: List[ValidationRuleResult] = []
        context_dict = self.context.to_dict()
        
        # Run all rules
        for rule in self.rules:
            try:
                result = rule.validate(obj, context_dict)
                rule_results.append(result)
                
                # Attempt auto-fix if enabled and rule failed
                if (self.context.auto_fix_enabled and 
                    result.status in [ValidationStatus.FAIL, ValidationStatus.WARN] and
                    result.auto_fixable):
                    try:
                        if rule.auto_fix(obj, context_dict):
                            # Re-validate after fix
                            fixed_result = rule.validate(obj, context_dict)
                            rule_results[-1] = fixed_result
                    except NotImplementedError:
                        pass  # Auto-fix not available
            
            except Exception as e:
                # Rule execution failed
                error_result = ValidationRuleResult(
                    category=rule.definition.category,
                    rule_id=rule.definition.rule_id,
                    severity=ValidationSeverity.FAIL,
                    status=ValidationStatus.FAIL,
                    message=f"Rule execution error: {str(e)}",
                    auto_fixable=False
                )
                rule_results.append(error_result)
        
        # Calculate statistics
        passed = sum(1 for r in rule_results if r.status == ValidationStatus.PASS)
        warnings = sum(1 for r in rule_results if r.status == ValidationStatus.WARN)
        failures = sum(1 for r in rule_results if r.status == ValidationStatus.FAIL)
        
        # Calculate risk score
        risk_score = RiskScoreCalculator.calculate_asset_risk(rule_results)
        export_ready = RiskScoreCalculator.is_export_ready(rule_results)
        
        # Determine asset type
        asset_type = AssetType.MESH
        if obj.type == 'ARMATURE':
            asset_type = AssetType.ARMATURE
        elif obj.type == 'CAMERA':
            asset_type = AssetType.CAMERA
        elif obj.type == 'LIGHT':
            asset_type = AssetType.LIGHT
        elif obj.type == 'EMPTY':
            asset_type = AssetType.EMPTY
        
        duration = (time.time() - start_time) * 1000  # ms
        
        return AssetValidationResult(
            asset_name=obj.name,
            asset_type=asset_type,
            risk_score=risk_score,
            export_ready=export_ready,
            rules_checked=len(rule_results),
            passed=passed,
            warnings=warnings,
            failures=failures,
            rules=rule_results,
            validation_duration_ms=duration
        )


# ============================================================================
# MAIN VALIDATION AGENT
# ============================================================================

class GameEngineValidationAgent:
    """
    Main validation agent for game engine asset validation.
    
    Usage:
        request = ValidationRequest(...)
        agent = GameEngineValidationAgent(request)
        report = agent.validate()
    """
    
    VERSION = "1.0.0"
    
    def __init__(self, request: ValidationRequest):
        self.request = request
        self.profile = EngineProfiles.get_profile(request.engine)
        self.context = ValidationContext(request, self.profile)
    
    def validate(self) -> ValidationReport:
        """
        Execute validation for all specified assets.
        
        Returns:
            Complete ValidationReport
        """
        start_time = time.time()
        
        # Get assets to validate
        assets = self._resolve_assets(self.request.asset_identifiers)
        
        # Validate each asset
        results: List[AssetValidationResult] = []
        for obj in assets:
            validator = AssetValidator(self.context)
            result = validator.validate(obj)
            results.append(result)
        
        # Generate summary
        summary = self._generate_summary(results)
        
        # Create report
        report = ValidationReport(
            validation_id=str(uuid.uuid4()),
            timestamp=datetime.utcnow().isoformat() + "Z",
            engine=self.request.engine,
            strictness=self.request.strictness,
            asset_count=len(results),
            results=results,
            summary=summary,
            blend_file_path=self.request.blend_file_path,
            validator_version=self.VERSION,
            execution_time_ms=(time.time() - start_time) * 1000,
            metadata=self.request.metadata
        )
        
        return report
    
    def _resolve_assets(self, identifiers: List[str]) -> List[bpy.types.Object]:
        """
        Resolve asset identifiers to Blender objects.
        
        Supports:
        - Exact object names
        - Wildcard patterns (e.g., "Character_*")
        - Collections
        """
        assets = []
        
        for identifier in identifiers:
            # Check if it's a collection
            if identifier in bpy.data.collections:
                collection = bpy.data.collections[identifier]
                assets.extend(collection.objects)
            # Check for exact object name
            elif identifier in bpy.data.objects:
                assets.append(bpy.data.objects[identifier])
            # Wildcard pattern
            elif '*' in identifier:
                import fnmatch
                pattern = identifier
                for obj in bpy.data.objects:
                    if fnmatch.fnmatch(obj.name, pattern):
                        assets.append(obj)
            else:
                self.context.errors.append(f"Asset not found: {identifier}")
        
        return assets
    
    def _generate_summary(self, results: List[AssetValidationResult]) -> ValidationSummary:
        """Generate aggregate summary from asset results."""
        total_rules = sum(r.rules_checked for r in results)
        passed = sum(r.passed for r in results)
        warnings = sum(r.warnings for r in results)
        failures = sum(r.failures for r in results)
        export_ready = all(r.export_ready for r in results)
        
        # Collect blocking issues
        blocking_issues = []
        for result in results:
            for rule in result.get_blocking_issues():
                issue_desc = f"{result.asset_name}: {rule.message}"
                blocking_issues.append(issue_desc)
        
        # Calculate risk scores
        risk_scores = [r.risk_score for r in results]
        avg_risk = sum(risk_scores) / len(risk_scores) if risk_scores else 0.0
        max_risk = max(risk_scores) if risk_scores else 0
        
        return ValidationSummary(
            total_assets=len(results),
            total_rules=total_rules,
            passed=passed,
            warnings=warnings,
            failures=failures,
            export_ready=export_ready,
            blocking_issues=blocking_issues,
            average_risk_score=avg_risk,
            max_risk_score=max_risk
        )
    
    @classmethod
    def validate_from_request(cls, request: ValidationRequest) -> ValidationReport:
        """
        Convenience method to validate from a request object.
        
        Args:
            request: ValidationRequest
        
        Returns:
            ValidationReport
        """
        agent = cls(request)
        return agent.validate()
    
    @classmethod
    def validate_from_json(cls, json_str: str) -> ValidationReport:
        """
        Validate from JSON request string.
        
        Args:
            json_str: JSON-serialized ValidationRequest
        
        Returns:
            ValidationReport
        """
        import json
        data = json.loads(json_str)
        request = ValidationRequest.from_dict(data)
        return cls.validate_from_request(request)


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def validate_for_unity(
    asset_names: List[str],
    **kwargs
) -> ValidationReport:
    """Quick validation for Unity."""
    request = ValidationRequest(
        engine=EngineType.UNITY,
        asset_identifiers=asset_names,
        **kwargs
    )
    return GameEngineValidationAgent.validate_from_request(request)


def validate_for_godot(
    asset_names: List[str],
    **kwargs
) -> ValidationReport:
    """Quick validation for Godot."""
    request = ValidationRequest(
        engine=EngineType.GODOT,
        asset_identifiers=asset_names,
        **kwargs
    )
    return GameEngineValidationAgent.validate_from_request(request)


def validate_for_unreal(
    asset_names: List[str],
    **kwargs
) -> ValidationReport:
    """Quick validation for Unreal Engine."""
    request = ValidationRequest(
        engine=EngineType.UNREAL,
        asset_identifiers=asset_names,
        **kwargs
    )
    return GameEngineValidationAgent.validate_from_request(request)


def validate_for_gamemaker(
    asset_names: List[str],
    **kwargs
) -> ValidationReport:
    """Quick validation for GameMaker Studio."""
    request = ValidationRequest(
        engine=EngineType.GAMEMAKER,
        asset_identifiers=asset_names,
        **kwargs
    )
    return GameEngineValidationAgent.validate_from_request(request)


# ============================================================================
# MODULE EXPORTS
# ============================================================================

__all__ = [
    # Core classes
    'GameEngineValidationAgent',
    'ValidationRule',
    'ValidationRuleRegistry',
    'RULE_REGISTRY',
    'AssetValidator',
    'ValidationContext',
    'RiskScoreCalculator',
    
    # Engine profiles
    'EngineProfiles',
    
    # Decorators
    'register_rule',
    
    # Convenience functions
    'validate_for_unity',
    'validate_for_godot',
    'validate_for_unreal',
    'validate_for_gamemaker'
]
