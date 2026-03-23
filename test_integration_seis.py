"""
Full-stack integration test — CISS → CDES → MRSS → SEIS → Orchestrator

Validates the complete 4-layer Veritaxis intelligence + evolution pipeline.
"""
import sys
sys.path.insert(0, '.')

from layer_2_intelligence.orchestrator import IntelligenceOrchestrator

print("=" * 70)
print("VERITAXIS FULL-STACK INTEGRATION TEST v2")
print("CISS (L2) + CDES (L2) + MRSS (L3) + SEIS (L4)")
print("=" * 70)

# ── Init ──────────────────────────────────────────────────────────────────
print("\n▸ Initializing IntelligenceOrchestrator (4 systems)...")
orch = IntelligenceOrchestrator()
print("  ✓ CISS  — Layer 2 Intelligence")
print("  ✓ CDES  — Layer 2 Trajectory")
print("  ✓ MRSS  — Layer 3 Simulation")
print("  ✓ SEIS  — Layer 4 Evolution")

# ── Daily Cycle ───────────────────────────────────────────────────────────
print("\n▸ Running daily intelligence cycle...")
daily = orch.run_daily_cycle()
print(daily.summary())

# Verify all layer fields populated
assert daily.mrss_dominant_scenario, "MRSS dominant scenario missing"
assert daily.seis_current_ses > 0, "SEIS SES missing"
assert daily.seis_performance_tier, "SEIS performance tier missing"
assert daily.seis_cycles_completed > 0, "SEIS cycles missing"
print("  ✓ All 4-layer fields in daily report populated")

# ── Evolution Cycle ───────────────────────────────────────────────────────
print("\n▸ Running evolution cycle (SEIS Layer 4)...")
evolution = orch.run_evolution_cycle()

print(f"\n  EVOLUTION CYCLE RESULTS:")
print(f"    System Health:     {evolution['system_health']}")
print(f"    Performance Tier:  {evolution['performance_tier']}")
print(f"    Overall Score:     {evolution['overall_score']:.3f}")

print(f"\n    Component Scores:")
for comp, score in evolution['component_scores'].items():
    bar = "█" * int(score * 20)
    print(f"      {comp:<25} {score:.3f}  {bar}")

print(f"\n    Feedback Loop:")
print(f"      Confirmed:   {evolution['confirmed_signals']}")
print(f"      Pending:     {evolution['pending_signals']}")
print(f"      Refuted:     {evolution['refuted_signals']}")
print(f"      Rate:        {evolution['confirmation_rate']:.0%}")
print(f"      Pressure:    {evolution['feedback_pressure']:.1f}/100")

print(f"\n    Learning Engine:")
print(f"      Applied:     {evolution['adjustments_applied']} adjustments")
print(f"      Pending:     {evolution['adjustments_pending']} adjustments")
print(f"      Expected:    +{evolution['expected_total_improvement']:.1f}% gain")

print(f"\n    Mutations (MMTS):")
print(f"      Tested:      {evolution['mutations_tested']}")
print(f"      Passed:      {evolution['mutations_passed']}")
print(f"      Failed:      {evolution['mutations_failed']}")
print(f"      Hit Rate:    {evolution['mutation_hit_rate']:.0%}")

print(f"\n    Validation (VSL):")
print(f"      Safety Score:  {evolution['safety_score']:.0f}/100")
print(f"      Drift:         {evolution['drift_detected']}")

print(f"\n    Deployments (UDE):")
print(f"      Upgrades Deployed: {evolution['upgrades_deployed']}")
print(f"      Cumulative Gain:   +{evolution['cumulative_gain']:.1f}%")
print(f"      Current Version:   {evolution['current_version']}")

print(f"\n    System Evolution Score (SES):")
print(f"      Current SES:    {evolution['current_ses']:.1f}")
print(f"      Total Delta:    +{evolution['ses_delta']:.1f}")
print(f"      Velocity:       +{evolution['adaptation_velocity']:.2f}/cycle")
print(f"      Projected 30d:  {evolution['projected_ses_30d']:.1f}")
print(f"      Trend:          {evolution['evolution_trend']}")
print(f"      Breakthrough Risk: {evolution['breakthrough_risk']}")

print(f"\n    Recommendations:")
for r in evolution['top_recommendations']:
    print(f"      → {r[:65]}")
print(f"\n    Next Focus: {evolution['next_evolution_focus']}")

# Assertions
assert evolution['safety_score'] > 0
assert evolution['current_ses'] > 58.4, "SES should be above baseline"
assert evolution['cumulative_gain'] > 0
assert not evolution['breakthrough_risk'], "No breakthrough risk expected"
print("\n  ✓ Evolution cycle: all assertions pass")

# ── Dashboard Export ──────────────────────────────────────────────────────
print("\n▸ Generating dashboard export...")
dash = orch.export_for_dashboard()

print(f"\n  DASHBOARD:")
print(f"    Alert:    {dash['alert_level']}")
print(f"    CHI:      {dash['metrics']['chi']:.1f}")
print(f"    IAI:      {dash['metrics']['iai']:.1f}")
print(f"    MRSS:     {dash['mrss']['dominant_scenario']} (resilience: {dash['mrss']['resilience_score']:.0f}/100)")
print(f"    SEIS:     SES {dash['seis']['current_ses']:.1f} | {dash['seis']['performance_tier']} | v{dash['seis']['current_version'] if 'current_version' in dash['seis'] else dash['seis']['cycles_completed']} cycles")

assert "seis" in dash
assert dash["seis"]["current_ses"] > 0
print("  ✓ Dashboard with SEIS: assertions pass")

# ── Cross-Layer Coherence ─────────────────────────────────────────────────
print("\n▸ Cross-layer coherence validation...")

# Alert consistent
assert daily.alert_level == dash["alert_level"], \
    f"Alert mismatch: {daily.alert_level} vs {dash['alert_level']}"
print(f"  ✓ Alert level consistent: {daily.alert_level}")

# SES consistent
ses_daily = daily.seis_current_ses
ses_evo = evolution["current_ses"]
ses_dash = dash["seis"]["current_ses"]
assert ses_daily == ses_evo == ses_dash, \
    f"SES mismatch: {ses_daily} / {ses_evo} / {ses_dash}"
print(f"  ✓ SES consistent across all outputs: {ses_daily}")

# MRSS dominant consistent
assert daily.mrss_dominant_scenario == dash["mrss"]["dominant_scenario"]
print(f"  ✓ MRSS dominant consistent: '{daily.mrss_dominant_scenario}'")

# CHI flows through all layers
assert abs(dash["metrics"]["chi"] - daily.civilizational_health_index) < 0.1
print(f"  ✓ CHI flows correctly: {daily.civilizational_health_index:.1f}")

print("\n" + "=" * 70)
print("FULL-STACK 4-LAYER INTEGRATION: ✓ PASS")
print("=" * 70)
print(f"""
Complete Veritaxis Intelligence Architecture:

  CISS (Layer 2) ────→ CHI={daily.civilizational_health_index:.1f}  RSI={daily.risk_severity_index:.1f}
       ↓                Phase: {daily.current_phase}
  CDES (Layer 2) ────→ IAI={daily.aggregate_instability:.1f}  Stability={daily.system_stability:.1f}
       ↓                Historical: {daily.historical_analog}
  MRSS (Layer 3) ────→ {daily.mrss_dominant_scenario} (resilience: {daily.mrss_resilience_score:.0f}/100)
       ↓                Crisis horizon: month {daily.mrss_crisis_horizon_months}
  SEIS (Layer 4) ────→ SES {daily.seis_current_ses:.1f} | {daily.seis_performance_tier.upper()}
       ↓                Velocity: +{daily.seis_adaptation_velocity:.2f}/cycle | {daily.seis_cycles_completed} cycles done
  Orchestrator   ────→ Alert: {daily.alert_level}

"We built a system that builds a better version of itself."
""")
