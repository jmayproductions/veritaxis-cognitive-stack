"""SEIS Agent — TestAgent (MMTS — testing phase)"""
from ..models import SEISRegistry, ValidationStatus


def run(registry: SEISRegistry) -> dict:
    from ..scoring_engine import SEISEngine
    engine = SEISEngine(registry)

    passing = engine.get_passing_mutations()
    failing = engine.get_failing_mutations()
    all_m = list(registry.model_mutations.values())

    total_cycles = sum(m.test_cycles for m in all_m)
    best = passing[0] if passing else None

    return {
        "status": "operational",
        "mutations_tested": len(all_m),
        "passed": len(passing),
        "failed": len(failing),
        "total_test_cycles": total_cycles,
        "avg_improvement_passing": engine.compute_avg_improvement(),
        "best_result": {
            "mutation_id": best.mutation_id if best else "None",
            "improvement": best.improvement_pct if best else 0.0,
            "test_cycles": best.test_cycles if best else 0,
        },
        "failed_mutations": [
            {"id": m.mutation_id, "improvement": m.improvement_pct, "notes": m.notes[:50]}
            for m in failing
        ],
        "passing_summary": [
            {"id": m.mutation_id, "improvement": m.improvement_pct, "target": m.target_component}
            for m in passing
        ],
    }
