"""
Quick Start Example for Module #159: GameMaker Implementation Intelligence

Generate your first GameMaker project in under 30 seconds!
"""

from pathlib import Path
import sys

# Add module to path
sys.path.append(str(Path(__file__).parent))

from gamemaker_implementation_intelligence import GameMakerImplementationEngine


def quick_start():
    """Generate a simple 2D platformer GameMaker project"""
    
    print("🎮 GameMaker Implementation Intelligence - Quick Start\n")
    
    # Step 1: Create engine
    print("Step 1: Creating engine...")
    engine = GameMakerImplementationEngine()
    print("✅ Engine ready\n")
    
    # Step 2: Define your game
    print("Step 2: Defining game concept...")
    game_concept = "A 2D platformer with jump, dash, and combat"
    mechanics = ["movement", "jump", "dash", "combat"]
    print(f"   Concept: {game_concept}")
    print(f"   Mechanics: {', '.join(mechanics)}\n")
    
    # Step 3: Generate GameMaker project
    print("Step 3: Generating GameMaker project...")
    result = engine.generate_gamemaker_project(
        game_concept=game_concept,
        output_path=Path("./output/QuickStartPlatformerGM"),
        project_name="QuickStartPlatformerGM",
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
    print(f"🎮 GameMaker Version: {result['gamemaker_version']}")
    print(f"📁 Folders Created: {result['folders_created']}")
    print(f"🎯 Objects Created: {result['objects_created']}")
    
    print(f"\n🎯 OBJECTS:")
    for obj in result['object_names']:
        print(f"   • {obj}")
    
    print(f"\n📜 SCRIPTS GENERATED ({result['scripts_generated']}):")
    for i, script in enumerate(result['script_files'][:8], 1):  # Show first 8
        print(f"   {i}. {script}")
    if len(result['script_files']) > 8:
        print(f"   ... and {len(result['script_files']) - 8} more")
    
    print(f"\n⚙️ MECHANICS IMPLEMENTED:")
    for mechanic in result['mechanics_implemented']:
        print(f"   • {mechanic}")
    
    complexity = result['complexity_estimate']
    print(f"\n🧮 COMPLEXITY:")
    print(f"   Level: {complexity['complexity']}")
    print(f"   Score: {complexity['score']:.1f}")
    print(f"   Estimated Hours: {complexity['estimated_hours']}")
    print(f"   Objects: {complexity['total_objects']}")
    print(f"   Events: {complexity['total_events']}")
    print(f"   Scripts: {complexity['total_scripts']}")
    
    print(f"\n🧪 FEATURES:")
    print(f"   • Physics Integration: {'✅' if result['physics_integrated'] else '❌'}")
    print(f"   • Rooms: {result['rooms_created']} (rm_game)")
    
    arch = result['architecture_recommendations']
    print(f"\n🏗️ ARCHITECTURE:")
    print(f"   Pattern: {arch['core_pattern']}")
    print(f"   State: {arch['state_management']}")
    print(f"   Data: {arch['data_architecture']}")
    
    print("\n" + "=" * 70)
    print("✅ SUCCESS! Your GameMaker project is ready.")
    print("=" * 70)
    
    print("\n📚 NEXT STEPS:")
    print("   1. Open GameMaker Studio 2 or 2023")
    print(f"   2. File → Open → {result['project_path']}/QuickStartPlatformerGM.yyp")
    print("   3. Create sprites for obj_player, obj_enemy, obj_solid")
    print("   4. Assign sprites to objects (right-click object → Properties)")
    print("   5. Open rm_game and place objects")
    print("   6. Press F5 to run!")
    
    print("\n💡 TIP: Check the generated README.md in your project folder")
    print("    for detailed setup instructions and GML code explanations.")
    
    return result


if __name__ == "__main__":
    try:
        result = quick_start()
        print("\n🎉 Module #159 is working perfectly!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
