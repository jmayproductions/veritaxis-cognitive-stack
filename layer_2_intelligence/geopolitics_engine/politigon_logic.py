
def compute_politigon_score(data):
    """
    Compute Politigon™ ideological fingerprint from 10 input axes (0–10 scale).
    Input: data dict with axis scores.
    Output: class band, red/green flags, and axis scores.
    """
    axes = {
        "corporate_allegiance": data.get("corporate_allegiance", 0),
        "technocrat_tendencies": data.get("technocrat_tendencies", 0),
        "intelligence_ties": data.get("intelligence_ties", 0),
        "zionist_index": data.get("zionist_index", 0),
        "rbf": data.get("rbf", 0),
        "woi": data.get("woi", 0),
        "bq": data.get("bq", 0),
        "cult_personality": data.get("cult_personality", 0),
        "media_clout": data.get("media_clout", 0),
        "human_price_index": data.get("human_price_index", 0)
    }

    # Flag zones
    flags = {}
    for axis, score in axes.items():
        if score >= 8:
            flags[axis] = "🟥 High"
        elif score <= 2:
            flags[axis] = "🟩 Low"
        else:
            flags[axis] = "🟨 Medium"

    # Class Logic
    ca = axes["corporate_allegiance"]
    tt = axes["technocrat_tendencies"]
    bq = axes["bq"]
    woi = axes["woi"]
    mc = axes["media_clout"]
    zpi = axes["zionist_index"]
    rbf = axes["rbf"]

    if bq >= 7 and ca <= 3 and tt <= 3:
        classification = "Based Leader"
    elif ca >= 7 and tt >= 7:
        classification = "Corporate Proxy"
    elif woi >= 6 and mc >= 6:
        classification = "Controlled Opposition"
    elif zpi >= 7 or rbf >= 7:
        classification = "Foreign Prop Network"
    elif all(score <= 2 for score in axes.values()):
        classification = "Civilian"
    else:
        classification = "Mixed Alignment"

    return {
        "classification": classification,
        "flags": flags,
        "axis_scores": axes
    }
