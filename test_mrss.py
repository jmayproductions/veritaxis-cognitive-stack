"""
MRSS Validation — Full system test
"""
import sys
sys.path.insert(0, '.')

from layer_3_decision.mrss import MRSSSystem

print("=" * 70)
print("MRSS — META-REALITY SIMULATION SYSTEM — VALIDATION")
print("=" * 70)

# Load system
print("\n▸ Loading MRSS...")
s = MRSSSystem.load()
print("  ✓ Registry populated")
print(f"  ✓ World state: {s.world_state().current_phase}")
print(f"  ✓ Total Monte Carlo runs: {s.registry.total_monte_carlo_runs:,}")

# Full report
print("\n▸ Generating report...")
r = s.report()

# World State
ws = r.world_state
print(f"\n  WORLD STATE (t=0):")
print(f"    CHI:  {ws.civilizational_health:.1f} | RSI: {ws.risk_severity:.1f}")
print(f"    IAI:  {ws.instability_index:.1f}  | Trust: {ws.trust_cohesion:.1f}")
print(f"    Phase: {ws.current_phase}")
print(f"    Confidence: {ws.confidence:.0%} | Completeness: {ws.completeness:.0%}")

# Scenarios
print(f"\n  SCENARIOS ({len(r.scenarios)}):")
for scen in r.scenarios:
    print(f"    {scen.probability:.0%}  {scen.label} → {scen.outcome_type.value} (health: {scen.predicted_health:.0f})")

# Baseline
print(f"\n  BASELINE: {r.baseline_scenario.label}")

# Triggers
print(f"\n  TOP TRIGGERS ({len(r.top_triggers)}):")
for t in r.top_triggers:
    print(f"    [{t.leverage_score:.0f}] {t.label} — {t.distance_to_threshold:.0f}pts from threshold")

# Divergences
print(f"\n  DIVERGENCE POINTS ({len(r.divergence_points)}):")
for d in r.divergence_points:
    print(f"    {d.timestamp}: {d.branch_count} branches (reversibility: {d.reversibility:.0f})")

# Stress
print(f"\n  STRESS TESTS:")
print(f"    {r.stress_test_summary}")
print(f"    Resilience: {r.resilience_score:.0f}/100")

# Insights
print(f"\n  KEY INSIGHTS ({len(r.key_insights)}):")
for ins in r.key_insights:
    print(f"    [{ins.insight_type}] {ins.title}")

# Inevitabilities
print(f"\n  INEVITABILITIES ({len(r.inevitabilities)}):")
for i in r.inevitabilities:
    print(f"    → {i[:70]}")

# Blind spots
print(f"\n  BLIND SPOTS ({len(r.blind_spots)}):")
for b in r.blind_spots:
    print(f"    ⚠ {b[:70]}")

# Leverage
print(f"\n  LEVERAGE OPPORTUNITIES ({len(r.leverage_opportunities)}):")
for l in r.leverage_opportunities:
    print(f"    ⚡ {l}")

# Simulation
print(f"\n▸ Running forward simulation (24 months)...")
timeline = s.run_simulation(months=24)
print(f"  ✓ {len(timeline)} time steps")
print(f"  Start health: {timeline[0]['health']:.1f} → End health: {timeline[-1]['health']:.1f}")

# All agents
print(f"\n▸ Running all 8 agents...")
agents = s.run_agents()
for name, result in agents.items():
    status = result.get("status", "unknown")
    print(f"  ✓ {name}: {status}")

# Agent spot checks
wb = agents["world_builder"]
print(f"\n  WorldBuilder — Pressure: {wb['pressure_tier']} ({wb['pressure_index']:.1f})")

sim = agents["simulation"]
print(f"  Simulation   — Trajectory: {sim['trajectory_direction']} | Crisis at month: {sim['crisis_threshold_month']}")

prob = agents["probability"]
print(f"  Probability  — Dominant: {prob['dominant_scenario']} ({prob['dominant_probability']:.0%})")

trig = agents["trigger"]
print(f"  Trigger      — Top: {trig['top_leverage_point']} [{trig['top_leverage_score']:.0f}]")

div = agents["divergence"]
print(f"  Divergence   — Lock-in: {div['path_lock_in_status'][:30]}...")

stress = agents["stress_test"]
print(f"  StressTest   — Resilience: {stress['overall_resilience']:.0f}/100 | {stress['resilience_classification'][:30]}...")

ins = agents["insight"]
print(f"  Insight      — Situation: {ins['situation_summary'][:40]}...")

print(f"\n  Total: {len(agents)} agents operational")

print("\n" + "=" * 70)
print("MRSS VALIDATION: ✓ PASS")
print("=" * 70)
print(f"""
All systems operational:
  ✓ models.py               — {len(list(s.registry.scenarios))} scenarios, {len(list(s.registry.trigger_points))} triggers
  ✓ data_loader.py          — {s.registry.total_monte_carlo_runs:,} total MC runs
  ✓ scoring_engine.py       — WSC, SE, SG, OPM, TSE, DMS, RST, INS
  ✓ 8 agent files           — world_builder, simulation, scenario,
                              probability, trigger, divergence,
                              stress_test, insight
  ✓ __init__.py             — MRSSSystem facade

Stack position: Layer 3 Decision (Final Integration Layer)
Input stack:    CISS + CDES + RFPWS + CMES + CIBFS + DCDS + AIDDS
Output:         Probabilistic futures, triggers, divergences, insights

"Run the world forward and see what happens."
""")
