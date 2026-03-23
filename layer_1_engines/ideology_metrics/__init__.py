"""Ideology Metrics Engine (IME) v1.0 — Layer 1, M-174. 27 probabilistic ideology variants."""
__version__ = "1.0.0"; __module__ = "ideology_metrics"; __layer__ = 1

from .ideology_metrics_engine import (
    IdeologyMetricsEngine, create_ideology_metrics_engine,
    BayesianPoliticalClassifier, MCMCIdeologyEstimator,
    SNAIdeologyMapper, EntropyIdeologyScorer, InfluenceIdeologyMapper,
    # Phase 25-B Group 1: Graph-based analyzers
    IdeologyGraphMetrics, GraphTheoryIdeologyMetrics, FlowBasedIdeologyMetrics,
    IdeologyVector, EnsembleResult,
    VotingRecord, SpeechCorpus, NetworkEdge,
    # Phase 25-B Group 1: Graph input types
    BeliefNode, BeliefEdge, GraphInput,
    IdeologyDimension,
)
__all__ = [
    "IdeologyMetricsEngine", "create_ideology_metrics_engine",
    "BayesianPoliticalClassifier", "MCMCIdeologyEstimator",
    "SNAIdeologyMapper", "EntropyIdeologyScorer", "InfluenceIdeologyMapper",
    # Phase 25-B Group 1: Graph-based analyzers
    "IdeologyGraphMetrics", "GraphTheoryIdeologyMetrics", "FlowBasedIdeologyMetrics",
    "IdeologyVector", "EnsembleResult",
    "VotingRecord", "SpeechCorpus", "NetworkEdge",
    # Phase 25-B Group 1: Graph input types
    "BeliefNode", "BeliefEdge", "GraphInput",
    "IdeologyDimension",
]
