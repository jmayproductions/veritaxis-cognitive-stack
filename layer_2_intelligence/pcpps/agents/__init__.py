"""pcpps/agents/__init__.py — PCPPS agent swarm exports."""
from .signal_agent import SignalAgent
from .convergence_agent import ConvergenceAgent
from .positioning_agent import PositioningAgent
from .forecast_agent import ForecastAgent
from .beneficiary_forecast_agent import BeneficiaryForecastAgent
from .stress_agent import StressAgent

AGENTS = {
    SignalAgent.KEY:               SignalAgent,
    ConvergenceAgent.KEY:          ConvergenceAgent,
    PositioningAgent.KEY:          PositioningAgent,
    ForecastAgent.KEY:             ForecastAgent,
    BeneficiaryForecastAgent.KEY:  BeneficiaryForecastAgent,
    StressAgent.KEY:               StressAgent,
}

__all__ = [
    "SignalAgent",
    "ConvergenceAgent",
    "PositioningAgent",
    "ForecastAgent",
    "BeneficiaryForecastAgent",
    "StressAgent",
    "AGENTS",
]
