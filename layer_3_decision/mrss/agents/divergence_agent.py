"""
DivergenceAgent — Maps where futures split into multiple paths.

Tracks and characterizes divergence points: when one timeline becomes
many, how fast they separate, and whether they can reconnect.
"""

from ..models import MRSSRegistry
from ..scoring_engine import MRSSEngine


def run(registry: MRSSRegistry) -> dict:
    """
    Map all divergence points and characterize future branching.

    Returns:
        dict with divergence timeline, nearest branch point, and
        reversibility assessment.
    """
    engine = MRSSEngine(registry)
    timeline = engine.compute_divergence_timeline()

    if not timeline:
        return {"agent": "DivergenceAgent", "divergence_count": 0, "status": "operational"}

    # Nearest divergence
    nearest = timeline[0]

    # Assess how constrained future paths are
    total_branches = sum(d["branch_count"] for d in timeline)
    avg_reversibility = sum(d["reversibility"] for d in timeline) / len(timeline)

    # Path lock-in: low reversibility = futures are hardening
    if avg_reversibility < 30:
        lock_in_status = "LOCKING IN — paths becoming hard to reverse"
    elif avg_reversibility < 55:
        lock_in_status = "NARROWING — reversal still possible but costly"
    else:
        lock_in_status = "OPEN — futures still highly malleable"

    # Most critical divergence (fastest + lowest reversibility)
    most_critical = min(
        timeline,
        key=lambda d: d["reversibility"] + (
            10 if d["speed"] == "Fast" else
            -10 if d["speed"] == "Slow" else 0
        )
    )

    return {
        "agent": "DivergenceAgent",
        "divergence_count": len(timeline),
        "total_branches": total_branches,
        "avg_reversibility": round(avg_reversibility, 1),
        "path_lock_in_status": lock_in_status,
        "nearest_divergence": {
            "id":           nearest["divergence_id"],
            "timestamp":    nearest["timestamp"],
            "branch_count": nearest["branch_count"],
            "branches":     nearest["branches"],
            "driver":       nearest["primary_driver"],
            "speed":        nearest["speed"],
            "reversibility": nearest["reversibility"],
            "status":       nearest["status"],
        },
        "most_critical_divergence": {
            "id":       most_critical["divergence_id"],
            "timestamp": most_critical["timestamp"],
            "driver":   most_critical["primary_driver"],
            "speed":    most_critical["speed"],
        },
        "divergence_timeline": timeline,
        "status": "operational",
    }
