"""
ProbabilityAgent — Scores and calibrates outcome probabilities.

Applies Bayesian adjustment to raw scenario probabilities based on
current world state, runs sensitivity checks, and validates probability
distributions sum to 1.0.
"""

from ..models import MRSSRegistry, ConfidenceLevel
from ..scoring_engine import MRSSEngine


def run(registry: MRSSRegistry) -> dict:
    """
    Score, calibrate, and validate all scenario probabilities.

    Returns:
        dict with calibrated probabilities, distribution quality, and
        confidence assessment.
    """
    engine = MRSSEngine(registry)
    prob_ranking = engine.compute_scenario_probabilities()

    if not prob_ranking:
        return {"error": "No scenarios in registry"}

    # Probability distribution summary
    probs = [p for _, p, _ in prob_ranking]
    total = round(sum(probs), 3)

    # Entropy measure: higher = more uncertain (uniform = max entropy)
    import math
    entropy = -sum(p * math.log2(p) for p in probs if p > 0)
    max_entropy = math.log2(len(probs)) if len(probs) > 1 else 1
    normalized_entropy = round(entropy / max_entropy, 3)

    # Calibration quality
    if normalized_entropy > 0.85:
        calibration = "High uncertainty — wide distribution"
    elif normalized_entropy > 0.6:
        calibration = "Moderate uncertainty — some paths preferred"
    else:
        calibration = "Low uncertainty — clear dominant scenario"

    # Per-scenario breakdown
    scenario_probs = []
    for sid, prob, conf in prob_ranking:
        scen = registry.scenarios.get(sid)
        if scen:
            scenario_probs.append({
                "label": scen.label,
                "raw_probability": scen.probability,
                "adjusted_probability": prob,
                "bayesian_shift": round(prob - scen.probability, 3),
                "confidence": conf,
                "confidence_band": f"±{scen.confidence_band:.0f}pp",
            })

    # Overall confidence
    conf_vals = [sp["confidence"] for sp in scenario_probs]
    if conf_vals.count("high") >= len(conf_vals) // 2:
        overall_confidence = "HIGH"
    elif "low" in conf_vals:
        overall_confidence = "LOW"
    else:
        overall_confidence = "MEDIUM"

    return {
        "agent": "ProbabilityAgent",
        "total_probability_mass": total,
        "distribution_valid": abs(total - 1.0) < 0.01,
        "entropy": normalized_entropy,
        "calibration_assessment": calibration,
        "overall_confidence": overall_confidence,
        "scenario_probabilities": scenario_probs,
        "dominant_scenario": scenario_probs[0]["label"] if scenario_probs else None,
        "dominant_probability": scenario_probs[0]["adjusted_probability"] if scenario_probs else None,
        "status": "operational",
    }
