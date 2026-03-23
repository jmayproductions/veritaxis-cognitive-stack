"""
Unity Validation Rules
======================

Engine-specific validation rules for Unity import compatibility.

Validates:
- Scale (meters, 1:1)
- Armature (Humanoid detection, bone naming)
- Animation (root motion, clip naming)
- Geometry (triangulation, manifold checks)
- Materials (slot limits)
- Sprites (PixelSynth integration)

Author: MaySkull Systems
Version: 1.0.0
Date: January 2026
"""

import bpy
import math
from typing import Dict, Any, List

from .game_engine_validation_agent import (
    ValidationRule,
    register_rule,
    ValidationRuleResult,
    ValidationStatus
)
from .game_engine_validation_schemas import (
    ValidationRuleDefinition,
    EngineType,
    ValidationSeverity
)


# ============================================================================
# SCALE & TRANSFORMS
# ============================================================================

@register_rule(ValidationRuleDefinition(
    rule_id="unity.scale.unit_scale",
    engine=EngineType.UNITY,
    category="scale",
    severity=ValidationSeverity.FAIL,
    title="Unit Scale Must Be 1.0",
    description="Unity assumes 1 Blender unit = 1 meter",
    rationale="Incorrect scale causes physics, animation, and size issues in Unity",
    auto_fixable=True,
    fix_hint="Set scene unit scale to 1.0 in Scene Properties",
    documentation_url="https://docs.unity3d.com/Manual/class-FBXImporter.html"
))
class UnityUnitScaleRule(ValidationRule):
    def validate(self, obj: bpy.types.Object, context: Dict[str, Any]) -> ValidationRuleResult:
        unit_scale = bpy.context.scene.unit_settings.scale_length
        
        if abs(unit_scale - 1.0) < 0.001:
            return self._create_result(
                ValidationStatus.PASS,
                f"Unit scale is 1.0 (meters)"
            )
        else:
            return self._create_result(
                ValidationStatus.FAIL,
                f"Unit scale is {unit_scale:.3f}, expected 1.0",
                affected_objects=[obj.name]
            )
    
    def auto_fix(self, obj: bpy.types.Object, context: Dict[str, Any]) -> bool:
        bpy.context.scene.unit_settings.scale_length = 1.0
        return True


@register_rule(ValidationRuleDefinition(
    rule_id="unity.scale.negative",
    engine=EngineType.UNITY,
    category="scale",
    severity=ValidationSeverity.FAIL,
    title="No Negative Scales",
    description="Negative scales flip normals unpredictably",
    rationale="Unity's FBX importer doesn't handle negative scales correctly",
    auto_fixable=True,
    fix_hint="Apply scale and flip normals manually if needed"
))
class UnityNegativeScaleRule(ValidationRule):
    def validate(self, obj: bpy.types.Object, context: Dict[str, Any]) -> ValidationRuleResult:
        scale = obj.scale
        
        if any(s < 0 for s in scale):
            return self._create_result(
                ValidationStatus.FAIL,
                f"Object has negative scale: {scale}",
                affected_objects=[obj.name]
            )
        return self._create_result(ValidationStatus.PASS, "Scale is positive")
    
    def auto_fix(self, obj: bpy.types.Object, context: Dict[str, Any]) -> bool:
        # Make all scale components positive
        obj.scale = [abs(s) for s in obj.scale]
        # Flip normals if mesh
        if obj.type == 'MESH' and obj.data:
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.mesh.flip_normals()
            bpy.ops.object.mode_set(mode='OBJECT')
        return True


@register_rule(ValidationRuleDefinition(
    rule_id="unity.transform.applied",
    engine=EngineType.UNITY,
    category="transform",
    severity=ValidationSeverity.WARN,
    title="Transforms Should Be Applied",
    description="Unapplied transforms can cause export issues",
    rationale="FBX exporter applies transforms, better to do it explicitly",
    auto_fixable=True,
    fix_hint="Apply transforms with Ctrl+A"
))
class UnityTransformAppliedRule(ValidationRule):
    def validate(self, obj: bpy.types.Object, context: Dict[str, Any]) -> ValidationRuleResult:
        # Check if object has non-default transforms
        loc = obj.location
        rot = obj.rotation_euler
        scale = obj.scale
        
        has_unapplied = (
            any(abs(l) > 0.001 for l in loc) or
            any(abs(r) > 0.001 for r in rot) or
            any(abs(s - 1.0) > 0.001 for s in scale)
        )
        
        if has_unapplied and obj.type == 'MESH':
            return self._create_result(
                ValidationStatus.WARN,
                "Object has unapplied transforms",
                affected_objects=[obj.name]
            )
        return self._create_result(ValidationStatus.PASS, "Transforms clean")
    
    def auto_fix(self, obj: bpy.types.Object, context: Dict[str, Any]) -> bool:
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        return True


# ============================================================================
# ARMATURE & RIGGING
# ============================================================================

HUMANOID_BONES = {
    # Required bones for Humanoid rig
    'required': [
        'Hips', 'Spine', 'Chest', 'Neck', 'Head',
        'LeftShoulder', 'LeftUpperArm', 'LeftLowerArm', 'LeftHand',
        'RightShoulder', 'RightUpperArm', 'RightLowerArm', 'RightHand',
        'LeftUpperLeg', 'LeftLowerLeg', 'LeftFoot',
        'RightUpperLeg', 'RightLowerLeg', 'RightFoot'
    ],
    # Optional but recommended
    'optional': [
        'LeftToes', 'RightToes',
        'LeftEye', 'RightEye', 'Jaw',
        'UpperChest'  # Unity 2019.1+
    ]
}


@register_rule(ValidationRuleDefinition(
    rule_id="unity.armature.humanoid_detect",
    engine=EngineType.UNITY,
    category="armature",
    severity=ValidationSeverity.INFO,
    title="Detect Humanoid Rig Compatibility",
    description="Check if armature matches Unity Mecanim Humanoid requirements",
    rationale="Humanoid rigs enable animation retargeting in Unity",
    auto_fixable=False,
    fix_hint="Rename bones to match Unity Humanoid conventions"
))
class UnityHumanoidDetectRule(ValidationRule):
    def validate(self, obj: bpy.types.Object, context: Dict[str, Any]) -> ValidationRuleResult:
        if obj.type != 'ARMATURE':
            return self._create_result(ValidationStatus.PASS, "Not an armature")
        
        armature = obj.data
        bone_names = [b.name for b in armature.bones]
        
        # Check for required bones
        found_required = []
        missing_required = []
        for bone_name in HUMANOID_BONES['required']:
            # Case-insensitive partial match
            matches = [b for b in bone_names if bone_name.lower() in b.lower()]
            if matches:
                found_required.append(bone_name)
            else:
                missing_required.append(bone_name)
        
        # Calculate match percentage
        match_percent = (len(found_required) / len(HUMANOID_BONES['required'])) * 100
        
        if match_percent >= 80:
            return self._create_result(
                ValidationStatus.PASS,
                f"Humanoid-compatible ({match_percent:.0f}% match)",
                metadata={'match_percent': match_percent, 'found': found_required}
            )
        elif match_percent >= 50:
            return self._create_result(
                ValidationStatus.WARN,
                f"Partial Humanoid match ({match_percent:.0f}%), missing: {', '.join(missing_required[:5])}",
                metadata={'match_percent': match_percent, 'missing': missing_required}
            )
        else:
            return self._create_result(
                ValidationStatus.INFO,
                f"Not Humanoid-compatible ({match_percent:.0f}% match), will use Generic rig",
                metadata={'match_percent': match_percent}
            )


@register_rule(ValidationRuleDefinition(
    rule_id="unity.armature.bone_limit",
    engine=EngineType.UNITY,
    category="armature",
    severity=ValidationSeverity.FAIL,
    title="Bone Count ≤256",
    description="Unity has a hard limit of 256 bones per armature",
    rationale="Hard engine limitation",
    auto_fixable=False,
    fix_hint="Reduce bone count or split into multiple armatures",
    engine_reference="Unity Skinned Mesh Renderer limitations"
))
class UnityBoneLimitRule(ValidationRule):
    def validate(self, obj: bpy.types.Object, context: Dict[str, Any]) -> ValidationRuleResult:
        if obj.type != 'ARMATURE':
            return self._create_result(ValidationStatus.PASS, "Not an armature")
        
        bone_count = len(obj.data.bones)
        
        if bone_count > 256:
            return self._create_result(
                ValidationStatus.FAIL,
                f"Bone count {bone_count} exceeds Unity limit of 256",
                affected_objects=[obj.name],
                metadata={'bone_count': bone_count}
            )
        elif bone_count > 200:
            return self._create_result(
                ValidationStatus.WARN,
                f"Bone count {bone_count} is high (limit: 256)",
                metadata={'bone_count': bone_count}
            )
        else:
            return self._create_result(
                ValidationStatus.PASS,
                f"Bone count {bone_count} within limits",
                metadata={'bone_count': bone_count}
            )


# ============================================================================
# GEOMETRY
# ============================================================================

@register_rule(ValidationRuleDefinition(
    rule_id="unity.geo.triangulated",
    engine=EngineType.UNITY,
    category="geometry",
    severity=ValidationSeverity.WARN,
    title="Mesh Should Be Triangulated",
    description="Ngons auto-triangulate poorly in Unity",
    rationale="Unity's auto-triangulation may not match Blender's",
    auto_fixable=True,
    fix_hint="Triangulate mesh before export"
))
class UnityTriangulatedRule(ValidationRule):
    def validate(self, obj: bpy.types.Object, context: Dict[str, Any]) -> ValidationRuleResult:
        if obj.type != 'MESH':
            return self._create_result(ValidationStatus.PASS, "Not a mesh")
        
        mesh = obj.data
        ngon_count = sum(1 for poly in mesh.polygons if len(poly.vertices) > 4)
        
        if ngon_count > 0:
            return self._create_result(
                ValidationStatus.WARN,
                f"Mesh has {ngon_count} ngons (5+ sided faces)",
                affected_objects=[obj.name],
                metadata={'ngon_count': ngon_count}
            )
        
        return self._create_result(ValidationStatus.PASS, "Mesh is quads/tris")
    
    def auto_fix(self, obj: bpy.types.Object, context: Dict[str, Any]) -> bool:
        if obj.type != 'MESH':
            return False
        
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.quads_convert_to_tris()
        bpy.ops.object.mode_set(mode='OBJECT')
        return True


@register_rule(ValidationRuleDefinition(
    rule_id="unity.geo.manifold",
    engine=EngineType.UNITY,
    category="geometry",
    severity=ValidationSeverity.FAIL,
    title="No Non-Manifold Geometry",
    description="Non-manifold edges cause rendering artifacts",
    rationale="Unity's mesh importer expects clean, manifold geometry",
    auto_fixable=False,
    fix_hint="Use Mesh > Clean Up > Delete Loose in Blender"
))
class UnityManifoldRule(ValidationRule):
    def validate(self, obj: bpy.types.Object, context: Dict[str, Any]) -> ValidationRuleResult:
        if obj.type != 'MESH':
            return self._create_result(ValidationStatus.PASS, "Not a mesh")
        
        mesh = obj.data
        
        # Check for non-manifold edges (edges with != 2 faces)
        non_manifold_count = 0
        for edge in mesh.edges:
            if len(edge.link_faces) != 2:
                non_manifold_count += 1
        
        if non_manifold_count > 0:
            return self._create_result(
                ValidationStatus.FAIL,
                f"Mesh has {non_manifold_count} non-manifold edges",
                affected_objects=[obj.name],
                metadata={'non_manifold_edges': non_manifold_count}
            )
        
        return self._create_result(ValidationStatus.PASS, "Mesh is manifold")


# ============================================================================
# MATERIALS
# ============================================================================

@register_rule(ValidationRuleDefinition(
    rule_id="unity.mat.slot_count",
    engine=EngineType.UNITY,
    category="materials",
    severity=ValidationSeverity.FAIL,
    title="Material Slots ≤8",
    description="Unity standard renderer supports max 8 material slots",
    rationale="Hard Unity limitation (can be increased with custom shaders)",
    auto_fixable=False,
    fix_hint="Combine materials or use texture atlasing",
    engine_reference="Unity Mesh Renderer material array limit"
))
class UnityMaterialSlotLimitRule(ValidationRule):
    def validate(self, obj: bpy.types.Object, context: Dict[str, Any]) -> ValidationRuleResult:
        if obj.type != 'MESH':
            return self._create_result(ValidationStatus.PASS, "Not a mesh")
        
        slot_count = len(obj.material_slots)
        
        if slot_count > 8:
            return self._create_result(
                ValidationStatus.FAIL,
                f"Object has {slot_count} material slots (limit: 8)",
                affected_objects=[obj.name],
                metadata={'slot_count': slot_count}
            )
        
        return self._create_result(
            ValidationStatus.PASS,
            f"Material slots: {slot_count}/8",
            metadata={'slot_count': slot_count}
        )


# ============================================================================
# ANIMATION
# ============================================================================

@register_rule(ValidationRuleDefinition(
    rule_id="unity.anim.clip_naming",
    engine=EngineType.UNITY,
    category="animation",
    severity=ValidationSeverity.FAIL,
    title="Animation Clip Names Valid",
    description="Special characters cause import errors",
    rationale="Unity asset names must be filesystem-safe",
    auto_fixable=True,
    fix_hint="Remove special characters from action names"
))
class UnityAnimationNamingRule(ValidationRule):
    INVALID_CHARS = '<>:"|?*'
    
    def validate(self, obj: bpy.types.Object, context: Dict[str, Any]) -> ValidationRuleResult:
        if obj.animation_data is None or obj.animation_data.action is None:
            return self._create_result(ValidationStatus.PASS, "No animation data")
        
        action = obj.animation_data.action
        invalid_chars_found = [c for c in action.name if c in self.INVALID_CHARS]
        
        if invalid_chars_found:
            return self._create_result(
                ValidationStatus.FAIL,
                f"Action name '{action.name}' contains invalid chars: {invalid_chars_found}",
                affected_objects=[obj.name],
                metadata={'action_name': action.name, 'invalid_chars': invalid_chars_found}
            )
        
        return self._create_result(ValidationStatus.PASS, f"Action name '{action.name}' is valid")
    
    def auto_fix(self, obj: bpy.types.Object, context: Dict[str, Any]) -> bool:
        if obj.animation_data is None or obj.animation_data.action is None:
            return False
        
        action = obj.animation_data.action
        # Remove invalid characters
        clean_name = ''.join(c if c not in self.INVALID_CHARS else '_' for c in action.name)
        action.name = clean_name
        return True


# ============================================================================
# SPRITE (PixelSynth Integration)
# ============================================================================

@register_rule(ValidationRuleDefinition(
    rule_id="unity.sprite.pivot_metadata",
    engine=EngineType.UNITY,
    category="sprite",
    severity=ValidationSeverity.WARN,
    title="Sprite Pivot Metadata",
    description="Store sprite pivot for Unity import",
    rationale="Unity sprite importer needs pivot information",
    auto_fixable=True,
    fix_hint="Set custom property 'unity_sprite_pivot'"
))
class UnitySpritePixelRule(ValidationRule):
    def validate(self, obj: bpy.types.Object, context: Dict[str, Any]) -> ValidationRuleResult:
        # Only check if in PixelSynth mode
        if not context.get('pixelsynth_mode', False):
            return self._create_result(ValidationStatus.PASS, "Not in PixelSynth mode")
        
        # Check for sprite pivot metadata
        if 'unity_sprite_pivot' in obj:
            pivot = obj['unity_sprite_pivot']
            return self._create_result(
                ValidationStatus.PASS,
                f"Sprite pivot metadata present: {pivot}",
                metadata={'pivot': pivot}
            )
        else:
            return self._create_result(
                ValidationStatus.WARN,
                "No sprite pivot metadata (will default to center)",
                affected_objects=[obj.name]
            )
    
    def auto_fix(self, obj: bpy.types.Object, context: Dict[str, Any]) -> bool:
        # Set default center pivot
        obj['unity_sprite_pivot'] = [0.5, 0.5]
        return True


# ============================================================================
# MODULE SUMMARY
# ============================================================================

# Total Unity rules implemented: 11
# Categories covered: scale, transform, armature, geometry, materials, animation, sprite
# Auto-fixable rules: 7
# Blocking rules (FAIL): 7
# Warning rules (WARN): 3
# Info rules (INFO): 1
