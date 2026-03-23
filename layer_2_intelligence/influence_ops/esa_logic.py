
def compute_esa_score(data):
    """
    Compute ESA-100+ ethical score from rubric components.
    Input: data dict with axis scores, expanded ethics, and modifiers.
    Output: final ESA score, band, and flags.
    """
    # Core Axes with weights
    axes = {
        "WEI": (data.get("WEI", 0), 1.5),
        "PBR": (data.get("PBR", 0), 1.5),
        "TnA": (data.get("TnA", 0), 1.0),
        "PII": (data.get("PII", 0), 1.0),
        "MvG": (data.get("MvG", 0), 1.0)
    }

    core_score = sum(score * weight for score, weight in axes.values())

    # Expanded Ethics normalized to 10
    expanded_list = data.get("expanded_ethics", [])
    expanded_score = sum(expanded_list) / len(expanded_list) if expanded_list else 0

    # Modifiers
    modifiers = data.get("modifiers", [])
    modifier_total = sum(modifiers)

    # Optional Archetype/Legacy bonuses
    tim_adjust = data.get("tim_adjust", 0)
    archetype_adjust = data.get("archetype_adjust", 0)

    # Final Score
    final_score = (core_score * 0.5) + (expanded_score * 0.3) + (modifier_total * 0.2) + tim_adjust + archetype_adjust
    final_score = max(0, min(100, final_score))  # Clamp 0–100

    # Band classification
    if final_score >= 95:
        band = "Transcendent"
    elif final_score >= 80:
        band = "Ethical Vanguard"
    elif final_score >= 60:
        band = "Ethical Operator"
    elif final_score >= 40:
        band = "Moderately Ethical"
    elif final_score >= 20:
        band = "Ethically Compromised"
    else:
        band = "Collapse Agent"

    return {
        "score": round(final_score, 2),
        "band": band,
        "core_score": round(core_score, 2),
        "expanded_score": round(expanded_score, 2),
        "modifier_total": round(modifier_total, 2),
        "axes": axes
    }
