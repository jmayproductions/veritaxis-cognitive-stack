"""ForecastAgent — generates probabilistic future scenarios from trajectory + loop modeling."""
from __future__ import annotations
from typing import Any, Dict, List


class ForecastAgent:
    """
    Produces 4 forecast scenarios (baseline, crisis, stabilization, transformation) with probabilities.

    Output keys
    -----------
    scenario_count      : int   — number of scenarios generated
    scenarios           : list  — full scenario details
    most_likely_scenario : dict — highest-probability scenario
    baseline_probability : float — probability of trajectory continuation
    crisis_probability  : float — probability of accelerated decline
    forecast_range      : str   — time horizon coverage
    key_uncertainties   : list  — major unknowns affecting forecasts
    recommendation      : str   — strategic guidance based on scenarios
    """

    def __init__(self, engine) -> None:
        self.engine = engine

    def run(self) -> Dict[str, Any]:
        scenarios = self.engine.generate_forecast_scenarios()

        baseline = next((s for s in scenarios if "Baseline" in s.label), None)
        crisis = next((s for s in scenarios if "Crisis" in s.label), None)

        most_likely = max(scenarios, key=lambda s: s.probability)

        # Extract time horizons
        horizons = set(s.time_horizon for s in scenarios)
        forecast_range = ", ".join(sorted(horizons))

        # Key uncertainties (simplified)
        uncertainties = [
            "Policy intervention timing and effectiveness",
            "Exogenous shocks (economic, geopolitical, technological)",
            "Feedback loop acceleration vs dissipation",
            "Narrative shift velocity",
        ]

        # Recommendation
        if most_likely.label.startswith("Crisis"):
            recommendation = "High-priority intervention required — baseline trajectory unsustainable"
        elif most_likely.label.startswith("Baseline"):
            recommendation = "Monitor closely — current path leads to decline without intervention"
        elif most_likely.label.startswith("Stabilization"):
            recommendation = "Positive signals detected — support stabilization efforts"
        else:
            recommendation = "Prepare for major system reconfiguration"

        scenario_detail = [
            {
                "id":          s.scenario_id,
                "label":       s.label,
                "probability": s.probability,
                "horizon":     s.time_horizon,
                "drivers":     s.key_drivers,
                "confidence_band": s.confidence_band,
            }
            for s in scenarios
        ]

        return {
            "scenario_count":       len(scenarios),
            "scenarios":            scenario_detail,
            "most_likely_scenario": {
                "label":       most_likely.label,
                "probability": most_likely.probability,
            },
            "baseline_probability": baseline.probability if baseline else 0.0,
            "crisis_probability":   crisis.probability if crisis else 0.0,
            "forecast_range":       forecast_range,
            "key_uncertainties":    uncertainties,
            "recommendation":       recommendation,
        }
