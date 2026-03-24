"""
Unity Advanced Mechanics Library - Quick Start Examples

Complete working examples for:
1. Action game mechanics
2. RPG game mechanics
3. Procedural/roguelike mechanics
4. Racing game mechanics
5. Custom mechanics mix
"""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from engine import (
    UnityAdvancedMechanicsEngine, MechanicsConfig,
    create_action_game_mechanics, create_rpg_mechanics,
    create_procedural_game_mechanics, create_racing_game_mechanics
)


def example_1_action_game():
    """
    Example 1: Add action game mechanics
    - Ragdoll physics
    - Destructible objects
    - FSM enemy AI
    - Pathfinding
    - IK system
    - Save/inventory
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 1: Action Game Mechanics")
    print("="*60 + "\n")
    
    base_project = "C:/Projects/MyActionGame"
    
    config = create_action_game_mechanics("MyActionGame")
    
    engine = UnityAdvancedMechanicsEngine()
    result = engine.add_mechanics_to_project(base_project, config)
    
    if result.success:
        print(f"\n✅ Action game mechanics added!")
        print(f"   Systems: {', '.join(result.systems_enabled)}")
    else:
        print(f"\n❌ Failed: {result.errors}")
    
    return result


def example_2_rpg_game():
    """
    Example 2: Add RPG game mechanics
    - Behavior tree AI
    - Pathfinding
    - Full IK with foot IK
    - Save/load system
    - Inventory system
    - Dialogue system
    - Quest system
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 2: RPG Game Mechanics")
    print("="*60 + "\n")
    
    base_project = "C:/Projects/MyRPG"
    
    config = create_rpg_mechanics("MyRPG")
    
    engine = UnityAdvancedMechanicsEngine()
    result = engine.add_mechanics_to_project(base_project, config)
    
    if result.success:
        print(f"\n✅ RPG mechanics added!")
        print(f"   Systems: {len(result.systems_enabled)}")
        print(f"   Perfect for: NPCs, quests, dialogue, inventory")
    else:
        print(f"\n❌ Failed: {result.errors}")
    
    return result


def example_3_procedural_game():
    """
    Example 3: Add procedural/roguelike mechanics
    - Procedural terrain
    - Dungeon generator
    - Destructible objects
    - FSM AI
    - Save/inventory
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 3: Procedural/Roguelike Mechanics")
    print("="*60 + "\n")
    
    base_project = "C:/Projects/MyRoguelike"
    
    config = create_procedural_game_mechanics("MyRoguelike")
    
    engine = UnityAdvancedMechanicsEngine()
    result = engine.add_mechanics_to_project(base_project, config)
    
    if result.success:
        print(f"\n✅ Procedural mechanics added!")
        print(f"   Systems: {', '.join(result.systems_enabled)}")
        print(f"   Perfect for: Randomly generated worlds & dungeons")
    else:
        print(f"\n❌ Failed: {result.errors}")
    
    return result


def example_4_racing_game():
    """
    Example 4: Add racing game mechanics
    - Vehicle physics
    - Ragdoll (for crashes)
    - Save system
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 4: Racing Game Mechanics")
    print("="*60 + "\n")
    
    base_project = "C:/Projects/MyRacer"
    
    config = create_racing_game_mechanics("MyRacer")
    
    engine = UnityAdvancedMechanicsEngine()
    result = engine.add_mechanics_to_project(base_project, config)
    
    if result.success:
        print(f"\n✅ Racing mechanics added!")
        print(f"   Systems: {', '.join(result.systems_enabled)}")
    else:
        print(f"\n❌ Failed: {result.errors}")
    
    return result


def example_5_custom_mix():
    """
    Example 5: Custom mechanics mix
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 5: Custom Mechanics Mix")
    print("="*60 + "\n")
    
    base_project = "C:/Projects/MyCustomGame"
    
    # Custom configuration
    config = MechanicsConfig(
        project_name="MyCustomGame",
        
        # Physics
        enable_rope_physics=True,
        enable_destructible=True,
        enable_vehicle=True,
        
        # AI
        enable_behavior_tree=True,
        enable_flocking=True,
        
        # Animation/Procedural
        enable_ik=True,
        enable_dungeon_generator=True,
        
        # Persistence/UI
        enable_save_system=True,
        enable_quest=True
    )
    
    engine = UnityAdvancedMechanicsEngine()
    result = engine.add_mechanics_to_project(base_project, config)
    
    if result.success:
        print(f"\n✅ Custom mechanics added!")
        print(f"   Systems: {len(result.systems_enabled)}")
        print(f"\nEnabled systems:")
        for system in result.systems_enabled:
            print(f"   - {system}")
    else:
        print(f"\n❌ Failed: {result.errors}")
    
    return result


def example_6_all_mechanics():
    """
    Example 6: Enable ALL mechanics (kitchen sink)
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 6: All Mechanics Enabled")
    print("="*60 + "\n")
    
    base_project = "C:/Projects/MegaGame"
    
    config = MechanicsConfig(
        project_name="MegaGame",
        
        # Enable everything
        enable_rope_physics=True,
        enable_destructible=True,
        enable_ragdoll=True,
        enable_vehicle=True,
        enable_fsm=True,
        enable_behavior_tree=True,
        enable_pathfinding=True,
        enable_flocking=True,
        enable_ik=True,
        enable_foot_ik=True,
        enable_look_at=True,
        enable_procedural_terrain=True,
        enable_dungeon_generator=True,
        enable_save_system=True,
        enable_inventory=True,
        enable_dialogue=True,
        enable_quest=True
    )
    
    engine = UnityAdvancedMechanicsEngine()
    result = engine.add_mechanics_to_project(base_project, config)
    
    if result.success:
        print(f"\n✅ ALL mechanics added!")
        print(f"   Total systems: {len(result.systems_enabled)}")
        print(f"   Scripts generated: {len(result.scripts_generated)}")
    else:
        print(f"\n❌ Failed: {result.errors}")
    
    return result


def main():
    """Run examples"""
    
    print("\n" + "="*60)
    print("Unity Advanced Mechanics Library - Quick Start")
    print("Module #162")
    print("="*60)
    
    examples = [
        ("Action Game Mechanics", example_1_action_game),
        ("RPG Game Mechanics", example_2_rpg_game),
        ("Procedural/Roguelike Mechanics", example_3_procedural_game),
        ("Racing Game Mechanics", example_4_racing_game),
        ("Custom Mechanics Mix", example_5_custom_mix),
        ("All Mechanics (Kitchen Sink)", example_6_all_mechanics)
    ]
    
    print("\n\nAvailable Examples:\n")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")
    
    print("\n" + "="*60)
    print("\nTo run an example, uncomment the desired line below:\n")
    
    # Uncomment to run:
    # example_1_action_game()
    # example_2_rpg_game()
    # example_3_procedural_game()
    # example_4_racing_game()
    # example_5_custom_mix()
    # example_6_all_mechanics()
    
    # Show system categories by default
    print("\n📦 Available Systems by Category:\n")
    print("PHYSICS:")
    print("  - Rope Physics (Verlet integration)")
    print("  - Destructible Objects (Procedural fracture)")
    print("  - Ragdoll System (Animation blending)")
    print("  - Vehicle Physics (Arcade-style)")
    
    print("\nAI:")
    print("  - Finite State Machine (FSM)")
    print("  - Behavior Trees")
    print("  - A* Pathfinding")
    print("  - Flocking/Boids")
    
    print("\nANIMATION/PROCEDURAL:")
    print("  - IK System (Full-body)")
    print("  - Foot IK (Terrain adaptation)")
    print("  - Look-At System")
    print("  - Procedural Terrain (Perlin noise)")
    print("  - Dungeon Generator")
    
    print("\nPERSISTENCE/UI:")
    print("  - Save/Load System")
    print("  - Inventory System")
    print("  - Dialogue System")
    print("  - Quest System")


if __name__ == "__main__":
    main()
