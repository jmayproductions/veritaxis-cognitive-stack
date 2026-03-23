"""
ScenarioAgent — Generates and characterizes alternative future realities.

Classifies scenarios by type, outcome, and probability. Provides
plain-language characterizations for each possible future.
"""

from ..models import MRSSRegistry, ScenarioType, OutcomeType
from ..scoring_engine import MRSSEngine


def run(registry: MRSSRegistry) -> dict:
    """
    Generate scenario catalog with probability-ranked alternatives.

    Returns:
        dict with ranked scenarios, their types, outcomes, and narrative context.
    """
    engine = MRSSEngine(registry)
    prob_ranking = engine.compute_scenario_probabilities()

    scenario_catalog = []
    for sid, adjusted_prob, conf_label in prob_ranking:
        scen = registry.scenarios.get(sid)
        if not scen:
            continue

        scenario_catalog.append({
            "scenario_id":    scen.scenario_id,
            "label":          scen.label,
            "type":           scen.scenario_type.value,
            "outcome":        scen.outcome_type.value,
            "probability":    f"{adjusted_prob:.0%}",
            "confidence":     conf_label,
            "confidence_band": f"±{scen.confidence_band:.0f}pp",
            "horizon_months": scen.time_horizon_months,
            "predicted_health": scen.predicted_health,
            "key_drivers":    scen.key_drivers,
            "trigger_events": scen.trigger_events,
            "description":    scen.description,
            "implications":   scen.implications,
            "divergence_from_baseline": f"{scen.baseline_divergence:.0f}%",
            "simulation_runs": scen.simulation_runs,
        })

    # Scenario type distribution
    type_distribution = {}
    for scen in registry.scenarios.values():
        t = scen.scenario_type.value
        type_distribution[t] = type_distribution.get(t, 0) + 1

    # Count catastrophic outcomes
    catastrophic = [
        s for s in registry.scenarios.values()
        if s.outcome_type in (OutcomeType.COLLAPSE, OutcomeType.FRAGMENTATION)
    ]
    catastrophic_total_prob = sum(s.probability for s in catastrophic)

    return {
        "agent": "ScenarioAgent",
        "total_scenarios": len(registry.scenarios),
        "scenario_catalog": scenario_catalog,
        "type_distribution": type_distribution,
        "catastrophic_outcome_probability": f"{catastrophic_total_prob:.0%}",
        "convergence_probability": f"{1 - catastrophic_total_prob:.0%}",
        "most_likely": scenario_catalog[0]["label"] if scenario_catalog else None,
        "baseline_scenario": registry.baseline_scenario_id,
        "status": "operational",
    }
