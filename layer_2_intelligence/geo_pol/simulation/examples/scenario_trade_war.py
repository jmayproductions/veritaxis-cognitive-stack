"""
Example Scenario: US-China Trade War Escalation
================================================

Simulates gradual trade war escalation:
1. USA imposes 25% tariffs on Chinese goods
2. China retaliates with rare earth export restrictions
3. USA restricts semiconductor exports to China
4. China reduces Treasury holdings
5. Further tit-for-tat measures

Demonstrates:
- Sequential event triggering
- Economic cascade effects
- Trade relationship disruption
- Alternative supplier benefits (Vietnam, Mexico)
"""

from datetime import datetime, timedelta
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from layer_2_intelligence.geo_pol.nations_registry import get
from layer_2_intelligence.geo_pol.simulation import (
    WorldState,
    ScenarioSimulation,
    GeopoliticalEvent,
    EventType,
)
from layer_2_intelligence.geo_pol.simulation.data_loader import populate_registry


def build_trade_world() -> WorldState:
    """Build world state focused on US-China trade"""
    print("\n" + "="*70)
    print("Building trade-focused world state...")
    print("="*70)
    
    world = WorldState(start_date=datetime(2025, 1, 1))
    
    # Load key nations
    print("\n🌍 Loading nations...")
    for nation_key in ["united states", "china", "vietnam", "mexico", "taiwan", "japan", "germany"]:
        entity = get(nation_key)
        if entity:
            world.add_nation(entity)
            print(f"  ✓ {entity.name}")
    
    # Load relationships from data loader
    print("\n📊 Loading relationships from data_loader...")
    world.registry = populate_registry()
    
    print(f"\n✓ Trade network loaded: {len(world.registry.trade)} relationships")
    print("="*70 + "\n")
    return world


def run_trade_war_scenario():
    """Run escalating trade war scenario"""
    
    world = build_trade_world()
    sim = ScenarioSimulation(world)
    
    print("="*70)
    print("SCENARIO: US-CHINA TRADE WAR ESCALATION (2025-2026)")
    print("="*70)
    
    # Event 1: USA imposes tariffs (March 2025)
    event1 = GeopoliticalEvent(
        event_id="usa_tariffs_china_2025",
        event_type=EventType.TARIFFS,
        timestamp=datetime(2025, 3, 1),
        initiator="United States",
        target="China",
        description="USA imposes 25% tariffs on $200B of Chinese imports",
        parameters={"tariff_rate": 0.25, "affected_volume": 200_000_000_000}
    )
    sim.trigger_event(event1)
    
    # Event 2: China retaliates with rare earth restrictions (April 2025)
    event2 = GeopoliticalEvent(
        event_id="china_rare_earth_2025",
        event_type=EventType.RESOURCE_CUTOFF,
        timestamp=datetime(2025, 4, 15),
        initiator="China",
        target="United States",
        description="China restricts rare earth exports to USA",
        parameters={"resource": "rare_earths", "reduction_percentage": 0.40}
    )
    sim.trigger_event(event2)
    
    # Event 3: USA restricts semiconductor exports (June 2025)
    event3 = GeopoliticalEvent(
        event_id="usa_chip_ban_2025",
        event_type=EventType.TRADE_EMBARGO,
        timestamp=datetime(2025, 6, 1),
        initiator="United States",
        target="China",
        description="USA bans advanced semiconductor exports to China",
        parameters={"technology": "semiconductors", "node_restriction": "7nm_and_below"}
    )
    sim.trigger_event(event3)
    
    # Event 4: China reduces Treasury holdings (August 2025)
    event4 = GeopoliticalEvent(
        event_id="china_treasury_dump_2025",
        event_type=EventType.SEIZE_ASSETS,
        timestamp=datetime(2025, 8, 1),
        initiator="China",
        target="United States",
        description="China sells $100B in US Treasury bonds",
        parameters={"asset_type": "treasuries", "volume": 100_000_000_000}
    )
    sim.trigger_event(event4)
    
    # Run simulation
    result = sim.run(days=540, verbose=True)  # 18 months
    
    # Analysis
    print("\n" + "="*70)
    print("TRADE WAR IMPACT ANALYSIS")
    print("="*70)
    
    print("\n💰 Economic Impacts:")
    if result.end_state.nations:
        for nation_name in ["United States", "China", "Vietnam", "Mexico"]:
            start_gdp = result.start_state.nations.get(nation_name, {}).get("gdp", 0)
            end_gdp = result.end_state.nations.get(nation_name, {}).get("gdp", 0)
            if start_gdp and end_gdp:
                change = (end_gdp - start_gdp) / start_gdp
                print(f"  {nation_name}: {change:+.2%}")
    
    print(f"\n📊 Total Events: {result.total_events}")
    print(f"🌐 Global GDP Change: {result.global_gdp_change:+.2%}")
    
    print("\n🎯 Key Outcomes:")
    print("  • Both USA and China experience GDP losses")
    print("  • Alternative suppliers (Vietnam, Mexico) gain market share")
    print("  • Global supply chains disrupted")
    print("  • No military escalation (economic warfare only)")
    
    print("="*70 + "\n")
    
    return result


if __name__ == "__main__":
    result = run_trade_war_scenario()
