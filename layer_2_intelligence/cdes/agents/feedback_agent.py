"""FeedbackAgent — maps system feedback loops via Feedback Loop Engine (FLE)."""
from __future__ import annotations
from typing import Any, Dict, List


class FeedbackAgent:
    """
    Identifies reinforcing, balancing, and oscillating loops, assesses system stability.

    Output keys
    -----------
    loop_count          : int   — total feedback loops identified
    reinforcing_count   : int   — loops amplifying change
    balancing_count     : int   — loops stabilizing system
    oscillating_count   : int   — loops creating cycles
    dominant_loops      : list  — top-3 by strength
    system_stability    : float — 0–100 (high = stable)
    stability_assessment : str  — interpreted stability state
    critical_loops      : list  — loops with strength > 0.75
    """

    def __init__(self, engine) -> None:
        self.engine = engine

    def run(self) -> Dict[str, Any]:
        analysis = self.engine.compute_feedback_analysis()
        loops = list(self.engine.registry.feedback_loops.values())

        # Flag critical loops (very strong)
        critical = [loop.label for loop in loops if loop.strength > 0.75]

        # Stability assessment
        if analysis.system_stability > 70:
            stability_assessment = "High stability — balancing forces dominate"
        elif analysis.system_stability > 40:
            stability_assessment = "Moderate stability — mixed forces"
        else:
            stability_assessment = "Low stability — reinforcing loops risk runaway dynamics"

        return {
            "loop_count":            analysis.loop_count,
            "reinforcing_count":     analysis.reinforcing_count,
            "balancing_count":       analysis.balancing_count,
            "oscillating_count":     analysis.oscillating_count,
            "dominant_loops":        analysis.dominant_loops,
            "system_stability":      analysis.system_stability,
            "stability_assessment":  stability_assessment,
            "critical_loops":        critical,
        }
