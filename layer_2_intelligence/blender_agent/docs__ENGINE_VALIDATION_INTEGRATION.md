# GameEngineValidationAgent - Integration Guide
## MaySkull Blender Agent System

**Version**: 1.0.0  
**Date**: January 2026

---

## 🎯 Quick Start

### 1. Import the Module
```python
from blender_agent.modules.game_engine_validation_agent import (
    GameEngineValidationAgent,
    validate_for_unity,
    validate_for_godot,
    validate_for_unreal,
    validate_for_gamemaker
)
from blender_agent.modules.game_engine_validation_schemas import (
    ValidationRequest,
    EngineType,
    StrictnessLevel
)
```

### 2. Basic Validation
```python
# Unity validation (quick)
report = validate_for_unity(
    asset_names=["Character_Rig", "Weapon_Mesh"],
    strictness=StrictnessLevel.RELEASE,
    auto_fix_enabled=True
)

if report.summary.export_ready:
    print("✅ Ready to export!")
else:
    print(f"❌ {len(report.summary.blocking_issues)} issues found")
```

### 3. Check Results
```python
for asset_result in report.results:
    print(f"{asset_result.asset_name}: Risk {asset_result.risk_score}/100")
    
    # Get blocking issues
    for issue in asset_result.get_blocking_issues():
        print(f"  ❌ {issue.message}")
    
    # Get warnings
    for warning in asset_result.get_warnings():
        print(f"  ⚠️ {warning.message}")
```

---

## 📦 Integration with MaySkull Pipeline

### Pipeline Flow
```
┌─────────────────────────────────────────────────────────┐
│                    ASSET CREATION                        │
│                 (Modeling, Rigging, etc.)                │
└───────────────────────┬─────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────┐
│               AssetQALintModule                          │
│           (General Blender Quality)                      │
│  • Topology checks                                       │
│  • UV validation                                         │
│  • Naming conventions                                    │
└───────────────────────┬─────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────┐
│          GameEngineValidationAgent ⭐                    │
│         (Engine-Specific Validation)                     │
│  • Scale correctness                                     │
│  • Coordinate system                                     │
│  • Import survival rules                                 │
└───────────────────────┬─────────────────────────────────┘
                        │
                        ▼
                  Export Ready?
                   /        \
                 No          Yes
                 │            │
                 ▼            ▼
         Block Export    ExportModule
         Show Report     (FBX/glTF/PNG)
                              │
                              ▼
                        Engine Import
                        (Unity/Godot/etc.)
```

### Integration Example
```python
from blender_agent.modules.asset_qa_lint_module import AssetQALintModule
from blender_agent.modules.game_engine_validation_agent import validate_for_unity
from blender_agent.modules.export_module import ExportModule

def export_asset_for_unity(asset_name: str, output_path: str):
    """Complete validation + export pipeline."""
    
    # Step 1: General QA
    qa_result = AssetQALintModule.validate_asset(asset_name)
    if not qa_result.passed:
        print("❌ Asset failed general QA")
        return False
    
    # Step 2: Engine-specific validation
    validation_report = validate_for_unity(
        asset_names=[asset_name],
        strictness="release",
        auto_fix_enabled=True
    )
    
    if not validation_report.summary.export_ready:
        print("❌ Asset failed Unity validation")
        for issue in validation_report.summary.blocking_issues:
            print(f"  • {issue}")
        return False
    
    # Step 3: Export
    ExportModule.export_to_fbx(
        asset_name=asset_name,
        output_path=output_path,
        engine_preset="unity"
    )
    
    print(f"✅ Exported: {output_path}")
    return True

# Usage
export_asset_for_unity("Character_Hero", "exports/hero.fbx")
```

---

## 🔌 Integration Points

### A. Pre-Export Hook (Recommended)
```python
# In export_module.py

from blender_agent.modules.game_engine_validation_agent import GameEngineValidationAgent
from blender_agent.modules.game_engine_validation_schemas import ValidationRequest, EngineType

class ExportModule:
    @staticmethod
    def export_to_fbx(asset_name, output_path, engine="unity", validate=True):
        """Export with optional pre-validation."""
        
        if validate:
            # Validate before export
            request = ValidationRequest(
                engine=EngineType.UNITY if engine == "unity" else EngineType.UNREAL,
                asset_identifiers=[asset_name],
                strictness="release",
                auto_fix_enabled=True
            )
            
            agent = GameEngineValidationAgent(request)
            report = agent.validate()
            
            if not report.summary.export_ready:
                raise ExportError(
                    f"Validation failed: {len(report.summary.blocking_issues)} issues"
                )
        
        # Proceed with export
        bpy.ops.export_scene.fbx(filepath=output_path, ...)
```

### B. PixelSynth Integration
```python
# In pixel_synth_capture_module.py

from blender_agent.modules.game_engine_validation_agent import validate_for_gamemaker

class PixelSynthCaptureModule:
    def capture_sprite_dataset(self, config):
        """Capture sprites with GameMaker validation."""
        
        # Render sprites
        frames = self.render_sprite_frames(config)
        
        # Validate for GameMaker
        report = validate_for_gamemaker(
            asset_names=[config.sprite_object],
            pixelsynth_mode=True,
            sprite_first_mode=True,
            auto_fix_enabled=True
        )
        
        if not report.summary.export_ready:
            raise ValueError("Sprite failed pixel-perfect validation")
        
        # Save validated sprites
        self.save_sprite_sheet(frames, config.output_path)
```

### C. Batch Validation (CI/CD)
```python
# batch_validate.py

import sys
import bpy
from blender_agent.modules.game_engine_validation_agent import GameEngineValidationAgent
from blender_agent.modules.game_engine_validation_schemas import ValidationRequest, EngineType

def validate_all_for_ci(engine_name: str, output_json: str):
    """Validate all objects in scene for CI/CD."""
    
    # Get all meshes and armatures
    assets = [obj.name for obj in bpy.data.objects if obj.type in ['MESH', 'ARMATURE']]
    
    request = ValidationRequest(
        engine=EngineType[engine_name.upper()],
        asset_identifiers=assets,
        strictness="ci",
        auto_fix_enabled=False,
        output_verbosity="minimal"
    )
    
    agent = GameEngineValidationAgent(request)
    report = agent.validate()
    
    # Save report
    report.save_to_file(output_json)
    
    # Exit with error code if failed
    if not report.summary.export_ready:
        print(f"VALIDATION FAILED: {report.summary.failures} failures")
        sys.exit(1)
    else:
        print(f"VALIDATION PASSED: {report.summary.passed} rules")
        sys.exit(0)

# Run from command line:
# blender --background scene.blend --python batch_validate.py -- unity report.json
if __name__ == "__main__":
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        validate_all_for_ci(args[0], args[1])
```

---

## 🛠️ Custom Rule Development

### Creating a Custom Rule
```python
from blender_agent.modules.game_engine_validation_agent import ValidationRule, register_rule
from blender_agent.modules.game_engine_validation_schemas import (
    ValidationRuleDefinition,
    EngineType,
    ValidationSeverity
)

# 1. Define the rule
@register_rule(ValidationRuleDefinition(
    rule_id="custom.mycompany.branding_check",
    engine=EngineType.UNITY,
    category="custom",
    severity=ValidationSeverity.WARN,
    title="Company Branding Asset Check",
    description="Ensure asset contains company metadata",
    rationale="All assets must have studio attribution",
    auto_fixable=True,
    fix_hint="Add custom property 'studio_name'"
))
class CompanyBrandingRule(ValidationRule):
    def validate(self, obj, context):
        # Check for custom property
        if 'studio_name' in obj and obj['studio_name'] == 'MaySkull':
            return self._create_result(
                ValidationStatus.PASS,
                "Studio branding present"
            )
        else:
            return self._create_result(
                ValidationStatus.WARN,
                "Missing studio branding metadata",
                affected_objects=[obj.name]
            )
    
    def auto_fix(self, obj, context):
        obj['studio_name'] = 'MaySkull'
        obj['studio_url'] = 'https://mayskull.com'
        return True

# 2. Rule is automatically registered and will be included in validation
```

### Custom Engine Profile
```python
from blender_agent.modules.game_engine_validation_agent import EngineProfiles
from blender_agent.modules.game_engine_validation_schemas import (
    EngineProfile,
    EngineType,
    CoordinateSystem
)

# Add support for a custom engine
custom_profile = EngineProfile(
    engine=EngineType.UNITY,  # Reuse enum or extend
    display_name="Custom Engine",
    version="1.0",
    unit_scale=1.0,
    coordinate_system=CoordinateSystem(
        handedness="right",
        up_axis="Z",
        forward_axis="Y"
    ),
    max_material_slots=16,
    max_bone_count=512,
    preferred_mesh_format="glTF",
    enabled_categories=["scale", "geometry", "materials"]
)

# Use in validation
request = ValidationRequest(
    engine=EngineType.UNITY,
    asset_identifiers=["MyAsset"],
    # ... other params
)
# Extend GameEngineValidationAgent to accept custom profiles
```

---

## 📊 Reporting & Analytics

### Generating HTML Reports
```python
def generate_html_report(report, output_html):
    """Convert validation report to HTML."""
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Validation Report - {report.engine.value}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .pass {{ color: green; }}
            .warn {{ color: orange; }}
            .fail {{ color: red; }}
            table {{ border-collapse: collapse; width: 100%; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #4CAF50; color: white; }}
        </style>
    </head>
    <body>
        <h1>Validation Report</h1>
        <p><strong>Engine:</strong> {report.engine.value}</p>
        <p><strong>Timestamp:</strong> {report.timestamp}</p>
        <p><strong>Export Ready:</strong> {'✅ Yes' if report.summary.export_ready else '❌ No'}</p>
        
        <h2>Summary</h2>
        <ul>
            <li>Total Assets: {report.summary.total_assets}</li>
            <li>Passed: {report.summary.passed}</li>
            <li>Warnings: {report.summary.warnings}</li>
            <li>Failures: {report.summary.failures}</li>
            <li>Avg Risk: {report.summary.average_risk_score:.1f}/100</li>
        </ul>
        
        <h2>Asset Results</h2>
        <table>
            <tr>
                <th>Asset</th>
                <th>Type</th>
                <th>Risk</th>
                <th>Status</th>
            </tr>
    """
    
    for result in report.results:
        status_class = "pass" if result.export_ready else "fail"
        html += f"""
            <tr class="{status_class}">
                <td>{result.asset_name}</td>
                <td>{result.asset_type.value}</td>
                <td>{result.risk_score}/100</td>
                <td>{'✅ Ready' if result.export_ready else '❌ Blocked'}</td>
            </tr>
        """
    
    html += """
        </table>
    </body>
    </html>
    """
    
    with open(output_html, 'w') as f:
        f.write(html)

# Usage
report = validate_for_unity(["Character"])
generate_html_report(report, "validation_report.html")
```

### Aggregating Statistics
```python
def analyze_validation_trends(reports: List[ValidationReport]):
    """Analyze multiple validation reports for trends."""
    
    total_assets = sum(r.asset_count for r in reports)
    total_failures = sum(r.summary.failures for r in reports)
    avg_risk = sum(r.summary.average_risk_score for r in reports) / len(reports)
    
    # Find most common failures
    failure_counts = {}
    for report in reports:
        for result in report.results:
            for rule in result.get_blocking_issues():
                rule_id = rule.rule_id
                failure_counts[rule_id] = failure_counts.get(rule_id, 0) + 1
    
    # Sort by frequency
    common_failures = sorted(failure_counts.items(), key=lambda x: x[1], reverse=True)
    
    print(f"Validation Trend Analysis ({len(reports)} reports)")
    print(f"Total Assets: {total_assets}")
    print(f"Total Failures: {total_failures}")
    print(f"Average Risk: {avg_risk:.1f}/100")
    print(f"\nMost Common Failures:")
    for rule_id, count in common_failures[:5]:
        print(f"  {rule_id}: {count} occurrences")
```

---

## 🚀 Production Deployment

### Phase 1: Gradual Rollout
```python
# Week 1: Warning mode only
VALIDATION_MODE = "warn_only"  # Don't block exports, just report

def export_with_validation(asset, path, engine):
    report = validate_for_engine(asset, engine)
    
    if VALIDATION_MODE == "warn_only":
        # Log warnings but don't block
        if not report.summary.export_ready:
            print(f"⚠️ Validation warnings for {asset}")
            for issue in report.summary.blocking_issues:
                print(f"  • {issue}")
        # Continue with export anyway
        export(asset, path)
    else:
        # Strict mode: block on failures
        if not report.summary.export_ready:
            raise ExportError("Validation failed")
        export(asset, path)
```

### Phase 2: Team Training
```python
# Add helpful error messages
def user_friendly_validation(asset, engine):
    report = validate_for_engine(asset, engine)
    
    if not report.summary.export_ready:
        print(f"\n{'='*50}")
        print(f"❌ {asset} cannot be exported to {engine}")
        print(f"{'='*50}\n")
        
        print("Blocking Issues:")
        for i, issue in enumerate(report.summary.blocking_issues, 1):
            print(f"{i}. {issue}")
        
        print(f"\n💡 Quick Fixes:")
        # Suggest auto-fixes
        fixable = [r for result in report.results for r in result.rules 
                   if r.status == ValidationStatus.FAIL and r.auto_fixable]
        
        if fixable:
            print(f"  Run with auto_fix_enabled=True to fix {len(fixable)} issues automatically")
        
        print(f"\n📚 Documentation: https://docs.mayskull.com/validation/{engine}")
        print(f"{'='*50}\n")
```

### Phase 3: CI/CD Integration
```yaml
# .github/workflows/validate-assets.yml
name: Validate Blender Assets

on: [push, pull_request]

jobs:
  validate:
    runs-on: ubuntu-latest
    container:
      image: nytimes/blender:3.6-cpu
    
    steps:
      - uses: actions/checkout@v2
      
      - name: Install Python deps
        run: pip install -r requirements.txt
      
      - name: Validate Unity assets
        run: |
          blender --background assets/characters.blend \
            --python validate_ci.py -- \
            --engine unity \
            --strictness ci \
            --output unity_report.json
      
      - name: Validate GameMaker sprites
        run: |
          blender --background assets/sprites.blend \
            --python validate_ci.py -- \
            --engine gamemaker \
            --strictness ci \
            --pixelsynth-mode \
            --output gm_report.json
      
      - name: Upload reports
        uses: actions/upload-artifact@v2
        with:
          name: validation-reports
          path: "*.json"
```

---

## 🧪 Testing Integration

### Unit Tests
```python
import pytest
from blender_agent.modules.game_engine_validation_agent import validate_for_unity

def test_unity_scale_validation():
    """Test Unity unit scale validation."""
    # Setup: Create test object with wrong scale
    bpy.context.scene.unit_settings.scale_length = 0.5
    
    # Validate
    report = validate_for_unity(["TestCube"], auto_fix_enabled=True)
    
    # Assert: Should pass after auto-fix
    assert report.summary.export_ready
    assert bpy.context.scene.unit_settings.scale_length == 1.0

def test_gamemaker_pixel_perfect():
    """Test GameMaker pixel-perfect validation."""
    # Setup: Create sprite with subpixel positions
    obj = bpy.data.objects["TestSprite"]
    obj.location = (10.5, 20.3, 0.0)
    
    # Validate
    report = validate_for_gamemaker([obj.name], auto_fix_enabled=True)
    
    # Assert: Location should be rounded
    assert obj.location.x == 11.0
    assert obj.location.y == 20.0
```

---

## 📋 Troubleshooting

### Common Issues

**Q: Validation is slow for large scenes**  
A: Use asset_identifiers patterns instead of `["*"]`:
```python
# Slow
validate_for_unity(["*"])

# Fast
validate_for_unity(["Character_*", "Weapon_*"])
```

**Q: Auto-fix changes unexpected objects**  
A: Disable auto-fix and review issues first:
```python
report = validate_for_unity(["MyAsset"], auto_fix_enabled=False)
# Review report.summary.blocking_issues
# Then selectively fix
```

**Q: Custom rules not running**  
A: Ensure rule is registered before validation:
```python
# Import your custom rules module BEFORE validating
import my_custom_rules  # This registers rules via @register_rule
report = validate_for_unity(["Asset"])
```

**Q: False positives for my workflow**  
A: Use strictness="dev" or disable specific categories:
```python
request = ValidationRequest(
    engine=EngineType.UNITY,
    asset_identifiers=["Asset"],
    strictness=StrictnessLevel.DEV,  # More lenient
    include_performance_rules=False  # Skip perf checks
)
```

---

## 🔗 External Integration

### Unity Editor Plugin
```csharp
// Unity C# - Validate before import
using UnityEngine;
using UnityEditor;
using System.Diagnostics;

public class BlenderAssetValidator : AssetPostprocessor
{
    void OnPreprocessModel()
    {
        string blenderPath = "/path/to/blender";
        string scriptPath = "/path/to/validate.py";
        string assetPath = assetPath;
        
        Process process = new Process();
        process.StartInfo.FileName = blenderPath;
        process.StartInfo.Arguments = $"--background --python {scriptPath} -- unity {assetPath}";
        process.Start();
        process.WaitForExit();
        
        if (process.ExitCode != 0)
        {
            Debug.LogError($"Asset validation failed: {assetPath}");
            // Optionally cancel import
        }
    }
}
```

### Godot GDScript
```gdscript
# Godot - Validate before scene load
extends Node

func _ready():
    var report_path = "res://validation_report.json"
    var report = load_validation_report(report_path)
    
    if not report["summary"]["export_ready"]:
        push_error("Scene validation failed")
        for issue in report["summary"]["blocking_issues"]:
            print("• ", issue)

func load_validation_report(path: String) -> Dictionary:
    var file = File.new()
    file.open(path, File.READ)
    var json = file.get_as_text()
    file.close()
    return JSON.parse(json).result
```

---

**End of Integration Guide**

For more examples, see:
- [VALIDATION_EXAMPLES.md](VALIDATION_EXAMPLES.md)
- [ENGINE_VALIDATION_ARCHITECTURE.md](ENGINE_VALIDATION_ARCHITECTURE.md)
- [ENGINE_VALIDATION_RULES.md](ENGINE_VALIDATION_RULES.md)
