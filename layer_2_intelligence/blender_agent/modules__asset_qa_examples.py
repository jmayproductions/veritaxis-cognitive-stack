"""
AssetQALintModule - Example Workflows
=====================================

Runnable examples demonstrating AssetQALintModule usage patterns.
"""

from blender_agent.modules.asset_qa_lint_module import AssetQALintModule
from blender_agent.modules.asset_qa_schemas import (
    EXAMPLE_QA_REQUEST_PIXEL_ART, EXAMPLE_POLICY_UNITY_PIXEL,
    EXAMPLE_POLICY_GODOT, EXAMPLE_POLICY_UNREAL
)


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 1: Basic Pixel Art Validation
# ═══════════════════════════════════════════════════════════════════════════

def example_pixel_art_validation():
    """
    Basic pixel art sprite validation with PixelSynth compatibility.
    
    Use Case: Validate 2D platformer character before PixelSynthCaptureModule
    """
    print("=" * 70)
    print("EXAMPLE 1: Basic Pixel Art Validation")
    print("=" * 70)
    
    qa = AssetQALintModule()
    
    # Set pixel art policy
    policy_result = qa.set_qa_policy({"profile": "pixel"})
    print(f"✅ Policy set: {policy_result['policy_id']}")
    
    # Run full QA report
    report_result = qa.run_qa_report({
        "asset_id": "platformer_hero_sprite",
        "target_objects": ["Character_Armature", "Character_Mesh"],
        "categories": ["scene_integrity", "geometry", "rigging", "animation", "camera"],
        "output_path": "qa_reports/hero_sprite.json",
        "apply_auto_fixes": False
    })
    
    print(f"\n📊 QA Report:")
    print(f"  Status: {report_result['overall_status']}")
    print(f"  Health Score: {report_result['health_score']:.1f}/100")
    print(f"  Total Checks: {report_result['report']['total_checks']}")
    print(f"  Passed: {report_result['report']['passed']}")
    print(f"  Warnings: {report_result['report']['warnings']}")
    print(f"  Failures: {report_result['report']['failures']}")
    
    if report_result["overall_status"] == "fail":
        print("\n❌ QA FAILED - ABORTING PIXELSYNTH PIPELINE")
        return False
    else:
        print("\n✅ QA PASSED - Safe to proceed to PixelSynthCaptureModule")
        return True


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 2: Game Asset with Auto-Fix
# ═══════════════════════════════════════════════════════════════════════════

def example_game_asset_auto_fix():
    """
    Game asset validation with automated fixes.
    
    Use Case: Fix common issues in props before Unity export
    """
    print("\n" + "=" * 70)
    print("EXAMPLE 2: Game Asset with Auto-Fix")
    print("=" * 70)
    
    qa = AssetQALintModule()
    
    # Set game asset policy with auto-fix enabled
    qa.set_qa_policy({
        "profile": "game",
        "poly_count_max": 5000,
        "texture_resolution_max": 1024,
        "auto_fix_enabled": True
    })
    
    # Validate geometry
    geo_result = qa.validate_geometry({
        "object_names": ["Prop_Crate"],
        "check_manifold": True,
        "check_normals": True,
        "check_poly_count": True,
        "check_ngons": True
    })
    
    print(f"\n🔍 Geometry Validation:")
    print(f"  Passed: {geo_result['success']}")
    
    # Apply auto-fixes if needed
    if not geo_result.get("passed", True):
        print("\n🔧 Applying auto-fixes...")
        fix_result = qa.apply_auto_fixes({
            "validation_results": geo_result.get("results", []),
            "categories": ["geometry"],
            "dry_run": False
        })
        
        print(f"  Fixes Applied: {fix_result['fixes_applied']}")
        print(f"  Fixes Failed: {fix_result['fixes_failed']}")
        
        # Re-validate after fixes
        geo_result_2 = qa.validate_geometry({
            "object_names": ["Prop_Crate"],
            "check_manifold": True
        })
        print(f"  Post-Fix Validation: {'PASS' if geo_result_2['success'] else 'FAIL'}")


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 3: Unity Export Pipeline
# ═══════════════════════════════════════════════════════════════════════════

def example_unity_export_pipeline():
    """
    Complete Unity export pipeline with custom policy.
    
    Use Case: Production Unity character export with strict validation
    """
    print("\n" + "=" * 70)
    print("EXAMPLE 3: Unity Export Pipeline")
    print("=" * 70)
    
    qa = AssetQALintModule()
    
    # Use Unity-specific policy
    qa.set_qa_policy({"custom_policy": EXAMPLE_POLICY_UNITY_PIXEL})
    
    print("📋 Running Unity export QA checks...")
    
    # Full validation
    result = qa.run_qa_report({
        "asset_id": "unity_character_warrior",
        "categories": ["scene_integrity", "geometry", "materials", "rigging"],
        "apply_auto_fixes": True
    })
    
    print(f"\n📊 Unity Export QA:")
    print(f"  Health Score: {result['health_score']:.1f}/100")
    print(f"  Failures: {result['report']['failures']}")
    
    # Export threshold
    if result["health_score"] >= 90.0:
        print("\n✅ Health score acceptable - EXPORTING TO UNITY")
        print("   Running: bpy.ops.export_scene.fbx(filepath='unity_warrior.fbx')")
        # Real export would happen here
    elif result["health_score"] >= 75.0:
        print("\n⚠️  Health score marginal - MANUAL REVIEW RECOMMENDED")
    else:
        print("\n❌ Health score too low - EXPORT BLOCKED")
        print("   Fix critical issues before exporting")


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 4: Godot GLTF Export
# ═══════════════════════════════════════════════════════════════════════════

def example_godot_export():
    """
    Godot 4.x GLTF export with permissive policy.
    
    Use Case: Export character to Godot with relaxed constraints
    """
    print("\n" + "=" * 70)
    print("EXAMPLE 4: Godot GLTF Export")
    print("=" * 70)
    
    qa = AssetQALintModule()
    
    # Godot allows ngons and higher poly counts
    qa.set_qa_policy({"custom_policy": EXAMPLE_POLICY_GODOT})
    
    result = qa.run_qa_report({
        "asset_id": "godot_character",
        "output_path": "qa_reports/godot_character.json"
    })
    
    print(f"\n📊 Godot Export QA:")
    print(f"  Status: {result['overall_status']}")
    print(f"  Health: {result['health_score']:.1f}/100")
    
    if result["overall_status"] == "pass":
        print("\n✅ EXPORTING TO GODOT")
        print("   Running: bpy.ops.export_scene.gltf(filepath='godot_character.glb')")
    else:
        print("\n❌ VALIDATION FAILED - Review issues before export")


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 5: Unreal Engine High-Quality Export
# ═══════════════════════════════════════════════════════════════════════════

def example_unreal_export():
    """
    Unreal Engine 5 export with high poly/texture budgets.
    
    Use Case: Cinematic character for Unreal Engine
    """
    print("\n" + "=" * 70)
    print("EXAMPLE 5: Unreal Engine Export")
    print("=" * 70)
    
    qa = AssetQALintModule()
    
    # Unreal allows higher budgets
    qa.set_qa_policy({"custom_policy": EXAMPLE_POLICY_UNREAL})
    
    # Validate rigging (critical for Unreal)
    rig_result = qa.validate_rigging({
        "armature_name": "Character_Armature",
        "check_hierarchy": True,
        "check_scale": True,
        "check_constraints": True
    })
    
    print(f"\n🦴 Rigging Validation:")
    print(f"  Passed: {rig_result['success']}")
    print(f"  Rig Health: {rig_result.get('rig_health', 0):.1f}%")
    
    # Full QA
    result = qa.run_qa_report({
        "asset_id": "unreal_cinematic_hero",
        "categories": ["geometry", "materials", "rigging", "animation"]
    })
    
    if result["health_score"] >= 95.0:
        print("\n✅ EXPORTING TO UNREAL ENGINE 5")
        print("   Running: bpy.ops.export_scene.fbx(filepath='unreal_hero.fbx')")
    else:
        print(f"\n⚠️  Health score {result['health_score']:.1f} - Review recommended")


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 6: Batch Dataset QA
# ═══════════════════════════════════════════════════════════════════════════

def example_batch_dataset_qa():
    """
    Batch QA validation for ML training dataset.
    
    Use Case: Validate 100 pose variations before dataset generation
    """
    print("\n" + "=" * 70)
    print("EXAMPLE 6: Batch Dataset QA")
    print("=" * 70)
    
    qa = AssetQALintModule()
    
    # ML dataset policy (permissive)
    qa.set_qa_policy({"profile": "ml"})
    
    # Simulate batch processing
    assets = [f"pose_{i:03d}" for i in range(1, 11)]  # 10 assets for demo
    
    passed_count = 0
    failed_count = 0
    health_scores = []
    
    print("\n📦 Processing batch...")
    
    for asset_id in assets:
        result = qa.run_qa_report({
            "asset_id": asset_id,
            "categories": ["geometry", "rigging", "animation"],
            "output_path": f"qa_reports/dataset/{asset_id}_qa.json"
        })
        
        health_scores.append(result["health_score"])
        
        if result["overall_status"] == "pass":
            passed_count += 1
            print(f"  ✅ {asset_id}: {result['health_score']:.1f}")
        else:
            failed_count += 1
            print(f"  ❌ {asset_id}: {result['health_score']:.1f} FAILED")
    
    avg_health = sum(health_scores) / len(health_scores)
    
    print(f"\n📊 Batch Summary:")
    print(f"  Total Assets: {len(assets)}")
    print(f"  Passed: {passed_count}")
    print(f"  Failed: {failed_count}")
    print(f"  Average Health: {avg_health:.1f}/100")
    
    if failed_count == 0:
        print("\n✅ BATCH PASSED - Safe for dataset generation")
    else:
        print(f"\n⚠️  {failed_count} assets failed - Review before proceeding")


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 7: Pre-Flight Check for PixelSynth
# ═══════════════════════════════════════════════════════════════════════════

def example_pixelsynth_preflight():
    """
    Comprehensive pre-flight check before PixelSynthCaptureModule.
    
    Use Case: Ensure asset is 100% compatible with pixel-art sprite generation
    """
    print("\n" + "=" * 70)
    print("EXAMPLE 7: PixelSynth Pre-Flight Check")
    print("=" * 70)
    
    qa = AssetQALintModule()
    qa.set_qa_policy({"profile": "pixel"})
    
    print("🚀 Running PixelSynth compatibility checks...")
    
    # Critical checks
    checks = {
        "Scene": qa.validate_scene({"check_unit_system": True}),
        "Geometry": qa.validate_geometry({"check_manifold": True, "check_poly_count": True}),
        "Camera": qa.validate_camera({"check_pixelsynth_compat": True}),
        "Animation": qa.validate_animation({"check_loops": True})
    }
    
    all_passed = True
    for check_name, result in checks.items():
        status = "✅" if result["success"] else "❌"
        print(f"  {status} {check_name}: {result['success']}")
        if not result["success"]:
            all_passed = False
    
    # Full QA report
    report = qa.run_qa_report({
        "asset_id": "pixelsynth_preflight",
        "categories": ["scene_integrity", "geometry", "camera", "animation"]
    })
    
    print(f"\n📊 Pre-Flight Summary:")
    print(f"  Health Score: {report['health_score']:.1f}/100")
    print(f"  Failures: {report['report']['failures']}")
    
    # Strict threshold for PixelSynth
    if report["health_score"] < 95.0:
        print("\n❌ PRE-FLIGHT FAILED")
        print("   PixelSynth requires health >= 95/100")
        print("   Fix issues before sprite capture")
        return False
    
    if report["report"]["failures"] > 0:
        print("\n❌ CRITICAL FAILURES DETECTED")
        print("   Cannot proceed to PixelSynth")
        return False
    
    print("\n✅ PRE-FLIGHT PASSED")
    print("   Safe to execute PixelSynthCaptureModule")
    print("   Proceeding to sprite capture...")
    return True


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 8: Custom Validation Rule
# ═══════════════════════════════════════════════════════════════════════════

def example_custom_validation():
    """
    Add custom studio-specific validation rule.
    
    Use Case: Studio requires all characters to have specific bone naming
    """
    print("\n" + "=" * 70)
    print("EXAMPLE 8: Custom Validation Rule")
    print("=" * 70)
    
    from blender_agent.modules.asset_qa_lint_module import (
        ValidationRule, ValidationCategory, ValidationSeverity, VALIDATION_RULES
    )
    
    # Define custom rule
    custom_rule = ValidationRule(
        rule_id="STUDIO001",
        category=ValidationCategory.RIGGING,
        name="Studio Bone Naming Convention",
        description="All bones must follow studio naming: prefix_BoneName_LR",
        severity=ValidationSeverity.WARN,
        auto_fixable=False,
        enabled=True
    )
    
    # Register custom rule
    VALIDATION_RULES["STUDIO001"] = custom_rule
    
    print("✅ Custom rule registered: STUDIO001")
    print(f"   Category: {custom_rule.category.value}")
    print(f"   Severity: {custom_rule.severity.value}")
    
    # Now custom rule will be checked in validations
    qa = AssetQALintModule()
    qa.set_qa_policy({"profile": "game"})
    
    # Validation would include STUDIO001 check
    print("\n📋 Custom rule now active in all rigging validations")


# ═══════════════════════════════════════════════════════════════════════════
# CLI INTERFACE
# ═══════════════════════════════════════════════════════════════════════════

def main():
    """Run example workflows"""
    import sys
    
    examples = {
        "1": ("Pixel Art Validation", example_pixel_art_validation),
        "2": ("Game Asset Auto-Fix", example_game_asset_auto_fix),
        "3": ("Unity Export Pipeline", example_unity_export_pipeline),
        "4": ("Godot GLTF Export", example_godot_export),
        "5": ("Unreal Engine Export", example_unreal_export),
        "6": ("Batch Dataset QA", example_batch_dataset_qa),
        "7": ("PixelSynth Pre-Flight", example_pixelsynth_preflight),
        "8": ("Custom Validation", example_custom_validation),
        "all": ("Run All Examples", None)
    }
    
    if len(sys.argv) > 1:
        choice = sys.argv[1]
    else:
        print("\nAssetQALintModule - Example Workflows")
        print("=" * 70)
        for key, (name, _) in examples.items():
            print(f"  {key}. {name}")
        print("\nUsage: python asset_qa_examples.py <example_number>")
        print("       python asset_qa_examples.py all")
        return
    
    if choice == "all":
        for key, (name, func) in examples.items():
            if key != "all" and func:
                func()
    elif choice in examples:
        name, func = examples[choice]
        if func:
            func()
    else:
        print(f"Unknown example: {choice}")


if __name__ == "__main__":
    main()
