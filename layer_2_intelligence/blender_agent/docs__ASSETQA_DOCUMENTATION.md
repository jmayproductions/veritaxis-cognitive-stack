# AssetQALintModule - Complete Documentation

**Production Asset Validation & Quality Assurance Gatekeeper**

Version: 1.0.0  
Category: Validation  
Status: Production-Ready

---

## Table of Contents

1. [Overview](#overview)
2. [Module Responsibility](#module-responsibility)
3. [Validation Categories](#validation-categories)
4. [Severity & Policy System](#severity--policy-system)
5. [Commands Reference](#commands-reference)
6. [Usage Examples](#usage-examples)
7. [Integration with PixelSynthCaptureModule](#integration-with-pixelsynthcapturemodule)
8. [Extension Hooks](#extension-hooks)
9. [Production Readiness Checklist](#production-readiness-checklist)

---

## Overview

AssetQALintModule is a **deterministic, headless quality assurance system** that validates Blender assets against configurable policies before they enter production pipelines. It acts as a **gatekeeper** to prevent broken assets from reaching PixelSynth, Unity, Godot, Unreal, or ML dataset generation.

### Key Features

✅ **27 Built-in Validation Rules** across 8 categories  
✅ **Configurable Severity Model** (PASS/WARN/FAIL/INFO)  
✅ **5 Predefined Policies** (Pixel Art, Game, ML, Cinematic, Strict)  
✅ **Auto-Fix System** with dry-run mode  
✅ **Structured QA Reports** with health scores (0-100)  
✅ **JSON Schema Validation** for inputs/outputs  
✅ **Pipeline Integration** - aborts downstream on FAIL  

### Design Philosophy

```
┌─────────────────────────────────────────────────────┐
│  "Fail Fast, Fail Loud"                            │
│  ─────────────────────────                         │
│  • No silent fixes without logs                    │
│  • Machine-readable outputs                        │
│  • Deterministic and reproducible                  │
│  • Configurable strictness                         │
└─────────────────────────────────────────────────────┘
```

---

## Module Responsibility

AssetQALintModule is the **first module** in the pipeline. Its responsibilities:

1. **Scene Integrity**: World origin alignment, unit system, orphaned data
2. **Geometry Validation**: Topology, poly budgets, normals, UVs
3. **Material/Shader QA**: Node whitelists, texture resolution, missing files
4. **Rigging QA**: Armature presence, bone hierarchy, scale uniformity
5. **Animation QA**: Loop validation, naming conventions, pose drift
6. **Camera QA**: Clipping planes, PixelSynth compatibility
7. **Policy Enforcement**: Apply studio-specific rules
8. **Auto-Fix**: Optional automated corrections with logging

**Critical Behavior**: If any validation with severity=FAIL fails, the module **MUST** abort downstream execution and return status `overall_status: "fail"`.

---

## Validation Categories

### 1. Scene Integrity

| Rule ID | Name | Severity | Auto-Fix | Description |
|---------|------|----------|----------|-------------|
| SI001 | World Origin Alignment | WARN | ✅ | Objects near world origin |
| SI002 | Unit System Consistency | FAIL | ❌ | Metric units, scale 1.0 |
| SI003 | Orphaned Datablocks | WARN | ✅ | No orphaned meshes/materials |
| SI004 | Hidden Object Detection | WARN | ❌ | Critical objects visible |

### 2. Geometry

| Rule ID | Name | Severity | Auto-Fix | Description |
|---------|------|----------|----------|-------------|
| GEO001 | Manifold Geometry | FAIL | ✅ | Watertight meshes |
| GEO002 | Zero-Area Faces | FAIL | ✅ | No degenerate faces |
| GEO003 | Inverted Normals | FAIL | ✅ | Normals point outward |
| GEO004 | Poly Count Budget | FAIL | ❌ | Within policy limits |
| GEO005 | Ngon Policy | WARN | ✅ | No ngons if enforced |
| GEO006 | Degenerate UV Islands | WARN | ❌ | Valid UV mapping |

### 3. Materials

| Rule ID | Name | Severity | Auto-Fix | Description |
|---------|------|----------|----------|-------------|
| MAT001 | Shader Node Whitelist | FAIL | ❌ | Only approved nodes |
| MAT002 | Texture Resolution Limit | WARN | ❌ | Within policy resolution |
| MAT003 | Missing Texture Files | FAIL | ❌ | All textures exist |
| MAT004 | Alpha Transparency | WARN | ❌ | Correct alpha setup |

### 4. Rigging

| Rule ID | Name | Severity | Auto-Fix | Description |
|---------|------|----------|----------|-------------|
| RIG001 | Armature Presence | FAIL | ❌ | Armature modifier exists |
| RIG002 | Bone Hierarchy | FAIL | ❌ | Valid parent-child chains |
| RIG003 | Uniform Scale | FAIL | ✅ | Armature scale (1,1,1) |
| RIG004 | Constraint Sanity | WARN | ❌ | Valid constraint targets |

### 5. Animation

| Rule ID | Name | Severity | Auto-Fix | Description |
|---------|------|----------|----------|-------------|
| ANIM001 | Action Naming Convention | WARN | ✅ | PascalCase names |
| ANIM002 | Animation Loopability | WARN | ❌ | First/last frames match |
| ANIM003 | Pose Drift Detection | WARN | ❌ | No cumulative drift |

### 6. Camera

| Rule ID | Name | Severity | Auto-Fix | Description |
|---------|------|----------|----------|-------------|
| CAM001 | Camera Clipping | WARN | ❌ | Reasonable near/far planes |
| CAM002 | Deterministic Naming | WARN | ✅ | CAM_TYPE_NNN format |
| CAM003 | PixelSynth Compatibility | FAIL | ❌ | Orthographic for pixel art |

---

## Severity & Policy System

### Severity Levels

```python
PASS  = No issues detected
INFO  = Informational (not counted as failure)
WARN  = Should fix, but not blocking
FAIL  = BLOCKS pipeline execution
```

### Predefined Policies

#### 1. Pixel Art Policy

```json
{
  "profile": "pixel",
  "poly_count_max": 10000,
  "texture_resolution_max": 1024,
  "enforce_manifold": true,
  "allow_ngons": false,
  "animation_loop_tolerance": 0.0001,
  "auto_fix_enabled": true,
  "auto_fix_categories": ["geometry", "naming"]
}
```

**Use Case**: PixelSynthCaptureModule sprites, 2D game assets, retro-style games

#### 2. Game Asset Policy

```json
{
  "profile": "game",
  "poly_count_max": 50000,
  "texture_resolution_max": 2048,
  "enforce_manifold": true,
  "allow_ngons": false,
  "auto_fix_enabled": true
}
```

**Use Case**: Unity/Godot/Unreal game exports

#### 3. ML Dataset Policy

```json
{
  "profile": "ml",
  "poly_count_max": 100000,
  "texture_resolution_max": 4096,
  "enforce_manifold": false,
  "allow_ngons": true,
  "auto_fix_enabled": false
}
```

**Use Case**: Machine learning training datasets (permissive)

#### 4. Strict Policy

```json
{
  "profile": "strict",
  "poly_count_max": 25000,
  "texture_resolution_max": 1024,
  "enforce_manifold": true,
  "enforce_unit_scale": true,
  "allow_ngons": false,
  "animation_loop_tolerance": 0.0001
}
```

**Use Case**: Production pipelines with tight technical constraints

### Custom Policies

You can define custom policies with rule severity overrides:

```json
{
  "profile": "custom",
  "name": "Unity Mobile Pipeline",
  "poly_budgets": {
    "character": 5000,
    "prop": 1000,
    "environment": 20000
  },
  "material_rules": {
    "max_texture_resolution": 512,
    "allowed_shader_nodes": ["ShaderNodeBsdfPrincipled", "ShaderNodeTexImage"],
    "require_pbr": false
  },
  "rule_severity_overrides": {
    "GEO004": "fail",
    "MAT002": "fail",
    "ANIM002": "warn"
  },
  "auto_fix": {
    "enabled": true,
    "allowed_categories": ["geometry"],
    "max_iterations": 3
  }
}
```

---

## Commands Reference

### 1. set_qa_policy

Configure validation policy.

**Inputs:**
```json
{
  "profile": "pixel",  // OR
  "custom_policy": { ... },  // OR
  "poly_count_max": 15000,
  "texture_resolution_max": 2048,
  "auto_fix_enabled": true
}
```

**Outputs:**
```json
{
  "success": true,
  "policy": { ... },
  "policy_id": "policy_pixel"
}
```

---

### 2. validate_scene

Full scene integrity validation.

**Inputs:**
```json
{
  "check_origin_alignment": true,
  "check_unit_system": true,
  "check_orphaned_data": true,
  "check_hidden_objects": true
}
```

**Outputs:**
```json
{
  "success": true,
  "results": [ ... ],
  "passed": true
}
```

---

### 3. validate_geometry

Mesh topology validation.

**Inputs:**
```json
{
  "object_names": ["Character_Mesh", "Weapon_Mesh"],
  "check_manifold": true,
  "check_normals": true,
  "check_poly_count": true,
  "check_ngons": true,
  "check_uvs": true
}
```

**Outputs:**
```json
{
  "results": [ ... ],
  "failed_objects": ["Weapon_Mesh"]
}
```

---

### 4. validate_materials

Material/shader validation.

**Inputs:**
```json
{
  "object_names": ["Character"],
  "check_shader_nodes": true,
  "check_textures": true,
  "check_alpha": true
}
```

---

### 5. validate_rigging

Armature validation.

**Inputs:**
```json
{
  "armature_name": "Armature",
  "check_hierarchy": true,
  "check_scale": true,
  "check_constraints": true
}
```

**Outputs:**
```json
{
  "results": [ ... ],
  "rig_health": 95.5
}
```

---

### 6. validate_animation

Animation quality checks.

**Inputs:**
```json
{
  "object_name": "Character",
  "action_names": ["Walk", "Run", "Idle"],
  "check_naming": true,
  "check_loops": true,
  "check_drift": true
}
```

**Outputs:**
```json
{
  "results": [ ... ],
  "loopable_actions": ["Walk", "Idle"]
}
```

---

### 7. validate_camera

Camera configuration validation.

**Inputs:**
```json
{
  "camera_names": ["CAM_FRONT_001", "CAM_SIDE_001"],
  "check_clipping": true,
  "check_naming": true,
  "check_pixelsynth_compat": true
}
```

**Outputs:**
```json
{
  "results": [ ... ],
  "compatible_cameras": ["CAM_FRONT_001"]
}
```

---

### 8. run_qa_report

Generate comprehensive QA report.

**Inputs:**
```json
{
  "asset_id": "character_warrior_001",
  "target_objects": ["Armature", "Body_Mesh"],
  "categories": ["scene_integrity", "geometry", "materials", "rigging"],
  "output_path": "qa_reports/warrior_001.json",
  "apply_auto_fixes": false
}
```

**Outputs:**
```json
{
  "report": {
    "asset_id": "character_warrior_001",
    "timestamp": "2024-01-15T10:30:00Z",
    "overall_status": "pass",
    "health_score": 98.5,
    "total_checks": 25,
    "passed": 24,
    "warnings": 1,
    "failures": 0,
    "execution_time_seconds": 2.34,
    "results": [ ... ]
  },
  "report_file": "qa_reports/warrior_001.json",
  "overall_status": "pass",
  "health_score": 98.5
}
```

---

### 9. apply_auto_fixes

Apply automated corrections.

**Inputs:**
```json
{
  "validation_results": [ ... ],
  "categories": ["geometry", "naming"],
  "dry_run": false
}
```

**Outputs:**
```json
{
  "fixes_applied": 5,
  "fixes_failed": 0,
  "fix_log": [
    {"rule_id": "GEO003", "success": true, "affected_objects": ["Mesh1"]},
    ...
  ]
}
```

---

## Usage Examples

### Example 1: Basic Pixel Art Validation

```python
from blender_agent.modules import AssetQALintModule

qa = AssetQALintModule()

# Set pixel art policy
qa.set_qa_policy({"profile": "pixel"})

# Run full QA report
result = qa.run_qa_report({
    "asset_id": "character_001",
    "output_path": "qa_reports/character_001.json"
})

# Check status
if result["overall_status"] == "fail":
    print(f"QA FAILED with health score: {result['health_score']}")
    # ABORT DOWNSTREAM PIPELINE
else:
    print("QA PASSED - safe to export")
    # Continue to PixelSynthCaptureModule
```

---

### Example 2: Game Asset with Auto-Fix

```python
qa = AssetQALintModule()

# Set game policy with auto-fix
qa.set_qa_policy({
    "profile": "game",
    "poly_count_max": 10000,
    "auto_fix_enabled": True
})

# Validate geometry
geo_result = qa.validate_geometry({
    "object_names": ["Prop_Crate"],
    "check_manifold": True,
    "check_normals": True
})

# Apply fixes if needed
if not geo_result["passed"]:
    fix_result = qa.apply_auto_fixes({
        "validation_results": geo_result["results"],
        "categories": ["geometry"]
    })
    print(f"Applied {fix_result['fixes_applied']} fixes")
```

---

### Example 3: Custom Policy for Unity

```python
unity_policy = {
    "profile": "custom",
    "poly_count_max": 8000,
    "texture_resolution_max": 1024,
    "allowed_shader_nodes": [
        "ShaderNodeBsdfPrincipled",
        "ShaderNodeTexImage",
        "ShaderNodeOutputMaterial"
    ],
    "enforce_manifold": True,
    "allow_ngons": False,
    "auto_fix_enabled": True,
    "auto_fix_categories": ["geometry", "naming"]
}

qa.set_qa_policy({"custom_policy": unity_policy})

result = qa.run_qa_report({
    "asset_id": "unity_character",
    "categories": ["geometry", "materials", "rigging"],
    "apply_auto_fixes": True
})

# Check for failures
if result["report"]["failures"] > 0:
    print("CRITICAL FAILURES:")
    for r in result["report"]["results"]:
        if r["severity"] == "fail" and not r["passed"]:
            print(f"  - {r['rule_id']}: {r['message']}")
```

---

### Example 4: Pre-Flight Check for PixelSynth

```python
# This runs BEFORE PixelSynthCaptureModule
qa = AssetQALintModule()
qa.set_qa_policy({"profile": "pixel"})

# Critical checks for pixel art
result = qa.run_qa_report({
    "asset_id": "sprite_character",
    "categories": ["scene_integrity", "geometry", "rigging", "animation", "camera"]
})

# Health score threshold
if result["health_score"] < 90.0:
    raise RuntimeError(f"Asset health too low: {result['health_score']}/100")

# Check PixelSynth compatibility
cam_result = qa.validate_camera({"check_pixelsynth_compat": True})
if not cam_result["passed"]:
    raise RuntimeError("Camera not compatible with PixelSynth!")

print("✅ Pre-flight checks passed - safe for PixelSynth")
```

---

### Example 5: Batch QA for Dataset

```python
import os

qa = AssetQALintModule()
qa.set_qa_policy({"profile": "ml"})

assets = ["pose_001.blend", "pose_002.blend", "pose_003.blend"]

for asset_path in assets:
    # Load asset (pseudo-code)
    bpy.ops.wm.open_mainfile(filepath=asset_path)
    
    asset_id = os.path.splitext(os.path.basename(asset_path))[0]
    
    result = qa.run_qa_report({
        "asset_id": asset_id,
        "output_path": f"qa_reports/{asset_id}_qa.json"
    })
    
    if result["overall_status"] == "fail":
        print(f"❌ {asset_id} FAILED QA")
    else:
        print(f"✅ {asset_id} PASSED (health: {result['health_score']:.1f})")
```

---

## Integration with PixelSynthCaptureModule

AssetQALintModule **MUST** run BEFORE PixelSynthCaptureModule. Integration pattern:

```python
from blender_agent.modules import AssetQALintModule, PixelSynthCaptureModule

# Phase 1: QA Validation
qa = AssetQALintModule()
qa.set_qa_policy({"profile": "pixel"})

qa_result = qa.run_qa_report({
    "asset_id": "character_sprite",
    "apply_auto_fixes": True
})

# Gatekeeper logic
if qa_result["overall_status"] == "fail":
    raise RuntimeError(f"QA FAILED - aborting pipeline\n{qa_result['report']}")

# Phase 2: PixelSynth Capture
pixel_synth = PixelSynthCaptureModule()
pixel_synth.configure_pixel_pipeline({
    "target_resolution": (64, 64),
    "anti_aliasing": False
})

sprite_result = pixel_synth.capture_sprite_sheet({
    "object_name": "Character",
    "action_name": "Walk",
    "rig_preset": "side_scroller_lr"
})

print(f"✅ Pipeline complete: {sprite_result['sprite_sheet_path']}")
```

### Health Score Thresholds

Recommended thresholds for PixelSynth integration:

- **health_score >= 95**: Production-ready, safe for batch processing
- **health_score >= 85**: Acceptable with warnings
- **health_score < 85**: Manual review required
- **overall_status == "fail"**: ABORT - fix failures first

---

## Extension Hooks

### Unity Pipeline

```python
# Unity-specific QA policy
unity_policy = {
    "profile": "custom",
    "poly_budgets": {"character": 8000, "prop": 2000},
    "material_rules": {"max_texture_resolution": 1024, "require_pbr": False},
    "rule_severity_overrides": {
        "GEO005": "fail",  # No ngons
        "MAT001": "warn"   # Shader nodes flexible
    }
}

qa.set_qa_policy({"custom_policy": unity_policy})
result = qa.run_qa_report({"asset_id": "unity_export", "apply_auto_fixes": True})

# Export to Unity FBX if passed
if result["overall_status"] == "pass":
    bpy.ops.export_scene.fbx(filepath="unity_character.fbx")
```

---

### Godot Pipeline

```python
godot_policy = {
    "profile": "custom",
    "poly_count_max": 15000,
    "texture_resolution_max": 2048,
    "allow_ngons": True,  # Godot handles ngons well
    "enforce_manifold": False
}

qa.set_qa_policy({"custom_policy": godot_policy})
result = qa.run_qa_report({"asset_id": "godot_character"})

if result["overall_status"] == "pass":
    bpy.ops.export_scene.gltf(filepath="godot_character.glb")
```

---

### Unreal Engine Pipeline

```python
unreal_policy = {
    "profile": "custom",
    "poly_count_max": 50000,
    "texture_resolution_max": 4096,
    "rigging_rules": {"max_bone_count": 100},
    "enforce_manifold": True
}

qa.set_qa_policy({"custom_policy": unreal_policy})
result = qa.run_qa_report({"asset_id": "unreal_character"})

if result["health_score"] >= 95:
    bpy.ops.export_scene.fbx(filepath="unreal_character.fbx", use_custom_props=True)
```

---

## Production Readiness Checklist

### ✅ Module Architecture
- [x] BaseModule subclass with proper spec
- [x] 8 validation categories implemented
- [x] 27 validation rules defined
- [x] 5 predefined policies

### ✅ Validation System
- [x] Scene integrity validators
- [x] Geometry topology checks
- [x] Material/shader validation
- [x] Rigging validation
- [x] Animation quality checks
- [x] Camera configuration checks
- [x] Policy engine with overrides

### ✅ Auto-Fix System
- [x] Dry-run mode
- [x] Category filtering
- [x] Fix logging
- [x] Error recovery

### ✅ Reporting
- [x] Structured QA reports (JSON)
- [x] Health score calculation (0-100)
- [x] Summary by category
- [x] Affected objects tracking

### ✅ Integration
- [x] JSON schema validation
- [x] Pipeline abort on FAIL
- [x] PixelSynth compatibility checks
- [x] Unity/Godot/Unreal extension hooks

### ✅ Testing
- [x] Unit tests for all validators
- [x] Integration tests
- [x] Performance tests
- [x] Schema validation tests

### ✅ Documentation
- [x] User guide (this document)
- [x] Command reference
- [x] Example workflows
- [x] Extension hooks

---

## Health Score Calculation

```python
# Formula:
passed_points = passed_count * 1
warning_penalty = warning_count * -2
failure_penalty = failure_count * -10

score = (passed_points + warning_penalty + failure_penalty) / total_checks * 100
health_score = max(0.0, min(100.0, score))
```

**Interpretation:**
- **100**: Perfect - no issues
- **90-99**: Excellent - minor warnings
- **75-89**: Good - some warnings
- **50-74**: Poor - many warnings or minor failures
- **0-49**: Critical - multiple failures

---

## Abort Conditions

Module **MUST** abort downstream pipeline if:

1. `overall_status == "fail"`
2. Any rule with severity=FAIL did not pass
3. Health score below configured threshold
4. PixelSynth compatibility check failed (for sprite pipelines)

---

## Contact & Support

Module: AssetQALintModule v1.0.0  
Category: Validation  
Dependencies: blender_agent.core  

For issues or feature requests, see module registry.

---

**END OF DOCUMENTATION**
