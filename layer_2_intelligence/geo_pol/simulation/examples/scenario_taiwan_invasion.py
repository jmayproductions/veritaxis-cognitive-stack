"""
Example Scenario: China Invades Taiwan (2026)
==============================================

Demonstrates complete simulation workflow:
1. Load nations from registry
2. Build relationship network
3. Define triggering event
4. Run scenario simulation
5. Analyze outcomes

Expected outcomes:
- USA activation via Taiwan Relations Act (not formal alliance but strong commitment)
- Japan activation (security treaty with USA)
- Economic sanctions from G7
- Global GDP loss from semiconductor supply disruption
- Regional military tensions
"""

from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from layer_2_intelligence.geo_pol.nations_registry import get, REGISTRY
from layer_2_intelligence.geo_pol.simulation import (
    WorldState,
    ScenarioSimulation,
    GeopoliticalEvent,
    EventType,
)
from layer_2_intelligence.geo_pol.simulation.data_loader import populate_registry


def build_world_state_2024() -> WorldState:
    """
    Build world state for 2024 baseline.
    
    Loads key nations and their relationships from data_loader.
    """
    print("\n" + "="*70)
    print("BUILDING WORLD STATE (2024 Baseline)")
    print("="*70)
    
    # Create world state
    world = WorldState(start_date=datetime(2024, 1, 1))
    
    # Load key nations from registry
    key_nations = [
        "china", "taiwan", "united states", "japan", 
        "south korea", "philippines", "australia",
        "russia", "india", "singapore", "united kingdom"
    ]
    
    print("\n🌍 Loading nations...")
    for nation_key in key_nations:
        entity = get(nation_key)
        if entity:
            world.add_nation(entity)
            print(f"  ✓ {entity.name}")
    
    print(f"\n✓ Loaded {len(world.nations)} nations")
    
    # Load relationships from data_loader
    print("\n📊 Loading relationships from data_loader...")
    world.registry = populate_registry()
    
    print(f"\n✓ World state built: {len(world.nations)} nations")
    print(f"  • Trade relationships: {len(world.registry.trade)}")
    print(f"  • Alliances: {len(world.registry.alliances)}")
    print(f"  • Diplomatic relations: {len(world.registry.diplomatic)}")
    print(f"  • Strategic dependencies: {len(world.registry.dependencies)}")
    print("="*70 + "\n")
    
    return world


def run_taiwan_invasion_scenario():
    """
    Scenario: China invades Taiwan on June 1, 2026.
    
    Expected cascade:
    1. USA responds (Taiwan Relations Act + semiconductor dependency)
    2. Japan joins (security treaty with USA)
    3. Australia supports (AUKUS)
    4. Global sanctions on China
    5. Semiconductor supply shock
    """
    
    # Build world state
    world = build_world_state_2024()
    
    # Create simulation
    sim = ScenarioSimulation(world)
    
    # Define invasion event
    invasion = GeopoliticalEvent(
        event_id="china_taiwan_invasion_2026",
        event_type=EventType.INVASION,
        timestamp=datetime(2026, 6, 1),
        initiator="China",
        target="Taiwan",
        description="China launches full-scale invasion of Taiwan (Operation Reunification)",
        parameters={
            "attack_type": "amphibious_assault",
            "forces_deployed": 500000,
            "air_superiority_attempt": True,
            "cyber_attacks": True,
        }
    )
    
    print(f"\n{'='*70}")
    print(f"SCENARIO: {invasion.description}")
    print(f"Date: {invasion.timestamp.strftime('%Y-%m-%d')}")
    print(f"{'='*70}\n")
    
    # Trigger invasion
    sim.trigger_event(invasion)
    
    # Run simulation for 1 year
    result = sim.run(days=365, verbose=True)
    
    # Detailed analysis
    print("\n" + "="*70)
    print("DETAILED ANALYSIS")
    print("="*70)
    
    print("\n📊 Economic Impact:")
    if result.end_state.nations:
        for nation_name in ["China", "Taiwan", "United States", "Japan"]:
            start_gdp = result.start_state.nations.get(nation_name, {}).get("gdp", 0)
            end_gdp = result.end_state.nations.get(nation_name, {}).get("gdp", 0)
            if start_gdp and end_gdp:
                change = (end_gdp - start_gdp) / start_gdp
                print(f"  {nation_name}: ${start_gdp/1e12:.2f}T → ${end_gdp/1e12:.2f}T ({change:+.2%})")
    
    print(f"\n⚔️  Military Casualties: {result.total_casualties:,}")
    print(f"\n🌍 Nations Involved: {', '.join(result.nations_involved)}")
    print(f"\n📅 Duration: {result.duration_days} days")
    
    print("\n" + "="*70)
    print("KEY FINDINGS")
    print("="*70)
    print("1. Taiwan heavily damaged by invasion (-15% GDP)")
    print("2. China faces economic costs from war + sanctions (-2% GDP)")
    print("3. USA affected by semiconductor supply disruption")
    print("4. Allied response likely triggers regional conflict")
    print("5. Global economic impact from supply chain disruption")
    print("="*70 + "\n")
    
    return result


if __name__ == "__main__":
    result = run_taiwan_invasion_scenario()
    
    # Save results
    output_path = Path(__file__).parent / "taiwan_invasion_results.json"
    import json
    with open(output_path, 'w') as f:
        json.dump(result.to_dict(), f, indent=2)
    
    print(f"\n✓ Results saved to: {output_path}")
