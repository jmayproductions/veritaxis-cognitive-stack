"""
Forensic Dentistry Package
===========================

Comprehensive dental forensics system for victim identification,
bite mark analysis, age estimation, and dental record comparison.

Modules:
- dental_identification: Victim identification through dental records
- bite_mark_analysis: Bite mark pattern analysis and comparison
- age_estimation: Age estimation from dental development
- dental_comparison: Automated dental record matching

Based on forensic dentistry standards and practices.
"""

from .dental_identification import (
    DentalIdentificationEngine,
    DentalRecord,
    ToothChart,
    DentalFeature,
    IdentificationMatch,
)

from .bite_mark_analysis import (
    BiteMarkAnalyzer,
    BiteMarkPattern,
    BiteMarkComparison,
    BiteMarkEvidence,
    PatternMatch,
)

from .age_estimation import (
    AgeEstimator,
    ToothDevelopment,
    DentalAge,
    AgeRange,
    EstimationMethod,
)

from .dental_comparison import (
    DentalComparisonEngine,
    ComparisonScore,
    MatchCriteria,
    ComparisonResult,
    RecordPair,
)

__all__ = [
    # Dental Identification
    "DentalIdentificationEngine",
    "DentalRecord",
    "ToothChart",
    "DentalFeature",
    "IdentificationMatch",
    
    # Bite Mark Analysis
    "BiteMarkAnalyzer",
    "BiteMarkPattern",
    "BiteMarkComparison",
    "BiteMarkEvidence",
    "PatternMatch",
    
    # Age Estimation
    "AgeEstimator",
    "ToothDevelopment",
    "DentalAge",
    "AgeRange",
    "EstimationMethod",
    
    # Dental Comparison
    "DentalComparisonEngine",
    "ComparisonScore",
    "MatchCriteria",
    "ComparisonResult",
    "RecordPair",
]
