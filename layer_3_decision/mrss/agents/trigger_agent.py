"""
TriggerAgent — Finds leverage points where small changes flip outcomes.

Identifies, ranks, and characterizes trigger points by leverage score,
proximity to threshold, and controllability.
This is the "what small change matters most?" engine.
"""

from ..models import MRSSRegistry
from ..scoring_engine import MRSSEngine


def run(registry: MRSSRegistry) -> dict:
    """
    Rank and analyze all trigger points for leverage and urgency.

    Returns:
        dict with ranked triggers, sensitivity analysis, and
        top controllable leverage opportunities.
    """
    engine = MRSSEngine(registry)

    ranked = engine.rank_triggers_by_leverage()
    sensitivity = engine.compute_sensitivity_analysis()

    # Build trigger report
    trigger_report = []
    for t in ranked:
        sens = sensitivity.get(t.trigger_id, {})
        trigger_report.append({
            "trigger_id":   t.trigger_id,
            "label":        t.label,
            "type":         t.trigger_type.value,
            "leverage":     t.leverage_score,
            "urgency":      sens.get("urgency", "MEDIUM"),
            "current":      t.current_value,
            "threshold":    t.threshold_value,
            "distance":     t.distance_to_threshold,
            "controllable": t.controllable,
            "cost":         t.intervention_cost,
            "outcome_shift": f"{t.outcome_shift:.0f}% scenario shift if crossed",
            "affected_scenarios": t.affected_scenarios,
        })

    # Controllable high-leverage triggers (actionable)
    actionable = [t for t in trigger_report if t["controllable"] and t["leverage"] >= 70]

    # Critical triggers (close to threshold)
    critical = [t for t in trigger_report if t["urgency"] == "CRITICAL"]

    # Most impactful uncontrollable risks
    external_risks = [t for t in trigger_report if not t["controllable"]][:3]

    return {
        "agent": "TriggerAgent",
        "total_triggers": len(ranked),
        "trigger_report": trigger_report,
        "actionable_triggers": actionable,
        "critical_triggers": critical,
        "external_risks": external_risks,
        "top_leverage_point": trigger_report[0]["label"] if trigger_report else None,
        "top_leverage_score": trigger_report[0]["leverage"] if trigger_report else None,
        "status": "operational",
    }
