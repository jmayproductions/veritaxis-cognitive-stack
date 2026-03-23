# GameEngineValidationAgent Architecture
## MaySkull Blender Agent System

**Module**: GameEngineValidationAgent  
**Type**: Pre-Export Validation Linter  
**Version**: 1.0.0  
**Date**: January 2026

---

## 🎯 Core Philosophy

### What This Module IS:
- **Engine-Aware Linter**: Validates assets against engine-specific constraints
- **Import Risk Analyzer**: Predicts what will break on engine import
- **Pipeline Gatekeeper**: Prevents broken assets from reaching export
- **Compliance Auditor**: Ensures engine idiomatic practices

### What This Module IS NOT:
- ❌ An exporter (use dedicated export modules)
- ❌ An engine-side validator (runs in Blender only)
- ❌ A guess-based heuristic (all rules are deterministic)
- ❌ A silent fixer (reports all issues explicitly)

---

## 🏗️ Architectural Principles

### 1. **Determinism First**
Every validation rule must:
- Be reproducible across runs
- Have clear pass/fail criteria
- Explain WHY it failed
- Reference engine documentation

### 2. **Zero Runtime Assumptions**
- No access to target engine
- No network calls to engine APIs
- Pure static analysis of Blender data
- Simulates engine import behavior

### 3. **Multi-Engine Support**
Validate for:
- **Unity** (3D-first, Humanoid rigs, meters)
- **Godot** (glTF-native, scene trees, flexible)
- **Unreal Engine** (centimeters, strict FBX, AAA standards)
- **GameMaker Studio** (sprite-first, pixel-perfect, 2D dominance)

### 4. **Pipeline Integration**
```
AssetQALintModule (general quality)
         ↓
GameEngineValidationAgent (engine-specific)
         ↓
ExportModule (FBX/glTF/PNG)
         ↓
Engine Import
```

---

## 📊 Validation Categories

### Universal Categories (All Engines)
1. **Scale & Transforms**
   - Unit scale compatibility
   - Axis conventions (Y-up vs Z-up, forward axis)
   - Origin alignment
   - Transform baking requirements

2. **Naming Conventions**
   - Reserved keywords
   - Special character restrictions
   - Case sensitivity issues
   - Path length limits

3. **Hierarchy Structure**
   - Parent-child relationships
   - Empty object usage
   - Nested depth limits

### 3D-Specific Categories (Unity, Godot, Unreal)
4. **Geometry Validation**
   - Triangle count ranges
   - Non-manifold geometry detection
   - Vertex color expectations
   - UV map requirements

5. **Armature/Rig Validation**
   - Bone naming conventions
   - Root bone requirements
   - Bone limit constraints
   - Deformation bone detection

6. **Animation Validation**
   - Keyframe density
   - Animation clip boundaries
   - Root motion detection
   - Curve interpolation types

7. **Material Validation**
   - Shader compatibility
   - Texture slot limits
   - Material name uniqueness

### 2D-Specific Categories (GameMaker, PixelSynth)
8. **Sprite Validation**
   - Frame dimension consistency
   - Pixel-perfect alignment (integer positions)
   - Origin/pivot correctness
   - Alpha channel integrity

9. **Animation Frame Validation**
   - Frame count consistency
   - Directional sprite conventions
   - Bounding box stability
   - Subpixel drift detection

---

## 🎮 Engine Profiles

### Unity Validation Profile

**Core Assumptions:**
- Meter scale (1 Blender unit = 1 meter)
- Right-handed, Y-up coordinate system
- Forward axis: -Z
- Humanoid vs Generic rig distinction
- FBX importer quirks

**Critical Rules:**
| Category | Rule | Severity | Auto-Fix |
|----------|------|----------|----------|
| Scale | Unit scale = 1.0 | FAIL | ✅ Yes |
| Armature | Humanoid rig bone naming | WARN | ❌ No |
| Animation | Root motion on Armature | WARN | ❌ No |
| Materials | Max 8 texture slots | FAIL | ❌ No |
| Geometry | No ngons (quads/tris only) | FAIL | ✅ Yes |
| Sprite | Pivot metadata for PixelSynth | WARN | ✅ Yes |

**Humanoid Rig Detection:**
- Detects if armature matches Unity Mecanim requirements
- Checks for: Hips, Spine, Chest, Neck, Head, Shoulders, Arms, Hands, Legs, Feet
- Validates bone hierarchy (spine → chest → shoulders)

---

### Godot Validation Profile

**Core Assumptions:**
- Meter scale (flexible)
- Right-handed, Y-up coordinate system
- glTF 2.0 is first-class citizen
- Scene tree hierarchy matters
- AnimationPlayer track naming

**Critical Rules:**
| Category | Rule | Severity | Auto-Fix |
|----------|------|----------|----------|
| Scale | Consistent unit scale | WARN | ✅ Yes |
| Armature | Skeleton node must exist | FAIL | ❌ No |
| Animation | Track paths match node names | FAIL | ❌ No |
| Materials | ORM texture packing | WARN | ❌ No |
| Geometry | Convex collision-safe | WARN | ❌ No |
| Scene | Root node naming convention | WARN | ✅ Yes |

**glTF Compliance:**
- Validates material properties (baseColor, metallic, roughness)
- Checks for unsupported Blender nodes
- Verifies animation sampled at 30fps

---

### Unreal Engine Validation Profile

**Core Assumptions:**
- Centimeter scale (1 Blender unit = 100 cm)
- Left-handed coordinate conversion
- Forward axis: +X (converted from Blender -Y)
- Strict FBX requirements
- AAA production standards

**Critical Rules:**
| Category | Rule | Severity | Auto-Fix |
|----------|------|----------|----------|
| Scale | Unit scale = 0.01 (cm) | FAIL | ✅ Yes |
| Armature | Root bone required | FAIL | ❌ No |
| Animation | Baked keyframes (no Bezier) | WARN | ✅ Yes |
| Materials | Material slots match mesh | FAIL | ❌ No |
| Geometry | Nanite-safe (<64k tris) | WARN | ❌ No |
| Lightmap | Second UV set exists | WARN | ❌ No |

**Skeleton Retargeting:**
- Detects UE skeleton structure (pelvis, spine_01, etc.)
- Validates bone orientation (X-axis down bone)
- Checks for IK bone setup

---

### GameMaker Studio Validation Profile

**Core Assumptions:**
- **Sprite-first architecture** (no skeletal animation at runtime)
- Pixel-perfect rendering (integer coordinates mandatory)
- Frame-based animation only
- Origin conventions matter (top-left vs custom)
- Texture page optimization

**Critical Rules:**
| Category | Rule | Severity | Auto-Fix |
|----------|------|----------|----------|
| Sprite | Integer frame dimensions | FAIL | ❌ No |
| Sprite | No subpixel motion | FAIL | ✅ Yes |
| Sprite | Consistent frame size | FAIL | ❌ No |
| Animation | Frame count matches all dirs | WARN | ❌ No |
| Origin | Origin point is integer | FAIL | ✅ Yes |
| Alpha | No premultiplied alpha | FAIL | ❌ No |
| Bounding Box | Stable across frames | WARN | ✅ Yes |
| Texture | Power-of-two friendly | WARN | ❌ No |

**Directional Sprite Conventions:**
- 4-directional: Down, Left, Right, Up
- 8-directional: Adds diagonals (DL, DR, UL, UR)
- 16-directional: Fine-grained rotation

**Pixel-Perfect Requirements:**
- All vertex positions must be integer multiples of pixel size
- Camera must be locked to pixel grid
- No floating-point sprite positions
- Subpixel drift = visual artifacts

---

## 📐 Shared Validation Rules

### Common Across All Engines:

1. **Transform Cleanup**
   - No unapplied rotations
   - No negative scales
   - No skewed objects

2. **Asset Hygiene**
   - No orphaned data blocks
   - No duplicate names
   - No hidden objects in export set

3. **Performance Budgets**
   - Triangle count warnings
   - Texture size limits
   - Bone count limits (if applicable)

4. **Naming Sanity**
   - No special characters: `<>:"|?*`
   - No leading/trailing spaces
   - ASCII-safe (or explicit UTF-8 mode)

---

## 🔄 Validation Flow

```
┌─────────────────────────────┐
│  Asset Identification       │
│  (meshes, armatures, etc.)  │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│  Select Engine Profile      │
│  (unity|godot|unreal|gm)    │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│  Load Validation Rules      │
│  (shared + engine-specific) │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│  Execute Validators         │
│  (parallel where possible)  │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│  Aggregate Results          │
│  (PASS/WARN/FAIL per rule)  │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│  Calculate Risk Score       │
│  (0-100, weighted by        │
│   severity)                 │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│  Generate Report            │
│  (JSON + human-readable)    │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│  Export Readiness Flag      │
│  (block if FAIL exists)     │
└─────────────────────────────┘
```

---

## 📊 Risk Scoring System

### Severity Weights:
- **FAIL**: 10 points (blocking issues)
- **WARN**: 3 points (non-blocking, best practices)
- **INFO**: 0 points (informational only)

### Risk Score Calculation:
```python
risk_score = min(100, sum(severity_weights)) 
export_ready = (fail_count == 0)
```

### Risk Categories:
- **0-20**: Low risk (minor warnings only)
- **21-50**: Medium risk (multiple warnings or minor fails)
- **51-80**: High risk (critical fails present)
- **81-100**: Critical risk (multiple blocking issues)

---

## 🔌 Integration Points

### 1. **Pre-Validation (Upstream)**
```python
from blender_agent.modules.asset_qa_lint_module import AssetQALintModule

# Run general quality checks first
qa_result = AssetQALintModule.validate(asset)
if not qa_result.passed:
    return  # Don't proceed to engine validation

# Then run engine-specific validation
engine_result = GameEngineValidationAgent.validate(asset, engine="unity")
```

### 2. **Post-Validation (Downstream)**
```python
if engine_result.export_ready:
    ExportModule.export_to_fbx(asset, path)
else:
    print(f"Export blocked: {engine_result.fail_count} critical issues")
```

### 3. **PixelSynth Integration**
```python
# Sprite-specific validation for ML datasets
result = GameEngineValidationAgent.validate(
    asset,
    engine="gamemaker",
    pixelsynth_mode=True,  # Enable strict pixel-perfect rules
    sprite_convention="8dir"
)
```

### 4. **CI/CD Integration**
```bash
# Batch validation in headless mode
blender --background --python validate_all.py -- \
    --engine unity \
    --strictness release \
    --output validation_report.json \
    --exit-on-fail
```

---

## 🛠️ Extension Hooks

### Custom Rule Registration:
```python
@GameEngineValidationAgent.register_rule(
    engine="unity",
    category="custom",
    severity="FAIL"
)
def validate_custom_rule(asset, context):
    """Your custom validation logic."""
    if not meets_requirement(asset):
        return ValidationResult(
            passed=False,
            message="Custom requirement not met",
            fix_hint="Apply custom fix..."
        )
    return ValidationResult(passed=True)
```

### Engine Profile Extension:
```python
# Add support for a new engine
GameEngineValidationAgent.register_engine_profile(
    name="custom_engine",
    scale_factor=1.0,
    coordinate_system="right_handed_y_up",
    forward_axis="-Z",
    rules=CustomEngineRules()
)
```

---

## 📋 Validation Report Schema

### JSON Output Structure:
```json
{
  "validation_id": "uuid-v4",
  "timestamp": "2026-01-04T12:00:00Z",
  "engine": "unity",
  "strictness": "release",
  "asset_count": 5,
  "results": [
    {
      "asset_name": "Character_Rig",
      "asset_type": "ARMATURE",
      "risk_score": 15,
      "export_ready": true,
      "rules_checked": 42,
      "passed": 38,
      "warnings": 4,
      "failures": 0,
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
          "category": "armature",
          "rule_id": "unity.armature.humanoid_bones",
          "severity": "WARN",
          "status": "WARN",
          "message": "Missing optional bones: LeftToes, RightToes",
          "auto_fixable": false,
          "fix_hint": "Add toe bones for full Humanoid compatibility"
        }
      ]
    }
  ],
  "summary": {
    "total_rules": 210,
    "passed": 195,
    "warnings": 12,
    "failures": 3,
    "export_ready": false,
    "blocking_issues": [
      "Character_Weapon: Non-manifold geometry detected",
      "Prop_Barrel: Texture path contains invalid characters",
      "UI_Icon: Sprite dimensions not integer (127.5 x 64.2)"
    ]
  }
}
```

---

## 🎓 Design Rationale

### Why Pre-Export Validation?

1. **Fast Feedback Loop**
   - Catch issues in seconds, not minutes
   - No need to wait for engine import
   - Iterate faster in Blender

2. **Deterministic Results**
   - Engine importers have quirks and version differences
   - Validation rules are explicit and versioned
   - Reproducible across teams

3. **CI/CD Friendly**
   - Runs headless
   - Returns machine-readable exit codes
   - Integrates with automated pipelines

4. **Artist-Friendly**
   - Clear error messages with fix hints
   - Auto-fix for common issues
   - Explains WHY something failed

### Why Engine-Specific Profiles?

Each engine has:
- **Different scale conventions** (meters vs centimeters)
- **Different coordinate systems** (Y-up vs Z-up, left vs right-handed)
- **Different importer assumptions** (FBX vs glTF quirks)
- **Different runtime constraints** (bone limits, material slots)

A Unity-ready asset is NOT a Godot-ready asset.

### Why Separate from AssetQALint?

- **AssetQALint**: General Blender quality (topology, UVs, naming)
- **GameEngineValidation**: Engine-specific import survival

They complement each other:
```
AssetQALint → "Is this a well-formed Blender asset?"
EngineValidation → "Will this survive import into Unity?"
```

---

## 🚀 Production Deployment

### Phase 1: Core Validation (Week 1)
- Implement shared validators (scale, naming, transforms)
- Build Unity profile (most common target)
- JSON schema and reporting

### Phase 2: Multi-Engine (Week 2)
- Add Godot profile (glTF focus)
- Add Unreal profile (FBX strictness)
- Add GameMaker profile (sprite-first)

### Phase 3: Integration (Week 3)
- Hook into existing export modules
- CI/CD scripts
- Batch validation tools

### Phase 4: Refinement (Week 4)
- Auto-fix implementations
- Performance optimization
- Documentation and examples

---

## 📚 References

### Engine Documentation:
- [Unity FBX Import Settings](https://docs.unity3d.com/Manual/FBXImporter-Model.html)
- [Godot glTF 2.0 Workflow](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/gltf.html)
- [Unreal FBX Best Practices](https://docs.unrealengine.com/5.3/en-US/fbx-content-pipeline-in-unreal-engine/)
- [GameMaker Sprite Editor](https://manual.gamemaker.io/monthly/en/The_Asset_Editors/Sprites.htm)

### Internal Dependencies:
- `asset_qa_lint_module.py` (upstream validation)
- `pixel_synth_schemas.py` (sprite metadata)
- `export_module.py` (downstream export)

---

**End of Architecture Document**

*This module prevents broken assets. Ship with confidence.*
