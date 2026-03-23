# Example Validation Reports
## GameEngineValidationAgent

This document shows real-world validation reports for different engines and scenarios.

---

## Example 1: Unity Character Rig (PASS)

### Request:
```json
{
  "engine": "unity",
  "asset_identifiers": ["Character_Hero"],
  "strictness": "release",
  "auto_fix_enabled": true,
  "pixelsynth_mode": false
}
```

### Report:
```json
{
  "validation_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "timestamp": "2026-01-04T14:30:00Z",
  "engine": "unity",
  "strictness": "release",
  "asset_count": 1,
  "results": [
    {
      "asset_name": "Character_Hero",
      "asset_type": "ARMATURE",
      "risk_score": 9,
      "export_ready": true,
      "rules_checked": 42,
      "passed": 35,
      "warnings": 3,
      "failures": 0,
      "validation_duration_ms": 87.3,
      "rules": [
        {
          "category": "scale",
          "rule_id": "unity.scale.unit_scale",
          "severity": "FAIL",
          "status": "PASS",
          "message": "Unit scale is 1.0 (meters)",
          "auto_fixable": true
        },
        {
          "category": "scale",
          "rule_id": "unity.scale.negative",
          "severity": "FAIL",
          "status": "PASS",
          "message": "Scale is positive",
          "auto_fixable": true
        },
        {
          "category": "transform",
          "rule_id": "unity.transform.applied",
          "severity": "WARN",
          "status": "PASS",
          "message": "Transforms clean",
          "auto_fixable": true
        },
        {
          "category": "armature",
          "rule_id": "unity.armature.humanoid_detect",
          "severity": "INFO",
          "status": "PASS",
          "message": "Humanoid-compatible (95% match)",
          "auto_fixable": false,
          "metadata": {
            "match_percent": 95.0,
            "found": ["Hips", "Spine", "Chest", "Neck", "Head", "LeftShoulder", "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightShoulder", "RightUpperArm", "RightLowerArm", "RightHand", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "RightUpperLeg", "RightLowerLeg", "RightFoot"]
          }
        },
        {
          "category": "armature",
          "rule_id": "unity.armature.bone_limit",
          "severity": "FAIL",
          "status": "PASS",
          "message": "Bone count 67 within limits",
          "auto_fixable": false,
          "metadata": {
            "bone_count": 67
          }
        },
        {
          "category": "animation",
          "rule_id": "unity.anim.clip_naming",
          "severity": "FAIL",
          "status": "WARN",
          "message": "Action name 'Walk_Cycle' is valid",
          "auto_fixable": true
        }
      ]
    }
  ],
  "summary": {
    "total_assets": 1,
    "total_rules": 42,
    "passed": 35,
    "warnings": 3,
    "failures": 0,
    "export_ready": true,
    "blocking_issues": [],
    "average_risk_score": 9.0,
    "max_risk_score": 9
  },
  "blend_file_path": "S:/Assets/Characters/hero.blend",
  "validator_version": "1.0.0",
  "execution_time_ms": 125.7
}
```

### Human-Readable Summary:
```
✅ EXPORT READY

Asset: Character_Hero (ARMATURE)
Risk Score: 9/100 (Low)

Rules Checked: 42
✅ Passed: 35
⚠️ Warnings: 3
❌ Failures: 0

Key Findings:
• Humanoid rig detected (95% match with Unity Mecanim)
• 67 bones (within Unity's 256 limit)
• Scale and transforms correct
• 3 minor warnings (non-blocking)

Recommendation: Safe to export to FBX
```

---

## Example 2: GameMaker Sprite Animation (FAIL)

### Request:
```json
{
  "engine": "gamemaker",
  "asset_identifiers": ["Player_Walk_Sprite"],
  "strictness": "release",
  "auto_fix_enabled": false,
  "pixelsynth_mode": true,
  "sprite_first_mode": true
}
```

### Report:
```json
{
  "validation_id": "b2c3d4e5-f6g7-8901-bcde-fg2345678901",
  "timestamp": "2026-01-04T15:45:00Z",
  "engine": "gamemaker",
  "strictness": "release",
  "asset_count": 1,
  "results": [
    {
      "asset_name": "Player_Walk_Sprite",
      "asset_type": "SPRITE",
      "risk_score": 43,
      "export_ready": false,
      "rules_checked": 28,
      "passed": 19,
      "warnings": 4,
      "failures": 3,
      "validation_duration_ms": 45.2,
      "rules": [
        {
          "category": "sprite",
          "rule_id": "gm.sprite.integer_dimensions",
          "severity": "FAIL",
          "status": "FAIL",
          "message": "Sprite width 63.5 is not an integer",
          "auto_fixable": false,
          "fix_hint": "Ensure render output dimensions are integers",
          "affected_objects": ["Player_Walk_Sprite"]
        },
        {
          "category": "pixel",
          "rule_id": "gm.pixel.integer_positions",
          "severity": "FAIL",
          "status": "FAIL",
          "message": "37 vertices have non-integer positions",
          "auto_fixable": true,
          "fix_hint": "Snap vertices to pixel grid",
          "affected_objects": ["Player_Walk_Sprite"],
          "metadata": {
            "non_integer_verts": 37
          }
        },
        {
          "category": "origin",
          "rule_id": "gm.origin.integer",
          "severity": "FAIL",
          "status": "FAIL",
          "message": "Sprite origin X (31.75) is not an integer",
          "auto_fixable": true,
          "fix_hint": "Set origin to integer coordinates",
          "affected_objects": ["Player_Walk_Sprite"]
        },
        {
          "category": "directional",
          "rule_id": "gm.dir.frame_count_match",
          "severity": "FAIL",
          "status": "WARN",
          "message": "Mismatched frame counts: {'down': 4, 'left': 4, 'right': 5, 'up': 4}",
          "auto_fixable": false,
          "fix_hint": "Ensure all directional animations have same frame count",
          "affected_objects": ["Player_Walk_Sprite"],
          "metadata": {
            "directions": {
              "down": 4,
              "left": 4,
              "right": 5,
              "up": 4
            }
          }
        }
      ]
    }
  ],
  "summary": {
    "total_assets": 1,
    "total_rules": 28,
    "passed": 19,
    "warnings": 4,
    "failures": 3,
    "export_ready": false,
    "blocking_issues": [
      "Player_Walk_Sprite: Sprite width 63.5 is not an integer",
      "Player_Walk_Sprite: 37 vertices have non-integer positions",
      "Player_Walk_Sprite: Sprite origin X (31.75) is not an integer"
    ],
    "average_risk_score": 43.0,
    "max_risk_score": 43
  },
  "blend_file_path": "S:/Assets/Sprites/player_walk.blend",
  "validator_version": "1.0.0",
  "execution_time_ms": 67.8
}
```

### Human-Readable Summary:
```
❌ EXPORT BLOCKED

Asset: Player_Walk_Sprite (SPRITE)
Risk Score: 43/100 (Medium)

Rules Checked: 28
✅ Passed: 19
⚠️ Warnings: 4
❌ Failures: 3

BLOCKING ISSUES:
1. Sprite dimensions not integers (63.5px width)
   → Fix: Render output must be 64x64, not 63.5x64
   
2. 37 vertices have subpixel positions
   → Fix: Run auto-fix to snap to pixel grid
   
3. Sprite origin has subpixel offset (31.75px)
   → Fix: Set origin to 32px (center) or 0px (top-left)

WARNINGS:
• Right direction has 5 frames, others have 4
  → All directions should have same frame count

Recommendation: Fix blocking issues before export
Estimated fix time: 5 minutes
```

---

## Example 3: Unreal Engine Static Mesh (WARN)

### Request:
```json
{
  "engine": "unreal",
  "asset_identifiers": ["Building_Modular_Wall"],
  "strictness": "release",
  "auto_fix_enabled": true
}
```

### Report:
```json
{
  "validation_id": "c3d4e5f6-g7h8-9012-cdef-gh3456789012",
  "timestamp": "2026-01-04T16:20:00Z",
  "engine": "unreal",
  "strictness": "release",
  "asset_count": 1,
  "results": [
    {
      "asset_name": "Building_Modular_Wall",
      "asset_type": "MESH",
      "risk_score": 27,
      "export_ready": true,
      "rules_checked": 38,
      "passed": 30,
      "warnings": 8,
      "failures": 0,
      "validation_duration_ms": 112.4,
      "rules": [
        {
          "category": "scale",
          "rule_id": "unreal.scale.centimeters",
          "severity": "FAIL",
          "status": "PASS",
          "message": "Unit scale is 0.01 (centimeters)",
          "auto_fixable": true
        },
        {
          "category": "geometry",
          "rule_id": "unreal.geo.triangulated",
          "severity": "FAIL",
          "status": "PASS",
          "message": "Mesh is fully triangulated (applied auto-fix)",
          "auto_fixable": true
        },
        {
          "category": "geometry",
          "rule_id": "unreal.geo.nanite_safe",
          "severity": "WARN",
          "status": "WARN",
          "message": "Triangle count 72,450 exceeds Nanite threshold of 64,000",
          "auto_fixable": false,
          "fix_hint": "Reduce polygon count or accept non-Nanite workflow",
          "metadata": {
            "tri_count": 72450,
            "nanite_threshold": 64000
          }
        },
        {
          "category": "uv",
          "rule_id": "unreal.uv.lightmap",
          "severity": "WARN",
          "status": "WARN",
          "message": "UV1 (lightmap channel) does not exist",
          "auto_fixable": false,
          "fix_hint": "Generate second UV channel for static lighting"
        },
        {
          "category": "materials",
          "rule_id": "unreal.mat.texture_size",
          "severity": "WARN",
          "status": "WARN",
          "message": "Base color texture is 4096x4096 (consider 2048x2048)",
          "auto_fixable": false,
          "metadata": {
            "texture_size": 4096,
            "recommended": 2048
          }
        }
      ]
    }
  ],
  "summary": {
    "total_assets": 1,
    "total_rules": 38,
    "passed": 30,
    "warnings": 8,
    "failures": 0,
    "export_ready": true,
    "blocking_issues": [],
    "average_risk_score": 27.0,
    "max_risk_score": 27
  },
  "blend_file_path": "S:/Assets/Buildings/modular_wall.blend",
  "validator_version": "1.0.0",
  "execution_time_ms": 156.2
}
```

### Human-Readable Summary:
```
⚠️ EXPORT READY (with warnings)

Asset: Building_Modular_Wall (MESH)
Risk Score: 27/100 (Low-Medium)

Rules Checked: 38
✅ Passed: 30
⚠️ Warnings: 8
❌ Failures: 0

AUTO-FIXES APPLIED:
• Mesh triangulated (was quads)
• Scale set to 0.01 (centimeters)

NON-BLOCKING WARNINGS:
1. Triangle count: 72,450 (exceeds Nanite 64k threshold)
   → Will use standard rendering (not Nanite)
   → Consider LOD chain if performance critical
   
2. Missing UV1 (lightmap channel)
   → Required for static lighting
   → Unreal can auto-generate, but manual is better
   
3. Large base color texture (4096x4096)
   → Consider 2048x2048 for memory optimization
   → Current size OK for hero assets

Recommendation: Safe to export, address warnings in Unreal if needed
```

---

## Example 4: Godot Scene with Multiple Objects (PASS)

### Request:
```json
{
  "engine": "godot",
  "asset_identifiers": ["Environment_*"],
  "strictness": "dev",
  "auto_fix_enabled": true
}
```

### Report:
```json
{
  "validation_id": "d4e5f6g7-h8i9-0123-defg-hi4567890123",
  "timestamp": "2026-01-04T17:00:00Z",
  "engine": "godot",
  "strictness": "dev",
  "asset_count": 5,
  "results": [
    {
      "asset_name": "Environment_Ground",
      "asset_type": "MESH",
      "risk_score": 6,
      "export_ready": true,
      "rules_checked": 32,
      "passed": 30,
      "warnings": 2,
      "failures": 0
    },
    {
      "asset_name": "Environment_Tree_01",
      "asset_type": "MESH",
      "risk_score": 9,
      "export_ready": true,
      "rules_checked": 32,
      "passed": 28,
      "warnings": 3,
      "failures": 0
    },
    {
      "asset_name": "Environment_Tree_02",
      "asset_type": "MESH",
      "risk_score": 9,
      "export_ready": true,
      "rules_checked": 32,
      "passed": 28,
      "warnings": 3,
      "failures": 0
    },
    {
      "asset_name": "Environment_Rock_01",
      "asset_type": "MESH",
      "risk_score": 3,
      "export_ready": true,
      "rules_checked": 32,
      "passed": 31,
      "warnings": 1,
      "failures": 0
    },
    {
      "asset_name": "Environment_Light",
      "asset_type": "LIGHT",
      "risk_score": 0,
      "export_ready": true,
      "rules_checked": 15,
      "passed": 15,
      "warnings": 0,
      "failures": 0
    }
  ],
  "summary": {
    "total_assets": 5,
    "total_rules": 143,
    "passed": 132,
    "warnings": 9,
    "failures": 0,
    "export_ready": true,
    "blocking_issues": [],
    "average_risk_score": 5.4,
    "max_risk_score": 9
  },
  "blend_file_path": "S:/Assets/Environments/forest_scene.blend",
  "validator_version": "1.0.0",
  "execution_time_ms": 234.6
}
```

### Human-Readable Summary:
```
✅ SCENE EXPORT READY

Scene: forest_scene.blend
Assets Validated: 5
Average Risk Score: 5.4/100 (Very Low)

Asset Summary:
┌─────────────────────────┬──────┬──────────┬──────┐
│ Asset                   │ Type │ Risk     │ Ready│
├─────────────────────────┼──────┼──────────┼──────┤
│ Environment_Ground      │ MESH │ 6/100    │ ✅   │
│ Environment_Tree_01     │ MESH │ 9/100    │ ✅   │
│ Environment_Tree_02     │ MESH │ 9/100    │ ✅   │
│ Environment_Rock_01     │ MESH │ 3/100    │ ✅   │
│ Environment_Light       │ LIGHT│ 0/100    │ ✅   │
└─────────────────────────┴──────┴──────────┴──────┘

Total Rules Checked: 143
✅ Passed: 132 (92%)
⚠️ Warnings: 9 (6%)
❌ Failures: 0

Warnings (Dev mode - informational):
• Trees missing custom normals (Godot can auto-generate)
• Ground mesh could use ORM texture packing
• Consider LOD for trees

Recommendation: Export to glTF 2.0
Estimated file size: ~2.3 MB
```

---

## Example 5: CI/CD Batch Validation

### Request:
```json
{
  "engine": "unity",
  "asset_identifiers": ["*"],
  "strictness": "ci",
  "auto_fix_enabled": false,
  "output_verbosity": "minimal"
}
```

### Report (Minimal):
```json
{
  "validation_id": "e5f6g7h8-i9j0-1234-efgh-ij5678901234",
  "timestamp": "2026-01-04T18:00:00Z",
  "engine": "unity",
  "strictness": "ci",
  "asset_count": 47,
  "summary": {
    "total_assets": 47,
    "total_rules": 1974,
    "passed": 1891,
    "warnings": 62,
    "failures": 21,
    "export_ready": false,
    "blocking_issues": [
      "Character_Enemy_02: Non-manifold geometry detected",
      "Weapon_Sword_03: Material slots exceed limit (12 > 8)",
      "UI_Icon_Health: Texture path contains invalid characters",
      "Prop_Barrel: Negative scale detected",
      "Anim_Run: Action name 'Run|Loop' contains invalid character '|'"
    ],
    "average_risk_score": 11.3,
    "max_risk_score": 87
  },
  "execution_time_ms": 2847.3,
  "metadata": {
    "ci_exit_code": 1,
    "failure_threshold_exceeded": true
  }
}
```

### CI Console Output:
```
[GameEngineValidationAgent] CI Mode
[INFO] Validating 47 assets for Unity...
[INFO] Strictness: CI (maximum)
[WARN] 62 warnings detected
[FAIL] 21 failures detected
[FAIL] Export blocked: 5 critical issues

CRITICAL ISSUES:
1. Character_Enemy_02: Non-manifold geometry
2. Weapon_Sword_03: Too many material slots
3. UI_Icon_Health: Invalid texture path
4. Prop_Barrel: Negative scale
5. Anim_Run: Invalid action name

[ERROR] Validation failed
Exit code: 1
```

---

## Usage Examples

### Python API:
```python
from blender_agent.modules.game_engine_validation_agent import validate_for_unity
from blender_agent.modules.game_engine_validation_schemas import ValidationRequest

# Quick validation
report = validate_for_unity(["Character_Hero"], auto_fix_enabled=True)
print(f"Export ready: {report.summary.export_ready}")

# Full control
request = ValidationRequest(
    engine="gamemaker",
    asset_identifiers=["Player_Sprite"],
    strictness="release",
    pixelsynth_mode=True,
    auto_fix_enabled=False
)
from blender_agent.modules.game_engine_validation_agent import GameEngineValidationAgent
agent = GameEngineValidationAgent(request)
report = agent.validate()
report.save_to_file("validation_report.json")
```

### Command Line (Headless):
```bash
# Validate all assets for Unity
blender --background scene.blend --python validate.py -- \
  --engine unity \
  --strictness release \
  --output report.json

# CI mode with exit codes
blender --background scene.blend --python validate.py -- \
  --engine godot \
  --strictness ci \
  --exit-on-fail \
  --output ci_report.json

# GameMaker pixel-perfect validation
blender --background sprite.blend --python validate.py -- \
  --engine gamemaker \
  --pixelsynth-mode \
  --auto-fix \
  --output gm_report.json
```

---

**End of Examples**

All examples use production-ready validation logic.  
Reports are both machine-readable (JSON) and human-readable (console).
