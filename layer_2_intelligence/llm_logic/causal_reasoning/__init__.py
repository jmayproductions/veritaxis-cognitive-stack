"""
Causal Reasoning & Intervention
================================

Understand cause-effect relationships and predict intervention outcomes.
"""

from .core import (
    CausalReasoningModule,
    CausalModel,
    CausalVariable,
    VariableType,
    CausalRelationship,
    RelationshipType,
    InterventionResult
)

from .graph_builder import (
    CausalGraphBuilder,
    CausalGraph,
    GraphNode,
    CausalEdge,
    EdgeStrength,
    DirectedAcyclicGraph,
    PathFinder
)

from .intervention import (
    InterventionEngine,
    Intervention,
    InterventionType,
    DoOperator,
    CounterfactualAnalyzer,
    TreatmentEffect,
    EffectEstimator
)

from .discovery import (
    CausalDiscovery,
    DiscoveryAlgorithm,
    ConstraintBasedDiscovery,
    ScoreBasedDiscovery,
    IndependenceTest,
    ConditionalIndependence
)

from .inference import (
    CausalInference,
    InferenceMethod,
    PearlInference,
    ProbabilisticInference,
    BayesianInference,
    StructuralEquation
)

from .confounding import (
    ConfoundingAnalyzer,
    Confounder,
    ConfounderType,
    BackdoorCriterion,
    FrontdoorCriterion,
    AdjustmentSet
)

__all__ = [
    # Core
    'CausalReasoningModule',
    'CausalModel',
    'CausalVariable',
    'VariableType',
    'CausalRelationship',
    'RelationshipType',
    'InterventionResult',
    
    # Graph Builder
    'CausalGraphBuilder',
    'CausalGraph',
    'GraphNode',
    'CausalEdge',
    'EdgeStrength',
    'DirectedAcyclicGraph',
    'PathFinder',
    
    # Intervention
    'InterventionEngine',
    'Intervention',
    'InterventionType',
    'DoOperator',
    'CounterfactualAnalyzer',
    'TreatmentEffect',
    'EffectEstimator',
    
    # Discovery
    'CausalDiscovery',
    'DiscoveryAlgorithm',
    'ConstraintBasedDiscovery',
    'ScoreBasedDiscovery',
    'IndependenceTest',
    'ConditionalIndependence',
    
    # Inference
    'CausalInference',
    'InferenceMethod',
    'PearlInference',
    'ProbabilisticInference',
    'BayesianInference',
    'StructuralEquation',
    
    # Confounding
    'ConfoundingAnalyzer',
    'Confounder',
    'ConfounderType',
    'BackdoorCriterion',
    'FrontdoorCriterion',
    'AdjustmentSet'
]
