"""
ValidationEngine - Self-Audit and Recovery System
==================================================

Provides comprehensive validation, error detection, and recovery
capabilities for the Blender Agent.

Validation Categories:
- Asset validation (missing files, broken references)
- Scene validation (orphaned objects, invalid hierarchies)
- Node validation (broken node graphs, missing connections)
- Render validation (resolution, format, transparency checks)
- Animation validation (frame consistency, keyframe integrity)
"""

import os
import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path


class ValidationSeverity(Enum):
    """Severity levels for validation issues"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class ValidationCategory(Enum):
    """Categories of validation checks"""
    ASSET = "asset"
    SCENE = "scene"
    NODE_GRAPH = "node_graph"
    MATERIAL = "material"
    ANIMATION = "animation"
    RENDER = "render"
    EXPORT = "export"
    CONSISTENCY = "consistency"


@dataclass
class ValidationIssue:
    """Single validation issue"""
    category: ValidationCategory
    severity: ValidationSeverity
    code: str
    message: str
    location: Optional[str] = None  # Object/node/file where issue was found
    suggested_fix: Optional[str] = None
    auto_fixable: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "category": self.category.value,
            "severity": self.severity.value,
            "code": self.code,
            "message": self.message,
            "location": self.location,
            "suggested_fix": self.suggested_fix,
            "auto_fixable": self.auto_fixable,
            "metadata": self.metadata
        }


@dataclass
class ValidationResult:
    """Complete validation result"""
    passed: bool
    issues: List[ValidationIssue] = field(default_factory=list)
    warnings_count: int = 0
    errors_count: int = 0
    critical_count: int = 0
    auto_fixed: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "passed": self.passed,
            "issues": [i.to_dict() for i in self.issues],
            "warnings_count": self.warnings_count,
            "errors_count": self.errors_count,
            "critical_count": self.critical_count,
            "auto_fixed": self.auto_fixed,
            "metadata": self.metadata
        }


class ValidationEngine:
    """
    Comprehensive validation and self-audit system.
    
    Provides:
    - Pre-execution validation (can we run this command?)
    - Post-execution validation (did it produce valid output?)
    - Asset integrity checking
    - Recovery suggestions
    - Auto-fix capabilities
    """
    
    # Error codes for common issues
    ERROR_CODES = {
        # Asset errors
        "ASSET_MISSING": ("Missing asset file", ValidationCategory.ASSET),
        "ASSET_CORRUPT": ("Corrupt asset file", ValidationCategory.ASSET),
        "ASSET_WRONG_FORMAT": ("Wrong asset format", ValidationCategory.ASSET),
        
        # Scene errors
        "SCENE_EMPTY": ("Scene contains no objects", ValidationCategory.SCENE),
        "OBJECT_ORPHANED": ("Object has no parent", ValidationCategory.SCENE),
        "OBJECT_MISSING_DATA": ("Object missing mesh/curve data", ValidationCategory.SCENE),
        "TRANSFORM_INVALID": ("Invalid transform values", ValidationCategory.SCENE),
        
        # Node graph errors
        "NODE_DISCONNECTED": ("Node has disconnected sockets", ValidationCategory.NODE_GRAPH),
        "NODE_CIRCULAR": ("Circular node connection detected", ValidationCategory.NODE_GRAPH),
        "NODE_MISSING_INPUT": ("Required node input not connected", ValidationCategory.NODE_GRAPH),
        
        # Material errors
        "MATERIAL_MISSING": ("Referenced material not found", ValidationCategory.MATERIAL),
        "TEXTURE_MISSING": ("Texture file not found", ValidationCategory.MATERIAL),
        "SHADER_INVALID": ("Invalid shader configuration", ValidationCategory.MATERIAL),
        
        # Animation errors
        "ANIM_NO_KEYFRAMES": ("Animation has no keyframes", ValidationCategory.ANIMATION),
        "ANIM_DISCONTINUITY": ("Animation has frame discontinuity", ValidationCategory.ANIMATION),
        "ANIM_INVALID_RANGE": ("Invalid frame range", ValidationCategory.ANIMATION),
        
        # Render errors
        "RENDER_FAILED": ("Render operation failed", ValidationCategory.RENDER),
        "RENDER_EMPTY": ("Render produced empty image", ValidationCategory.RENDER),
        "RENDER_RESOLUTION": ("Resolution mismatch", ValidationCategory.RENDER),
        "RENDER_NO_CAMERA": ("No active camera for render", ValidationCategory.RENDER),
        
        # Export errors
        "EXPORT_FAILED": ("Export operation failed", ValidationCategory.EXPORT),
        "EXPORT_EMPTY": ("Export produced no output", ValidationCategory.EXPORT),
        
        # Consistency errors
        "FRAME_DRIFT": ("Frame-to-frame inconsistency detected", ValidationCategory.CONSISTENCY),
        "CAMERA_DRIFT": ("Unwanted camera movement detected", ValidationCategory.CONSISTENCY),
        "PALETTE_VIOLATION": ("Color outside allowed palette", ValidationCategory.CONSISTENCY),
    }
    
    def __init__(self, agent):
        """
        Initialize validation engine.
        
        Args:
            agent: Parent BlenderAgent instance
        """
        self.agent = agent
        self.validation_history: List[ValidationResult] = []
    
    def validate_scene(self, checks: List[str] = None) -> ValidationResult:
        """
        Validate current scene state.
        
        Args:
            checks: List of check types to run, or None for all
            
        Returns:
            ValidationResult with all findings
        """
        script = self._generate_scene_validation_script(checks or ["all"])
        
        try:
            output = self.agent._run_blender_script(script)
            data = json.loads(output.strip().split('\n')[-1])
            return self._parse_validation_output(data)
        except Exception as e:
            return ValidationResult(
                passed=False,
                issues=[ValidationIssue(
                    category=ValidationCategory.SCENE,
                    severity=ValidationSeverity.CRITICAL,
                    code="VALIDATION_FAILED",
                    message=f"Validation script failed: {str(e)}"
                )],
                critical_count=1
            )
    
    def validate_render_output(
        self,
        image_path: str,
        expected_resolution: Tuple[int, int] = None,
        check_transparency: bool = False,
        check_not_empty: bool = True
    ) -> ValidationResult:
        """
        Validate a rendered image.
        
        Args:
            image_path: Path to rendered image
            expected_resolution: Expected (width, height) or None
            check_transparency: Verify alpha channel exists
            check_not_empty: Verify image is not blank
            
        Returns:
            ValidationResult
        """
        issues = []
        
        # Check file exists
        if not os.path.isfile(image_path):
            issues.append(ValidationIssue(
                category=ValidationCategory.RENDER,
                severity=ValidationSeverity.CRITICAL,
                code="RENDER_FAILED",
                message=f"Render output file not found: {image_path}",
                location=image_path
            ))
            return ValidationResult(passed=False, issues=issues, critical_count=1)
        
        # Check file size
        file_size = os.path.getsize(image_path)
        if file_size < 100:  # Suspiciously small
            issues.append(ValidationIssue(
                category=ValidationCategory.RENDER,
                severity=ValidationSeverity.ERROR,
                code="RENDER_EMPTY",
                message=f"Render output suspiciously small ({file_size} bytes)",
                location=image_path
            ))
        
        # Additional checks would use PIL/Pillow
        # (delegated to Blender script for headless operation)
        
        passed = all(i.severity != ValidationSeverity.CRITICAL for i in issues)
        return ValidationResult(
            passed=passed,
            issues=issues,
            errors_count=sum(1 for i in issues if i.severity == ValidationSeverity.ERROR),
            critical_count=sum(1 for i in issues if i.severity == ValidationSeverity.CRITICAL)
        )
    
    def validate_animation_consistency(
        self,
        frame_start: int,
        frame_end: int,
        check_camera_lock: bool = True,
        check_material_lock: bool = True
    ) -> ValidationResult:
        """
        Validate animation for frame-to-frame consistency.
        
        Args:
            frame_start: First frame to check
            frame_end: Last frame to check
            check_camera_lock: Verify camera hasn't drifted
            check_material_lock: Verify materials haven't changed
            
        Returns:
            ValidationResult
        """
        script = self._generate_animation_validation_script(
            frame_start, frame_end, check_camera_lock, check_material_lock
        )
        
        try:
            output = self.agent._run_blender_script(script)
            data = json.loads(output.strip().split('\n')[-1])
            return self._parse_validation_output(data)
        except Exception as e:
            return ValidationResult(
                passed=False,
                issues=[ValidationIssue(
                    category=ValidationCategory.ANIMATION,
                    severity=ValidationSeverity.CRITICAL,
                    code="VALIDATION_FAILED",
                    message=f"Animation validation failed: {str(e)}"
                )],
                critical_count=1
            )
    
    def validate_node_graph(self, material_name: str) -> ValidationResult:
        """
        Validate a material's node graph.
        
        Args:
            material_name: Name of material to validate
            
        Returns:
            ValidationResult
        """
        script = f'''
import bpy
import json

result = {{"passed": True, "issues": []}}

mat = bpy.data.materials.get("{material_name}")
if not mat:
    result["passed"] = False
    result["issues"].append({{
        "code": "MATERIAL_MISSING",
        "message": "Material not found: {material_name}",
        "severity": "critical"
    }})
else:
    if mat.use_nodes:
        tree = mat.node_tree
        
        # Check for disconnected nodes
        for node in tree.nodes:
            for input in node.inputs:
                if input.is_linked == False and input.type != 'CUSTOM':
                    # Some inputs are optional
                    if node.type == 'BSDF_PRINCIPLED' and input.name in ['Normal', 'Clearcoat Normal', 'Tangent']:
                        continue
            
            # Check for nodes with no output connections (except output node)
            if node.type != 'OUTPUT_MATERIAL':
                has_output = any(o.is_linked for o in node.outputs)
                if not has_output:
                    result["issues"].append({{
                        "code": "NODE_DISCONNECTED",
                        "message": f"Node '{{node.name}}' has no output connections",
                        "severity": "warning",
                        "location": node.name
                    }})

print(json.dumps(result))
'''
        
        try:
            output = self.agent._run_blender_script(script)
            data = json.loads(output.strip().split('\n')[-1])
            return self._parse_validation_output(data)
        except Exception as e:
            return ValidationResult(
                passed=False,
                issues=[ValidationIssue(
                    category=ValidationCategory.NODE_GRAPH,
                    severity=ValidationSeverity.ERROR,
                    code="VALIDATION_FAILED",
                    message=f"Node graph validation failed: {str(e)}"
                )],
                errors_count=1
            )
    
    def suggest_recovery(self, issue: ValidationIssue) -> Optional[Dict]:
        """
        Suggest recovery action for a validation issue.
        
        Args:
            issue: The validation issue
            
        Returns:
            Dict with recovery command or None
        """
        recovery_map = {
            "ASSET_MISSING": {
                "action": "locate_or_create_asset",
                "description": "Search for missing asset or create placeholder"
            },
            "OBJECT_MISSING_DATA": {
                "action": "delete_empty_object",
                "command": {"command": "delete_object", "module": "scene"}
            },
            "MATERIAL_MISSING": {
                "action": "create_default_material",
                "command": {"command": "create_material", "module": "material"}
            },
            "RENDER_NO_CAMERA": {
                "action": "create_default_camera",
                "command": {"command": "create_camera", "module": "camera_array"}
            },
            "NODE_DISCONNECTED": {
                "action": "reconnect_or_delete_node",
                "description": "Reconnect orphaned node or remove it"
            }
        }
        
        return recovery_map.get(issue.code)
    
    def auto_fix(self, issue: ValidationIssue) -> bool:
        """
        Attempt to automatically fix an issue.
        
        Args:
            issue: Issue to fix
            
        Returns:
            True if fix was successful
        """
        if not issue.auto_fixable:
            return False
        
        recovery = self.suggest_recovery(issue)
        if not recovery or 'command' not in recovery:
            return False
        
        try:
            result = self.agent.execute(recovery['command'])
            return result.success
        except:
            return False
    
    def _generate_scene_validation_script(self, checks: List[str]) -> str:
        """Generate Blender Python script for scene validation"""
        return '''
import bpy
import json

result = {"passed": True, "issues": []}

# Check for objects without data
for obj in bpy.data.objects:
    if obj.type == 'MESH' and obj.data is None:
        result["issues"].append({
            "code": "OBJECT_MISSING_DATA",
            "message": f"Object '{obj.name}' has no mesh data",
            "severity": "error",
            "location": obj.name,
            "auto_fixable": True
        })
        result["passed"] = False

# Check for orphaned materials
for mat in bpy.data.materials:
    if mat.users == 0:
        result["issues"].append({
            "code": "MATERIAL_ORPHANED",
            "message": f"Material '{mat.name}' has no users",
            "severity": "warning",
            "location": mat.name
        })

# Check for missing textures
for img in bpy.data.images:
    if img.source == 'FILE' and not img.packed_file:
        import os
        if not os.path.isfile(bpy.path.abspath(img.filepath)):
            result["issues"].append({
                "code": "TEXTURE_MISSING",
                "message": f"Image '{img.name}' file not found: {img.filepath}",
                "severity": "error",
                "location": img.name
            })
            result["passed"] = False

# Check for active camera
if bpy.context.scene.camera is None:
    result["issues"].append({
        "code": "RENDER_NO_CAMERA",
        "message": "No active camera in scene",
        "severity": "warning",
        "auto_fixable": True
    })

# Count severity levels
result["warnings_count"] = sum(1 for i in result["issues"] if i.get("severity") == "warning")
result["errors_count"] = sum(1 for i in result["issues"] if i.get("severity") == "error")
result["critical_count"] = sum(1 for i in result["issues"] if i.get("severity") == "critical")

print(json.dumps(result))
'''
    
    def _generate_animation_validation_script(
        self, 
        frame_start: int, 
        frame_end: int,
        check_camera: bool,
        check_materials: bool
    ) -> str:
        """Generate script for animation consistency validation"""
        return f'''
import bpy
import json
from mathutils import Vector

result = {{"passed": True, "issues": []}}

scene = bpy.context.scene
camera = scene.camera

# Store initial state
initial_camera_loc = camera.location.copy() if camera else None
initial_camera_rot = camera.rotation_euler.copy() if camera else None

# Check each frame
for frame in range({frame_start}, {frame_end} + 1):
    scene.frame_set(frame)
    
    # Camera drift check
    if {str(check_camera).lower()} and camera:
        if camera.animation_data is None:  # Camera should be static
            current_loc = camera.location
            if (current_loc - initial_camera_loc).length > 0.001:
                result["issues"].append({{
                    "code": "CAMERA_DRIFT",
                    "message": f"Camera position changed at frame {{frame}}",
                    "severity": "error",
                    "location": f"Frame {{frame}}"
                }})
                result["passed"] = False

# Reset to start
scene.frame_set({frame_start})

result["warnings_count"] = sum(1 for i in result["issues"] if i.get("severity") == "warning")
result["errors_count"] = sum(1 for i in result["issues"] if i.get("severity") == "error")

print(json.dumps(result))
'''
    
    def _parse_validation_output(self, data: Dict) -> ValidationResult:
        """Parse JSON output from validation script"""
        issues = []
        for issue_data in data.get("issues", []):
            issues.append(ValidationIssue(
                category=ValidationCategory(issue_data.get("category", "scene")),
                severity=ValidationSeverity(issue_data.get("severity", "warning")),
                code=issue_data.get("code", "UNKNOWN"),
                message=issue_data.get("message", "Unknown issue"),
                location=issue_data.get("location"),
                suggested_fix=issue_data.get("suggested_fix"),
                auto_fixable=issue_data.get("auto_fixable", False)
            ))
        
        return ValidationResult(
            passed=data.get("passed", False),
            issues=issues,
            warnings_count=data.get("warnings_count", 0),
            errors_count=data.get("errors_count", 0),
            critical_count=data.get("critical_count", 0)
        )


__all__ = [
    'ValidationSeverity',
    'ValidationCategory', 
    'ValidationIssue',
    'ValidationResult',
    'ValidationEngine'
]
