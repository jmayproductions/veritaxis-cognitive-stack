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
