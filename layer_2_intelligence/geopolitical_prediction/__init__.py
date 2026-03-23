"""
Geopolitical Prediction Engine (GPE) v1.0
Layer 2 Intelligence — Stack AB (terminal stage)
Spec: MODULE_REGISTRY.md M-182, veritlogicaddon1.md
"""
__version__ = "1.0.0"; __module__ = "geopolitical_prediction"; __layer__ = 2

from .geopolitical_prediction_engine import (
    GeopoliticalPredictionEngine, create_gpe,
    GeopoliticalMDPEngine, GeopoliticalPOMDPEngine,
    BayesianForeignPolicyPredictor,
    IsraelPolicyMDP, USPolicyMDP, IranPolicyMDP,
    BRICSBlockMDP, EUBlockMDP,
    CountrySpecificCPT,
    MDPPolicy, GeopoliticalPOMDPResult,
    GeopoliticalAction, GeopoliticalState,
    COUNTRY_CPTS, COUNTRY_MDP_REGISTRY,
)

__all__ = [
    "GeopoliticalPredictionEngine", "create_gpe",
    "GeopoliticalMDPEngine", "GeopoliticalPOMDPEngine",
    "BayesianForeignPolicyPredictor",
    "IsraelPolicyMDP", "USPolicyMDP", "IranPolicyMDP",
    "BRICSBlockMDP", "EUBlockMDP",
    "CountrySpecificCPT",
    "MDPPolicy", "GeopoliticalPOMDPResult",
    "GeopoliticalAction", "GeopoliticalState",
    "COUNTRY_CPTS", "COUNTRY_MDP_REGISTRY",
]
