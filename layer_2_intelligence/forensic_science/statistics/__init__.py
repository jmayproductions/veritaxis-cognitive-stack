"""
Forensic Statistics
===================

Complete statistical framework for forensic evidence analysis.

Based on "Handbook of Forensic Statistics" (Banks, Kafadar, Kaye, Tackett)

Key concepts:
- Likelihood ratios and weight of evidence
- Bayesian inference for forensic comparisons
- Error rate estimation and validation
- Match probability calculations
- Statistical significance in forensic context

Modules:
- likelihood_ratio: LR calculation and interpretation
- bayesian_inference: Prior/posterior probability updates
- error_analysis: Type I/II errors, validation metrics
- match_probability: Random match probability estimation

Usage:
    from core.intelligence.forensics.statistics import (
        LikelihoodRatioCalculator,
        BayesianInference,
        ErrorAnalyzer,
        MatchProbabilityCalculator,
    )
"""

__all__ = [
    # Likelihood Ratio
    "LikelihoodRatioCalculator",
    "LRResult",
    "EvidenceWeight",
    
    # Bayesian
    "BayesianInference",
    "PriorPosterior",
    "BayesianUpdate",
    
    # Error Analysis
    "ErrorAnalyzer",
    "ErrorRates",
    "ValidationMetrics",
    
    # Match Probability
    "MatchProbabilityCalculator",
    "MatchProbability",
    "PopulationFrequency",
]

# Modules now created - import all
from .likelihood_ratio import (
    LikelihoodRatioCalculator,
    LRResult,
    EvidenceWeight,
    EvidenceStrength,
)

from .bayesian_inference import (
    BayesianInference,
    PriorPosterior,
    BayesianUpdate,
)

from .error_analysis import (
    ErrorAnalyzer,
    ErrorRates,
    ValidationMetrics,
    ErrorType,
    ValidationLevel,
)

from .match_probability import (
    MatchProbabilityCalculator,
    MatchProbability,
    PopulationFrequency,
    PopulationType,
    MatchType,
)
