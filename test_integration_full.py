"""
Full-stack integration test — CISS → CDES → MRSS → Orchestrator

Verifies the complete Veritaxis intelligence pipeline produces
a coherent, cross-system report with no attribute errors.
"""
import sys
sys.path.insert(0, '.')

from layer_2_intelligence.orchestrator import IntelligenceOrchestrator

print("=" * 70)
print("VERITAXIS FULL-STACK INTEGRATION TEST")
print("CISS (Layer 2) + CDES (Layer 2) + MRSS (Layer 3)")
print("=" * 70)

# ── Init ──────────────────────────────────────────────────────────────────
print("\n▸ Initializing IntelligenceOrchestrator (loads all 3 systems)...")
orch = IntelligenceOrchestrator()
print("  ✓ CISS loaded")
print("  ✓ CDES loaded")
print("  ✓ MRSS loaded")

# ── Daily Cycle ───────────────────────────────────────────────────────────
print("\n▸ Running daily intelligence cycle...")
daily = orch.run_daily_cycle()

print(daily.summary())

# Verify MRSS fields populated
assert daily.mrss_dominant_scenario, "MRSS dominant scenario missing"
assert daily.mrss_resilience_score > 0, "MRSS resilience score missing"
assert daily.mrss_crisis_horizon_months > 0, "MRSS crisis horizon missing"
assert daily.mrss_top_trigger, "MRSS top trigger missing"
print("  ✓ MRSS fields in daily report: all populated")

# ── Reality Simulation ────────────────────────────────────────────────────
print("\n▸ Running full reality simulation (MRSS)...")
reality = orch.run_reality_simulation()

print(f"\n  REALITY SIMULATION RESULTS:")
print(f"    Integrated Alert:   {reality['integrated_alert']}")
print(f"    World Phase:        {reality['world_state']['phase']}")
print(f"    CHI:                {reality['world_state']['chi']:.1f}")
print(f"    IAI:                {reality['world_state']['iai']:.1f}")
print(f"    Pressure Tier:      {reality['world_state']['pressure_tier']}")
print(f"\n    Dominant Future:    {reality['dominant_scenario']} ({reality['dominant_probability']:.0%})")
print(f"    All Scenarios ({len(reality['scenario_distribution'])}):")
for s in reality['scenario_distribution']:
    print(f"      {s['probability']:.0%}  {s['label']} → {s['outcome']} (health: {s['predicted_health']:.0f})")

print(f"\n    Trajectory:         {reality['trajectory_direction']}")
print(f"    Crisis Horizon:     month {reality['crisis_horizon_months']}")
print(f"    Health at 24mo:     {reality['health_24mo']:.1f}")

print(f"\n    Top Triggers:")
for t in reality['top_triggers']:
    ctrl = "✓ controllable" if t['controllable'] else "✗ external"
    print(f"      [{t['leverage']:.0f}] {t['label']} — {t['distance']:.0f}pts ({ctrl})")

print(f"\n    Divergence Lock-in: {reality['path_lock_in_status']}")
print(f"    Nearest Branch:     {reality['nearest_divergence']}")
print(f"\n    Resilience:         {reality['resilience_score']:.0f}/100")
print(f"    Inevitabilities:")
for i in reality['inevitabilities']:
    print(f"      → {i[:65]}")
print(f"    Blind Spots:")
for b in reality['blind_spots']:
    print(f"      ⚠ {b[:65]}")
print(f"    Leverage Ops:")
for l in reality['leverage_opportunities']:
    print(f"      ⚡ {l[:65]}")
print(f"\n    Key Insights:")
for ins in reality['key_insights']:
    print(f"      [{ins['type']}] {ins['title']} (importance: {ins['importance']})")
print(f"\n    Total Simulations:  {reality['total_simulations']:,}")
print(f"    Confidence:         {reality['confidence']}")

assert reality['integrated_alert'] in {"GREEN", "YELLOW", "ORANGE", "RED"}
assert len(reality['scenario_distribution']) == 4
assert reality['resilience_score'] > 0
print("\n  ✓ Reality simulation: all assertions pass")

# ── Monthly Forecast ──────────────────────────────────────────────────────
print("\n▸ Running monthly forecast (now includes MRSS)...")
monthly = orch.run_monthly_forecast()

print(f"\n  MONTHLY FORECAST:")
print(f"    Horizon:           {monthly['forecast_horizon']}")
print(f"    Phase:             {monthly['phase_analysis']['current']}")
print(f"    Transition Risk:   {monthly['phase_analysis']['transition_risk']:.1f}%")
print(f"    Historical Analog: {monthly['historical_context']['analog']}")
print(f"\n    MRSS Section:")
print(f"      Dominant:        {monthly['mrss']['dominant_scenario']}")
print(f"      Resilience:      {monthly['mrss']['resilience']:.0f}/100")
print(f"      Crisis Horizon:  month {monthly['mrss']['crisis_horizon_months']}")
print(f"      Trajectory:      {monthly['mrss']['trajectory']}")
print(f"      Path Lock-in:    {monthly['mrss']['path_lock_in']}")

assert "mrss" in monthly, "MRSS not in monthly forecast"
assert monthly['mrss']['dominant_scenario'], "MRSS dominant scenario missing"
assert len(monthly['mrss']['scenario_distribution']) == 4
print("\n  ✓ Monthly forecast with MRSS: all assertions pass")

# ── Dashboard Export ──────────────────────────────────────────────────────
print("\n▸ Generating dashboard export...")
dash = orch.export_for_dashboard()

print(f"\n  DASHBOARD EXPORT:")
print(f"    Alert Level:       {dash['alert_level']}")
print(f"    CHI:               {dash['metrics']['chi']:.1f}")
print(f"    IAI:               {dash['metrics']['iai']:.1f}")
print(f"    Phase:             {dash['phase']}")
print(f"    MRSS Dominant:     {dash['mrss']['dominant_scenario']}")
print(f"    MRSS Resilience:   {dash['mrss']['resilience_score']:.0f}/100")
print(f"    MRSS Crisis:       month {dash['mrss']['crisis_horizon_months']}")

assert "mrss" in dash, "MRSS not in dashboard export"
assert dash['mrss']['resilience_score'] > 0
print("\n  ✓ Dashboard export with MRSS: all assertions pass")

# ── Cross-System Coherence Checks ─────────────────────────────────────────
print("\n▸ Cross-system coherence validation...")

# Alert level should be consistent (MRSS resilience 30 → ORANGE floor)
assert daily.alert_level == dash['alert_level'] == reality['integrated_alert'], \
    f"Alert level mismatch: {daily.alert_level} / {dash['alert_level']} / {reality['integrated_alert']}"
print(f"  ✓ Alert level consistent across all outputs: {daily.alert_level}")

# CHI should flow from CISS → MRSS world state
mrss_chi = reality['world_state']['chi']
orch_chi = daily.civilizational_health_index
assert abs(mrss_chi - orch_chi) < 1.0, \
    f"CHI mismatch: orchestrator={orch_chi:.1f}, MRSS={mrss_chi:.1f}"
print(f"  ✓ CHI consistent CISS→MRSS: {orch_chi:.1f} ≈ {mrss_chi:.1f}")

# IAI should flow from CDES → MRSS
mrss_iai = reality['world_state']['iai']
orch_iai = daily.aggregate_instability
assert abs(mrss_iai - orch_iai) < 1.0, \
    f"IAI mismatch: orchestrator={orch_iai:.1f}, MRSS={mrss_iai:.1f}"
print(f"  ✓ IAI consistent CDES→MRSS: {orch_iai:.1f} ≈ {mrss_iai:.1f}")

# MRSS dominant scenario consistent across outputs
assert daily.mrss_dominant_scenario == reality['dominant_scenario'] == \
       monthly['mrss']['dominant_scenario'] == dash['mrss']['dominant_scenario'], \
    "Dominant scenario inconsistent across reports"
print(f"  ✓ Dominant scenario consistent: '{daily.mrss_dominant_scenario}'")

print("\n" + "=" * 70)
print("FULL-STACK INTEGRATION: ✓ PASS")
print("=" * 70)
print(f"""
Stack verified end-to-end:

  CISS (Layer 2) ────→ civilizational_health={daily.civilizational_health_index:.1f}
       ↓                risk_severity={daily.risk_severity_index:.1f}
  CDES (Layer 2) ────→ instability={daily.aggregate_instability:.1f}
       ↓                phase={daily.current_phase}
  MRSS (Layer 3) ────→ dominant={daily.mrss_dominant_scenario}
       ↓                resilience={daily.mrss_resilience_score:.0f}/100
  Orchestrator ──────→ alert={daily.alert_level}
                        crisis_horizon=month {daily.mrss_crisis_horizon_months}

"Run the world forward and see what happens."
""")
