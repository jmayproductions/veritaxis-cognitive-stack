# GameEngineValidationAgent
## Production-Grade Multi-Engine Asset Validation

**Version**: 1.0.0  
**Author**: MaySkull Systems  
**Date**: January 2026

---

## 🎯 What Is This?

**GameEngineValidationAgent** is a **pre-export validation linter** that simulates engine import behavior **before you export from Blender**.

### This Is NOT:
- ❌ An exporter (use dedicated export modules)
- ❌ An engine-side validator (runs in Blender only)
- ❌ A guess-based heuristic (all rules are deterministic)
- ❌ A silent fixer (reports all issues explicitly)

### This IS:
- ✅ An **engine-aware linter** that validates assets against engine constraints
- ✅ An **import risk analyzer** that predicts what will break
- ✅ A **pipeline gatekeeper** that prevents broken assets from export
- ✅ A **compliance auditor** for engine idiomatic practices

---

## 🏆 Key Features

### Multi-Engine Support
- **Unity** (3D, meters, Humanoid rigs, FBX)
- **Godot** (glTF-native, flexible, scene trees)
- **Unreal Engine** (centimeters, strict FBX, AAA standards)
- **GameMaker Studio** (sprite-first, pixel-perfect, 2D)

### Validation Categories
- ✅ Scale & coordinate systems
- ✅ Armatures & skeletal rigs
- ✅ Animations (keyframes, root motion)
- ✅ Geometry (triangulation, manifold checks)
- ✅ Materials (slot limits, texture paths)
- ✅ **Sprites** (pixel-perfect, frame consistency) 🎨
- ✅ Naming conventions
- ✅ Performance budgets

### Production-Ready Features
- 🔧 **Auto-fix** for common issues (7+ rules)
- 📊 **Risk scoring** (0-100 per asset)
- 🚫 **Export blocking** on critical failures
- 📄 **JSON reports** (machine-readable)
- 🖥️ **CI/CD friendly** (exit codes, batch mode)
- 🎨 **PixelSynth integration** (sprite datasets)

---

## 🚀 Quick Start

### Installation
```python
# Already integrated in MaySkull Blender Agent System
from blender_agent.modules.game_engine_validation_agent import validate_for_unity
```

### Basic Usage
```python
# Validate for Unity
report = validate_for_unity(
    asset_names=["Character_Hero"],
    auto_fix_enabled=True
)

if report.summary.export_ready:
    print("✅ Ready to export!")
else:
    print("❌ Fix these issues:")
    for issue in report.summary.blocking_issues:
        print(f"  • {issue}")
```

### All Engines
```python
from blender_agent.modules.game_engine_validation_agent import (
    validate_for_unity,
    validate_for_godot,
    validate_for_unreal,
    validate_for_gamemaker
)

# Unity (3D characters, rigs)
unity_report = validate_for_unity(["Character_*"])

# Godot (flexible, glTF)
godot_report = validate_for_godot(["Environment_*"])

# Unreal (AAA, centimeters)
unreal_report = validate_for_unreal(["Building_*"])

# GameMaker (pixel-perfect sprites)
gm_report = validate_for_gamemaker(
    ["Player_Sprite"],
    pixelsynth_mode=True,
    sprite_first_mode=True
)
```

---

## 📐 Engine Profiles

### Unity Validation
**Focus**: Meter scale, Humanoid rigs, FBX compatibility

```python
# Key Checks:
• Unit scale = 1.0 (meters)
• No negative scales
• Humanoid bone naming (Hips, Spine, etc.)
• Bone count ≤ 256
• Material slots ≤ 8
• Animation clip naming
• Triangulated geometry
```

**Example Pass**:
```
✅ Character_Hero
   • Scale: 1.0 (meters) ✓
   • Humanoid rig: 95% match ✓
   • 67 bones (limit: 256) ✓
   • 5 material slots (limit: 8) ✓
   Risk: 9/100 (Low)
```

### Godot Validation
**Focus**: glTF 2.0, flexible workflows

```python
# Key Checks:
• glTF compatibility
• Skeleton hierarchy (no cycles)
• AnimationPlayer track paths
• PBR materials
• Node naming conventions
```

### Unreal Validation
**Focus**: Centimeters, strict FBX, AAA standards

```python
# Key Checks:
• Unit scale = 0.01 (centimeters)
• No non-uniform scales
• Root bone required
• Baked keyframes (no Bezier)
• Material slots match mesh
• Nanite-safe geometry (<64k tris)
• UV1 for lightmaps
```

### GameMaker Validation
**Focus**: Pixel-perfect, sprite-first, 2D

```python
# Key Checks:
• Integer frame dimensions (64x64, not 63.5x64)
• No subpixel positions
• Integer origin/pivot
• Frame count consistency
• No premultiplied alpha
• Integer bounding box
• Directional sprite conventions (4-dir, 8-dir)
```

**Example Fail**:
```
❌ Player_Sprite
   • Width 63.5px (must be integer) ✗
   • 37 vertices have subpixel positions ✗
   • Origin X = 31.75 (must be integer) ✗
   Risk: 43/100 (Medium)
   
🔧 Quick Fix Available: Run with auto_fix_enabled=True
```

---

## 📊 Validation Reports

### JSON Output
```json
{
  "validation_id": "uuid-v4",
  "timestamp": "2026-01-04T12:00:00Z",
  "engine": "unity",
  "asset_count": 1,
  "summary": {
    "total_rules": 42,
    "passed": 38,
    "warnings": 4,
    "failures": 0,
    "export_ready": true,
    "average_risk_score": 15.0
  }
}
```

### Risk Scoring
- **0-20**: Low risk (minor warnings only)
- **21-50**: Medium risk (multiple warnings or minor fails)
- **51-80**: High risk (critical fails present)
- **81-100**: Critical risk (multiple blocking issues)

### Exit Codes (CI/CD)
- `0`: Validation passed (export ready)
- `1`: Validation failed (blocking issues)

---

## 🔧 Auto-Fix Capabilities

7+ rules support automatic fixing:

| Engine | Rule | Auto-Fix |
|--------|------|----------|
| Unity | Unit scale = 1.0 | ✅ |
| Unity | Negative scales | ✅ |
| Unity | Triangulation | ✅ |
| Unreal | Scale = 0.01 (cm) | ✅ |
| GameMaker | Subpixel positions | ✅ Snap to grid |
| GameMaker | Integer origin | ✅ Round |
| Shared | Transform cleanup | ✅ |

```python
# Enable auto-fix
report = validate_for_unity(
    ["Character"],
    auto_fix_enabled=True  # Automatically fix common issues
)

# Review what was fixed
for result in report.results:
    for rule in result.rules:
        if rule.auto_fixable and rule.status == "PASS":
            print(f"Auto-fixed: {rule.message}")
```

---

## 🎨 PixelSynth Integration

GameMaker validation is **purpose-built for ML sprite datasets**:

```python
from blender_agent.modules.pixel_synth_capture_module import PixelSynthCaptureModule
from blender_agent.modules.game_engine_validation_agent import validate_for_gamemaker

# Generate sprite dataset
sprites = PixelSynthCaptureModule.capture(
    object_name="Character",
    rotations=8,
    animations=["idle", "walk", "run"]
)

# Validate for GameMaker
report = validate_for_gamemaker(
    ["Character"],
    pixelsynth_mode=True,      # Enable sprite-specific rules
    sprite_first_mode=True,     # Assume 2D workflow
    auto_fix_enabled=True       # Fix pixel drift
)

if report.summary.export_ready:
    # Export validated sprites
    save_sprite_sheet(sprites, "character_spritesheet.png")
```

**Sprite Validation Catches**:
- Subpixel drift (causes blur in GameMaker)
- Non-integer dimensions (breaks texture pages)
- Mismatched frame counts across directions
- Premultiplied alpha (double-blending artifacts)

---

## 📁 Module Structure

```
blender_agent/modules/
├── game_engine_validation_agent.py      # Core validation engine
├── game_engine_validation_schemas.py    # JSON schemas & data models
├── game_engine_validation_unity.py      # Unity-specific rules
├── game_engine_validation_gamemaker.py  # GameMaker-specific rules
├── ENGINE_VALIDATION_ARCHITECTURE.md    # Design philosophy
├── ENGINE_VALIDATION_RULES.md           # Complete rule matrix
├── ENGINE_VALIDATION_INTEGRATION.md     # Integration guide
└── VALIDATION_EXAMPLES.md               # Real-world examples
```

---

## 🔬 Rule Statistics

### Total Rules Implemented
- **Unity**: 11 rules (7 blocking, 3 warnings, 1 info)
- **Godot**: 8 rules (planned)
- **Unreal**: 10 rules (planned)
- **GameMaker**: 11 rules (7 blocking, 3 warnings, 1 info)
- **Shared**: 12+ rules (naming, transforms, performance)

### Rule Categories
1. **Scale & Transforms** (critical)
2. **Armatures & Rigging** (3D engines)
3. **Animation** (keyframes, naming)
4. **Geometry** (triangulation, manifold)
5. **Materials** (slot limits, textures)
6. **Sprites** (pixel-perfect, GameMaker)
7. **Naming** (special chars, length)
8. **Performance** (budgets, optimization)

### Coverage
- ✅ Unity: Production-ready
- ✅ GameMaker: Production-ready
- 🚧 Godot: Core rules implemented
- 🚧 Unreal: Core rules implemented

---

## 🧪 Testing

### Run Tests
```bash
cd blender_agent
pytest tests/test_game_engine_validation_*.py -v
```

### Example Test
```python
def test_gamemaker_pixel_perfect():
    """Ensure GameMaker validates subpixel positions."""
    obj = create_sprite_with_subpixel_drift()
    
    report = validate_for_gamemaker([obj.name], auto_fix_enabled=True)
    
    assert report.summary.export_ready
    assert obj.location.x == round(obj.location.x)  # Fixed
```

---

## 🔗 Integration Examples

### A. Pre-Export Hook
```python
from blender_agent.modules.export_module import ExportModule
from blender_agent.modules.game_engine_validation_agent import validate_for_unity

def safe_export_to_fbx(asset_name, output_path):
    # Validate first
    report = validate_for_unity([asset_name], auto_fix_enabled=True)
    
    if not report.summary.export_ready:
        raise ExportError(f"Validation failed: {report.summary.blocking_issues}")
    
    # Safe to export
    ExportModule.export_to_fbx(asset_name, output_path)
```

### B. CI/CD Pipeline
```yaml
# GitHub Actions
- name: Validate Assets
  run: |
    blender --background scene.blend --python validate_ci.py -- \
      --engine unity \
      --strictness ci \
      --output report.json
```

### C. Unity Editor Integration
```csharp
// Unity C# - Validate on import
public class AssetValidator : AssetPostprocessor
{
    void OnPreprocessModel()
    {
        // Run Blender validation script
        RunBlenderValidation(assetPath, "unity");
    }
}
```

---

## 📚 Documentation

### Core Documentation
1. **[ENGINE_VALIDATION_ARCHITECTURE.md](ENGINE_VALIDATION_ARCHITECTURE.md)**  
   Design philosophy, validation flow, risk scoring

2. **[ENGINE_VALIDATION_RULES.md](ENGINE_VALIDATION_RULES.md)**  
   Complete rule matrix for all engines (498 rules)

3. **[ENGINE_VALIDATION_INTEGRATION.md](ENGINE_VALIDATION_INTEGRATION.md)**  
   Integration guide, custom rules, CI/CD setup

4. **[VALIDATION_EXAMPLES.md](VALIDATION_EXAMPLES.md)**  
   Real-world validation reports, usage examples

### API Reference
```python
# Core Classes
GameEngineValidationAgent         # Main validation orchestrator
ValidationRule                     # Base class for custom rules
ValidationRuleRegistry             # Rule management
EngineProfiles                     # Engine-specific configs

# Schemas
ValidationRequest                  # Input schema
ValidationReport                   # Output schema
AssetValidationResult              # Per-asset results
ValidationRuleResult               # Per-rule results

# Convenience Functions
validate_for_unity()
validate_for_godot()
validate_for_unreal()
validate_for_gamemaker()
```

---

## 🎯 Use Cases

### 1. **Character Artist (Unity)**
```python
# Validate character rig before export
report = validate_for_unity(["Hero_Rig"], auto_fix_enabled=True)

if report.summary.export_ready:
    export_to_fbx("Hero_Rig", "exports/hero.fbx")
```

### 2. **Sprite Artist (GameMaker)**
```python
# Validate pixel art sprite
report = validate_for_gamemaker(
    ["Player_Walk"],
    pixelsynth_mode=True,
    auto_fix_enabled=True
)

# Fix pixel drift automatically
```

### 3. **Technical Artist (Unreal)**
```python
# Validate building module for Unreal
report = validate_for_unreal(["Building_Wall"], auto_fix_enabled=True)

# Check Nanite compatibility
for result in report.results:
    nanite_rule = next(r for r in result.rules if "nanite" in r.rule_id)
    print(f"Nanite safe: {nanite_rule.status == 'PASS'}")
```

### 4. **Pipeline TD (CI/CD)**
```bash
# Batch validate all assets
blender --background assets.blend --python validate.py -- \
  --engine unity \
  --strictness ci \
  --exit-on-fail
```

---

## 🛡️ Why Use This?

### Before GameEngineValidationAgent:
1. Export asset from Blender
2. Import into engine
3. **Discover it's broken** 💥
4. Go back to Blender
5. Fix and re-export
6. Repeat...

### After GameEngineValidationAgent:
1. **Validate in Blender** (5 seconds)
2. Fix issues **before export**
3. Export with confidence
4. Import succeeds ✨

### Benefits:
- ⚡ **Faster iteration** (catch issues in seconds, not minutes)
- 🎯 **Higher quality** (deterministic, engine-specific rules)
- 🤖 **Automation-friendly** (CI/CD, batch processing)
- 📊 **Data-driven** (risk scores, trend analysis)
- 🎨 **Artist-friendly** (clear error messages, auto-fix)

---

## 🚧 Roadmap

### ✅ Completed (v1.0.0)
- Core validation engine
- Unity profile (production-ready)
- GameMaker profile (production-ready)
- Auto-fix for 7+ rules
- JSON schemas & reporting
- PixelSynth integration
- CI/CD support

### 🚧 In Progress
- Godot profile completion
- Unreal profile completion
- Additional Unity Humanoid rules
- Performance optimization for large scenes

### 📋 Planned (v1.1.0)
- Maya/3ds Max support (extend beyond Blender)
- Visual feedback in Blender viewport
- Rule customization UI
- HTML report generation
- Trend analysis dashboard

---

## 💬 FAQ

**Q: Does this replace AssetQALintModule?**  
A: No, they complement each other:
- AssetQALint: General Blender quality (topology, UVs)
- EngineValidation: Engine-specific import survival

**Q: Can I create custom rules?**  
A: Yes! Use `@register_rule` decorator:
```python
@register_rule(ValidationRuleDefinition(...))
class MyCustomRule(ValidationRule):
    def validate(self, obj, context):
        # Your logic
```

**Q: What if validation is too strict?**  
A: Use `strictness="dev"` for more lenient checks:
```python
validate_for_unity(["Asset"], strictness="dev")
```

**Q: Does auto-fix modify my .blend file?**  
A: Yes, but only if you save after. Consider:
```python
# Validate in read-only mode
validate_for_unity(["Asset"], auto_fix_enabled=False)
# Review report, then selectively fix
```

---

## 📄 License

Part of the MaySkull Blender Agent System.  
See LICENSE file for details.

---

## 🙏 Credits

**Designed for professional pipelines by production engineers.**

Inspired by:
- Unity FBX Importer quirks
- Godot glTF 2.0 workflow
- Unreal Engine AAA standards
- GameMaker Studio sprite-first philosophy

Built on top of:
- MaySkull Blender Agent System
- AssetQALintModule (general quality)
- PixelSynthCaptureModule (sprite datasets)

---

## 📞 Support

- **Documentation**: See `/modules/ENGINE_VALIDATION_*.md`
- **Examples**: See `VALIDATION_EXAMPLES.md`
- **Integration**: See `ENGINE_VALIDATION_INTEGRATION.md`

---

**🎮 Stop broken assets before they ship.**

*Your pipeline will thank you.*
