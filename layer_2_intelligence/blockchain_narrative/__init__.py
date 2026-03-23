"""Blockchain Narrative Simulation (BNS) v1.0 — Layer 2, M-187. Provenance + multi-actor simulation."""
__version__ = "1.0.0"; __module__ = "blockchain_narrative"; __layer__ = 2

from .blockchain_narrative_engine import (
    # Orchestrator
    BlockchainNarrativeSimulator, create_blockchain_narrative_simulator,
    # Chain
    GeoNarrativeChain, NarrativeBlock, ChainVerificationResult,
    # Simulation
    SimChain, SimActor, SimStep, SimResult,
    # Data types
    BNSResult,
    # Enums
    NarrativeEventType, ActorType, SimulationOutcome,
)

__all__ = [
    "BlockchainNarrativeSimulator", "create_blockchain_narrative_simulator",
    "GeoNarrativeChain", "NarrativeBlock", "ChainVerificationResult",
    "SimChain", "SimActor", "SimStep", "SimResult",
    "BNSResult",
    "NarrativeEventType", "ActorType", "SimulationOutcome",
]
