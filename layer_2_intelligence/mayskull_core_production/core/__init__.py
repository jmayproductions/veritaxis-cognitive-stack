"""
mayskull.core - Legacy mayskull Components
==================================================

This module contains all the production-grade logic previously in mayskull,
now unified under the mayskull.core namespace.

A comprehensive framework for building production-grade LLM systems.

Note: Sub-modules are loaded on demand to avoid circular imports.
Import specific modules as needed:
    from mayskull.core.reliability import CircuitBreaker
    from mayskull.core.agents import Agent
"""

__all__ = []
#
# Features:
#   - Multi-model orchestration
#   - Agent systems with tool calling
#   - Retrieval-augmented generation (RAG)
#   - Memory systems (working, vector, episodic)
#   - Pipeline orchestration
#   - Security hardening
#   - Production observability
#   - Plugin architecture
#   - OpenAI-compatible API
#
# Copyright (c) 2025 mayskull.core
# Licensed under MIT License
# ═══════════════════════════════════════════════════════════════════════════════

__version__ = "1.1.0"
__author__ = "mayskull.core Team"

# ═══════════════════════════════════════════════════════════════════════════════
# CORE LAYER
# ═══════════════════════════════════════════════════════════════════════════════

# Full re-export of all core module classes
from .core import *

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIDENCE SYSTEM (Phase 1)
# ═══════════════════════════════════════════════════════════════════════════════

from .confidence import (
    # Core
    ConfidenceEnvelope,
    ConfidenceLevel,
    # Calibration
    ConfidenceCalibrator,
    CalibrationProfile,
    # Policy
    ConfidencePolicy,
    PolicyDecision,
    # Decay
    ConfidenceDecay,
    DecayStrategy,
    # Abstention
    AbstentionPolicy,
    AbstentionDecision,
    AbstentionReason,
)

# ═══════════════════════════════════════════════════════════════════════════════
# HARDENING LAYER (Phase 1)
# ═══════════════════════════════════════════════════════════════════════════════

from .hardening import (
    # Deterministic Execution
    ExecutionRecorder,
    ExecutionReplayer,
    StateSnapshot,
    ExecutionHash,
    RunSignature,
    DeterministicPipeline,
    # State Persistence
    StatePersistenceEngine,
    SessionState,
    ColdStartRestorer,
    CognitionCheckpoint,
    # Fault Isolation
    Sandbox,
    SandboxPolicy,
    AgentSandbox,
    ToolSandbox,
    MemorySandbox,
    PluginSandbox,
    IsolationViolation,
    # Failure Containment
    CircuitBreaker as HardeningCircuitBreaker,
    CircuitState as HardeningCircuitState,
    FallbackRouter,
    DegradedModeExecutor,
    PartialPipelineSurvivor,
    # Failure-First Architecture
    FailureClass,
    Severity,
    BlastRadius,
    Detectability,
    TaxonomyEntry,
    FailureTaxonomy,
    DEFAULT_TAXONOMY,
    FailureDetector,
    FailureSignal,
    DetectionResult,
    SignalType,
    RecoveryStrategy,
    RecoveryAction,
    RecoveryEngine,
    EscalationPolicy,
    EscalationTrigger,
    EscalationResult,
    FailureContract,
    ContractViolation,
)

# ═══════════════════════════════════════════════════════════════════════════════
# GOVERNANCE LAYER (Phase 3)
# ═══════════════════════════════════════════════════════════════════════════════

from .governance import (
    # HITL Control Plane
    HITLControlPlane,
    ControlledWorkflow,
    ControlState,
    ReviewRequest,
    ReviewResponse,
    ReviewStatus,
    ReviewPriority,
    ReviewType,
    # Trust Index
    TrustIndex,
    TrustScore,
    ComponentMetrics,
    ReliabilityScore,
    # Audit Trail
    AuditTrail,
    AuditEntry,
    AuditEvent,
    EventType,
    # Policy Enforcement
    PolicyEnforcer,
    Policy,
    PolicyViolation,
    PolicyDecision as GovernancePolicyDecision,
)

# ═══════════════════════════════════════════════════════════════════════════════
# PROVIDERS LAYER
# ═══════════════════════════════════════════════════════════════════════════════

from .providers import (
    # Implementations
    OpenAIProvider,
    AnthropicProvider,
    ProviderGateway,
    GatewayConfig,
    RoutingStrategy,
    SecurityManager,
    ModelRouter,
)

# ═══════════════════════════════════════════════════════════════════════════════
# MEMORY LAYER
# ═══════════════════════════════════════════════════════════════════════════════

from .memory import (
    BaseMemory,
    MemoryEntry,
    MemoryConfig,
    MemoryType,
    WorkingMemory,
    VectorMemory,
)

# ═══════════════════════════════════════════════════════════════════════════════
# AGENTS LAYER
# ═══════════════════════════════════════════════════════════════════════════════

from .agents import (
    ChatAgent,
    TaskAgent,
    ReActAgent,
)

# ═══════════════════════════════════════════════════════════════════════════════
# TOOLS LAYER
# ═══════════════════════════════════════════════════════════════════════════════

from .tools import (
    WebFetchTool,
    WebSearchTool,
    FileReadTool,
    FileWriteTool,
    FileListTool,
    PythonExecutorTool,
)

# ═══════════════════════════════════════════════════════════════════════════════
# ORCHESTRATION LAYER
# ═══════════════════════════════════════════════════════════════════════════════

from .orchestration import (
    PipelineExecutor,
    StateMachine,
    State,
    Transition,
    AgentCoordinator,
    CoordinationStrategy,
    MasterOrchestrationHub,
    OrchestrationMode,
)

# ═══════════════════════════════════════════════════════════════════════════════
# RAG LAYER
# ═══════════════════════════════════════════════════════════════════════════════

from .rag import (
    DocumentIndexer,
    Document,
    Chunk,
    Retriever,
    RetrievalConfig,
    RetrievalResult,
    RAGPipeline,
    RAGConfig,
)

# ═══════════════════════════════════════════════════════════════════════════════
# SECURITY LAYER
# ═══════════════════════════════════════════════════════════════════════════════

from .security import (
    InjectionDetector,
    InjectionResult,
    ThreatLevel,
    ThreatType,
    PIIProtector,
    PIIEntity,
    PIIType,
    RedactionConfig,
    InputSanitizer,
    SanitizerConfig,
)

# ═══════════════════════════════════════════════════════════════════════════════
# OBSERVABILITY LAYER (Phase 4)
# ═══════════════════════════════════════════════════════════════════════════════

from .observability import (
    StructuredLogger,
    LogLevel,
    LogEntry,
    Tracer,
    Span,
    SpanContext,
    SpanStatus,
    MetricsCollector,
    Counter,
    Gauge,
    Histogram,
    # Phase 4 additions
    HealthChecker,
    HealthStatus,
    ComponentHealth,
    SystemHealth,
    ProbeType,
    AlertManager,
    Alert,
    AlertSeverity,
    ThresholdRule,
    RateRule,
    AnomalyRule,
)

# NOTE: Temporarily disabled - requires fixing missing imports
# # ═══════════════════════════════════════════════════════════════════════════════
# # PLUGINS LAYER
# # ═══════════════════════════════════════════════════════════════════════════════

# from .plugins import (
#     PluginManager,
#     PluginInfo,
#     PluginState,
#     BasePlugin,
#     PluginConfig,
#     PluginCapability,
# )

# # ═══════════════════════════════════════════════════════════════════════════════
# # API LAYER
# # ═══════════════════════════════════════════════════════════════════════════════

# from .api import (
#     APIServer,
#     APIChatRequest,
#     APIChatResponse,
#     APIStreamChunk,
#     ErrorResponse,
#     ChatHandler,
#     HealthHandler,
# )

# ═══════════════════════════════════════════════════════════════════════════════
# PUBLIC API
# ═══════════════════════════════════════════════════════════════════════════════

__all__ = [
    # Version
    "__version__",
    
    # Core - Base Classes
    "BaseModule",
    "BaseAgent",
    "BasePipeline",
    "BaseProvider",
    "BaseTool",
    
    # Core - Monads
    "Result",
    "Ok",
    "Err",
    "Maybe",
    "Some",
    "Nothing",
    
    # Core - Context
    "ExecutionContext",
    "ContextManager",
    
    # Core - Errors
    "CoreError",
    "ProviderError",
    "ValidationError",
    
    # Core - Contracts
    "Contract",
    "ContractViolation",
    "Precondition",
    "Postcondition",
    "Invariant",
    
    # Core - Registries
    "ModelRegistry",
    "AgentRegistry",
    "ToolRegistry",
    "PipelineRegistry",
    "MemoryRegistry",
    "PolicyRegistry",
    "SchemaRegistry",
    "PluginRegistry",
    "RuntimeRegistry",
    "SecurityRegistry",
    "AuditRegistry",
    "SimulationRegistry",
    "DeploymentRegistry",
    
    # Core - Patterns
    "ConfidenceEnvelope",
    "ConfidenceLevel",
    
    # Providers
    "Provider",
    "Message",
    "ToolCall",
    "ProviderChatRequest",
    "ProviderChatResponse",
    "ProviderStreamChunk",
    "Usage",
    "ProviderConfig",
    "OpenAIProvider",
    "AnthropicProvider",
    "ProviderGateway",
    "RouteConfig",
    
    # Memory
    "BaseMemory",
    "MemoryEntry",
    "MemoryConfig",
    "MemoryType",
    "WorkingMemory",
    "VectorMemory",
    
    # Agents
    "ChatAgent",
    "TaskAgent",
    "ReActAgent",
    
    # Tools
    "WebFetchTool",
    "WebSearchTool",
    "FileReadTool",
    "FileWriteTool",
    "FileListTool",
    "PythonExecutorTool",
    
    # Orchestration
    "PipelineExecutor",
    "StateMachine",
    "State",
    "Transition",
    "AgentCoordinator",
    "CoordinationStrategy",
    
    # RAG
    "DocumentIndexer",
    "Document",
    "Chunk",
    "Retriever",
    "RetrievalConfig",
    "RetrievalResult",
    "RAGPipeline",
    "RAGConfig",
    
    # Security
    "InjectionDetector",
    "InjectionResult",
    "ThreatLevel",
    "ThreatType",
    "PIIProtector",
    "PIIEntity",
    "PIIType",
    "RedactionConfig",
    "InputSanitizer",
    "SanitizerConfig",
    
    # Providers
    "OpenAIProvider",
    "AnthropicProvider",
    "ProviderGateway",
    "GatewayConfig",
    "RoutingStrategy",
    "SecurityManager",
    "ModelRouter",
    
    # Memory
    "BaseMemory",
    "MemoryEntry",
    "MemoryConfig",
    "MemoryType",
    "WorkingMemory",
    "VectorMemory",
    
    # Agents
    "ChatAgent",
    "TaskAgent",
    "ReActAgent",
    
    # Tools
    "WebFetchTool",
    "WebSearchTool",
    "FileReadTool",
    "FileWriteTool",
    "FileListTool",
    "PythonExecutorTool",
    
    # Orchestration
    "PipelineExecutor",
    "StateMachine",
    "State",
    "Transition",
    "AgentCoordinator",
    "CoordinationStrategy",
    "MasterOrchestrationHub",
    "OrchestrationMode",
    
    # RAG
    "DocumentIndexer",
    "Document",
    "Chunk",
    "Retriever",
    "RetrievalConfig",
    "RetrievalResult",
    "RAGPipeline",
    "RAGConfig",
    
    # Security
    "InjectionDetector",
    "InjectionResult",
    "ThreatLevel",
    "ThreatType",
    "PIIProtector",
    "PIIEntity",
    "PIIType",
    "RedactionConfig",
    "InputSanitizer",
    "SanitizerConfig",
    
    # Observability
    "StructuredLogger",
    "LogLevel",
    "LogEntry",
    "Tracer",
    "Span",
    "SpanContext",
    "SpanStatus",
    "MetricsCollector",
    "Counter",
    "Gauge",
    "Histogram",
    
    # Plugins
    "PluginManager",
    "PluginInfo",
    "PluginState",
    "BasePlugin",
    "PluginConfig",
    "PluginCapability",
    
    # API
    "APIServer",
    "APIChatRequest",
    "APIChatResponse",
    "APIStreamChunk",
    "ErrorResponse",
    "ChatHandler",
    "HealthHandler",
]
