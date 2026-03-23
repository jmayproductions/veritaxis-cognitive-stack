"""
InsightAgent — Extracts meaning, patterns, and actionable intelligence from simulations.

Identifies:
- Inevitabilities (≥85% probability outcomes)
- Blind spots (low probability, high impact)
- Leverage opportunities (controllable, high-impact triggers)
- Patterns across simulation runs
"""

from ..models import MRSSRegistry
from ..scoring_engine import MRSSEngine


def run(registry: MRSSRegistry) -> dict:
    """
    Extract top insights, inevitabilities, blind spots, and leverage opportunities.

    Returns:
        dict with prioritized insights and simulation intelligence.
    """
    engine = MRSSEngine(registry)

    top_insights = engine.extract_top_insights(n=4)
    inevitabilities = engine.extract_inevitabilities()
    blind_spots = engine.extract_blind_spots()
    leverage = engine.extract_leverage_opportunities()

    # Format insights
    insight_list = []
    for ins in top_insights:
        insight_list.append({
            "id":          ins.insight_id,
            "type":        ins.insight_type,
            "title":       ins.title,
            "description": ins.description,
            "importance":  ins.importance,
            "confidence":  ins.confidence,
            "actionable":  ins.actionable,
            "actions":     ins.recommended_actions,
        })

    # Summary classification
    if len(inevitabilities) >= 2:
        situation = "CONSTRAINED — multiple high-probability outcomes locked in"
    elif len(blind_spots) >= 2:
        situation = "UNCERTAIN — significant hidden risks present"
    elif len(leverage) >= 3:
        situation = "ACTIONABLE — multiple leverage points available"
    else:
        situation = "MONITORING — situation developing, watch triggers"

    return {
        "agent": "InsightAgent",
        "total_insights": len(registry.insights),
        "situation_summary": situation,
        "top_insights": insight_list,
        "inevitabilities": inevitabilities,
        "blind_spots": blind_spots,
        "leverage_opportunities": leverage,
        "insight_types": list({ins.insight_type for ins in registry.insights.values()}),
        "actionable_count": sum(1 for ins in registry.insights.values() if ins.actionable),
        "status": "operational",
    }
