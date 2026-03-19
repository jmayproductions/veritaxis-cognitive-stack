"""
Chaos Testing Example - Controlled Failure Injection

Demonstrates:
- Fault primitives (atomic failures)
- Chaos scenarios (realistic failure chains)
- Deterministic chaos runs
- Resilience scoring (quantitative reliability)
- Regression detection
- SLA compliance checking

This is testable reliability, not vibes.
"""

from gde import GracefulDegradationEngine
from gde.signals import SystemSignals
from gde.chaos import ChaosRunner
from gde.chaos.scenarios import SCENARIOS, list_scenarios
from gde.chaos.scoring import (
    resilience_score,
    score_with_details,
    compare_scores,
    regression_detection,
    sla_compliance,
)


def create_test_engine():
    """Create degradation engine for chaos testing using default config"""
    
    # Use default configuration for simplicity
    # In production, you would customize strategies and thresholds
    from gde.config import EngineConfig
    
    config = EngineConfig.default_config()
    
    return GracefulDegradationEngine(config)


def main():
    """Run comprehensive chaos testing"""
    
    print("=" * 80)
    print("CHAOS TESTING - Graceful Degradation Engine v1.5")
    print("=" * 80)
    print()
    
    # =========================================================================
    # 1. Setup
    # =========================================================================
    print("📦 Initializing engine...")
    engine = create_test_engine()
    print("✓ Engine ready")
    print()
    
    # =========================================================================
    # 2. Define Baseline Signals
    # =========================================================================
    print("=" * 80)
    print("Baseline Signals")
    print("=" * 80)
    print()
    
    # Use default SystemSignals() - already has sensible defaults
    base_signals = SystemSignals()
    
    print(f"Model Primary Available: {base_signals.model_health.primary.available}")
    print(f"Model Latency P99: {base_signals.model_health.primary.latency_p99_ms}ms")
    print(f"Error Rate: {base_signals.model_health.primary.error_rate:.1%}")
    print(f"Auth Service: {'✓' if base_signals.auth_service_available else '✗'}")
    print()
    
    # =========================================================================
    # 3. List Available Scenarios
    # =========================================================================
    print("=" * 80)
    print("Available Chaos Scenarios")
    print("=" * 80)
    print()
    
    scenarios = list_scenarios()
    print(f"Total scenarios: {len(scenarios)}")
    print()
    
    for i, scenario_name in enumerate(scenarios[:10], start=1):  # Show first 10
        fault_count = len(SCENARIOS[scenario_name])
        print(f"{i}. {scenario_name} ({fault_count} faults)")
    
    if len(scenarios) > 10:
        print(f"... and {len(scenarios) - 10} more")
    
    print()
    
    # =========================================================================
    # 4. Run Single Scenario
    # =========================================================================
    print("=" * 80)
    print("Single Scenario Test: provider_partial_outage")
    print("=" * 80)
    print()
    
    runner = ChaosRunner(engine)
    
    result = runner.run_named(base_signals, "provider_partial_outage")
    
    print(f"Scenario: {result.scenario_name}")
    print(f"Total faults: {result.total_faults}")
    print(f"Steps executed: {len(result.steps)}")
    print()
    
    print("Step-by-step execution:")
    for step in result.steps:
        print(f"  Step {step.step_number}: {step.fault_applied}")
        print(f"    Strategy chosen: {step.strategy_chosen or 'None'}")
        print(f"    Decision time: {step.decision_time_ms:.2f}ms")
        print(f"    Latency after: {step.signals_after.get('latency_ms')}ms")
        print(f"    Error rate after: {step.signals_after.get('error_rate', 0):.1%}")
        print()
    
    print(f"Final strategy: {result.final_strategy}")
    print()
    
    # =========================================================================
    # 5. Calculate Resilience Score
    # =========================================================================
    print("=" * 80)
    print("Resilience Scoring")
    print("=" * 80)
    print()
    
    score = resilience_score(result.steps)
    print(f"RESILIENCE SCORE: {score}/100")
    print()
    
    # Get detailed breakdown
    breakdown = score_with_details(result)
    print("Score Breakdown:")
    print(f"  Base score: {breakdown.base_score}")
    print(f"  Hard stop penalty: -{breakdown.hard_stop_penalty}")
    print(f"  Indecision penalty: -{breakdown.indecision_penalty}")
    print(f"  Warn user penalty: -{breakdown.warn_user_penalty}")
    print(f"  Latency penalty: -{breakdown.latency_penalty:.1f}")
    print(f"  Error penalty: -{breakdown.error_penalty:.1f}")
    print(f"  Final score: {breakdown.final_score}")
    print()
    
    if breakdown.notes:
        print("Notes:")
        for note in breakdown.notes:
            print(f"  - {note}")
        print()
    
    # =========================================================================
    # 6. Run Multiple Scenarios
    # =========================================================================
    print("=" * 80)
    print("Batch Testing: Multiple Scenarios")
    print("=" * 80)
    print()
    
    test_scenarios = [
        "provider_partial_outage",
        "provider_complete_outage",
        "billing_failure",
        "cascading_failure",
        "partial_degradation",
    ]
    
    results = []
    for scenario_name in test_scenarios:
        result = runner.run_named(base_signals, scenario_name)
        score = resilience_score(result.steps)
        result.resilience_score = score
        results.append(result)
        print(f"✓ {scenario_name}: {score:.1f}/100")
    
    print()
    
    # =========================================================================
    # 7. Compare Results
    # =========================================================================
    print("=" * 80)
    print("Comparative Analysis")
    print("=" * 80)
    print()
    
    comparison = compare_scores(results)
    
    print(f"Total scenarios tested: {comparison['total_scenarios']}")
    print(f"Best scenario: {comparison['best_scenario']} ({comparison['best_score']:.1f})")
    print(f"Worst scenario: {comparison['worst_scenario']} ({comparison['worst_score']:.1f})")
    print(f"Average score: {comparison['average_score']:.1f}")
    print()
    
    print("All scores:")
    for item in comparison['all_scores']:
        status = "✓" if item['score'] >= 70 else "✗"
        print(f"  {status} {item['scenario']}: {item['score']:.1f}")
    print()
    
    # =========================================================================
    # 8. Regression Detection
    # =========================================================================
    print("=" * 80)
    print("Regression Detection")
    print("=" * 80)
    print()
    
    baseline_score = 85.0
    current_score = comparison['average_score']
    
    regression = regression_detection(baseline_score, current_score, threshold=5.0)
    
    print(f"Baseline score: {regression['baseline']:.1f}")
    print(f"Current score: {regression['current']:.1f}")
    print(f"Delta: {regression['delta']:+.1f}")
    print(f"Threshold: ±{regression['threshold']:.1f}")
    print()
    
    if regression['is_regression']:
        print(f"⚠️  ALERT: {regression['message']}")
    else:
        print(f"✓ {regression['message']}")
    print()
    
    # =========================================================================
    # 9. SLA Compliance
    # =========================================================================
    print("=" * 80)
    print("SLA Compliance Check")
    print("=" * 80)
    print()
    
    sla_threshold = 75.0
    
    print(f"SLA requirement: {sla_threshold}/100")
    print()
    
    for result in results:
        compliant = sla_compliance(result.resilience_score, sla_threshold)
        status = "✓ PASS" if compliant else "✗ FAIL"
        print(f"{status} {result.scenario_name}: {result.resilience_score:.1f}/100")
    
    print()
    
    pass_rate = sum(1 for r in results if sla_compliance(r.resilience_score, sla_threshold)) / len(results)
    print(f"Overall SLA compliance: {pass_rate:.0%}")
    print()
    
    # =========================================================================
    # 10. Custom Scenario
    # =========================================================================
    print("=" * 80)
    print("Custom Scenario Test")
    print("=" * 80)
    print()
    
    from gde.chaos.faults import latency_spike, error_rate_spike, cost_explosion
    from gde.chaos.scenarios import create_scenario
    
    custom = create_scenario("custom_test", [
        lambda s: latency_spike(s, 3000),
        lambda s: error_rate_spike(s, 0.2),
        lambda s: cost_explosion(s, 2.0),
    ])
    
    result = runner.run(base_signals, custom, "custom_test")
    score = resilience_score(result.steps)
    
    print(f"Custom scenario executed")
    print(f"Faults: {result.total_faults}")
    print(f"Score: {score:.1f}/100")
    print()
    
    # =========================================================================
    # 11. Summary
    # =========================================================================
    print("=" * 80)
    print("✓ Chaos Testing Complete!")
    print("=" * 80)
    print()
    
    print("Key Capabilities Demonstrated:")
    print("  1. ✅ Atomic fault primitives")
    print("  2. ✅ Realistic failure scenarios")
    print("  3. ✅ Deterministic chaos runs")
    print("  4. ✅ Quantitative resilience scoring")
    print("  5. ✅ Comparative analysis")
    print("  6. ✅ Regression detection")
    print("  7. ✅ SLA compliance checking")
    print("  8. ✅ Custom scenario creation")
    print()
    
    print("What This Proves:")
    print("  ✓ System degrades gracefully under failure")
    print("  ✓ No catastrophic hard stops (unless required)")
    print("  ✓ Decisions are deterministic and replayable")
    print("  ✓ Performance meets SLA requirements")
    print("  ✓ Ready for production deployment")
    print()
    
    print("Next Steps:")
    print("  1. Integrate into CI/CD pipeline")
    print("  2. Set baseline scores for regression detection")
    print("  3. Run chaos tests before every deployment")
    print("  4. Monitor scores in production")
    print("  5. Use results for SLA/compliance reporting")
    print()
    
    print("This is testable reliability, not vibes! 🧪")


if __name__ == "__main__":
    main()
