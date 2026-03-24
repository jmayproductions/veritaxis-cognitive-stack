"""
Behavioral Analysis Module
===========================

Comprehensive multimodal behavioral analysis for detecting deception,
emotional states, stress indicators, and nonverbal communication patterns.

Based on "The Dictionary of Body Language" by Joe Navarro (FBI) and
scientific research in kinesics, FACS, voice stress analysis, and forensic psychology.

Supports analysis of:
- Criminal suspects
- Witnesses
- Politicians
- Business executives
- Informants
- Any subject requiring behavioral assessment

Author: Veritaxis Framework
Date: November 4, 2025
"""

from .body_language_analyzer import (
    BodyLanguageAnalyzer,
    BodyLanguageCue,
    EmotionalState,
    DeceptionIndicator,
    CulturalContext,
    BehaviorCategory,
    BehaviorCluster
)

from .micro_expression_detector import (
    MicroExpressionDetector,
    MicroExpression,
    FacialExpression,
    ExpressionIntensity,
    FACS_ActionUnit
)

from .voice_stress_analyzer import (
    VoiceStressAnalyzer,
    VoiceMetrics,
    StressLevel,
    DeceptionVoiceMarkers,
    BaselineVoiceProfile
)

from .multimodal_deception_detector import (
    MultimodalDeceptionDetector,
    DeceptionScore,
    DeceptionEvidence,
    InterviewAnalysis,
    DeceptionConfidence,
    SubjectType
)

from .baseline_profiler import (
    BaselineProfiler,
    BaselineProfile,
    DeviationDetector,
    BehavioralFingerprint
)

from .political_analysis import (
    PoliticalBehaviorAnalyzer,
    RhetoricAnalyzer,
    PersuasionTactics,
    PublicSpeakingMetrics,
    PoliticalDeceptionPattern,
    RhetoricDevice
)

__all__ = [
    # Body Language Analysis
    'BodyLanguageAnalyzer',
    'BodyLanguageCue',
    'EmotionalState',
    'DeceptionIndicator',
    'CulturalContext',
    'BehaviorCategory',
    'BehaviorCluster',
    
    # Micro-Expression Detection
    'MicroExpressionDetector',
    'MicroExpression',
    'FacialExpression',
    'ExpressionIntensity',
    'FACS_ActionUnit',
    
    # Voice Stress Analysis
    'VoiceStressAnalyzer',
    'VoiceMetrics',
    'StressLevel',
    'DeceptionVoiceMarkers',
    'BaselineVoiceProfile',
    
    # Multimodal Integration
    'MultimodalDeceptionDetector',
    'DeceptionScore',
    'DeceptionEvidence',
    'InterviewAnalysis',
    'DeceptionConfidence',
    'SubjectType',
    
    # Baseline Profiling
    'BaselineProfiler',
    'BaselineProfile',
    'DeviationDetector',
    'BehavioralFingerprint',
    
    # Political Analysis
    'PoliticalBehaviorAnalyzer',
    'RhetoricAnalyzer',
    'PersuasionTactics',
    'PublicSpeakingMetrics',
    'PoliticalDeceptionPattern',
    'RhetoricDevice'
]

# Version
__version__ = '1.0.0'
