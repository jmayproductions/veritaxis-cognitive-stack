"""
WorldBuilderAgent — Constructs and assesses the simulation's starting state.

Aggregates all intelligence systems into a unified WorldStateSnapshot.
This is the "t=0 frame" for all forward simulations.
"""

from ..models import MRSSRegistry
from ..scoring_engine import MRSSEngine


def run(registry: MRSSRegistry) -> dict:
    """
    Build and assess the current world state.

    Returns:
        dict with world state metrics, quality assessment, and pressure analysis.
    """
    engine = MRSSEngine(registry)
    ws = registry.current_world_state
    quality = engine.compute_world_state_quality()

    if ws is None:
        return {"error": "No world state in registry"}

    # Classify overall system pressure
    pressure = quality["pressure_index"]
    if pressure >= 70:
        pressure_tier = "CRITICAL"
    elif pressure >= 55:
        pressure_tier = "ELEVATED"
    elif pressure >= 40:
        pressure_tier = "MODERATE"
    else:
        pressure_tier = "STABLE"

    # Identify most stressed dimensions
    stress_map = {
        "Instability Index":       ws.instability_index,
        "Reality Fracture":        ws.reality_fracture_index,
        "Cognitive Influence":     ws.cognitive_influence_level,
        "Risk Severity":           ws.risk_severity,
        "Economic Stress":         ws.economic_stress,
    }
    low_map = {
        "Information Clarity":     ws.information_clarity,
        "Institutional Trust":     ws.institutional_trust,
        "Narrative Coherence":     ws.narrative_coherence,
        "Belief Stability":        ws.belief_stability,
        "Trust & Cohesion":        ws.trust_cohesion,
        "Civilizational Health":   ws.civilizational_health,
    }

    top_stressors = sorted(stress_map.items(), key=lambda x: x[1], reverse=True)[:3]
    top_weaknesses = sorted(low_map.items(), key=lambda x: x[1])[:3]

    return {
        "agent": "WorldBuilderAgent",
        "phase": ws.current_phase,
        "pressure_tier": pressure_tier,
        "pressure_index": quality["pressure_index"],
        "risk_density": quality["risk_density"],
        "world_state_confidence": quality["confidence"],
        "data_completeness": quality["completeness"],
        "top_stressors": [{"metric": k, "value": v} for k, v in top_stressors],
        "top_weaknesses": [{"metric": k, "value": v} for k, v in top_weaknesses],
        "data_sources": ws.data_sources,
        "status": "operational",
    }
