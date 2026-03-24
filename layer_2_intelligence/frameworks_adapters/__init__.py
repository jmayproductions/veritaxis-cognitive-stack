"""
S_TIER_LLM_CORE Integration Layer
=================================

Unified integration layer that wires all addon modules into S_TIER_LLM_CORE.

This module provides:
- Pre-configured integration adapters
- Unified configuration
- Cross-addon orchestration
- Factory functions for common setups

Available Adapters:
- ThinkingAgentAdapter: Multi-paradigm reasoning (quantum, critical, etc.)
- DegradationAdapter: Graceful degradation and fallback
- CritiqueAdapter: Self-critique and validation
- LearningLoopAdapter: Self-improvement loops
- DecisionAdapter: DecisionOS + ITT++ integration
- RAGAdapter: Retrieval-augmented generation
- IngestorAdapter: Document ingestion (PDF, images, video)
- FFAPAdapter: Failure-first architecture patterns
- ConflictAdapter: Multi-agent conflict resolution

Usage:
    from integrations import create_hardened_agent, create_thinking_agent
    
    # Create an agent with thinking capabilities
    agent = create_thinking_agent(provider, thinking_types=["quantum", "critical"])
    
    # Create a production-hardened agent
    agent = create_hardened_agent(provider, with_degradation=True)
    
    # Create a full-stack agent with all integrations
    agent = create_full_stack_agent(base_agent)
"""

from .thinking_adapter import (
    ThinkingAgentAdapter,
    ThinkingEnhancedAgent,
    ThinkingConfig,
    create_thinking_agent,
)

from .degradation_adapter import (
    DegradationAdapter,
    DegradedResponse,
    DegradationConfig,
    create_degradation_wrapper,
)

from .critique_adapter import (
    CritiqueAdapter,
    CritiquedAgent,
    create_critiqued_agent,
)

from .learning_adapter import (
    LearningLoopAdapter,
    LearningAgent,
    create_learning_agent,
)

from .decision_adapter import (
    DecisionAdapter,
    DecisionEnhancedAgent,
    create_decision_agent,
)

from .rag_adapter import (
    RAGAdapter,
    RAGEnhancedAgent,
    RAGConfig,
    RAGContext,
    with_rag,
    create_rag_agent,
)

from .ingestor_adapter import (
    IngestorAdapter,
    IngestorConfig,
    IngestorPipeline,
    IngestedDocument,
    DocumentChunk,
    ContentType,
    create_ingestor,
)

from .ffap_adapter import (
    FFAPAdapter,
    FFAPConfig,
    FFAPWrappedComponent,
    FailureEvent,
    FailureClass,
    RecoveryType,
    CircuitBreaker,
    failure_first,
    create_ffap_adapter,
)

from .conflict_adapter import (
    ConflictAdapter,
    ConflictConfig,
    ConflictDetector,
    ConflictResolver,
    Conflict,
    Resolution,
    ConflictType,
    ResolutionMethod,
    create_conflict_resolver,
)

from .semantic_cache_adapter import (
    SemanticCacheAdapter,
    SemanticCache,
    CacheConfig,
    CacheEntry,
    CacheHit,
    CacheStats,
    CacheBackendType,
    SimilarityMetric,
    create_cached_provider,
)

from .reasoning_strategy_adapter import (
    ReasoningStrategyAdapter,
    ReasoningStrategy,
    ReasoningPath,
    ReasoningStep,
    ConsensusResult,
    ReflectionCycle,
    ReasoningConfig,
    ReasoningStats,
)

from .neuro_symbolic_adapter import (
    NeuroSymbolicAdapter,
    ReasoningMode,
    NeuroSymbolicResult,
    LogicalRule,
    SymbolicFact,
    NeuralPattern,
    NeuroSymbolicConfig,
    NeuroSymbolicStats,
)

from .bayesian_confidence_adapter import (
    BayesianConfidenceAdapter,
    BayesianInferenceResult,
    BayesianHypothesis,
    CredibleInterval,
    PriorDistribution,
    BayesianConfig,
    BayesianStats,
    bayesian_inference,
)

from .multi_strategy_ensemble import (
    MultiStrategyEnsemble,
    EnsembleResult,
    EnsembleConfig,
    EnsembleStats,
    ProblemType,
    EnsembleMode,
    create_ensemble,
)

from .causal_reasoning_adapter import (
    CausalReasoningAdapter,
    CausalAnalysisResult,
    CausalMethod,
    CausalConfig,
    CausalStats,
    VariableType,
    RelationshipType,
    create_causal_adapter,
)

from .game_theory_adapter import (
    GameTheoryAdapter,
    GameAnalysisResult,
    GameType,
    EquilibriumType,
    GameConfig,
    GameStats,
    create_game_theory_adapter,
)

from .strategic_decision_adapter import (
    StrategicDecisionAdapter,
    StrategicDecisionResult,
    DecisionMethod,
    RiskProfile,
    DecisionCriterion,
    DecisionAlternative,
    DecisionScenario,
    DecisionConfig as StrategicDecisionConfig,
    DecisionStats as StrategicDecisionStats,
    create_strategic_decision_adapter,
)
from .multi_agent_adapter import (
    MultiAgentAdapter,
    MultiAgentResult,
    CoordinationMethod,
    AgentRole,
    AllocationStrategy,
    VoteType,
    AgentCapability,
    AgentProfile,
    CoordinationTask,
    TaskAllocation,
    Coalition,
    ConsensusResult,
    MultiAgentConfig,
    MultiAgentStats,
    create_multi_agent_adapter,
)
from .multi_agent_adapter import (
    MultiAgentAdapter,
    MultiAgentResult,
    CoordinationMethod,
    AgentRole,
    AllocationStrategy,
    VoteType,
    AgentCapability,
    AgentProfile,
    CoordinationTask,
    TaskAllocation,
    Coalition,
    ConsensusResult,
    MultiAgentConfig,
    MultiAgentStats,
    create_multi_agent_adapter,
)

from .knowledge_graph_adapter import (
    KnowledgeGraphAdapter,
    KnowledgeGraphResult,
    GraphMethod,
    EntityType,
    RelationType,
    Entity,
    Triple,
    Path,
    InferredRelation,
    KnowledgeGraphConfig,
    KnowledgeGraphStats,
    create_knowledge_graph_adapter,
)

from .meta_learning_adapter import (
    MetaLearningAdapter,
    MetaLearningResult,
    LearningMethod,
    FewShotStrategy,
    TransferMode,
    Task,
    Example,
    TaskRepresentation,
    MetaLearningConfig,
    MetaLearningStats,
    create_meta_learning_adapter,
)

from .reinforcement_learning_adapter import (
    ReinforcementLearningAdapter,
    RLMethod,
    ExplorationStrategy,
    BanditAlgorithm,
    State,
    Action,
    PolicyAction,
    BanditArm,
    RLConfig,
    RLResult,
    RLStats,
    create_reinforcement_learning_adapter,
)

from .factory import (
    create_hardened_agent,
    create_full_stack_agent,
    IntegrationConfig,
    StackLevel,
)

__version__ = "1.0.0"
__all__ = [
    # Thinking
    "ThinkingAgentAdapter",
    "ThinkingEnhancedAgent",
    "ThinkingConfig",
    "create_thinking_agent",
    # Degradation
    "DegradationAdapter",
    "DegradedResponse",
    "DegradationConfig",
    "create_degradation_wrapper",
    # Critique
    "CritiqueAdapter",
    "CritiquedAgent",
    "create_critiqued_agent",
    # Learning
    "LearningLoopAdapter",
    "LearningAgent",
    "create_learning_agent",
    # Decision
    "DecisionAdapter",
    "DecisionEnhancedAgent",
    "create_decision_agent",
    # RAG
    "RAGAdapter",
    "RAGEnhancedAgent",
    "RAGConfig",
    "RAGContext",
    "with_rag",
    "create_rag_agent",
    # Ingestor
    "IngestorAdapter",
    "IngestorConfig",
    "IngestorPipeline",
    "IngestedDocument",
    "DocumentChunk",
    "ContentType",
    "create_ingestor",
    # FFAP
    "FFAPAdapter",
    "FFAPConfig",
    "FFAPWrappedComponent",
    "FailureEvent",
    "FailureClass",
    "RecoveryType",
    "CircuitBreaker",
    "failure_first",
    "create_ffap_adapter",
    # Conflict Resolution
    "ConflictAdapter",
    "ConflictConfig",
    "ConflictDetector",
    "ConflictResolver",
    "Conflict",
    "Resolution",
    "ConflictType",
    "ResolutionMethod",
    "create_conflict_resolver",
    # Semantic Cache
    "SemanticCacheAdapter",
    "SemanticCache",
    "CacheConfig",
    "CacheEntry",
    "CacheHit",
    "CacheStats",
    "CacheBackendType",
    "SimilarityMetric",
    "create_cached_provider",
    # Reasoning Strategies
    "ReasoningStrategyAdapter",
    "ReasoningStrategy",
    "ReasoningPath",
    "ReasoningStep",
    "ConsensusResult",
    "ReflectionCycle",
    "ReasoningConfig",
    "ReasoningStats",
    # Neuro-Symbolic
    "NeuroSymbolicAdapter",
    "ReasoningMode",
    "NeuroSymbolicResult",
    "LogicalRule",
    "SymbolicFact",
    "NeuralPattern",
    "NeuroSymbolicConfig",
    "NeuroSymbolicStats",
    # Bayesian Confidence
    "BayesianConfidenceAdapter",
    "BayesianInferenceResult",
    "BayesianHypothesis",
    "CredibleInterval",
    "PriorDistribution",
    "BayesianConfig",
    "BayesianStats",
    "bayesian_inference",
    # Multi-Strategy Ensemble
    "MultiStrategyEnsemble",
    "EnsembleResult",
    "EnsembleConfig",
    "EnsembleStats",
    "ProblemType",
    "EnsembleMode",
    "create_ensemble",
    # Causal Reasoning
    "CausalReasoningAdapter",
    "CausalAnalysisResult",
    "CausalMethod",
    "CausalConfig",
    "CausalStats",
    "VariableType",
    "RelationshipType",
    "create_causal_adapter",
    # Game Theory
    "GameTheoryAdapter",
    "GameAnalysisResult",
    "GameType",
    "EquilibriumType",
    "GameConfig",
    "GameStats",
    "create_game_theory_adapter",
    # Strategic Decisions
    'StrategicDecisionAdapter',
    'StrategicDecisionResult',
    'DecisionMethod',
    'RiskProfile',
    'DecisionCriterion',
    'DecisionAlternative',
    'DecisionScenario',
    'StrategicDecisionConfig',
    'StrategicDecisionStats',
    'create_strategic_decision_adapter',
    # Multi-Agent Coordination
    'MultiAgentAdapter',
    'MultiAgentResult',
    'CoordinationMethod',
    'AgentRole',
    'AllocationStrategy',
    'VoteType',
    'AgentCapability',
    'AgentProfile',
    'CoordinationTask',
    'TaskAllocation',
    'Coalition',
    'ConsensusResult',
    'MultiAgentConfig',
    'MultiAgentStats',
    'create_multi_agent_adapter',
    # Knowledge Graphs
    'KnowledgeGraphAdapter',
    'KnowledgeGraphResult',
    'GraphMethod',
    'EntityType',
    'RelationType',
    'Entity',
    'Triple',
    'Path',
    'InferredRelation',
    'KnowledgeGraphConfig',
    'KnowledgeGraphStats',
    'create_knowledge_graph_adapter',
    # Meta-Learning
    'MetaLearningAdapter',
    'MetaLearningResult',
    'LearningMethod',
    'FewShotStrategy',
    'TransferMode',
    'Task',
    'Example',
    'TaskRepresentation',
    'MetaLearningConfig',
    'MetaLearningStats',
    'create_meta_learning_adapter',
    # Reinforcement Learning
    'ReinforcementLearningAdapter',
    'RLMethod',
    'ExplorationStrategy',
    'BanditAlgorithm',
    'State',
    'Action',
    'PolicyAction',
    'BanditArm',
    'RLConfig',
    'RLResult',
    'RLStats',
    'create_reinforcement_learning_adapter',
    # Factory
    "create_hardened_agent",
    "create_full_stack_agent",
    "IntegrationConfig",
    "StackLevel",
]
