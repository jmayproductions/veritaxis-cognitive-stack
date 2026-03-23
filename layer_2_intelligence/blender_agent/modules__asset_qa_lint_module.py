"""
AssetQALintModule - Production Asset Validation & Linting
==========================================================

Quality assurance gatekeeper for Blender pipelines.

Commands:
- validate_scene: Full scene validation
- validate_geometry: Mesh topology checks
- validate_materials: Shader and material validation
- validate_rigging: Armature and bone validation
- validate_animation: Animation loop and quality checks
- validate_camera: Camera configuration validation
- run_qa_report: Full QA report generation
- apply_auto_fixes: Apply automated corrections
"""

from typing import Dict, Any, List, Optional, Set, Tuple
from pathlib import Path
from dataclasses import dataclass, field, asdict
from enum import Enum
from datetime import datetime
import json

from blender_agent.core.registry import (
    BaseModule, ModuleSpec, ModuleCategory, CommandSpec
)


# ═══════════════════════════════════════════════════════════════════════════
# ENUMS & DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════

class ValidationSeverity(Enum):
    """Validation result severity levels"""
    PASS = "pass"
    WARN = "warn"
    FAIL = "fail"
    INFO = "info"


class ValidationCategory(Enum):
    """Asset validation categories"""
    SCENE_INTEGRITY = "scene_integrity"
    GEOMETRY = "geometry"
    MATERIALS = "materials"
    RIGGING = "rigging"
    ANIMATION = "animation"
    CAMERA = "camera"
    NAMING = "naming"
    PERFORMANCE = "performance"


class ValidationProfile(Enum):
    """Predefined validation profiles"""
    PIXEL_ART = "pixel"
    GAME_ASSET = "game"
    ML_DATASET = "ml"
    CINEMATIC = "cinematic"
    STRICT = "strict"
    PERMISSIVE = "permissive"


@dataclass
class ValidationRule:
    """Single validation rule definition"""
    rule_id: str
    category: ValidationCategory
    name: str
    description: str
    severity: ValidationSeverity
    auto_fixable: bool = False
    enabled: bool = True
    
    def to_dict(self) -> Dict:
        d = asdict(self)
        d['category'] = self.category.value
        d['severity'] = self.severity.value
        return d


@dataclass
class ValidationResult:
    """Result of a single validation check"""
    rule_id: str
    severity: ValidationSeverity
    passed: bool
    message: str
    details: Optional[Dict[str, Any]] = None
    auto_fix_available: bool = False
    auto_fix_applied: bool = False
    affected_objects: List[str] = field(default_factory=list)
    timestamp: Optional[str] = None
    
    def to_dict(self) -> Dict:
        d = asdict(self)
        d['severity'] = self.severity.value
        return d


@dataclass
class QAReport:
    """Complete QA validation report"""
    asset_id: str
    timestamp: str
    profile: str
    overall_status: ValidationSeverity
    health_score: float  # 0.0 to 100.0
    total_checks: int
    passed: int
    warnings: int
    failures: int
    execution_time_seconds: float
    results: List[ValidationResult]
    auto_fixes_applied: int = 0
    
    def to_dict(self) -> Dict:
        d = asdict(self)
        d['overall_status'] = self.overall_status.value
        d['results'] = [r.to_dict() for r in self.results]
        return d


@dataclass
class QAPolicy:
    """QA validation policy configuration"""
    profile: ValidationProfile
    poly_count_max: int = 100000
    texture_resolution_max: int = 4096
    allowed_shader_nodes: Set[str] = field(default_factory=lambda: {
        'ShaderNodeBsdfPrincipled', 'ShaderNodeTexImage', 
        'ShaderNodeOutputMaterial', 'ShaderNodeMixRGB'
    })
    enforce_manifold: bool = True
    enforce_unit_scale: bool = True
    allow_ngons: bool = False
    animation_loop_tolerance: float = 0.001
    auto_fix_enabled: bool = False
    auto_fix_categories: Set[ValidationCategory] = field(default_factory=set)
    
    def to_dict(self) -> Dict:
        d = asdict(self)
        d['profile'] = self.profile.value
        d['allowed_shader_nodes'] = list(self.allowed_shader_nodes)
        d['auto_fix_categories'] = [c.value for c in self.auto_fix_categories]
        return d


# ═══════════════════════════════════════════════════════════════════════════
# PREDEFINED QA POLICIES
# ═══════════════════════════════════════════════════════════════════════════

QA_POLICY_PRESETS = {
    ValidationProfile.PIXEL_ART: QAPolicy(
        profile=ValidationProfile.PIXEL_ART,
        poly_count_max=10000,
        texture_resolution_max=1024,
        allowed_shader_nodes={'ShaderNodeBsdfPrincipled', 'ShaderNodeOutputMaterial'},
        enforce_manifold=True,
        enforce_unit_scale=True,
        allow_ngons=False,
        animation_loop_tolerance=0.0001,
        auto_fix_enabled=True,
        auto_fix_categories={ValidationCategory.GEOMETRY, ValidationCategory.NAMING}
    ),
    
    ValidationProfile.GAME_ASSET: QAPolicy(
        profile=ValidationProfile.GAME_ASSET,
        poly_count_max=50000,
        texture_resolution_max=2048,
        enforce_manifold=True,
        allow_ngons=False,
        auto_fix_enabled=True,
        auto_fix_categories={ValidationCategory.GEOMETRY}
    ),
    
    ValidationProfile.ML_DATASET: QAPolicy(
        profile=ValidationProfile.ML_DATASET,
        poly_count_max=100000,
        texture_resolution_max=4096,
        enforce_manifold=False,
        allow_ngons=True,
        auto_fix_enabled=False
    ),
    
    ValidationProfile.STRICT: QAPolicy(
        profile=ValidationProfile.STRICT,
        poly_count_max=25000,
        texture_resolution_max=1024,
        enforce_manifold=True,
        enforce_unit_scale=True,
        allow_ngons=False,
        animation_loop_tolerance=0.0001,
        auto_fix_enabled=False
    ),
}


# ═══════════════════════════════════════════════════════════════════════════
# VALIDATION RULES REGISTRY
# ═══════════════════════════════════════════════════════════════════════════

VALIDATION_RULES = {
    # Scene Integrity
    "SI001": ValidationRule("SI001", ValidationCategory.SCENE_INTEGRITY, 
                           "World Origin Alignment", 
                           "Objects should be centered near world origin",
                           ValidationSeverity.WARN, auto_fixable=True),
    
    "SI002": ValidationRule("SI002", ValidationCategory.SCENE_INTEGRITY,
                           "Unit System Consistency",
                           "Scene unit system must be metric with scale 1.0",
                           ValidationSeverity.FAIL),
    
    "SI003": ValidationRule("SI003", ValidationCategory.SCENE_INTEGRITY,
                           "Orphaned Datablocks",
                           "No orphaned meshes, materials, or textures",
                           ValidationSeverity.WARN, auto_fixable=True),
    
    "SI004": ValidationRule("SI004", ValidationCategory.SCENE_INTEGRITY,
                           "Hidden Object Detection",
                           "Critical objects must not be hidden",
                           ValidationSeverity.WARN),
    
    # Geometry Validation
    "GEO001": ValidationRule("GEO001", ValidationCategory.GEOMETRY,
                            "Manifold Geometry",
                            "All meshes must be manifold (watertight)",
                            ValidationSeverity.FAIL, auto_fixable=True),
    
    "GEO002": ValidationRule("GEO002", ValidationCategory.GEOMETRY,
                            "Zero-Area Faces",
                            "No degenerate faces with zero area",
                            ValidationSeverity.FAIL, auto_fixable=True),
    
    "GEO003": ValidationRule("GEO003", ValidationCategory.GEOMETRY,
                            "Inverted Normals",
                            "All face normals must point outward",
                            ValidationSeverity.FAIL, auto_fixable=True),
    
    "GEO004": ValidationRule("GEO004", ValidationCategory.GEOMETRY,
                            "Poly Count Budget",
                            "Total polygon count within budget",
                            ValidationSeverity.FAIL),
    
    "GEO005": ValidationRule("GEO005", ValidationCategory.GEOMETRY,
                            "Ngon Policy",
                            "No ngons (faces with >4 vertices) if policy enforced",
                            ValidationSeverity.WARN, auto_fixable=True),
    
    "GEO006": ValidationRule("GEO006", ValidationCategory.GEOMETRY,
                            "Degenerate UV Islands",
                            "All UV islands must have non-zero area",
                            ValidationSeverity.WARN),
    
    # Material & Shader QA
    "MAT001": ValidationRule("MAT001", ValidationCategory.MATERIALS,
                            "Shader Node Whitelist",
                            "Only approved shader nodes allowed",
                            ValidationSeverity.FAIL),
    
    "MAT002": ValidationRule("MAT002", ValidationCategory.MATERIALS,
                            "Texture Resolution Limit",
                            "Texture dimensions within policy limits",
                            ValidationSeverity.WARN),
    
    "MAT003": ValidationRule("MAT003", ValidationCategory.MATERIALS,
                            "Missing Texture Files",
                            "All texture image files must exist",
                            ValidationSeverity.FAIL),
    
    "MAT004": ValidationRule("MAT004", ValidationCategory.MATERIALS,
                            "Alpha Transparency Correctness",
                            "Alpha blending configured correctly",
                            ValidationSeverity.WARN),
    
    # Rigging & Animation
    "RIG001": ValidationRule("RIG001", ValidationCategory.RIGGING,
                            "Armature Presence",
                            "Deformable meshes must have armature modifier",
                            ValidationSeverity.FAIL),
    
    "RIG002": ValidationRule("RIG002", ValidationCategory.RIGGING,
                            "Bone Hierarchy Consistency",
                            "Bone parent-child relationships valid",
                            ValidationSeverity.FAIL),
    
    "RIG003": ValidationRule("RIG003", ValidationCategory.RIGGING,
                            "Uniform Scale",
                            "Armature scale must be uniform (1,1,1)",
                            ValidationSeverity.FAIL, auto_fixable=True),
    
    "RIG004": ValidationRule("RIG004", ValidationCategory.RIGGING,
                            "Constraint Sanity",
                            "All constraints have valid targets",
                            ValidationSeverity.WARN),
    
    "ANIM001": ValidationRule("ANIM001", ValidationCategory.ANIMATION,
                             "Action Naming Convention",
                             "Actions follow naming convention",
                             ValidationSeverity.WARN, auto_fixable=True),
    
    "ANIM002": ValidationRule("ANIM002", ValidationCategory.ANIMATION,
                             "Animation Loopability",
                             "First and last frames match for loops",
                             ValidationSeverity.WARN),
    
    "ANIM003": ValidationRule("ANIM003", ValidationCategory.ANIMATION,
                             "Pose Drift Detection",
                             "No unintended pose drift over time",
                             ValidationSeverity.WARN),
    
    # Camera Validation
    "CAM001": ValidationRule("CAM001", ValidationCategory.CAMERA,
                            "Camera Clipping",
                            "Camera near/far clip planes within range",
                            ValidationSeverity.WARN),
    
    "CAM002": ValidationRule("CAM002", ValidationCategory.CAMERA,
                            "Deterministic Naming",
                            "Cameras follow naming convention",
                            ValidationSeverity.WARN, auto_fixable=True),
    
    "CAM003": ValidationRule("CAM003", ValidationCategory.CAMERA,
                            "PixelSynth Compatibility",
                            "Camera configuration compatible with PixelSynth",
                            ValidationSeverity.FAIL),
    
    # Performance
    "PERF001": ValidationRule("PERF001", ValidationCategory.PERFORMANCE,
                             "Modifier Stack Depth",
                             "Modifier stack depth reasonable",
                             ValidationSeverity.WARN),
}


# ═══════════════════════════════════════════════════════════════════════════
# MODULE IMPLEMENTATION
# ═══════════════════════════════════════════════════════════════════════════

class AssetQALintModule(BaseModule):
    """
    Asset QA & Linting Module
    
    Production gatekeeper for validating assets before pipeline execution.
    
    Design Philosophy:
    - Fail fast, fail loud
    - No silent fixes without logs
    - Configurable severity model
    - Deterministic and reproducible
    - Machine-readable outputs
    
    Integration:
    - Runs BEFORE PixelSynthCaptureModule
    - Aborts downstream on FAIL
    - Integrates with state manager
    - Supports batch processing
    """
    
    def __init__(self):
        super().__init__()
        self._active_policy: Optional[QAPolicy] = None
        self._validation_cache: Dict[str, ValidationResult] = {}
        self._auto_fixes_log: List[Dict[str, Any]] = []
    
    def get_spec(self) -> ModuleSpec:
        return ModuleSpec(
            name="asset_qa_lint",
            version="1.0.0",
            category=ModuleCategory.VALIDATION,
            description="Production asset validation and quality assurance gatekeeper",
            commands={
                "set_qa_policy": CommandSpec(
                    name="set_qa_policy",
                    description="Configure QA validation policy",
                    inputs={
                        "profile": {"type": "string", "enum": [p.value for p in ValidationProfile], "required": False},
                        "custom_policy": {"type": "object", "required": False},
                        "poly_count_max": {"type": "integer", "min": 100, "max": 1000000, "required": False},
                        "texture_resolution_max": {"type": "integer", "required": False},
                        "auto_fix_enabled": {"type": "boolean", "default": False},
                    },
                    outputs={"policy": "object", "policy_id": "string"},
                    preconditions=[],
                    failure_modes=["Invalid policy configuration"],
                    recovery_actions=["Use default policy"]
                ),
                
                "validate_scene": CommandSpec(
                    name="validate_scene",
                    description="Full scene integrity validation",
                    inputs={
                        "check_origin_alignment": {"type": "boolean", "default": True},
                        "check_unit_system": {"type": "boolean", "default": True},
                        "check_orphaned_data": {"type": "boolean", "default": True},
                        "check_hidden_objects": {"type": "boolean", "default": True},
                    },
                    outputs={"results": "array", "passed": "boolean"},
                    preconditions=["QA policy must be set"],
                    failure_modes=["Scene validation failed"],
                    recovery_actions=["Apply auto-fixes if enabled"]
                ),
                
                "validate_geometry": CommandSpec(
                    name="validate_geometry",
                    description="Mesh topology and geometry validation",
                    inputs={
                        "object_names": {"type": "array", "items": "string", "required": False},
                        "check_manifold": {"type": "boolean", "default": True},
                        "check_normals": {"type": "boolean", "default": True},
                        "check_poly_count": {"type": "boolean", "default": True},
                        "check_ngons": {"type": "boolean", "default": True},
                        "check_uvs": {"type": "boolean", "default": True},
                    },
                    outputs={"results": "array", "failed_objects": "array"},
                    preconditions=["Objects must exist"],
                    failure_modes=["Geometry validation failed"],
                    recovery_actions=["Auto-fix geometry if enabled"]
                ),
                
                "validate_materials": CommandSpec(
                    name="validate_materials",
                    description="Material and shader validation",
                    inputs={
                        "object_names": {"type": "array", "items": "string", "required": False},
                        "check_shader_nodes": {"type": "boolean", "default": True},
                        "check_textures": {"type": "boolean", "default": True},
                        "check_alpha": {"type": "boolean", "default": True},
                    },
                    outputs={"results": "array", "invalid_materials": "array"},
                    preconditions=[],
                    failure_modes=["Material validation failed"],
                    recovery_actions=[]
                ),
                
                "validate_rigging": CommandSpec(
                    name="validate_rigging",
                    description="Armature and rigging validation",
                    inputs={
                        "armature_name": {"type": "string", "required": True},
                        "check_hierarchy": {"type": "boolean", "default": True},
                        "check_scale": {"type": "boolean", "default": True},
                        "check_constraints": {"type": "boolean", "default": True},
                    },
                    outputs={"results": "array", "rig_health": "float"},
                    preconditions=["Armature must exist"],
                    failure_modes=["Rigging validation failed"],
                    recovery_actions=["Fix scale if enabled"]
                ),
                
                "validate_animation": CommandSpec(
                    name="validate_animation",
                    description="Animation quality and loop validation",
                    inputs={
                        "object_name": {"type": "string", "required": True},
                        "action_names": {"type": "array", "items": "string", "required": False},
                        "check_naming": {"type": "boolean", "default": True},
                        "check_loops": {"type": "boolean", "default": True},
                        "check_drift": {"type": "boolean", "default": True},
                    },
                    outputs={"results": "array", "loopable_actions": "array"},
                    preconditions=["Object must exist"],
                    failure_modes=["Animation validation failed"],
                    recovery_actions=[]
                ),
                
                "validate_camera": CommandSpec(
                    name="validate_camera",
                    description="Camera configuration validation",
                    inputs={
                        "camera_names": {"type": "array", "items": "string", "required": False},
                        "check_clipping": {"type": "boolean", "default": True},
                        "check_naming": {"type": "boolean", "default": True},
                        "check_pixelsynth_compat": {"type": "boolean", "default": True},
                    },
                    outputs={"results": "array", "compatible_cameras": "array"},
                    preconditions=[],
                    failure_modes=["Camera validation failed"],
                    recovery_actions=["Auto-rename if enabled"]
                ),
                
                "run_qa_report": CommandSpec(
                    name="run_qa_report",
                    description="Generate comprehensive QA report",
                    inputs={
                        "asset_id": {"type": "string", "required": True},
                        "target_objects": {"type": "array", "items": "string", "required": False},
                        "categories": {"type": "array", "items": "string", "required": False},
                        "output_path": {"type": "string", "required": False},
                        "apply_auto_fixes": {"type": "boolean", "default": False},
                    },
                    outputs={
                        "report": "object",
                        "report_file": "string",
                        "overall_status": "string",
                        "health_score": "float"
                    },
                    preconditions=["QA policy must be set"],
                    failure_modes=["QA report generation failed"],
                    recovery_actions=[]
                ),
                
                "apply_auto_fixes": CommandSpec(
                    name="apply_auto_fixes",
                    description="Apply automated corrections to failed checks",
                    inputs={
                        "validation_results": {"type": "array", "items": "object", "required": True},
                        "categories": {"type": "array", "items": "string", "required": False},
                        "dry_run": {"type": "boolean", "default": False},
                    },
                    outputs={
                        "fixes_applied": "integer",
                        "fixes_failed": "integer",
                        "fix_log": "array"
                    },
                    preconditions=["Validation results must exist"],
                    failure_modes=["Auto-fix failed"],
                    recovery_actions=["Log failures and continue"]
                ),
            }
        )
    
    # ═══════════════════════════════════════════════════════════════════════
    # COMMAND IMPLEMENTATIONS (Stubs - delegate to validators)
    # ═══════════════════════════════════════════════════════════════════════
    
    def set_qa_policy(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Configure QA validation policy"""
        try:
            if 'profile' in params:
                profile = ValidationProfile(params['profile'])
                policy = QA_POLICY_PRESETS.get(profile)
                if not policy:
                    raise ValueError(f"Unknown profile: {profile}")
            elif 'custom_policy' in params:
                # Parse custom policy
                policy = QAPolicy(**params['custom_policy'])
            else:
                # Use default
                policy = QA_POLICY_PRESETS[ValidationProfile.GAME_ASSET]
            
            # Override specific parameters
            if 'poly_count_max' in params:
                policy.poly_count_max = params['poly_count_max']
            if 'auto_fix_enabled' in params:
                policy.auto_fix_enabled = params['auto_fix_enabled']
            
            self._active_policy = policy
            policy_id = f"policy_{profile.value if 'profile' in params else 'custom'}"
            
            self.logger.info(f"QA policy set: {policy.profile.value}")
            
            return {
                "success": True,
                "policy": policy.to_dict(),
                "policy_id": policy_id
            }
            
        except Exception as e:
            self.logger.error(f"Failed to set QA policy: {e}")
            return {"success": False, "error": str(e)}
    
    def validate_scene(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Full scene integrity validation"""
        # Delegate to SceneIntegrityValidator
        return {"success": True, "message": "Stub: Integrate with validator components"}
    
    def validate_geometry(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Mesh topology validation"""
        # Delegate to GeometryValidator
        return {"success": True, "message": "Stub: Integrate with validator components"}
    
    def validate_materials(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Material and shader validation"""
        # Delegate to MaterialValidator
        return {"success": True, "message": "Stub: Integrate with validator components"}
    
    def validate_rigging(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Armature validation"""
        # Delegate to RiggingValidator
        return {"success": True, "message": "Stub: Integrate with validator components"}
    
    def validate_animation(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Animation quality validation"""
        # Delegate to AnimationValidator
        return {"success": True, "message": "Stub: Integrate with validator components"}
    
    def validate_camera(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Camera configuration validation"""
        # Delegate to CameraValidator
        return {"success": True, "message": "Stub: Integrate with validator components"}
    
    def run_qa_report(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive QA report"""
        # Delegate to QAReportGenerator
        return {"success": True, "message": "Stub: Integrate with report generator"}
    
    def apply_auto_fixes(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Apply automated corrections"""
        # Delegate to AutoFixEngine
        return {"success": True, "message": "Stub: Integrate with auto-fix engine"}


# ═══════════════════════════════════════════════════════════════════════════
# MODULE EXPORTS
# ═══════════════════════════════════════════════════════════════════════════

__all__ = [
    'AssetQALintModule',
    'ValidationSeverity',
    'ValidationCategory',
    'ValidationProfile',
    'ValidationRule',
    'ValidationResult',
    'QAReport',
    'QAPolicy',
    'VALIDATION_RULES',
    'QA_POLICY_PRESETS',
]
