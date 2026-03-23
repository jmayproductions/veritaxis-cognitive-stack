"""
Query Understanding Module

Provides intelligent query analysis and understanding:
- Intent detection (fact-seeking, how-to, comparison, etc.)
- Query decomposition (break complex queries into sub-queries)
- Ambiguity resolution
- Query routing (select best strategy per intent)
- Entity extraction from queries
- Query rewriting and normalization
- Multi-intent handling

Components:
- QueryUnderstanding: Main orchestrator
- IntentClassifier: Detect query intent
- QueryDecomposer: Break complex queries
- AmbiguityResolver: Handle unclear queries
- QueryRouter: Route to best retrieval strategy
- EntityRecognizer: Extract query entities

Architecture:
    Query → Intent Detection → Decomposition (if complex)
          ↓
    Entity Extraction → Ambiguity Resolution
          ↓
    Query Routing → Optimized Retrieval Strategy

Benefits:
- Better retrieval accuracy (intent-aware)
- Handle complex multi-part queries
- Resolve ambiguous queries
- Route to optimal strategy per intent
- Extract structured information
"""

from .core import (
    QueryUnderstanding,
    QueryAnalysis,
    QueryIntent,
    QueryComplexity,
    AnalysisConfig,
)

from .intent import (
    IntentClassifier,
    Intent,
    IntentType,
    IntentConfidence,
    MultiIntentResult,
)

from .decomposition import (
    QueryDecomposer,
    SubQuery,
    DecompositionStrategy,
    QueryRelation,
    DecomposedQuery,
)

from .ambiguity import (
    AmbiguityResolver,
    AmbiguityType,
    Clarification,
    ResolvedQuery,
    AmbiguityCheck,
)

from .routing import (
    QueryRouter,
    RoutingDecision,
    RetrievalMode,
    StrategySelector,
)

from .entities import (
    EntityRecognizer,
    QueryEntity,
    EntityType,
    EntityRelation,
)

__all__ = [
    # Core
    'QueryUnderstanding',
    'QueryAnalysis',
    'QueryIntent',
    'QueryComplexity',
    'AnalysisConfig',
    
    # Intent
    'IntentClassifier',
    'Intent',
    'IntentType',
    'IntentConfidence',
    'MultiIntentResult',
    
    # Decomposition
    'QueryDecomposer',
    'SubQuery',
    'DecompositionStrategy',
    'QueryRelation',
    'DecomposedQuery',
    
    # Ambiguity
    'AmbiguityResolver',
    'AmbiguityType',
    'Clarification',
    'ResolvedQuery',
    'AmbiguityCheck',
    
    # Routing
    'QueryRouter',
    'RoutingDecision',
    'RetrievalMode',
    'StrategySelector',
    
    # Entities
    'EntityRecognizer',
    'QueryEntity',
    'EntityType',
    'EntityRelation',
]
