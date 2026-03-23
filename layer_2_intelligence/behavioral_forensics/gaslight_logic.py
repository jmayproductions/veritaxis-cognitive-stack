
def compute_gaslight_score(data):
    """
    Detect gaslighting based on suppression patterns, contradiction, and grooming cues.
    Input: dict with facets: deletion, redaction, legal_silence, metadata_tamper, gaps, contradiction_score, emotional_score
    Output: gaslight risk verdict and sub-scores
    """

    # Suppression Score (0–30)
    suppression_weights = {
        "deletion": 2,
        "redaction": 3,
        "legal_silence": 3,
        "metadata_tamper": 2,
        "comm_gaps": 2
    }

    suppression_score = sum(data.get(k, 0) * w for k, w in suppression_weights.items())
    if suppression_score > 30:
        suppression_score = 30

    # Coherence Score (0–5)
    coherence_score = data.get("contradiction_score", 0.0)
    if coherence_score > 5:
        coherence_score = 5

    # Emotional Grooming Score (0.0–1.0)
    gaslight_score = data.get("emotional_score", 0.0)
    if gaslight_score > 1.0:
        gaslight_score = 1.0

    # Verdict
    if gaslight_score < 0.35:
        verdict = "Low Risk"
    elif gaslight_score < 0.66:
        verdict = "Probable Grooming"
    else:
        verdict = "High Gaslighting Detected"

    # Flags
    trigger_flags = []
    if suppression_score > 20:
        trigger_flags.append("Redacted Info")
    if coherence_score < 3:
        trigger_flags.append("Contradiction Drift")
    if gaslight_score > 0.65:
        trigger_flags.append("Emotional Grooming")

    return {
        "suppression_score": suppression_score,
        "coherence_score": round(coherence_score, 2),
        "gaslight_score": round(gaslight_score, 2),
        "verdict": verdict,
        "trigger_flags": trigger_flags
    }
