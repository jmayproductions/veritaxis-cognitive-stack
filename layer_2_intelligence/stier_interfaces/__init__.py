"""
S-Tier LLM Core - Interfaces Module
====================================

Protocol definitions for cross-layer interfaces.

This module provides type-safe interfaces (protocols) that enable:
- Dependency injection and inversion of control
- Multiple implementations (adapters, mocks, stubs)
- Clean separation between interface and implementation
- Type checking at development time
- Easy testing and mocking

Modules:
    reasoning: Reasoning engine protocols (IReasoningEngine, ICausalReasoner, etc.)
    memory: Memory system protocols (IMemoryStore, IVectorMemory, etc.)
    
Usage:
    from S_TIER_LLM_CORE.interfaces import IReasoningEngine, ReasoningResult
    from S_TIER_LLM_CORE.interfaces import IMemoryStore, MemoryEntry
    
    class MyReasoner:
        def reason(self, query, context=None, strategy=None) -> ReasoningResult:
            # Implementation
            pass
    
    # Type checking ensures protocol compliance
    reasoner: IReasoningEngine = MyReasoner()
"""

from S_TIER_LLM_CORE.interfaces.reasoning import (
    # Enums
    ReasoningStrategy,
    # Data structures
    ReasoningStep,
    ReasoningResult,
    CausalGraph,
    GameState,
    SymbolicRule,
    LearningTask,
    # Protocols
    IReasoningEngine,
    ICausalReasoner,
    IGameTheoreticReasoner,
    INeuroSymbolicReasoner,
    IMetaLearner,
)

from S_TIER_LLM_CORE.interfaces.memory import (
    # Enums
    MemoryType,
    ImportanceLevel,
    RetrievalStrategy,
    # Data structures
    MemoryEntry,
    ConversationTurn,
    ConversationSummary,
    VectorSearchResult,
    MemoryStats,
    # Protocols
    IMemoryStore,
    IVectorMemory,
    IConversationMemory,
    IMemoryPersistence,
)

from S_TIER_LLM_CORE.interfaces.agents import (
    # Enums
    AgentStatus,
    MessageType,
    CoordinationMode,
    # Data structures
    AgentMessage,
    AgentTask,
    AgentResult,
    AgentState,
    TeamComposition,
    # Protocols
    IAgent,
    ISupervisor,
    IMultiAgentSystem,
)

from S_TIER_LLM_CORE.interfaces.rag import (
    # Enums
    IndexType,
    RerankingStrategy,
    ChunkingStrategy,
    # Data structures
    DocumentChunk,
    RetrievedDocument,
    IndexedDocument,
    RerankResult,
    RAGContext,
    RAGResult,
    # Protocols
    IRetriever,
    IIndexer,
    IReranker,
    IRAGPipeline,
)

# Tool interfaces
from S_TIER_LLM_CORE.interfaces.tools import (
    # Enums
    ToolCategory,
    ParameterType,
    ToolStatus,
    ValidationLevel,
    # Data structures
    ParameterSchema,
    ToolSchema,
    ToolCall,
    ToolResult,
    ToolExecutionContext,
    ToolMetrics,
    # Protocols
    ITool,
    IToolExecutor,
    IToolRegistry,
)

# Orchestration interfaces
from S_TIER_LLM_CORE.interfaces.orchestration import (
    # Enums
    ExecutionMode,
    ExecutionStatus,
    WorkflowState,
    RetryStrategy,
    # Data structures
    Task,
    TaskResult,
    Stage,
    PipelineDefinition,
    PipelineContext,
    PipelineResult,
    WorkflowDefinition,
    WorkflowInstance,
    WorkflowResult,
    OrchestrationMetrics,
    # Protocols
    IOrchestrator,
    IPipeline,
    IWorkflow,
)

__all__ = [
    # Reasoning - Enums
    "ReasoningStrategy",
    # Reasoning - Data structures
    "ReasoningStep",
    "ReasoningResult",
    "CausalGraph",
    "GameState",
    "SymbolicRule",
    "LearningTask",
    # Reasoning - Protocols
    "IReasoningEngine",
    "ICausalReasoner",
    "IGameTheoreticReasoner",
    "INeuroSymbolicReasoner",
    "IMetaLearner",
    # Memory - Enums
    "MemoryType",
    "ImportanceLevel",
    "RetrievalStrategy",
    # Memory - Data structures
    "MemoryEntry",
    "ConversationTurn",
    "ConversationSummary",
    "VectorSearchResult",
    "MemoryStats",
    # Memory - Protocols
    "IMemoryStore",
    "IVectorMemory",
    "IConversationMemory",
    "IMemoryPersistence",
    # Agents - Enums
    "AgentStatus",
    "MessageType",
    "CoordinationMode",
    # Agents - Data structures
    "AgentMessage",
    "AgentTask",
    "AgentResult",
    "AgentState",
    "TeamComposition",
    # Agents - Protocols
    "IAgent",
    "ISupervisor",
    "IMultiAgentSystem",
    # RAG - Enums
    "IndexType",
    "RerankingStrategy",
    "ChunkingStrategy",
    # RAG - Data structures
    "DocumentChunk",
    "RetrievedDocument",
    "IndexedDocument",
    "RerankResult",
    "RAGContext",
    "RAGResult",
    # RAG - Protocols
    "IRetriever",
    "IIndexer",
    "IReranker",
    "IRAGPipeline",
    # Tool - Enums
    "ToolCategory",
    "ParameterType",
    "ToolStatus",
    "ValidationLevel",
    # Tool - Data structures
    "ParameterSchema",
    "ToolSchema",
    "ToolCall",
    "ToolResult",
    "ToolExecutionContext",
    "ToolMetrics",
    # Tool - Protocols
    "ITool",
    "IToolExecutor",
    "IToolRegistry",
    # Orchestration - Enums
    "ExecutionMode",
    "ExecutionStatus",
    "WorkflowState",
    "RetryStrategy",
    # Orchestration - Data structures
    "Task",
    "TaskResult",
    "Stage",
    "PipelineDefinition",
    "PipelineContext",
    "PipelineResult",
    "WorkflowDefinition",
    "WorkflowInstance",
    "WorkflowResult",
    "OrchestrationMetrics",
    # Orchestration - Protocols
    "IOrchestrator",
    "IPipeline",
    "IWorkflow",
]
