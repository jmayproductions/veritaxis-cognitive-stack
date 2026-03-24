"""
Unity RTS Intelligence - Quick Start Examples
Module #163

Complete examples for creating RTS games with different configurations.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from engine import (
    UnityRTSEngine, RTSConfig,
    create_basic_rts, create_full_rts,
    create_combat_rts, create_economy_rts
)


def example_1_basic_rts():
    """
    Example 1: Basic RTS game
    
    Features:
    - Unit selection & formations
    - Minimap (no fog of war)
    - Resources & gathering
    - Building construction
    - Unit commands
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 1: Basic RTS Game")
    print("="*60 + "\n")
    
    base_project = "C:/Projects/MyRTS"
    
    config = create_basic_rts("MyRTS")
    
    engine = UnityRTSEngine()
    result = engine.add_rts_to_project(base_project, config)
    
    if result.success:
        print(f"\n✅ Basic RTS systems added!")
        print(f"   Systems: {len(result.systems_enabled)}")
        print(f"   Scripts: {len(result.scripts_generated)}")
        print(f"\nEnabled systems:")
        for system in result.systems_enabled:
            print(f"   - {system}")
    else:
        print(f"\n❌ Failed: {result.errors}")
    
    return result


def example_2_full_rts():
    """
    Example 2: Full-featured RTS
    
    All systems enabled:
    - Unit selection & formations
    - Fog of war & minimap
    - Complete economy
    - All commands
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 2: Full-Featured RTS (All Systems)")
    print("="*60 + "\n")
    
    base_project = "C:/Projects/FullRTS"
    
    config = create_full_rts("FullRTS")
    
    engine = UnityRTSEngine()
    result = engine.add_rts_to_project(base_project, config)
    
    if result.success:
        print(f"\n✅ Full RTS created!")
        print(f"   Total systems: {len(result.systems_enabled)}")
        print(f"   Perfect for: StarCraft-style RTS")
    else:
        print(f"\n❌ Failed: {result.errors}")
    
    return result


def example_3_combat_rts():
    """
    Example 3: Combat-focused RTS
    
    Features:
    - Unit selection & formations
    - Fog of war & minimap
    - Combat commands
    - No economy/buildings
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 3: Combat-Focused RTS")
    print("="*60 + "\n")
    
    base_project = "C:/Projects/CombatRTS"
    
    config = create_combat_rts("CombatRTS")
    
    engine = UnityRTSEngine()
    result = engine.add_rts_to_project(base_project, config)
    
    if result.success:
        print(f"\n✅ Combat RTS created!")
        print(f"   Perfect for: Arena battles, tactical combat")
    else:
        print(f"\n❌ Failed: {result.errors}")
    
    return result


def example_4_economy_rts():
    """
    Example 4: Economy-focused RTS
    
    Features:
    - Unit selection
    - Minimap
    - Resource management
    - Building construction
    - No fog of war
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 4: Economy-Focused RTS")
    print("="*60 + "\n")
    
    base_project = "C:/Projects/EconomyRTS"
    
    config = create_economy_rts("EconomyRTS")
    
    engine = UnityRTSEngine()
    result = engine.add_rts_to_project(base_project, config)
    
    if result.success:
        print(f"\n✅ Economy RTS created!")
        print(f"   Perfect for: City builders, colony sims")
    else:
        print(f"\n❌ Failed: {result.errors}")
    
    return result


def example_5_custom_rts():
    """
    Example 5: Custom RTS configuration
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 5: Custom RTS Configuration")
    print("="*60 + "\n")
    
    base_project = "C:/Projects/CustomRTS"
    
    # Custom configuration
    config = RTSConfig(
        project_name="CustomRTS",
        
        # Enable only specific systems
        enable_unit_selection=True,
        enable_formations=True,
        enable_fog_of_war=True,
        enable_minimap=False,  # No minimap
        enable_resources=True,
        enable_resource_gathering=False,  # No gathering
        enable_buildings=True,
        enable_unit_commands=True,
        enable_group_commands=True,
        
        # Custom starting resources
        starting_resources={
            "gold": 1000,
            "wood": 500,
            "food": 200,
            "stone": 300
        }
    )
    
    engine = UnityRTSEngine()
    result = engine.add_rts_to_project(base_project, config)
    
    if result.success:
        print(f"\n✅ Custom RTS created!")
        print(f"   Systems enabled: {len(result.systems_enabled)}")
    else:
        print(f"\n❌ Failed: {result.errors}")
    
    return result


def example_6_starcraft_style():
    """
    Example 6: StarCraft-style RTS
    
    All features for a classic RTS experience
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 6: StarCraft-Style RTS")
    print("="*60 + "\n")
    
    base_project = "C:/Projects/StarCraftRTS"
    
    config = RTSConfig(
        project_name="StarCraftRTS",
        enable_unit_selection=True,
        enable_formations=True,
        enable_fog_of_war=True,  # Important for RTS
        enable_minimap=True,
        enable_resources=True,
        enable_resource_gathering=True,
        enable_buildings=True,
        enable_unit_commands=True,
        enable_group_commands=True,
        starting_resources={
            "gold": 50,  # Minerals
            "wood": 0,   # Not used
            "food": 0,   # Supply (handled separately)
            "stone": 0   # Not used
        }
    )
    
    engine = UnityRTSEngine()
    result = engine.add_rts_to_project(base_project, config)
    
    if result.success:
        print(f"\n✅ StarCraft-style RTS created!")
        print(f"   All classic RTS features included")
        print(f"   Scripts: {len(result.scripts_generated)}")
    else:
        print(f"\n❌ Failed: {result.errors}")
    
    return result


def main():
    """Run examples"""
    
    print("\n" + "="*60)
    print("Unity RTS Intelligence - Quick Start")
    print("Module #163")
    print("="*60)
    
    examples = [
        ("Basic RTS Game", example_1_basic_rts),
        ("Full-Featured RTS (All Systems)", example_2_full_rts),
        ("Combat-Focused RTS", example_3_combat_rts),
        ("Economy-Focused RTS", example_4_economy_rts),
        ("Custom RTS Configuration", example_5_custom_rts),
        ("StarCraft-Style RTS", example_6_starcraft_style)
    ]
    
    print("\n\nAvailable Examples:\n")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")
    
    print("\n" + "="*60)
    print("\nTo run an example, uncomment the desired line below:\n")
    
    # Uncomment to run:
    # example_1_basic_rts()
    # example_2_full_rts()
    # example_3_combat_rts()
    # example_4_economy_rts()
    # example_5_custom_rts()
    # example_6_starcraft_style()
    
    # Show system categories by default
    engine = UnityRTSEngine()
    
    print("\n📦 Available RTS Systems:\n")
    for i, system in enumerate(engine.list_available_systems(), 1):
        print(f"  {i}. {system}")
    
    print("\n" + "="*60)
    print("\n🎮 RTS Features:")
    print("  • Unit Selection (single, multi, drag-box)")
    print("  • Selection Groups (1-9 hotkeys)")
    print("  • Unit Formations (line, box, circle, wedge)")
    print("  • Fog of War (grid-based visibility)")
    print("  • Minimap (camera, unit icons)")
    print("  • Resources (gold, wood, food, stone)")
    print("  • Resource Gathering (worker units)")
    print("  • Buildings (construction, placement, queues)")
    print("  • Unit Commands (move, attack, patrol, follow)")
    print("  • Group Commands (formation movement)")
    print("  • Combat System (health, damage, targeting)")
    print("\n" + "="*60)


if __name__ == "__main__":
    main()
