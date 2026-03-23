"""SEIS Agent — PerformanceAgent (PEE)"""
from ..models import SEISRegistry


def run(registry: SEISRegistry) -> dict:
    from ..scoring_engine import SEISEngine
    engine = SEISEngine(registry)

    metrics = engine.evaluate_performance()
    bottlenecks = engine.identify_bottlenecks()
    tier = metrics.performance_tier.value

    return {
        "status": "operational",
        "performance_tier": tier,
        "overall_score": metrics.overall_score,
        "component_scores": metrics.component_scores,
        "weak_components": metrics.weak_components,
        "strong_components": metrics.strong_components,
        "bottlenecks": [{"component": c, "gap_pp": round(g * 100, 1)} for c, g in bottlenecks],
        "latency_ms": metrics.system_latency_ms,
        "data_completeness": metrics.data_completeness,
        "agent_coherence": metrics.agent_coherence,
        "recommendations": [
            f"Improve {c}: {round(g*100,1)}pp below 80% target" for c, g in bottlenecks[:3]
        ],
    }
