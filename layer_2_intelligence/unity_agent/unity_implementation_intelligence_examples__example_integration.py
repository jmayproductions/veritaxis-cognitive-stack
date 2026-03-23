"""
Example Integration of Unity Implementation Intelligence

Demonstrates full workflow from concept → Unity project.
"""

from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from unity_implementation_intelligence import UnityImplementationEngine
from unity_implementation_intelligence.mappers import ComponentMapper


def example_1_simple_platformer():
    """Generate a simple 2D platformer from concept"""
    
    print("=" * 80)
    print("EXAMPLE 1: Simple 2D Platformer")
    print("=" * 80)
    
    engine = UnityImplementationEngine()
    
    result = engine.generate_unity_project(
        game_concept="A 2D platformer with jump and basic combat",
        output_path=Path("./output/SimplePlatformer"),
        project_name="SimplePlatformer",
        game_type="2D",
        mechanics=["movement", "jump", "combat"],
        include_physics=True
    )
    
    print(f"\n✅ Project Created!")
    print(f"   Path: {result['project_path']}")
    print(f"   Unity Version: {result['unity_version']}")
    print(f"   Folders: {result['folders_created']}")
    print(f"   Scripts: {result['scripts_generated']}")
    print(f"\n📜 Generated Scripts:")
    for script in result['script_files']:
        print(f"   • {script}")
    
    print(f"\n⚙️ Mechanics Implemented:")
    for mechanic in result['mechanics_implemented']:
        print(f"   • {mechanic}")
    
    complexity = result['complexity_estimate']
    print(f"\n🧮 Complexity Estimate:")
    print(f"   Level: {complexity['complexity']}")
    print(f"   Score: {complexity['score']:.1f}")
    print(f"   Estimated Hours: {complexity['estimated_hours']}")
    print(f"   Components: {complexity['total_components']}")
    
    if result['physics_integrated']:
        print(f"\n🧪 Physics Integration: ✅ Enabled")
    
    print(f"\n📦 Packages Installed: {result['packages_installed']}")


def example_2_roguelike():
    """Generate a roguelike with procedural generation"""
    
    print("\n" + "=" * 80)
    print("EXAMPLE 2: Procedural Roguelike")
    print("=" * 80)
    
    engine = UnityImplementationEngine()
    
    result = engine.generate_unity_project(
        game_concept="Top-down roguelike dungeon crawler with procedural generation",
        output_path=Path("./output/RogueCrawler"),
        project_name="RogueCrawler",
        game_type="2D",
        mechanics=["movement", "combat", "inventory", "procedural_generation"],
        include_physics=False
    )
    
    print(f"\n✅ Project Created!")
    print(f"   Path: {result['project_path']}")
    print(f"   Type: {result['game_type']}")
    
    print(f"\n📜 Scripts ({result['scripts_generated']}):")
    for script in result['script_files']:
        print(f"   • {script}")
    
    arch = result['architecture_recommendations']
    print(f"\n🏗️ Architecture Recommendations:")
    print(f"   Core Pattern: {arch['core_pattern']}")
    print(f"   State Management: {arch['state_management']}")
    print(f"   Data Architecture: {arch['data_architecture']}")
    print(f"\n   Recommended Patterns:")
    for pattern in arch['recommended_patterns']:
        print(f"   • {pattern}")


def example_3_component_analysis():
    """Analyze component architecture for different game types"""
    
    print("\n" + "=" * 80)
    print("EXAMPLE 3: Component Architecture Analysis")
    print("=" * 80)
    
    mapper = ComponentMapper()
    
    # Analyze player mechanics
    print("\n=== PLAYER MECHANICS ===")
    player_mappings = mapper.map_player_mechanics(["movement", "jump", "dash", "combat", "inventory"])
    
    for mapping in player_mappings:
        print(f"\n{mapping.mechanic_name}:")
        print(f"  Pattern: {mapping.pattern.value}")
        print(f"  Components: {', '.join(mapping.components)}")
        if mapping.dependencies:
            print(f"  Dependencies: {', '.join(mapping.dependencies)}")
        print(f"  Description: {mapping.description}")
    
    # Get architecture recommendation
    print("\n=== ARCHITECTURE RECOMMENDATION (Medium Platformer) ===")
    arch = mapper.recommend_architecture(game_genre="platformer", scope="medium")
    
    print(f"\nCore Pattern: {arch['core_pattern']}")
    print(f"State Management: {arch['state_management']}")
    print(f"Data Architecture: {arch['data_architecture']}")
    print(f"\nRecommended Patterns:")
    for pattern in arch['recommended_patterns']:
        print(f"  • {pattern}")
    print(f"\nGenre-Specific:")
    for key, value in arch['genre_specific'].items():
        print(f"  {key}: {value}")
    
    # Estimate complexity
    print("\n=== COMPLEXITY ESTIMATE ===")
    complexity = mapper.estimate_complexity(player_mappings)
    
    print(f"Complexity: {complexity['complexity']}")
    print(f"Score: {complexity['score']:.1f}")
    print(f"Estimated Hours: {complexity['estimated_hours']}")
    print(f"Total Components: {complexity['total_components']}")
    print(f"Unique Dependencies: {complexity['unique_dependencies']}")
    print(f"Patterns Used: {complexity['patterns_used']}")


def example_4_with_game_design_schema():
    """Generate Unity project from game_design_intelligence schema"""
    
    print("\n" + "=" * 80)
    print("EXAMPLE 4: Integration with game_design_intelligence")
    print("=" * 80)
    
    # Simulate GameDesignSchema output
    schema_dict = {
        "game_title": "Shadow Runner",
        "genre": "platformer",
        "mechanics": ["movement", "jump", "dash", "wall_jump", "combat"],
        "rendering": {
            "style": "2D",
            "art_style": "pixel art",
            "camera": "side-scrolling"
        },
        "narrative": {
            "theme": "cyberpunk",
            "story": "Runner escapes dystopian city"
        }
    }
    
    print(f"\n📋 Game Design Schema:")
    print(f"   Title: {schema_dict['game_title']}")
    print(f"   Genre: {schema_dict['genre']}")
    print(f"   Mechanics: {', '.join(schema_dict['mechanics'])}")
    print(f"   Rendering: {schema_dict['rendering']['style']}")
    
    engine = UnityImplementationEngine()
    
    result = engine.generate_from_game_design_schema(
        schema_dict=schema_dict,
        output_path=Path("./output/ShadowRunner"),
        project_name="ShadowRunner"
    )
    
    print(f"\n✅ Unity Project Generated!")
    print(f"   Path: {result['project_path']}")
    print(f"   Source: {result['source_schema']['game_title']}")
    print(f"   Scripts: {result['scripts_generated']}")
    
    print(f"\n📜 Generated Scripts:")
    for script in result['script_files']:
        print(f"   • {script}")
    
    print(f"\n⚙️ Mechanics Implemented:")
    for mechanic in result['mechanics_implemented']:
        print(f"   • {mechanic}")
    
    complexity = result['complexity_estimate']
    print(f"\n🧮 Complexity: {complexity['complexity']} ({complexity['estimated_hours']} hours)")


def example_5_3d_action_game():
    """Generate a 3D action game"""
    
    print("\n" + "=" * 80)
    print("EXAMPLE 5: 3D Action Game")
    print("=" * 80)
    
    engine = UnityImplementationEngine()
    
    result = engine.generate_unity_project(
        game_concept="Third-person action game with melee combat and dodge mechanics",
        output_path=Path("./output/ActionGame3D"),
        project_name="ActionGame3D",
        game_type="3D",
        mechanics=["movement", "combat", "dash", "camera_control"],
        include_physics=True
    )
    
    print(f"\n✅ 3D Project Created!")
    print(f"   Path: {result['project_path']}")
    print(f"   Unity Version: {result['unity_version']}")
    print(f"   Type: {result['game_type']}")
    
    print(f"\n📜 Scripts ({result['scripts_generated']}):")
    for script in result['script_files']:
        print(f"   • {script}")
    
    print(f"\n📦 3D-Specific Packages:")
    print(f"   • Cinemachine (camera control)")
    print(f"   • ProBuilder (level design)")
    print(f"   • NavMesh (AI pathfinding)")
    
    arch = result['architecture_recommendations']
    print(f"\n🏗️ Architecture:")
    print(f"   {arch['core_pattern']}")
    print(f"   {arch['state_management']}")


def main():
    """Run all examples"""
    
    print("\n" + "=" * 80)
    print(" UNITY IMPLEMENTATION INTELLIGENCE - INTEGRATION EXAMPLES")
    print("=" * 80)
    
    try:
        # Example 1: Simple platformer
        example_1_simple_platformer()
        
        # Example 2: Roguelike
        example_2_roguelike()
        
        # Example 3: Component analysis
        example_3_component_analysis()
        
        # Example 4: game_design_intelligence integration
        example_4_with_game_design_schema()
        
        # Example 5: 3D action game
        example_5_3d_action_game()
        
        print("\n" + "=" * 80)
        print("✅ ALL EXAMPLES COMPLETED SUCCESSFULLY")
        print("=" * 80)
        
        print("\n📂 Check the ./output folder for generated Unity projects")
        print("💡 Open projects in Unity 6 to explore generated code")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
