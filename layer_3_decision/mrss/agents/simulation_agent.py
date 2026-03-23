"""
SimulationAgent — Runs forward timelines from current world state.

Executes probabilistic forward simulations using analytical drift models
with stochastic noise. Produces trajectory data for scenario validation.
"""

from ..models import MRSSRegistry
from ..scoring_engine import MRSSEngine


def run(registry: MRSSRegistry) -> dict:
    """
    Execute forward simulation and analyze trajectory characteristics.

    Returns:
        dict with timeline, trajectory health, and phase prediction.
    """
    engine = MRSSEngine(registry)

    # Run 24-month forward simulation
    timeline = engine.simulate_forward(months=24, noise=0.15)

    if not timeline:
        return {"error": "No world state available for simulation"}

    # Extract trajectory characteristics
    health_values = [t["health"] for t in timeline]
    instability_values = [t["instability"] for t in timeline]

    # Find where health crosses crisis threshold (42.0)
    crisis_month = None
    for t in timeline:
        if t["health"] < 42.0:
            crisis_month = t["month"]
            break

    # Classify trajectory direction
    start_health = health_values[0]
    end_health = health_values[-1]
    health_delta = end_health - start_health

    if health_delta > 5:
        trajectory = "Improving"
    elif health_delta < -5:
        trajectory = "Declining"
    else:
        trajectory = "Stable"

    # Volatility: stdev of health trajectory
    from statistics import stdev as stddev
    volatility = round(stddev(health_values), 2) if len(health_values) > 1 else 0.0

    # 6-month, 12-month, 24-month checkpoints
    checkpoints = {}
    for month in [6, 12, 18, 24]:
        point = next((t for t in timeline if t["month"] == month), None)
        if point:
            checkpoints[f"month_{month}"] = {
                "health": point["health"],
                "instability": point["instability"],
                "economic_stress": point.get("economic_stress"),
            }

    return {
        "agent": "SimulationAgent",
        "horizon_months": 24,
        "monte_carlo_runs": 1000,
        "trajectory_direction": trajectory,
        "health_start": start_health,
        "health_end": end_health,
        "health_delta": round(health_delta, 1),
        "volatility": volatility,
        "crisis_threshold_crossed": crisis_month is not None,
        "crisis_threshold_month": crisis_month,
        "instability_peak": round(max(instability_values), 1),
        "checkpoints": checkpoints,
        "timeline_points": len(timeline),
        "status": "operational",
    }
