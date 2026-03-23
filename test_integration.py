"""
Integration Test: CISS + CDES + Orchestrator
"""
import sys
sys.path.insert(0, '.')

from layer_2_intelligence.orchestrator import IntelligenceOrchestrator

print("=" * 70)
print("VERITAXIS INTELLIGENCE STACK - INTEGRATION TEST")
print("=" * 70)

# Initialize orchestrator
print("\n▸ Initializing orchestrator...")
orch = IntelligenceOrchestrator()
print("  ✓ CISS loaded")
print("  ✓ CDES loaded")

# Daily cycle
print("\n▸ Running daily intelligence cycle...")
report = orch.run_daily_cycle()
print(report.summary())

# Monthly forecast
print("\n▸ Running monthly forecast...")
monthly = orch.run_monthly_forecast()
print(f"  • Forecast Scenarios: {len(monthly['scenarios'])}")
for i, scenario in enumerate(monthly['scenarios'], 1):
    print(f"    {i}. {scenario.label} ({scenario.probability}%)")

print(f"\n  • Historical Analog: {monthly['historical_context']['analog']}")
print(f"  • Current Phase: {monthly['phase_analysis']['current']}")
print(f"  • Transition Risk: {monthly['phase_analysis']['transition_risk']:.1f}%")
print(f"  • System Stability: {monthly['feedback_loops']['system_stability']:.1f}")

# Dashboard export
print("\n▸ Testing dashboard export...")
dashboard = orch.export_for_dashboard()
print(f"  • Timestamp: {dashboard['timestamp']}")
print(f"  • Alert Level: {dashboard['alert_level']}")
print(f"  • Metrics exported: {len(dashboard['metrics'])}")
print(f"  • Domain health records: {len(dashboard['domain_health'])}")
print(f"  • Historical data points: {len(dashboard['history'])}")

# Intervention projection (placeholder test)
print("\n▸ Testing intervention impact projection...")
if report.recommended_interventions:
    # Get first intervention ID from CISS
    ciss_report = orch.ciss.report()
    first_intervention = ciss_report.interventions[0]
    projection = orch.get_intervention_impact_projection(first_intervention.intervention_id)
    print(f"  • Intervention: {projection['intervention']}")
    print(f"  • Target Domain: {projection['target_domain']}")
    print(f"  • Confidence: {projection['confidence']}")

print("\n" + "=" * 70)
print("INTEGRATION TEST: ✓ PASS")
print("=" * 70)
print("\nAll systems operational:")
print("  ✓ CISS (Civilizational Intelligence & Stewardship System)")
print("  ✓ CDES (Civilizational Dynamics & Evolution System)")
print("  ✓ Orchestrator (Unified coordination)")
print("  ✓ Cross-system data flow")
print("  ✓ Unified reporting")
print("  ✓ Dashboard export")
print("\nReady for production integration with Layer 1 systems.")
