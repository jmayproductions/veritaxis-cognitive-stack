# veritaxis_core_router.py

import json
from engines import fact_pipeline, scoreboard_evaluator, selfcheck_wrapper
from veritaxis_feed_scan import fetch_recent_tweets, detect_contradiction
try:
    from veritaxis_contradiction_engine import init_db, save_contradiction, generate_esa_modifier_report
except ImportError:
    raise ImportError("Ensure 'veritaxis_contradiction_engine' is in the Python path or the same directory.")

# Initialize contradiction database
conn = init_db()

def classify_input(input_data):
    if isinstance(input_data, dict):
        return input_data.get("target_type", "unknown")
    if isinstance(input_data, str):
        if any(x in input_data.lower() for x in ["claims", "said", "stated"]):
            return "claim"
        if any(x in input_data.lower() for x in ["organization", "company", "firm"]):
            return "org"
        if any(x in input_data.lower() for x in ["senator", "president", "minister"]):
            return "person"
        return "event"
    return "unknown"

def route_to_engine(input_data):
    target_type = classify_input(input_data)
    selfcheck_wrapper.run_integrity_check()

    if target_type == "claim":
        print("Routing to NPRS narrative analysis pipeline...")
        return fact_pipeline.score_narrative(input_data)

    elif target_type in ["person", "org"]:
        print("Routing to ESA-100 + Politigon logic...")
        base_score = scoreboard_evaluator.score_entity(input_data)
        modifier_report = generate_esa_modifier_report(conn, input_data.get("name", "Unknown"))
        base_score["modifiers"] = modifier_report
        return base_score

    elif target_type == "event":
        print("Routing to mixed-mode audit...")
        narrative_score = fact_pipeline.score_narrative(input_data)
        entity_scores = scoreboard_evaluator.score_event_participants(input_data)
        return {"narrative": narrative_score, "entities": entity_scores}

    else:
        return {"error": "Unrecognized input structure."}

def check_recent_feed(entity):
    tweets = fetch_recent_tweets(entity)
    results = []
    for tweet in tweets:
        contradiction = detect_contradiction(entity, tweet["content"])
        if contradiction:
            save_contradiction(conn, contradiction)
            results.append(contradiction)
    return results

# Example runtime trigger
def run_veritaxis(input_data):
    contradiction_hits = []
    if isinstance(input_data, dict) and input_data.get("target_type") in ["person", "org"]:
        contradiction_hits = check_recent_feed(input_data["name"])

    result = route_to_engine(input_data)
try:
    from veritaxis_fec_engine import simulate_fec_summary, calculate_CA_score
except ImportError:
    raise ImportError("Ensure 'veritaxis_fec_engine' is in the Python path or the same directory.")
    return json.dumps(result, indent=2)

from veritaxis_fec_engine import simulate_fec_summary, calculate_CA_score

def enrich_entity_with_fec(entity_name, core_axes, modifiers):
    fec_data = simulate_fec_summary(entity_name)
    if "error" not in fec_data:
        # Inject ESA Modifier
        modifiers["FEC Modifier"] = {
            "value": fec_data["esa_modifier"],
            "trigger": fec_data["trigger_flag"]
        }
        # Inject Corporate Allegiance Score for Politigon
        core_axes["Corporate Allegiance"] = calculate_CA_score(fec_data)
    return core_axes, modifiers

# Future Expansion: plug into UI, dashboard or LLM API pipeline
