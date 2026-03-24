"""
Unity AI & Pathfinding Intelligence - Build Verification
Module #167

Verifies that all systems are properly generated and functional.
"""

import os
import sys


def verify_build() -> bool:
    """Verify Module #167 build completion"""
    
    print("\n" + "="*70)
    print("Module #167 - Unity AI & Pathfinding Intelligence")
    print("Build Verification")
    print("="*70 + "\n")
    
    all_passed = True
    
    # Check generators
    print("📁 Checking Generators...")
    generators = [
        "generators/behavior_systems.py",
        "generators/pathfinding_systems.py",
        "generators/perception_decision.py",
        "generators/steering_formation.py"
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
    if os.path.exists("ai_engine.py"):
        size = os.path.getsize("ai_engine.py")
        print(f"   ✓ ai_engine.py ({size:,} bytes)")
    else:
        print(f"   ✗ ai_engine.py - MISSING")
        all_passed = False
    
    # Check documentation
    print("\n📚 Checking Documentation...")
    docs = ["README.md", "QUICKSTART.md"]
    
    for doc in docs:
        if os.path.exists(doc):
            size = os.path.getsize(doc)
            print(f"   ✓ {doc} ({size:,} bytes)")
        else:
            print(f"   ✗ {doc} - MISSING")
            all_passed = False
    
    # Test generator imports
    print("\n🔧 Testing Generator Imports...")
    try:
        from generators.behavior_systems import BehaviorSystemsGenerator
        print("   ✓ BehaviorSystemsGenerator imported")
    except Exception as e:
        print(f"   ✗ BehaviorSystemsGenerator import failed: {e}")
        all_passed = False
    
    try:
        from generators.pathfinding_systems import PathfindingSystemsGenerator
        print("   ✓ PathfindingSystemsGenerator imported")
    except Exception as e:
        print(f"   ✗ PathfindingSystemsGenerator import failed: {e}")
        all_passed = False
    
    try:
        from generators.perception_decision import PerceptionDecisionGenerator
        print("   ✓ PerceptionDecisionGenerator imported")
    except Exception as e:
        print(f"   ✗ PerceptionDecisionGenerator import failed: {e}")
        all_passed = False
    
    try:
        from generators.steering_formation import SteeringFormationGenerator
        print("   ✓ SteeringFormationGenerator imported")
    except Exception as e:
        print(f"   ✗ SteeringFormationGenerator import failed: {e}")
        all_passed = False
    
    # Test system generation
    print("\n🎯 Testing System Generation...")
    try:
        from generators.behavior_systems import BehaviorSystemsGenerator
        gen = BehaviorSystemsGenerator()
        files = gen.generate_all_behavior_systems()
        
        expected = ["BehaviorTree.cs", "StateMachine.cs", "HierarchicalFSM.cs"]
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
        ("Behavior", ["BehaviorTree", "StateMachine", "HierarchicalFSM"]),
        ("Pathfinding", ["AStarPathfinder", "SmartNavAgent", "ObstacleAvoidance"]),
        ("Perception", ["SensorSystem", "UtilityAI", "TargetSelector"]),
        ("Movement", ["SteeringBehaviors", "FlockingAgent", "FormationManager"]),
        ("Utilities", ["AIManager", "AIDebugVisualizer"])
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
        print("\nModule #167 is complete and ready to use!")
        print("\nNext steps:")
        print("  1. Run: python ai_engine.py")
        print("  2. Copy generated files to Unity project")
        print("  3. Read QUICKSTART.md for examples")
        return True
    else:
        print("❌ BUILD VERIFICATION FAILED")
        print("="*70)
        print("\nSome checks did not pass. Please review errors above.")
        return False


if __name__ == "__main__":
    success = verify_build()
    sys.exit(0 if success else 1)
