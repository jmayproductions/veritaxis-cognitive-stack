"""StateAgent — builds Civilizational State Model (CSM) from current snapshot."""
from __future__ import annotations
from typing import Any, Dict


class StateAgent:
    """
    Produces a comprehensive CSM snapshot with all 6 dimensions, phase, and key markers.

    Output keys
    -----------
    timestamp           : str   — snapshot timestamp
    aggregate_health    : float — 0–100 composite across dimensions
    phase               : str   — current cultural phase
    dimension_scores    : dict  — all 6 dimension scores
    dominant_narratives : list  — current narrative landscape
    key_institutions    : list  — power-holding institutions
    power_centers       : list  — loci of influence
    tech_markers        : list  — significant technological states
    snapshot_quality    : str   — data completeness assessment
    """

    def __init__(self, engine) -> None:
        self.engine = engine

    def run(self) -> Dict[str, Any]:
        state = self.engine.current_state()

        # Assess snapshot quality (all dimensions present?)
        expected_dims = 6
        actual_dims = len(state.dimension_scores)
        quality = "complete" if actual_dims == expected_dims else f"partial ({actual_dims}/{expected_dims})"

        return {
            "timestamp":           state.timestamp,
            "aggregate_health":    state.aggregate_health,
            "phase":               state.phase.value,
            "dimension_scores":    state.dimension_scores,
            "dominant_narratives": state.dominant_narratives,
            "key_institutions":    state.key_institutions,
            "power_centers":       state.power_centers,
            "tech_markers":        state.technological_markers,
            "snapshot_quality":    quality,
        }
