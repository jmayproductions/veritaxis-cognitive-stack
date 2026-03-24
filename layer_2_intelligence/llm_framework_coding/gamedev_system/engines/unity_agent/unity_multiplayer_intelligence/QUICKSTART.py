"""
Quick Start Example for Unity Multiplayer Intelligence (Module #160)

Demonstrates adding multiplayer to existing Unity projects.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from unity_multiplayer_intelligence.engine import (
    UnityMultiplayerEngine,
    MultiplayerConfig,
    NetworkFramework
)


def example_1_add_netcode_to_existing_project():
    """
    Example 1: Add Unity Netcode to existing project
    (Extends a project from Module #158)
    """
    
    print("=" * 60)
    print("EXAMPLE 1: Add Unity Netcode to Existing Project")
    print("=" * 60)
    
    engine = UnityMultiplayerEngine()
    
    config = MultiplayerConfig(
        framework=NetworkFramework.NETCODE,
        max_players=4,
        min_players=2,
        enable_lobby=True,
        enable_matchmaking=False,
        sync_rate=0.1,  # 10 updates per second
        enable_lag_compensation=True,
        enable_client_prediction=True
    )
    
    # Extend existing Unity project (from Module #158)
    result = engine.add_multiplayer_to_project(
        base_project_path=r"S:\Stack Template\Modules\unity_multiplayer_intelligence\examples\ExampleProject",
        project_name="TestGame",
        config=config,
        mechanics=["movement", "jump", "combat"],
        has_combat=True
    )
    
    print("\n" + "=" * 60)
    print("RESULTS:")
    print("=" * 60)
    print(f"✅ Project Path: {result['project_path']}")
    print(f"✅ Multiplayer Scripts: {result['multiplayer_path']}")
    print(f"✅ Framework: {result['framework']}")
    print(f"✅ Generated Scripts: {result['scripts_generated']}")
    print(f"✅ Max Players: {result['max_players']}")
    print(f"✅ Lobby System: {result['has_lobby']}")
    print(f"\n📁 Generated Files:")
    for script in result['script_files']:
        print(f"   - {script}")
    
    return result


def example_2_add_photon_multiplayer():
    """
    Example 2: Add Photon PUN2 to project
    (Cloud-based networking, easier for beginners)
    """
    
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Add Photon PUN2 (Cloud Networking)")
    print("=" * 60)
    
    engine = UnityMultiplayerEngine()
    
    config = MultiplayerConfig(
        framework=NetworkFramework.PHOTON,
        max_players=8,  # Photon Free tier supports more players
        min_players=2,
        enable_lobby=True,
        enable_matchmaking=True,  # Photon has built-in matchmaking
        sync_rate=0.05,  # 20 updates per second (Photon handles bandwidth well)
        enable_lag_compensation=True,
        enable_client_prediction=False  # Photon uses interpolation instead
    )
    
    result = engine.add_multiplayer_to_project(
        base_project_path=r"S:\Stack Template\Modules\unity_multiplayer_intelligence\examples\ExampleProject2",
        project_name="PhotonArena",
        config=config,
        mechanics=["movement", "dash", "combat"],
        has_combat=True
    )
    
    print("\n✅ Photon multiplayer added successfully!")
    print(f"   - Max Players: {result['max_players']}")
    print(f"   - Matchmaking: {result['has_matchmaking']}")
    print(f"   - Scripts: {result['scripts_generated']}")
    
    return result


def example_3_generate_multiplayer_project_from_scratch():
    """
    Example 3: Generate complete multiplayer project from scratch
    """
    
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Generate Complete Multiplayer Project")
    print("=" * 60)
    
    engine = UnityMultiplayerEngine()
    
    config = MultiplayerConfig(
        framework=NetworkFramework.NETCODE,
        max_players=4,
        min_players=2,
        enable_lobby=True,
        enable_matchmaking=False,
        sync_rate=0.1,
        enable_lag_compensation=True,
        enable_client_prediction=True
    )
    
    result = engine.generate_multiplayer_project(
        output_path=r"S:\Stack Template\Modules\unity_multiplayer_intelligence\examples",
        project_name="MultiplayerBrawler",
        config=config,
        game_concept="Top-down multiplayer brawler with 2D physics",
        mechanics=["movement", "dash", "punch", "kick", "block"]
    )
    
    print("\n✅ Complete multiplayer project generated!")
    print(f"   - Game: {result['game_concept']}")
    print(f"   - Project Path: {result['project_path']}")
    
    return result


def example_4_integration_with_module_158():
    """
    Example 4: Integration with Module #158 (Unity Implementation Intelligence)
    Shows workflow: Design → Implementation → Multiplayer
    """
    
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Integration with Module #158")
    print("=" * 60)
    print("\nWorkflow: Design (Module #156) → Implementation (Module #158) → Multiplayer (Module #160)")
    
    # Step 1: Generate base Unity project (Module #158)
    print("\n[Step 1] Generate base Unity project (Module #158)")
    print("   ↓ (would call unity_implementation_intelligence)")
    
    # Simulating Module #158 output
    base_project = {
        "project_path": r"S:\Stack Template\Modules\unity_multiplayer_intelligence\examples\PlatformerGame",
        "project_name": "PlatformerGame",
        "mechanics": ["movement", "jump", "double_jump", "wall_slide", "combat"]
    }
    
    print(f"   ✓ Base project created: {base_project['project_name']}")
    
    # Step 2: Add multiplayer (Module #160)
    print("\n[Step 2] Add multiplayer networking (Module #160)")
    
    engine = UnityMultiplayerEngine()
    
    config = MultiplayerConfig(
        framework=NetworkFramework.NETCODE,
        max_players=4,
        min_players=2,
        enable_lobby=True,
        enable_matchmaking=False,
        sync_rate=0.1,
        enable_lag_compensation=True,
        enable_client_prediction=True
    )
    
    result = engine.add_multiplayer_to_project(
        base_project_path=base_project["project_path"],
        project_name=base_project["project_name"],
        config=config,
        mechanics=base_project["mechanics"],
        has_combat=True
    )
    
    print("\n✅ Complete workflow executed!")
    print(f"   Single-player → Multiplayer conversion complete")
    print(f"   Generated {result['scripts_generated']} networking scripts")
    
    return result


def example_5_compare_frameworks():
    """
    Example 5: Compare all three networking frameworks
    """
    
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Framework Comparison")
    print("=" * 60)
    
    frameworks = [
        (NetworkFramework.NETCODE, "Unity's Official Solution"),
        (NetworkFramework.PHOTON, "Cloud-Based, Beginner-Friendly"),
        (NetworkFramework.MIRROR, "Open-Source, High-Performance")
    ]
    
    print("\n┌─────────────────┬──────────────────────────────────────────────────┐")
    print("│ Framework       │ Best For                                         │")
    print("├─────────────────┼──────────────────────────────────────────────────┤")
    
    for framework, description in frameworks:
        print(f"│ {framework.value.upper():15} │ {description:48} │")
    
    print("└─────────────────┴──────────────────────────────────────────────────┘")
    
    print("\nDetailed Comparison:")
    print("\n1. UNITY NETCODE FOR GAMEOBJECTS")
    print("   Pros:")
    print("   + Official Unity support")
    print("   + Well-integrated with Unity services")
    print("   + Good documentation")
    print("   Cons:")
    print("   - Requires hosting setup")
    print("   - Newer, smaller community")
    print("   - Self-hosting can be complex")
    
    print("\n2. PHOTON PUN2")
    print("   Pros:")
    print("   + Cloud hosting included (no server setup)")
    print("   + Largest multiplayer community")
    print("   + Free tier for development")
    print("   + Built-in matchmaking")
    print("   Cons:")
    print("   - Paid plans for production (CCU-based)")
    print("   - Less control over server logic")
    print("   - Vendor lock-in")
    
    print("\n3. MIRROR NETWORKING")
    print("   Pros:")
    print("   + Completely free and open-source")
    print("   + Very high performance")
    print("   + Large community")
    print("   + Full control over networking")
    print("   Cons:")
    print("   - Requires hosting setup")
    print("   - More complex for beginners")
    print("   - Community-driven (not official)")


def run_all_examples():
    """Run all examples"""
    
    print("╔" + "=" * 58 + "╗")
    print("║  UNITY MULTIPLAYER INTELLIGENCE - QUICK START EXAMPLES  ║")
    print("║                    (Module #160)                         ║")
    print("╚" + "=" * 58 + "╝")
    
    try:
        # Example 1: Add Netcode
        example_1_add_netcode_to_existing_project()
        
        # Example 2: Add Photon
        example_2_add_photon_multiplayer()
        
        # Example 3: Generate from scratch
        example_3_generate_multiplayer_project_from_scratch()
        
        # Example 4: Integration workflow
        example_4_integration_with_module_158()
        
        # Example 5: Framework comparison
        example_5_compare_frameworks()
        
        print("\n" + "=" * 60)
        print("✅ ALL EXAMPLES COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        
        print("\nNext Steps:")
        print("1. Open generated Unity projects")
        print("2. Install required packages (see README.md)")
        print("3. Setup scenes with NetworkManager")
        print("4. Build and test multiplayer!")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # Run specific example or all
    import sys
    
    if len(sys.argv) > 1:
        example_num = sys.argv[1]
        
        examples = {
            "1": example_1_add_netcode_to_existing_project,
            "2": example_2_add_photon_multiplayer,
            "3": example_3_generate_multiplayer_project_from_scratch,
            "4": example_4_integration_with_module_158,
            "5": example_5_compare_frameworks
        }
        
        if example_num in examples:
            examples[example_num]()
        else:
            print(f"Unknown example: {example_num}")
            print("Available examples: 1, 2, 3, 4, 5")
    else:
        # Run all examples
        run_all_examples()
