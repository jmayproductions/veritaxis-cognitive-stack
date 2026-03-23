"""Content Authenticity Engine (CAE) v1.0 — Layer 2, M-194. AI detection + deepfake scoring + provenance."""
__version__ = "1.0.0"; __module__ = "content_authenticity"; __layer__ = 2

from .content_authenticity_engine import (
    # Orchestrator
    ContentAuthenticityEngine, create_content_authenticity_engine,
    # Detectors
    AITextDetector, DeepfakeScorer, ProvenanceTracker,
    # Data types
    AITextSignals, DeepfakeSignals, ProvenanceClaim, ProvenanceChain, AuthenticityReport,
    # Enums
    ContentOrigin, AuthenticityRisk, DeepfakeType, ProvenanceTrustLevel,
)

__all__ = [
    "ContentAuthenticityEngine", "create_content_authenticity_engine",
    "AITextDetector", "DeepfakeScorer", "ProvenanceTracker",
    "AITextSignals", "DeepfakeSignals", "ProvenanceClaim", "ProvenanceChain", "AuthenticityReport",
    "ContentOrigin", "AuthenticityRisk", "DeepfakeType", "ProvenanceTrustLevel",
]
