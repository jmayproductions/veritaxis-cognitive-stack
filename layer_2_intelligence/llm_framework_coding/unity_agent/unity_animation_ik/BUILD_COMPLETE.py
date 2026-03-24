"""
Unity Animation & IK Intelligence - Build Verification
Module #168

Verifies that all systems are properly generated and functional.
"""

import os
import sys


def verify_build() -> bool:
    """Verify Module #168 build completion"""
    
    print("\n" + "="*70)
    print("Module #168 - Unity Animation & IK Intelligence")
    print("Build Verification")
    print("="*70 + "\n")
    
    all_passed = True
    
    # Check generators
    print("📁 Checking Generators...")
    generators = [
        "generators/animation_state.py",
        "generators/ik_systems.py",
        "generators/procedural_animation.py",
        "generators/rigging_systems.py"
    ]
    
    for gen in generators:
        if os.path.exists(gen):
            size = os.path.getsize(gen)
            print(f"   ✓ {gen} ({size:,} bytes)")
        else:
            print(f"   ✗ {gen} - MISSING")
            all_passed = False
    
    # Check main engine
    print("\n🚀 Checking Main Engine...")
    if os.path.exists("animation_engine.py"):
        size = os.path.getsize("animation_engine.py")
        print(f"   ✓ animation_engine.py ({size:,} bytes)")
    else:
        print(f"   ✗ animation_engine.py - MISSING")
        all_passed = False
    
    # Check documentation
    print("\n📚 Checking Documentation...")
    if os.path.exists("README.md"):
        size = os.path.getsize("README.md")
        print(f"   ✓ README.md ({size:,} bytes)")
    else:
        print(f"   ✗ README.md - MISSING")
        all_passed = False
    
    # Test generator imports
    print("\n🔧 Testing Generator Imports...")
    try:
        from generators.animation_state import AnimationStateGenerator
        print("   ✓ AnimationStateGenerator imported")
    except Exception as e:
        print(f"   ✗ AnimationStateGenerator import failed: {e}")
        all_passed = False
    
    try:
        from generators.ik_systems import IKSystemsGenerator
        print("   ✓ IKSystemsGenerator imported")
    except Exception as e:
        print(f"   ✗ IKSystemsGenerator import failed: {e}")
        all_passed = False
    
    try:
        from generators.procedural_animation import ProceduralAnimationGenerator
        print("   ✓ ProceduralAnimationGenerator imported")
    except Exception as e:
        print(f"   ✗ ProceduralAnimationGenerator import failed: {e}")
        all_passed = False
    
    try:
        from generators.rigging_systems import RiggingSystemsGenerator
        print("   ✓ RiggingSystemsGenerator imported")
    except Exception as e:
        print(f"   ✗ RiggingSystemsGenerator import failed: {e}")
        all_passed = False
    
    # Test system generation
    print("\n🎯 Testing System Generation...")
    try:
        from generators.animation_state import AnimationStateGenerator
        gen = AnimationStateGenerator()
        files = gen.generate_all_animation_state_systems()
        
        expected = ["AnimationController.cs", "BlendTreeController.cs", "AnimationEvents.cs"]
        for filename in expected:
            if filename in files:
                print(f"   ✓ {filename} generated ({len(files[filename]):,} bytes)")
            else:
                print(f"   ✗ {filename} not generated")
                all_passed = False
    except Exception as e:
        print(f"   ✗ System generation test failed: {e}")
        all_passed = False
    
    # Count lines of code
    print("\n📊 Code Statistics...")
    total_lines = 0
    total_files = 0
    
    for root, dirs, files in os.walk("."):
        for file in files:
            if file.endswith(".py") and not file.startswith("__"):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        lines = len(f.readlines())
                        total_lines += lines
                        total_files += 1
                except:
                    pass
    
    print(f"   Python files: {total_files}")
    print(f"   Total lines: {total_lines:,}")
    
    # Expected systems
    print("\n✨ Expected Generated Systems:")
    systems = [
        ("Animation State", ["AnimationController", "BlendTreeController", "AnimationEvents"]),
        ("IK Systems", ["LookAtIK", "FootIK", "HandIK"]),
        ("Procedural", ["ProceduralMotion", "SpringSystem", "CurveAnimator"]),
        ("Rigging", ["RootMotionController", "AnimationMatching", "RagdollController"])
    ]
    
    total_systems = 0
    for category, system_list in systems:
        print(f"   {category}: {len(system_list)} systems")
        for system in system_list:
            print(f"      • {system}")
        total_systems += len(system_list)
    
    print(f"\n   Total: {total_systems} Unity C# systems")
    
    # Final result
    print("\n" + "="*70)
    if all_passed:
        print("✅ BUILD VERIFICATION PASSED")
        print("="*70)
        print("\nModule #168 is complete and ready to use!")
        print("\nNext steps:")
        print("  1. Run: python animation_engine.py")
        print("  2. Copy generated files to Unity project")
        print("  3. Attach components to characters")
        return True
    else:
        print("❌ BUILD VERIFICATION FAILED")
        print("="*70)
        print("\nSome checks did not pass. Please review errors above.")
        return False


if __name__ == "__main__":
    success = verify_build()
    sys.exit(0 if success else 1)
