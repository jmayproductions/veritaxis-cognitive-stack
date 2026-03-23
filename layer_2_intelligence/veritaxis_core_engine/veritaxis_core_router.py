import json
import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

# Import engines with fallback handling
try:
    from engines import fact_pipeline, scoreboard_evaluator
    from engines.veritaxis_contradiction_engine import generate_esa_modifier_report, init_db
    from engines.veritaxis_feed_scan import analyze_social_feeds, detect_feed_contradictions
    from engines.veritaxis_fec_engine import analyze_campaign_finance, simulate_fec_summary
    ENGINES_AVAILABLE = True
    print("✅ Core engines loaded successfully")
except ImportError as e:
    print(f"⚠️ Warning: Engine imports failed: {e}")
    ENGINES_AVAILABLE = False
    # Create fallback functions
    def fallback_score_narrative(data):
        return {"error": "fact_pipeline not available", "fallback": True}
    def fallback_score_entity(data):
        return {"error": "scoreboard_evaluator not available", "fallback": True}
    def fallback_generate_esa_modifier_report(conn, name):
        return {"error": "contradiction_engine not available", "fallback": True}
    def fallback_analyze_social_feeds(entity, platforms):
        return {"error": "feed_scan not available", "fallback": True}
    def fallback_detect_feed_contradictions(entity, statement):
        return {"error": "feed_scan not available", "fallback": True}
    def fallback_analyze_campaign_finance(candidate):
        return {"error": "fec_engine not available", "fallback": True}
    def fallback_init_db():
        return None

# Relative path to the logic registry JSON
LOGIC_REGISTRY_PATH = os.path.join("logic", "logic_registry.json")

# Database connection manager for thread safety
def get_db_connection():
    """Get thread-safe database connection"""
    try:
        if ENGINES_AVAILABLE:
            return init_db()
        else:
            return fallback_init_db()
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return None

# Routing logic from the base directory version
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
        if any(x in input_data.lower() for x in ["feed", "social", "twitter", "posts"]):
            return "feed"
        if any(x in input_data.lower() for x in ["campaign", "finance", "fec", "donations", "pac"]):
            return "finance"
        return "event"
    return "unknown"

def route_to_engine(input_data):
    """
    Route input data to appropriate analysis engine based on content type
    
    Args:
        input_data: Dict or string containing data to analyze
        
    Returns:
        Dict containing analysis results
    """
    target_type = classify_input(input_data)

    if not ENGINES_AVAILABLE:
        return {
            "error": "Engines not available", 
            "target_type": target_type,
            "fallback_mode": True,
            "suggestion": "Check engine imports and dependencies"
        }

    try:
        if target_type == "claim":
            print("🔍 Routing to NPRS narrative analysis pipeline...")
            return fact_pipeline.score_narrative(input_data)

        elif target_type in ["person", "org"]:
            print("👤 Routing to ESA-100 + Politigon logic...")
            base_score = scoreboard_evaluator.score_entity(input_data)
            # Use thread-safe database connection
            local_conn = get_db_connection()
            if local_conn:
                try:
                    modifier_report = generate_esa_modifier_report(local_conn, input_data.get("name", "Unknown"))
                    base_score["modifiers"] = modifier_report
                finally:
                    # Close connection to prevent thread issues
                    if hasattr(local_conn, 'close'):
                        local_conn.close()
            return base_score

        elif target_type == "event":
            print("📊 Routing to mixed-mode audit...")
            narrative_score = fact_pipeline.score_narrative(input_data)
            entity_scores = scoreboard_evaluator.score_event_participants(input_data)
            return {"narrative": narrative_score, "entities": entity_scores}

        elif target_type == "feed":
            print("📱 Routing to social media feed analysis...")
            if ENGINES_AVAILABLE:
                entity_name = input_data.get("entity_name", "unknown_entity")
                platforms = input_data.get("platforms", ["twitter"])
                
                # Analyze social feeds
                feed_analysis = analyze_social_feeds(entity_name, platforms)
                
                # Check for contradictions if statement provided
                if "statement" in input_data:
                    contradiction_analysis = detect_feed_contradictions(
                        entity_name, 
                        input_data["statement"]
                    )
                    feed_analysis["contradiction_analysis"] = contradiction_analysis
                
                return feed_analysis
            else:
                return fallback_analyze_social_feeds(
                    input_data.get("entity_name", "unknown"), 
                    input_data.get("platforms", ["twitter"])
                )

        elif target_type == "finance":
            print("💰 Routing to FEC campaign finance analysis...")
            if ENGINES_AVAILABLE:
                candidate_name = input_data.get("candidate_name", input_data.get("name", "Unknown Candidate"))
                
                # Comprehensive campaign finance analysis
                finance_analysis = analyze_campaign_finance(candidate_name)
                
                return finance_analysis
            else:
                return fallback_analyze_campaign_finance(
                    input_data.get("candidate_name", input_data.get("name", "Unknown"))
                )

        else:
            return {"error": "Unrecognized input structure.", "target_type": target_type}
    
    except Exception as e:
        return {
            "error": f"Engine execution failed: {str(e)}",
            "target_type": target_type,
            "fallback_mode": True
        }

def load_logic_module(name, fallback=None):
    """
    Loads the logic module contents by name from the logic registry.

    Args:
        name (str): Logic system name (e.g. 'ESA-100+')
        fallback (str | None): Optional fallback system name if not found

    Returns:
        str: Contents of the corresponding .md file

    Raises:
        FileNotFoundError: If registry or file is missing
        ValueError: If logic system is not registered
    """
    if not os.path.exists(LOGIC_REGISTRY_PATH):
        raise FileNotFoundError(f"Logic registry not found: {LOGIC_REGISTRY_PATH}")

    with open(LOGIC_REGISTRY_PATH, "r", encoding="utf-8") as f:
        registry = json.load(f)

    path = registry.get(name) or registry.get(fallback)
    if not path:
        raise ValueError(f"No registered logic for: {name}")

    full_path = os.path.abspath(path)
    if not os.path.exists(full_path):
        raise FileNotFoundError(f"Logic module file not found at: {full_path}")

    with open(full_path, "r", encoding="utf-8") as f:
        return f.read()


def check_recent_feed(entity):
    """Check recent feed for contradictions (stub for ARC compatibility)"""
    # This is a compatibility stub for the ARC system
    # Real implementation would check social feeds for contradictions
    return []
