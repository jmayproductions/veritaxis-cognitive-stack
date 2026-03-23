"""
Knowledge Representation & Reasoning Module
============================================

Formal knowledge structures and reasoning mechanisms.

This module provides:
- Ontologies and taxonomies
- Knowledge graphs
- Semantic networks
- Logic-based reasoning
- Rule engines
- Inference mechanisms
"""

from .core import (
    KnowledgeRepresentationModule,
    KnowledgeBase,
    KnowledgeType,
    KnowledgeSource,
    KnowledgeEntry,
    KnowledgeQuery
)

from .ontology import (
    Ontology,
    Concept,
    ConceptType,
    Relationship,
    RelationType,
    Taxonomy,
    OntologyBuilder
)

from .knowledge_graph import (
    KnowledgeGraph,
    Entity,
    EntityType,
    Triple,
    GraphQuery,
    GraphTraversal,
    PathFinder
)

from .semantic_network import (
    SemanticNetwork,
    SemanticNode,
    SemanticLink,
    LinkType,
    NetworkBuilder,
    ActivationSpread
)

from .logic_system import (
    LogicSystem,
    LogicType,
    Proposition,
    Predicate,
    LogicalOperator,
    InferenceRule,
    Reasoner
)

from .rule_engine import (
    RuleEngine,
    Rule,
    RuleType,
    Condition,
    Action,
    RuleEvaluator,
    ConflictResolver
)

__all__ = [
    # Core
    'KnowledgeRepresentationModule',
    'KnowledgeBase',
    'KnowledgeType',
    'KnowledgeSource',
    'KnowledgeEntry',
    'KnowledgeQuery',
    
    # Ontology
    'Ontology',
    'Concept',
    'ConceptType',
    'Relationship',
    'RelationType',
    'Taxonomy',
    'OntologyBuilder',
    
    # Knowledge Graph
    'KnowledgeGraph',
    'Entity',
    'EntityType',
    'Triple',
    'GraphQuery',
    'GraphTraversal',
    'PathFinder',
    
    # Semantic Network
    'SemanticNetwork',
    'SemanticNode',
    'SemanticLink',
    'LinkType',
    'NetworkBuilder',
    'ActivationSpread',
    
    # Logic System
    'LogicSystem',
    'LogicType',
    'Proposition',
    'Predicate',
    'LogicalOperator',
    'InferenceRule',
    'Reasoner',
    
    # Rule Engine
    'RuleEngine',
    'Rule',
    'RuleType',
    'Condition',
    'Action',
    'RuleEvaluator',
    'ConflictResolver'
]
