"""
Neuro-Symbolic Reasoning
=========================

Combines neural learning with symbolic logic for hybrid reasoning.
"""

from .core import (
    NeuroSymbolicModule,
    ReasoningTask,
    ReasoningResult,
    ReasoningMode,
    KnowledgeRepresentation,
    InferenceType
)

from .symbolic_engine import (
    SymbolicReasoner,
    LogicalRule,
    RuleType,
    Fact,
    Predicate,
    UnificationEngine,
    BackwardChainer,
    ForwardChainer
)

from .neural_interface import (
    NeuralInterface,
    NeuralEmbedding,
    PatternLearner,
    FeatureExtractor,
    SimilarityMatcher,
    NeuralPredictor
)

from .knowledge_base import (
    KnowledgeBase,
    KnowledgeGraph,
    Concept,
    ConceptType,
    Triple,
    Ontology,
    TaxonomyBuilder
)

from .abstraction import (
    AbstractionEngine,
    AbstractionLevel,
    ConceptAbstractor,
    PatternAbstractor,
    HierarchyBuilder,
    Generalizer
)

from .grounding import (
    SymbolGrounder,
    GroundingStrategy,
    PerceptualGrounding,
    ContextualGrounding,
    EmbeddingGrounder,
    GroundingResult
)

__all__ = [
    # Core
    'NeuroSymbolicModule',
    'ReasoningTask',
    'ReasoningResult',
    'ReasoningMode',
    'KnowledgeRepresentation',
    'InferenceType',
    
    # Symbolic Engine
    'SymbolicReasoner',
    'LogicalRule',
    'RuleType',
    'Fact',
    'Predicate',
    'UnificationEngine',
    'BackwardChainer',
    'ForwardChainer',
    
    # Neural Interface
    'NeuralInterface',
    'NeuralEmbedding',
    'PatternLearner',
    'FeatureExtractor',
    'SimilarityMatcher',
    'NeuralPredictor',
    
    # Knowledge Base
    'KnowledgeBase',
    'KnowledgeGraph',
    'Concept',
    'ConceptType',
    'Triple',
    'Ontology',
    'TaxonomyBuilder',
    
    # Abstraction
    'AbstractionEngine',
    'AbstractionLevel',
    'ConceptAbstractor',
    'PatternAbstractor',
    'HierarchyBuilder',
    'Generalizer',
    
    # Grounding
    'SymbolGrounder',
    'GroundingStrategy',
    'PerceptualGrounding',
    'ContextualGrounding',
    'EmbeddingGrounder',
    'GroundingResult'
]
