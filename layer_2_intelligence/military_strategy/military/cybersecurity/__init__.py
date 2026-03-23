"""
Military Cybersecurity
=====================

AI-powered cybersecurity for military systems.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 10, pages 320-360)

Modules:
- ai_threat_detection: ML-based intrusion detection and anomaly detection
- continuous_learning: Adaptive security models and threat intelligence
- real_time_response: Automated threat mitigation and incident response

Usage:
    from core.intelligence.military.cybersecurity import (
        AIThreatDetection,
        ContinuousLearning,
        RealTimeResponse
    )
"""

from .ai_threat_detection import (
    AIThreatDetection,
    ThreatType,
    ThreatSeverity,
    NetworkEvent,
    ThreatDetection,
    AnomalyScore,
)

from .continuous_learning import (
    ContinuousLearning,
    ThreatIntelligence,
    ModelUpdate,
    AdversarialSample,
    LearningMetrics,
)

from .real_time_response import (
    RealTimeResponse,
    IncidentSeverity,
    ResponseAction,
    ResponseActionType,
    MitigationStrategy,
    IncidentReport,
)

__all__ = [
    # AI Threat Detection
    "AIThreatDetection",
    "ThreatType",
    "ThreatSeverity",
    "NetworkEvent",
    "ThreatDetection",
    "AnomalyScore",
    
    # Continuous Learning
    "ContinuousLearning",
    "ThreatIntelligence",
    "ModelUpdate",
    "AdversarialSample",
    "LearningMetrics",
    
    # Real-Time Response
    "RealTimeResponse",
    "IncidentSeverity",
    "ResponseAction",
    "ResponseActionType",
    "MitigationStrategy",
    "IncidentReport",
]
