"""SEIS Agent — ValidationAgent (VSL)"""
from ..models import SEISRegistry


def run(registry: SEISRegistry) -> dict:
    from ..scoring_engine import SEISEngine
    engine = SEISEngine(registry)

    validated = engine.get_validated_results()
    rejected = engine.get_rejected_results()
    safety_score = engine.compute_safety_score()
    drift = engine.is_drift_detected()

    return {
        "status": "operational",
        "validations_run": len(registry.validation_results),
        "validated": len(validated),
        "rejected": len(rejected),
        "safety_score": safety_score,
        "drift_detected": drift,
        "safety_flags": sum(1 for v in registry.validation_results.values() if v.drift_detected),
        "rejection_reasons": [
            v.notes[:70] for v in rejected
        ],
        "truth_check_failures": sum(
            1 for v in registry.validation_results.values()
            if not v.truth_check_passed
        ),
        "integrity_check_failures": sum(
            1 for v in registry.validation_results.values()
            if not v.integrity_check_passed
        ),
        "validated_details": [
            {
                "result_id": v.result_id,
                "mutation_id": v.mutation_id,
                "improvement": v.improvement_over_baseline,
                "timestamp": v.validation_timestamp,
            }
            for v in validated
        ],
    }
