"""
StressTestAgent — Breaks the system to test its limits.

Runs adversarial, worst-case, and black swan scenarios against the
system model to identify breaking points, cascades, and resilience.
"""

from ..models import MRSSRegistry
from ..scoring_engine import MRSSEngine


def run(registry: MRSSRegistry) -> dict:
    """
    Aggregate stress test results and compute overall system resilience.

    Returns:
        dict with resilience scores, vulnerabilities, and failure mode analysis.
    """
    engine = MRSSEngine(registry)

    resilience = engine.compute_system_resilience()
    vulnerabilities = engine.identify_systemic_vulnerabilities()

    tests = list(registry.stress_test_results.values())

    if not tests:
        return {"agent": "StressTestAgent", "status": "no_stress_tests"}

    # Classify overall resilience
    overall = resilience.get("overall_resilience", 50.0)
    if overall < 25:
        resilience_class = "FRAGILE — system cannot absorb moderate shocks"
    elif overall < 45:
        resilience_class = "WEAK — limited ability to absorb shocks"
    elif overall < 65:
        resilience_class = "MODERATE — can absorb partial shocks"
    else:
        resilience_class = "ROBUST — significant shock absorption capacity"

    # Build per-test summary
    test_summaries = []
    for test in sorted(tests, key=lambda t: t.resilience_score):
        test_summaries.append({
            "test_id":       test.test_id,
            "type":          test.test_type,
            "magnitude":     test.stress_magnitude,
            "resilience":    test.resilience_score,
            "has_breaking_point": test.breaking_point is not None,
            "breaking_point": test.breaking_point,
            "recovery_months": test.recovery_time_months,
            "failure_modes": len(test.failure_cascade),
            "top_vulnerability": test.systemic_vulnerabilities[0] if test.systemic_vulnerabilities else None,
            "key_damper": test.effective_dampers[0] if test.effective_dampers else None,
        })

    # Collect all effective dampers (what actually helps)
    all_dampers = []
    for test in tests:
        all_dampers.extend(test.effective_dampers)
    unique_dampers = list(dict.fromkeys(all_dampers))  # Deduplicate preserving order

    return {
        "agent": "StressTestAgent",
        "stress_test_count": len(tests),
        "overall_resilience": overall,
        "worst_case_resilience": resilience.get("worst_case_resilience"),
        "minimum_breaking_point": resilience.get("minimum_breaking_point"),
        "average_recovery_months": resilience.get("average_recovery_months"),
        "resilience_classification": resilience_class,
        "systemic_vulnerabilities": vulnerabilities,
        "effective_dampers": unique_dampers,
        "test_summaries": test_summaries,
        "status": "operational",
    }
