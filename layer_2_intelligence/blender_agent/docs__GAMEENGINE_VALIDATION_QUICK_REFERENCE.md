# GameEngineValidationAgent - Quick Reference Card

## 🚀 Quick Start

```python
from blender_agent.modules.game_engine_validation_agent import (
    validate_for_unity,
    validate_for_godot,
    validate_for_unreal,
    validate_for_gamemaker
)

# Validate and auto-fix
report = validate_for_unity(["Character"], auto_fix_enabled=True)

if report.summary.export_ready:
    print("✅ Export ready!")
else:
    for issue in report.summary.blocking_issues:
        print(f"❌ {issue}")
```

---

## 📋 Engine Cheat Sheet

| Engine | Scale | Coord System | Format | Key Check |
|--------|-------|--------------|--------|-----------|
| **Unity** | 1.0 (meters) | Right, Y-up, -Z fwd | FBX | Humanoid bones |
| **Godot** | 1.0 (flexible) | Right, Y-up, -Z fwd | glTF | Track paths |
| **Unreal** | 0.01 (cm) | Left, Z-up, X fwd | FBX | Root bone |
| **GameMaker** | 1.0 (pixels) | Right, Y-up | PNG | Integer dims |

---

## 🎯 Common Validation Patterns

### Pattern 1: Pre-Export Hook
```python
def safe_export(asset, path, engine="unity"):
    report = validate_for_unity([asset], auto_fix_enabled=True)
    if not report.summary.export_ready:
        raise ExportError("Validation failed")
    export_to_fbx(asset, path)
```

### Pattern 2: Batch Validation
```python
report = validate_for_unity(["Character_*", "Weapon_*"])
print(f"{report.asset_count} assets validated")
print(f"Export ready: {report.summary.export_ready}")
```

### Pattern 3: Pixel-Perfect Sprites
```python
report = validate_for_gamemaker(
    ["Sprite"],
    pixelsynth_mode=True,
    sprite_first_mode=True,
    auto_fix_enabled=True
)
```

### Pattern 4: CI/CD
```bash
blender --background scene.blend --python validate.py -- \
  --engine unity --strictness ci --exit-on-fail
```

---

## 🔧 Auto-Fix Rules

| Engine | Rule | Fix |
|--------|------|-----|
| Unity | `unity.scale.unit_scale` | Set to 1.0 |
| Unity | `unity.scale.negative` | Make positive |
| Unity | `unity.geo.triangulated` | Triangulate mesh |
| Unreal | `unreal.scale.centimeters` | Set to 0.01 |
| GameMaker | `gm.pixel.integer_positions` | Snap to grid |
| GameMaker | `gm.pixel.no_subpixel_drift` | Round location |
| GameMaker | `gm.origin.integer` | Round origin |

---

## 📊 Risk Score Interpretation

- **0-20**: ✅ Low (minor warnings)
- **21-50**: ⚠️ Medium (multiple warnings)
- **51-80**: ⚡ High (critical fails)
- **81-100**: 💥 Critical (multiple fails)

---

## 🎮 Engine-Specific Quick Checks

### Unity
```python
# Check Humanoid compatibility
if "humanoid_detect" in [r.rule_id for r in result.rules]:
    humanoid_rule = next(r for r in result.rules if "humanoid" in r.rule_id)
    match = humanoid_rule.metadata.get('match_percent', 0)
    print(f"Humanoid match: {match}%")
```

### GameMaker
```python
# Check pixel-perfect status
pixel_rules = [r for r in result.rules if r.category == "pixel"]
if all(r.status == "PASS" for r in pixel_rules):
    print("✅ Pixel-perfect!")
```

### Unreal
```python
# Check Nanite compatibility
nanite_rule = next((r for r in result.rules if "nanite" in r.rule_id), None)
if nanite_rule and nanite_rule.status == "PASS":
    print("✅ Nanite-safe")
```

---

## 🐛 Troubleshooting

### "Validation is slow"
```python
# Use specific patterns, not "*"
validate_for_unity(["Character_*"])  # ✅ Fast
validate_for_unity(["*"])            # ❌ Slow
```

### "False positives"
```python
# Use dev strictness
validate_for_unity(["Asset"], strictness="dev")
```

### "Auto-fix changed too much"
```python
# Review first, then fix
report = validate_for_unity(["Asset"], auto_fix_enabled=False)
# Review report.summary.blocking_issues
# Then selectively fix
```

---

## 📚 Documentation Quick Links

- **Architecture**: [ENGINE_VALIDATION_ARCHITECTURE.md](ENGINE_VALIDATION_ARCHITECTURE.md)
- **Rules Reference**: [ENGINE_VALIDATION_RULES.md](ENGINE_VALIDATION_RULES.md) (498+ rules)
- **Integration**: [ENGINE_VALIDATION_INTEGRATION.md](ENGINE_VALIDATION_INTEGRATION.md)
- **Examples**: [VALIDATION_EXAMPLES.md](VALIDATION_EXAMPLES.md) (5 scenarios)
- **README**: [GAMEENGINE_VALIDATION_README.md](GAMEENGINE_VALIDATION_README.md)

---

## 🎨 PixelSynth Integration

```python
# Validate sprite dataset
from blender_agent.modules.pixel_synth_capture_module import PixelSynthCaptureModule

sprites = PixelSynthCaptureModule.capture(...)

report = validate_for_gamemaker(
    ["Character"],
    pixelsynth_mode=True,
    sprite_first_mode=True
)

if report.summary.export_ready:
    save_sprite_sheet(sprites, "output.png")
```

---

## 💡 Pro Tips

1. **Always validate before export**
   ```python
   validate() → fix() → export()
   ```

2. **Enable auto-fix for common issues**
   ```python
   auto_fix_enabled=True  # Saves time
   ```

3. **Use strictness levels wisely**
   - `dev`: Lenient (prototyping)
   - `release`: Strict (final assets)
   - `ci`: Maximum (automated builds)

4. **Save reports for analysis**
   ```python
   report.save_to_file("validation_report.json")
   ```

5. **Check risk scores**
   ```python
   if report.summary.average_risk_score > 50:
       print("⚠️ High risk, review issues")
   ```

---

## 🚨 Common Failures & Fixes

| Failure | Engine | Fix |
|---------|--------|-----|
| "Unit scale is 0.5" | Unity | `bpy.context.scene.unit_settings.scale_length = 1.0` |
| "Sprite width 63.5 is not integer" | GameMaker | Set render to 64x64 exactly |
| "37 vertices have non-integer positions" | GameMaker | Run auto-fix to snap |
| "12 material slots (limit: 8)" | Unity | Combine materials |
| "Non-manifold geometry" | All | Fix topology in edit mode |

---

## 🔗 External Tool Integration

### Unity C#
```csharp
// Validate before import
Process.Start("blender", "--python validate.py -- unity asset.fbx");
```

### Godot GDScript
```gdscript
# Check validation report
var report = JSON.parse(File.read("report.json"))
if not report.summary.export_ready:
    push_error("Validation failed")
```

### GitHub Actions
```yaml
- name: Validate Assets
  run: blender --background scene.blend --python validate.py -- unity ci
```

---

**Version**: 1.0.0  
**Date**: January 2026

🎮 **Stop broken assets before they ship**
