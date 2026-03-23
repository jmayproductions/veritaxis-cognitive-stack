"""SEIS Agent — LearningAgent (ALE)"""
from ..models import SEISRegistry


def run(registry: SEISRegistry) -> dict:
    from ..scoring_engine import SEISEngine
    engine = SEISEngine(registry)

    adjustments = engine.generate_adjustments()
    total_expected = engine.compute_expected_total_improvement()
    confirmation_rate = engine.compute_confirmation_rate()

    # Bayesian update example: use confirmed rate to update trust in top signal
    top_prior = 0.70
    updated_weight = engine.bayesian_weight_update(
        prior=top_prior,
        confirmation_rate=confirmation_rate,
        impact=0.85,
    )

    applied = [a for a in adjustments if a.status == "applied"]
    pending = [a for a in adjustments if a.status == "pending"]

    return {
        "status": "operational",
        "adjustments_total": len(adjustments),
        "adjustments_applied": len(applied),
        "adjustments_pending": len(pending),
        "expected_total_improvement": total_expected,
        "top_adjustment": adjustments[0].parameter if adjustments else "None",
        "top_expected_gain": adjustments[0].expected_improvement if adjustments else 0.0,
        "bayesian_weight_update_example": {
            "prior": top_prior,
            "confirmation_rate": confirmation_rate,
            "posterior": updated_weight,
        },
        "pending_deployments": [
            {"id": a.adjustment_id, "parameter": a.parameter, "expected_gain": a.expected_improvement}
            for a in pending
        ],
    }
