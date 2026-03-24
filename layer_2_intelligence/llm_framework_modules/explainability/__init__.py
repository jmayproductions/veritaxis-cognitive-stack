"""
Explainability & Interpretability
==================================

Make AI reasoning transparent and understandable.

This module provides:
- Explanation generation for decisions and predictions
- Feature attribution and importance
- Decision path tracing and visualization
- Counterfactual explanations (what-if scenarios)
- Model interpretability methods
- Human-readable explanations
"""

from .core import (
    ExplainabilityModule,
    Explanation,
    ExplanationType,
    ExplanationLevel,
    ExplanationRequest,
    ExplanationResult
)

from .attribution import (
    AttributionMethod,
    FeatureAttribution,
    ImportanceScore,
    AttributionAnalyzer,
    SHAP,
    LIME,
    IntegratedGradients
)

from .decision_trace import (
    DecisionTracer,
    DecisionPath,
    DecisionNode,
    PathStep,
    TraceVisualizer,
    ExecutionTrace
)

from .counterfactual import (
    CounterfactualGenerator,
    CounterfactualExplanation,
    ContrastiveExplanation,
    MinimalChange,
    AlternativeScenario
)

from .natural_language import (
    NaturalLanguageExplainer,
    ExplanationTemplate,
    TemplateType,
    TextGenerator,
    ExplanationStyle,
    Simplifier
)

from .visualization import (
    ExplanationVisualizer,
    VisualizationType,
    DecisionTree,
    FeatureMap,
    SaliencyMap,
    AttentionVisualization
)

__all__ = [
    # Core
    'ExplainabilityModule',
    'Explanation',
    'ExplanationType',
    'ExplanationLevel',
    'ExplanationRequest',
    'ExplanationResult',
    
    # Attribution
    'AttributionMethod',
    'FeatureAttribution',
    'ImportanceScore',
    'AttributionAnalyzer',
    'SHAP',
    'LIME',
    'IntegratedGradients',
    
    # Decision Trace
    'DecisionTracer',
    'DecisionPath',
    'DecisionNode',
    'PathStep',
    'TraceVisualizer',
    'ExecutionTrace',
    
    # Counterfactual
    'CounterfactualGenerator',
    'CounterfactualExplanation',
    'ContrastiveExplanation',
    'MinimalChange',
    'AlternativeScenario',
    
    # Natural Language
    'NaturalLanguageExplainer',
    'ExplanationTemplate',
    'TemplateType',
    'TextGenerator',
    'ExplanationStyle',
    'Simplifier',
    
    # Visualization
    'ExplanationVisualizer',
    'VisualizationType',
    'DecisionTree',
    'FeatureMap',
    'SaliencyMap',
    'AttentionVisualization'
]
