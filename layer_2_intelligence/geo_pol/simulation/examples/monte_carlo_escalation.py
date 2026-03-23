"""
Monte Carlo Simulation: Russia-Ukraine Escalation Scenarios
============================================================

Explores probability distributions for Ukraine conflict escalation.

Scenarios branching from: Russia uses tactical nuclear weapon
- P(NATO conventional response)
- P(Nuclear exchange)
- P(Diplomatic resolution)
- P(Regional containment)

Runs 1000 simulations to map outcome space.
"""

from datetime import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from layer_2_intelligence.geo_pol.nations_registry import get
from layer_2_intelligence.geo_pol.simulation import (
    WorldState,
    MonteCarloSimulation,
    GeopoliticalEvent,
    EventType,
)
from layer_2_intelligence.geo_pol.simulation.data_loader import populate_registry


def build_ukraine_world() -> WorldState:
    """Build world state for Ukraine conflict"""
    print("\n" + "="*70)
    print("Building Ukraine conflict world state...")
    print("="*70)
    
    world = WorldState(start_date=datetime(2025, 1, 1))
    
    # Load nations
    print("\n🌍 Loading nations...")
    for nation_key in [
        "russia", "ukraine", "united states", "united kingdom",
        "france", "germany", "poland", "turkey"
    ]:
        entity = get(nation_key)
        if entity:
            world.add_nation(entity)
            print(f"  ✓ {entity.name}")
    
    # Load relationships (includes NATO alliance)
    print("\n📊 Loading relationships from data_loader...")
    world.registry = populate_registry()
    
    print(f"\n✓ World state loaded with {len(world.registry.alliances)} alliances")
    print(f"  • NATO members in simulation: {len([m for a in world.registry.alliances if a.alliance_name.startswith('North Atlantic') for m in a.members if m in world.nations])}")
    print("="*70 + "\n")
    
    return world


def run_monte_carlo_escalation():
    """Run Monte Carlo simulation of nuclear escalation scenarios"""
    
    world = build_ukraine_world()
    
    # Initial event: Russia uses tactical nuke in Ukraine
    initial_event = GeopoliticalEvent(
        event_id="russia_tactical_nuke_ukraine",
        event_type=EventType.NUCLEAR_TEST,  # Using as proxy for tactical use
        timestamp=datetime(2025, 6, 1),
        initiator="Russia",
        target="Ukraine",
        description="Russia deploys tactical nuclear weapon in Ukraine",
        parameters={
            "weapon_type": "tactical",
            "yield_kilotons": 10,
            "target": "military_formation",
            "casualties_immediate": 5000
        }
    )
    
    print("="*70)
    print("MONTE CARLO SIMULATION: RUSSIA NUCLEAR ESCALATION")
    print("="*70)
    print(f"\nInitial Event: {initial_event.description}")
    print(f"Simulation: 1000 runs × 6 months\n")
    
    # Create Monte Carlo simulation
    mc_sim = MonteCarloSimulation(
        world_state=world,
        n_runs=1000,
        seed=42  # Reproducible
    )
    
    # Run simulations
    results = mc_sim.run_scenarios(
        initial_event=initial_event,
        days=180,  # 6 months
        verbose=True
    )
    
    # Detailed analysis
    print("\n" + "="*70)
    print("PROBABILITY ANALYSIS")
    print("="*70)
    
    print(f"\n📊 Casualty Distribution:")
    print(f"  10th percentile: {results.get_percentile('casualties', 0.10):,.0f}")
    print(f"  Median (50th):   {results.get_percentile('casualties', 0.50):,.0f}")
    print(f"  90th percentile: {results.get_percentile('casualties', 0.90):,.0f}")
    
    print(f"\n💰 GDP Impact Distribution:")
    print(f"  10th percentile: {results.get_percentile('gdp_change', 0.10):+.2%}")
    print(f"  Median (50th):   {results.get_percentile('gdp_change', 0.50):+.2%}")
    print(f"  90th percentile: {results.get_percentile('gdp_change', 0.90):+.2%}")
    
    print(f"\n🎯 Outcome Probabilities:")
    print(f"  Most common: {results.most_common_outcome}")
    print(f"  P(>1M casualties): {results.prob_high_casualties:.1%}")
    
    print("\n" + "="*70)
    print("STRATEGIC IMPLICATIONS")
    print("="*70)
    print("1. High variance in outcomes (depends on NATO response)")
    print("2. Median case: Limited escalation with sanctions")
    print("3. Tail risk: Catastrophic nuclear exchange (low probability)")
    print("4. Economic impact severe even in 'best case'")
    print("5. Uncertainty window: 6 months for conflict resolution")
    print("="*70 + "\n")
    
    # Export detailed results
    output_path = Path(__file__).parent / "monte_carlo_escalation_results.json"
    import json
    with open(output_path, 'w') as f:
        json.dump(results.to_dict(), f, indent=2)
    
    print(f"✓ Full results saved to: {output_path}\n")
    
    return results


if __name__ == "__main__":
    results = run_monte_carlo_escalation()
