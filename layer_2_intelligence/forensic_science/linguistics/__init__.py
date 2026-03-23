"""
Forensic Linguistics
====================

Complete system for forensic linguistic analysis.

Applications:
- Authorship attribution and comparison
- Threat assessment and credibility
- Linguistic profiling
- Stylometry and writing style analysis

Modules:
- authorship_analysis: Author identification and comparison
- threat_assessment: Threat level and credibility evaluation
- stylometry: Quantitative writing style analysis
- linguistic_profiling: Demographic and psychological profiling

Usage:
    from core.intelligence.forensics.linguistics import (
        AuthorshipAnalyzer,
        ThreatAssessor,
        StylometryEngine,
        LinguisticProfiler,
    )
"""

__all__ = [
    # Authorship
    "AuthorshipAnalyzer",
    "AuthorshipComparison",
    "TextSample",
    
    # Threat Assessment
    "ThreatAssessor",
    "ThreatAnalysis",
    "ThreatLevel",
    
    # Stylometry
    "StylometryEngine",
    "StyleProfile",
    "StyleComparison",
    
    # Profiling
    "LinguisticProfiler",
    "LinguisticProfile",
    "ProfileFeatures",
]

# Import when modules are created
try:
    from .authorship_analysis import (
        AuthorshipAnalyzer,
        AuthorshipComparison,
        TextSample,
    )
    from .threat_assessment import (
        ThreatAssessor,
        ThreatAnalysis,
        ThreatLevel,
    )
    from .stylometry import (
        StylometryEngine,
        StyleProfile,
        StyleComparison,
    )
    from .linguistic_profiling import (
        LinguisticProfiler,
        LinguisticProfile,
        ProfileFeatures,
    )
except ImportError:
    pass
