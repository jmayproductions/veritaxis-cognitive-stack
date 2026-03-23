
from veritaxis_core_router import calculate_gaslight_index

# Simulated scoring engine for NPRS narrative analysis

def score_narrative(narrative):
    # Sample logic: basic scoring by keyword detection
    text = narrative.get("text", "")
    axes = {
        "Factual": 0.8 if "data" in text else 0.3,
        "Intent": 0.7 if "goal" in text else 0.5,
        "Plausibility": 0.9 if "study" in text else 0.6,
        "Contradiction": 0.6 if "not" in text else 0.2,
        "Verification": 0.8 if "source" in text else 0.4,
        "Suppression": 0.5 if "censor" in text else 0.1
    }

    # Contradiction limiter: Factual < 0.4 caps Plausibility
    if axes["Factual"] < 0.4:
        axes["Plausibility"] = min(axes["Plausibility"], 0.5)

    result = {
        "axes": axes,
        "summary": "Narrative scored via keyword heuristic."
    }

    # Inject Gaslight Index
    result["gaslight_index"] = calculate_gaslight_index(axes)

    return result
