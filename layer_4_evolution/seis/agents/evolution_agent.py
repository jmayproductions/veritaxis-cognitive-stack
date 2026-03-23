"""SEIS Agent — EvolutionAgent (SES)"""
from ..models import SEISRegistry, EvolutionCycleStatus


def run(registry: SEISRegistry) -> dict:
    from ..scoring_engine import SEISEngine
    engine = SEISEngine(registry)

    ses = engine.compute_evolution_score()
    velocity = engine.compute_adaptation_velocity()

    completed = [
        c for c in registry.evolution_cycles
        if c.status == EvolutionCycleStatus.COMPLETE
    ]
    active = next(
        (c for c in registry.evolution_cycles if c.status == EvolutionCycleStatus.ACTIVE),
        None,
    )

    # Breakthrough risk: SES compounding too fast → check for overfitting signal
    breakthrough_risk = ses.compounding_rate > 10.0

    summary = (
        f"System is {ses.trend.lower()}. {len(completed)} cycles complete. "
        f"Total gain: +{ses.delta:.1f} SES pts. "
        f"Accuracy +{ses.accuracy_delta:.1f}pp, Latency {ses.speed_delta:.0f}ms."
    )

    return {
        "status": "operational",
        "current_ses": ses.current_ses,
        "initial_ses": ses.initial_ses,
        "ses_delta_total": ses.delta,
        "cycles_completed": len(completed),
        "active_cycle": active.cycle_number if active else None,
        "trend": ses.trend,
        "compounding_rate": ses.compounding_rate,
        "adaptation_velocity": velocity,
        "projected_ses_30d": ses.projected_ses_30d,
        "component_deltas": {
            "accuracy_pp": ses.accuracy_delta,
            "speed_ms": ses.speed_delta,
            "insight_quality": ses.insight_delta,
            "stability": ses.stability_delta,
        },
        "breakthrough_risk": breakthrough_risk,
        "evolution_summary": summary,
        "cycle_history": [
            {
                "cycle": c.cycle_number,
                "ses_delta": c.ses_delta,
                "deployed": c.mutations_deployed,
                "rejected": c.mutations_rejected,
            }
            for c in completed
        ],
    }
