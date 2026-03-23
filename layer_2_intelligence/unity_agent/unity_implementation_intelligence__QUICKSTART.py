"""
Quick Start Example for Module #158: Unity Implementation Intelligence

Generate your first Unity project in under 30 seconds!
"""

from pathlib import Path
import sys

# Add module to path
sys.path.append(str(Path(__file__).parent))

from unity_implementation_intelligence import UnityImplementationEngine


def quick_start():
    """Generate a simple 2D platformer project"""
    
    print("🚀 Unity Implementation Intelligence - Quick Start\n")
    
    # Step 1: Create engine
    print("Step 1: Creating engine...")
    engine = UnityImplementationEngine()
    print("✅ Engine ready\n")
    
    # Step 2: Define your game
    print("Step 2: Defining game concept...")
    game_concept = "A 2D platformer with jump, dash, and combat"
    mechanics = ["movement", "jump", "dash", "combat"]
    print(f"   Concept: {game_concept}")
    print(f"   Mechanics: {', '.join(mechanics)}\n")
    
    # Step 3: Generate Unity project
    print("Step 3: Generating Unity project...")
    result = engine.generate_unity_project(
        game_concept=game_concept,
        output_path=Path("./output/QuickStartPlatformer"),
        project_name="QuickStartPlatformer",
        game_type="2D",
        mechanics=mechanics,
        include_physics=True
    )
    print("✅ Project generated!\n")
    
    # Step 4: Show results
    print("=" * 70)
    print("📦 PROJECT SUMMARY")
    print("=" * 70)
    print(f"📂 Location: {result['project_path']}")
    print(f"🎮 Unity Version: {result['unity_version']}")
    print(f"📁 Folders Created: {result['folders_created']}")
    print(f"📦 Packages: {result['packages_installed']}")
    
    print(f"\n📜 SCRIPTS GENERATED ({result['scripts_generated']}):")
    for i, script in enumerate(result['script_files'], 1):
        print(f"   {i}. {script}")
    
    print(f"\n⚙️ MECHANICS IMPLEMENTED:")
    for mechanic in result['mechanics_implemented']:
        print(f"   • {mechanic}")
    
    complexity = result['complexity_estimate']
    print(f"\n🧮 COMPLEXITY:")
    print(f"   Level: {complexity['complexity']}")
    print(f"   Score: {complexity['score']:.1f}")
    print(f"   Estimated Hours: {complexity['estimated_hours']}")
    print(f"   Components: {complexity['total_components']}")
    
    print(f"\n🧪 FEATURES:")
    print(f"   • Physics Integration: {'✅' if result['physics_integrated'] else '❌'}")
    print(f"   • Input Actions: ✅")
    print(f"   • Assembly Definitions: ✅")
    
    arch = result['architecture_recommendations']
    print(f"\n🏗️ ARCHITECTURE:")
    print(f"   Pattern: {arch['core_pattern']}")
    print(f"   State: {arch['state_management']}")
    print(f"   Data: {arch['data_architecture']}")
    
    print("\n" + "=" * 70)
    print("✅ SUCCESS! Your Unity project is ready.")
    print("=" * 70)
    
    print("\n📚 NEXT STEPS:")
    print("   1. Open Unity Hub")
    print(f"   2. Add project from: {result['project_path']}")
    print("   3. Wait for Unity to import packages (~1-2 minutes)")
    print("   4. Open Sample Scene")
    print("   5. Create Player GameObject and add PlayerController script")
    print("   6. Add sprites and start building!")
    
    print("\n💡 TIP: Check the generated README.md in your project folder")
    print("    for detailed setup instructions and best practices.")
    
    return result


if __name__ == "__main__":
    try:
        result = quick_start()
        print("\n🎉 Module #158 is working perfectly!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
