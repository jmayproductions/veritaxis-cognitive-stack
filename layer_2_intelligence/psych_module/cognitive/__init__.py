"""
Cognitive Module for PSYCH_MODULE.

Provides cognitive bias detection, decision analysis,
and reasoning pattern analysis.
"""

from .biases import (
    BiasDetector,
    CognitiveBias,
    BIAS_CATALOG,
    get_bias_by_name,
    list_all_biases,
    get_biases_by_severity,
)

from .decision import (
    DecisionType,
    DecisionState,
    RiskTolerance,
    DecisionOption,
    DecisionContext,
    DecisionAnalysis,
    DecisionAnalyzer,
)

from .reasoning import (
    ReasoningType,
    FallacyType,
    LogicalFallacy,
    ReasoningPattern,
    FALLACY_CATALOG,
    ReasoningAnalyzer,
)

__all__ = [
    # Bias detection
    "BiasDetector",
    "CognitiveBias",
    "BIAS_CATALOG",
    "get_bias_by_name",
    "list_all_biases",
    "get_biases_by_severity",
    # Decision analysis
    "DecisionType",
    "DecisionState",
    "RiskTolerance",
    "DecisionOption",
    "DecisionContext",
    "DecisionAnalysis",
    "DecisionAnalyzer",
    # Reasoning analysis
    "ReasoningType",
    "FallacyType",
    "LogicalFallacy",
    "ReasoningPattern",
    "FALLACY_CATALOG",
    "ReasoningAnalyzer",
]
