
def compute_nprs_score(data):
    """
    Compute NPRS (Narrative Probability & Risk Score) from 6 axis inputs.
    Input: data dict with values between 0.0–1.0 for each axis.
    Output: entropy index, band, and flags.
    """
    axes = [
        "physical_plausibility",
        "scientific_evidence",
        "suppression_detection",
        "contradiction_pattern",
        "manipulation_cues",
        "emotional_grooming"
    ]

    scores = [data.get(axis, 0.0) for axis in axes]
    entropy_index = sum(scores) / len(scores)

    # Narrative Band classification
    if entropy_index <= 0.20:
        band = "Minimal Disparity"
    elif entropy_index <= 0.40:
        band = "Narrative Drift"
    elif entropy_index <= 0.70:
        band = "Coordinated Smear"
    elif entropy_index <= 0.89:
        band = "Active Gaslighting"
    else:
        band = "Elite Disinfo Event"

    return {
        "entropy_index": round(entropy_index, 3),
        "classification_band": band,
        "axis_scores": dict(zip(axes, scores))
    }
