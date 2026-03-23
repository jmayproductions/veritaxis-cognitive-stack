"""
BUILD VERIFICATION for Module #170: Unity UI Intelligence
Tests all generated UI systems
"""

import os
import sys


def verify_module_structure():
    """Verify module directory structure"""
    
    print("Verifying Module #170 Structure...")
    print("=" * 60)
    
    required_files = [
        "__init__.py",
        "ui_engine.py",
        "README.md",
        "BUILD_COMPLETE.py",
        "generators/__init__.py",
        "generators/ui_management.py",
        "generators/hud_systems.py",
        "generators/dialogue_systems.py",
        "generators/inventory_systems.py"
    ]
    
    base_path = os.path.dirname(os.path.abspath(__file__))
    
    all_exist = True
    for file_path in required_files:
        full_path = os.path.join(base_path, file_path)
        exists = os.path.exists(full_path)
        status = "✓" if exists else "✗"
        print(f"  {status} {file_path}")
        if not exists:
            all_exist = False
    
    print()
    return all_exist


def verify_generators():
    """Verify all generator classes"""
    
    print("Verifying Generators...")
    print("=" * 60)
    
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        
        from generators.ui_management import UIManagementGenerator
        from generators.hud_systems import HUDSystemsGenerator
        from generators.dialogue_systems import DialogueSystemsGenerator
        from generators.inventory_systems import InventorySystemsGenerator
        
        generators = {
            "UIManagementGenerator": UIManagementGenerator,
            "HUDSystemsGenerator": HUDSystemsGenerator,
            "DialogueSystemsGenerator": DialogueSystemsGenerator,
            "InventorySystemsGenerator": InventorySystemsGenerator
        }
        
        for name, gen_class in generators.items():
            gen = gen_class()
            print(f"  ✓ {name} instantiated")
        
        print()
        return True
        
    except Exception as e:
        print(f"  ✗ Generator verification failed: {e}")
        print()
        return False


def verify_system_generation():
    """Verify all systems can be generated"""
    
    print("Verifying System Generation...")
    print("=" * 60)
    
    try:
        from ui_engine import UnityUIEngine
        
        engine = UnityUIEngine()
        systems = engine.generate_all_systems()
        
        expected_systems = [
            # UI Management
            "UIManager.cs",
            "UIScreen.cs",
            "MenuSystem.cs",
            # HUD Systems
            "HealthBar.cs",
            "ProgressBar.cs",
            "DamageNumbers.cs",
            "Minimap.cs",
            # Dialogue Systems
            "DialogueSystem.cs",
            "NotificationManager.cs",
            "TutorialPopup.cs",
            # Inventory Systems
            "InventoryUI.cs",
            "ItemSlot.cs",
            "TooltipManager.cs"
        ]
        
        all_generated = True
        for system_name in expected_systems:
            if system_name in systems:
                code = systems[system_name]
                lines = len(code.split('\n'))
                print(f"  ✓ {system_name} ({lines} lines)")
            else:
                print(f"  ✗ {system_name} NOT GENERATED")
                all_generated = False
        
        print(f"\n  Total Systems: {len(systems)}")
        print()
        return all_generated
        
    except Exception as e:
        print(f"  ✗ System generation failed: {e}")
        import traceback
        traceback.print_exc()
        print()
        return False


def verify_code_quality():
    """Verify generated code quality"""
    
    print("Verifying Code Quality...")
    print("=" * 60)
    
    try:
        from ui_engine import UnityUIEngine
        
        engine = UnityUIEngine()
        systems = engine.generate_all_systems()
        
        quality_checks = {
            "namespace": 0,
            "class_declaration": 0,
            "serialized_fields": 0,
            "public_methods": 0,
            "xml_docs": 0,
            "unity_messages": 0
        }
        
        for system_name, code in systems.items():
            if "namespace Game.UI" in code:
                quality_checks["namespace"] += 1
            if "public class" in code or "public enum" in code:
                quality_checks["class_declaration"] += 1
            if "[SerializeField]" in code:
                quality_checks["serialized_fields"] += 1
            if "public void" in code or "public bool" in code or "public float" in code:
                quality_checks["public_methods"] += 1
            if "/// <summary>" in code:
                quality_checks["xml_docs"] += 1
            if any(msg in code for msg in ["void Awake()", "void Start()", "void Update()"]):
                quality_checks["unity_messages"] += 1
        
        print(f"  ✓ Namespaces: {quality_checks['namespace']}")
        print(f"  ✓ Class Declarations: {quality_checks['class_declaration']}")
        print(f"  ✓ Serialized Fields: {quality_checks['serialized_fields']}")
        print(f"  ✓ Public Methods: {quality_checks['public_methods']}")
        print(f"  ✓ XML Documentation: {quality_checks['xml_docs']}")
        print(f"  ✓ Unity Messages: {quality_checks['unity_messages']}")
        
        print()
        return all(v > 0 for v in quality_checks.values())
        
    except Exception as e:
        print(f"  ✗ Code quality check failed: {e}")
        print()
        return False


def verify_system_features():
    """Verify specific system features"""
    
    print("Verifying System Features...")
    print("=" * 60)
    
    try:
        from ui_engine import UnityUIEngine
        
        engine = UnityUIEngine()
        systems = engine.generate_all_systems()
        
        feature_checks = [
            ("UIManager.cs", ["screenStack", "OpenScreen", "CloseScreen", "transition"]),
            ("UIScreen.cs", ["TransitionType", "Fade", "Show", "Hide"]),
            ("MenuSystem.cs", ["Pause", "Resume", "mainMenu"]),
            ("HealthBar.cs", ["smooth", "gradient", "flash", "shake"]),
            ("ProgressBar.cs", ["FillMode", "Linear", "Radial", "pulse"]),
            ("DamageNumbers.cs", ["pool", "floating", "ShowDamage", "ShowHeal"]),
            ("Minimap.cs", ["camera", "zoom", "icon", "rotate"]),
            ("DialogueSystem.cs", ["typewriter", "choice", "portrait", "voice"]),
            ("NotificationManager.cs", ["queue", "toast", "NotificationType", "slide"]),
            ("TutorialPopup.cs", ["highlight", "step", "arrow", "overlay"]),
            ("InventoryUI.cs", ["slot", "stack", "AddItem", "RemoveItem", "sort"]),
            ("ItemSlot.cs", ["drag", "drop", "swap", "IBeginDragHandler"]),
            ("TooltipManager.cs", ["mouse", "follow", "fade", "position"])
        ]
        
        all_features = True
        for system_name, features in feature_checks:
            if system_name in systems:
                code = systems[system_name].lower()
                missing = [f for f in features if f.lower() not in code]
                if missing:
                    print(f"  ✗ {system_name} missing: {', '.join(missing)}")
                    all_features = False
                else:
                    print(f"  ✓ {system_name}")
            else:
                print(f"  ✗ {system_name} NOT FOUND")
                all_features = False
        
        print()
        return all_features
        
    except Exception as e:
        print(f"  ✗ Feature verification failed: {e}")
        print()
        return False


def main():
    """Run all verification tests"""
    
    print("\n" + "=" * 60)
    print("MODULE #170: Unity UI Intelligence")
    print("BUILD VERIFICATION")
    print("=" * 60 + "\n")
    
    results = {
        "Structure": verify_module_structure(),
        "Generators": verify_generators(),
        "System Generation": verify_system_generation(),
        "Code Quality": verify_code_quality(),
        "System Features": verify_system_features()
    }
    
    print("=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)
    
    for test_name, passed in results.items():
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"  {status}: {test_name}")
    
    all_passed = all(results.values())
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ MODULE #170 BUILD COMPLETE")
        print("All systems verified and ready for use!")
    else:
        print("✗ MODULE #170 BUILD INCOMPLETE")
        print("Some verification tests failed.")
    print("=" * 60 + "\n")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
