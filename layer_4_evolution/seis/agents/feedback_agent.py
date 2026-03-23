"""SEIS Agent — FeedbackAgent (FIS)"""
from ..models import SEISRegistry


def run(registry: SEISRegistry) -> dict:
    from ..scoring_engine import SEISEngine
    engine = SEISEngine(registry)

    feedback = engine.ingest_feedback()
    confirmation_rate = engine.compute_confirmation_rate()
    pressure = engine.compute_feedback_pressure()

    confirmed = feedback["confirmed"]
    pending = feedback["pending"]
    refuted = feedback["refuted"]

    top = confirmed[0] if confirmed else (pending[0] if pending else None)

    return {
        "status": "operational",
        "total_signals": len(registry.feedback_signals),
        "confirmed": len(confirmed),
        "pending": len(pending),
        "refuted": len(refuted),
        "confirmation_rate": confirmation_rate,
        "feedback_pressure": pressure,
        "top_signal": top.description[:60] if top else "None",
        "top_signal_impact": top.impact_score if top else 0.0,
        "high_impact_confirmed": [
            {"id": s.signal_id, "description": s.description[:50], "impact": s.impact_score}
            for s in confirmed[:3]
        ],
        "unconfirmed_predictions": [
            {"id": s.signal_id, "description": s.description[:50], "confidence": s.confidence}
            for s in pending
        ],
    }
