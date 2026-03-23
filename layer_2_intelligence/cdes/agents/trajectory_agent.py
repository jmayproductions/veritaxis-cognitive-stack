"""TrajectoryAgent — computes Civilizational Trajectory Vectors (CTV) across all dimensions."""
from __future__ import annotations
from typing import Any, Dict, List


class TrajectoryAgent:
    """
    Produces velocity + direction for all 6 dimensions, identifies fastest changes.

    Output keys
    -----------
    trajectory_count   : int   — number of dimensions tracked
    average_velocity   : float — mean absolute velocity across dimensions
    declining_dims     : list  — dimensions with negative velocity
    rising_dims        : list  — dimensions with positive velocity
    fastest_decline    : str   — dimension declining fastest
    fastest_rise       : str   — dimension rising fastest
    trajectories       : dict  — full trajectory detail per dimension
    system_momentum    : str   — overall system direction assessment
    """

    def __init__(self, engine) -> None:
        self.engine = engine

    def run(self) -> Dict[str, Any]:
        trajectories = self.engine.registry.trajectories

        declining = [dim for dim, tv in trajectories.items() if tv.velocity < 0]
        rising = [dim for dim, tv in trajectories.items() if tv.velocity > 0]

        avg_velocity = sum(abs(tv.velocity) for tv in trajectories.values()) / len(trajectories) if trajectories else 0.0

        fastest_decline = min(trajectories.items(), key=lambda x: x[1].velocity)[0] if declining else None
        fastest_rise = max(trajectories.items(), key=lambda x: x[1].velocity)[0] if rising else None

        # System momentum: more declining than rising = negative momentum
        if len(declining) > len(rising):
            momentum = "negative (more dimensions declining)"
        elif len(rising) > len(declining):
            momentum = "positive (more dimensions rising)"
        else:
            momentum = "mixed (balanced)"

        trajectory_detail = {
            dim: {
                "velocity":   tv.velocity,
                "direction":  tv.direction.value,
                "confidence": tv.confidence,
            }
            for dim, tv in trajectories.items()
        }

        return {
            "trajectory_count":  len(trajectories),
            "average_velocity":  round(avg_velocity, 2),
            "declining_dims":    declining,
            "rising_dims":       rising,
            "fastest_decline":   fastest_decline,
            "fastest_rise":      fastest_rise,
            "trajectories":      trajectory_detail,
            "system_momentum":   momentum,
        }
