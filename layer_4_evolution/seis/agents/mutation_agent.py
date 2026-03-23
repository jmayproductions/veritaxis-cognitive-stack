"""SEIS Agent — MutationAgent (MMTS — creation phase)"""
from ..models import SEISRegistry, MutationType


def run(registry: SEISRegistry) -> dict:
    from ..scoring_engine import SEISEngine
    engine = SEISEngine(registry)

    all_mutations = engine.rank_mutations()
    hit_rate = engine.compute_mutation_hit_rate()
    avg_improvement = engine.compute_avg_improvement()

    # Count by type
    type_counts: dict = {}
    for m in all_mutations:
        k = m.mutation_type.value
        type_counts[k] = type_counts.get(k, 0) + 1

    best = all_mutations[0] if all_mutations else None

    return {
        "status": "operational",
        "mutations_created": len(all_mutations),
        "mutation_types": type_counts,
        "hit_rate": hit_rate,
        "avg_improvement_passing": avg_improvement,
        "best_candidate": best.mutation_id if best else "None",
        "best_improvement_pct": best.improvement_pct if best else 0.0,
        "best_description": best.description[:60] if best else "None",
        "all_mutations": [
            {
                "id": m.mutation_id,
                "type": m.mutation_type.value,
                "improvement": m.improvement_pct,
                "status": m.validation_status.value,
            }
            for m in all_mutations
        ],
    }
