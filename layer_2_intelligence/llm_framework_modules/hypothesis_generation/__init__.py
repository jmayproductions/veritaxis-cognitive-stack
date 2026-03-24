"""
Hypothesis Generation & Testing
================================

AI-driven hypothesis formulation, counterfactual reasoning,
and scenario simulation.
"""

from .core import (
    HypothesisGenerationModule,
    Hypothesis,
    HypothesisStatus,
    HypothesisPriority,
    Evidence,
    EvidenceType,
    SupportLevel
)

from .generator import (
    HypothesisGenerator,
    GenerationStrategy,
    HypothesisTemplate,
    ObservationAnalyzer,
    PatternRecognizer,
    AnomalyHypothesizer
)

from .testing import (
    HypothesisTester,
    TestMethod,
    TestResult,
    ExperimentDesign,
    TestPlan,
    ValidationFramework,
    StatisticalValidator,
    ABTestValidator
)

from .counterfactual import (
    CounterfactualReasoner,
    CounterfactualScenario,
    CausalModel,
    InterventionEffect,
    AlternativeOutcome,
    WhatIfAnalyzer
)

from .scenario_simulation import (
    ScenarioSimulator,
    Scenario,
    SimulationResult,
    ParameterSpace,
    OutcomeDistribution,
    MonteCarloSimulator,
    SensitivityAnalyzer
)

from .bayesian_update import (
    BayesianUpdater,
    PriorDistribution,
    PosteriorDistribution,
    BeliefState,
    EvidenceUpdate,
    ConfidenceInterval,
    BayesianNetwork
)

__all__ = [
    # Core
    'HypothesisGenerationModule',
    'Hypothesis',
    'HypothesisStatus',
    'HypothesisPriority',
    'Evidence',
    'EvidenceType',
    'SupportLevel',
    
    # Generator
    'HypothesisGenerator',
    'GenerationStrategy',
    'HypothesisTemplate',
    'ObservationAnalyzer',
    'PatternRecognizer',
    'AnomalyHypothesizer',
    
    # Testing
    'HypothesisTester',
    'TestMethod',
    'TestResult',
    'ExperimentDesign',
    'TestPlan',
    'ValidationFramework',
    'StatisticalValidator',
    'ABTestValidator',
    
    # Counterfactual Reasoning
    'CounterfactualReasoner',
    'CounterfactualScenario',
    'CausalModel',
    'InterventionEffect',
    'AlternativeOutcome',
    'WhatIfAnalyzer',
    
    # Scenario Simulation
    'ScenarioSimulator',
    'Scenario',
    'SimulationResult',
    'ParameterSpace',
    'OutcomeDistribution',
    'MonteCarloSimulator',
    'SensitivityAnalyzer',
    
    # Bayesian Update
    'BayesianUpdater',
    'PriorDistribution',
    'PosteriorDistribution',
    'BeliefState',
    'EvidenceUpdate',
    'ConfidenceInterval',
    'BayesianNetwork'
]
