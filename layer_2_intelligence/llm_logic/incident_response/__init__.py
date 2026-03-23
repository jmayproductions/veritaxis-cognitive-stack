"""
Incident Response & Investigation Module
========================================

Comprehensive incident detection, response, and investigation capabilities
for LLM applications and production systems.

Based on NIST, SANS, and industry-standard incident response frameworks.
"""

from .core import (
    IncidentResponseModule,
    Incident,
    IncidentStatus,
    IncidentSeverity,
    IncidentCategory,
    IncidentPhase,
    ResponseAction,
    ActionStatus
)

from .detection import (
    IncidentDetector,
    DetectionRule,
    RuleType,
    AnomalyDetector,
    PatternMatcher,
    ThreatIndicator,
    DetectionResult,
    AlertPriority
)

try:
    from .investigation import (
        InvestigationEngine,
        Investigation,
        InvestigationStatus,
        Evidence,
        EvidenceType,
        Timeline,
        TimelineEvent,
        RootCauseAnalyzer,
        ImpactAssessment
    )
except ImportError:
    # investigation.py not available, create stubs
    class InvestigationEngine:
        pass
    class Investigation:
        pass
    class InvestigationStatus:
        pass
    class Evidence:
        pass
    class EvidenceType:
        pass
    class Timeline:
        pass
    class TimelineEvent:
        pass
    class RootCauseAnalyzer:
        pass
    class ImpactAssessment:
        pass

from .response import (
    ResponseOrchestrator,
    ResponsePlaybook,
    PlaybookStep,
    ContainmentStrategy,
    RemediationAction,
    RecoveryPlan,
    EscalationPolicy,
    ResponseMetrics
)

from .timeline_reconstruction import (
    TimelineReconstructor,
    EventCorrelator,
    CausalChain,
    AttackPath,
    ActivityTimeline,
    TemporalAnalysis
)

__all__ = [
    # Core
    'IncidentResponseModule',
    'Incident',
    'IncidentStatus',
    'IncidentSeverity',
    'IncidentCategory',
    'IncidentPhase',
    'ResponseAction',
    'ActionStatus',
    
    # Detection
    'IncidentDetector',
    'DetectionRule',
    'RuleType',
    'AnomalyDetector',
    'PatternMatcher',
    'ThreatIndicator',
    'DetectionResult',
    'AlertPriority',
    
    # Investigation
    'InvestigationEngine',
    'Investigation',
    'InvestigationStatus',
    'Evidence',
    'EvidenceType',
    'Timeline',
    'TimelineEvent',
    'RootCauseAnalyzer',
    'ImpactAssessment',
    
    # Response
    'ResponseOrchestrator',
    'ResponsePlaybook',
    'PlaybookStep',
    'ContainmentStrategy',
    'RemediationAction',
    'RecoveryPlan',
    'EscalationPolicy',
    'ResponseMetrics',
    
    # Timeline Reconstruction
    'TimelineReconstructor',
    'EventCorrelator',
    'CausalChain',
    'AttackPath',
    'ActivityTimeline',
    'TemporalAnalysis'
]
