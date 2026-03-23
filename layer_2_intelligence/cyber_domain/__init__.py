"""
Cyber Domain Intelligence Module
Layer 6 — Cyber/Infrastructure Analysis

Source: cyberwar.md

Sub-systems:
    ThreatMatrix     — CPS/SCADA/ICS attack surface scoring per entity
    NarrativeSim     — EdgeNarrativeMesh, TruthChain, SimChain blockchain-style
                       misinformation propagation and counter-narrative simulation
"""

__version__ = "1.0.0"
__module__ = "cyber_domain"
__layer__ = 6

from .threat_matrix import ThreatMatrix, InfrastructureProfile, ThreatScore
from .narrative_sim import NarrativeSim, NarrativeNode, PropagationResult

__all__ = [
    "ThreatMatrix",
    "InfrastructureProfile",
    "ThreatScore",
    "NarrativeSim",
    "NarrativeNode",
    "PropagationResult",
]
