# ═══════════════════════════════════════════════════════════════════════════════
# mayskull.core - Core Package Exports
# ═══════════════════════════════════════════════════════════════════════════════
# Foundation layer exports. This is the single import point for all core
# framework components.
# ═══════════════════════════════════════════════════════════════════════════════

"""
mayskull.core Foundation Layer

This module provides the core building blocks for the mayskull.core framework:
- Protocol definitions for structural typing
- Result and Maybe types for safe error handling
- Base classes for modules, agents, pipelines, providers, and tools
- Exception hierarchy
- Contract system
- Registry system

Basic Usage:
    from mayskull.core.core import (
        BaseModule,
        BaseAgent,
        BasePipeline,
        BaseProvider,
        BaseTool,
        Result, Ok, Err,
        ExecutionContext,
    )
"""

from .protocols import (
    # Core protocols
    Module,
    Executable,
    Observable,
    Configurable,
    # LLM protocols
    LLMProvider,
    EmbeddingProvider,
    # Agent protocols
    Agent,
    Tool,
    # Memory protocols
    MemoryStore,
    # Event protocols
    EventEmitter,
)

from .types import (
    # Result types
    Result,
    Ok,
    Err,
    # Maybe types
    Maybe,
    Some,
    Nothing,
    # Core types
    ConfidenceEnvelope,
    ExecutionContext,
    ExecutionStatus,
)

from .exceptions import (
    # Error codes
    ErrorCode,
    # Base exception
    CoreException,
    # Exception categories
    ValidationError,
    ConfigurationError,
    RuntimeError as CoreRuntimeError,
    ProviderError,
    SecurityError,
    AgentError,
    MemoryError as CoreMemoryError,
    PipelineError,
    ToolError,
    # Specific exceptions
    ExecutionError,
    TimeoutError as CoreTimeoutError,
    ProviderUnavailableError,
    ProviderAuthenticationError,
    ProviderRateLimitError,
    ProviderTimeoutError,
    MemoryStorageError,
    MemoryRetrievalError,
    StorageError,
    RetrievalError,
    VectorStoreError,
    CoreAgentError,
    CoreToolError,
    CorePipelineError,
    CoreValidationError,
    CoreConfigurationError,
    CoreSecurityError,
    CoreProviderError,
    SchemaValidationError,
    ContractViolationError,
)

# Configuration Management
from .config_manager import (
    ConfigManager,
    get_config,
    reset_config,
    FrameworkConfig,
    ProvidersConfig,
    OpenAIConfig,
    AnthropicConfig,
    CacheConfig,
    ObservabilityConfig,
    SecurityConfig,
    PerformanceConfig,
)

# Distributed Locking & Synchronization
from .distributed_lock import (
    DistributedLock,
    FileLock,
    LockInfo,
)

from .synchronization import (
    SynchronizedDict,
    SynchronizedList,
    ReadWriteLock,
    synchronized,
)

from .base_module import (
    BaseModule,
    ModuleStatus,
    ModuleMetadata,
    ModuleMetrics,
    ModuleEvent,
)

from .base_agent import (
    BaseAgent,
    AgentStatus,
    AgentState,
    AgentGoal,
    AgentAction,
    AgentStep,
    AgentConfig,
    ActionType,
)

from .base_pipeline import (
    BasePipeline,
    PipelineStage,
    PipelineState,
    PipelineConfig,
    PipelineType,
    StageStatus,
    StageResult,
)

from .base_provider import (
    BaseProvider,
    ProviderConfig,
    ProviderMetrics,
    ProviderStatus,
    Message,
    ChatRequest,
    ChatResponse,
    StreamChunk,
    ToolDefinition,
    ToolCall,
    Usage,
    RateLimiter,
    CircuitBreaker,
)

from .base_tool import (
    BaseTool,
    ToolConfig,
    ToolSchema,
    ToolParameter,
    ToolResult,
    ToolMetrics,
    ToolCategory,
    ToolRiskLevel,
    # Built-in tools
    CalculatorTool,
    CurrentTimeTool,
)


# ═══════════════════════════════════════════════════════════════════════════════
# VERSION INFO
# ═══════════════════════════════════════════════════════════════════════════════

__version__ = "1.0.0"
__author__ = "mayskull.core Team"

__all__ = [
    # Version
    "__version__",
    "__author__",
    
    # Protocols
    "Module",
    "Executable",
    "Observable",
    "Configurable",
    "LLMProvider",
    "EmbeddingProvider",
    "Agent",
    "Tool",
    "MemoryStore",
    "EventEmitter",
    # Removed: "EventHandler", "Pipeline", "PipelineStageProtocol" - not defined
    
    # Result types
    "Result",
    "Ok",
    "Err",
    "Maybe",
    "Some",
    "Nothing",
    
    # Core types
    "ConfidenceEnvelope",
    "ExecutionContext",
    "ExecutionStatus",
    
    # Exceptions
    "ErrorCode",
    "CoreException",
    "ValidationError",
    "ConfigurationError",
    "CoreRuntimeError",
    "ProviderError",
    "SecurityError",
    "AgentError",
    "CoreAgentError",
    "CoreMemoryError",
    "PipelineError",
    "CorePipelineError",
    "ToolError",
    "CoreToolError",
    "CoreValidationError",
    "CoreConfigurationError",
    "CoreSecurityError",
    "CoreProviderError",
    "SchemaValidationError",
    "ContractViolationError",
    "ExecutionError",
    "CoreTimeoutError",
    "ProviderRateLimitError",
    "ProviderTimeoutError",
    "ProviderAuthenticationError",
    "ProviderUnavailableError",
    "MemoryStorageError",
    "StorageError",
    "MemoryRetrievalError",
    "RetrievalError",
    "VectorStoreError",
    
    # Distributed Lock & Synchronization
    "FileLock",
    "SynchronizedDict",
    "SynchronizedList",
    "ReadWriteLock",
    
    # Base Module
    "BaseModule",
    "ModuleStatus",
    "ModuleMetadata",
    "ModuleMetrics",
    "ModuleEvent",
    
    # Base Agent
    "BaseAgent",
    "AgentStatus",
    "AgentState",
    "AgentGoal",
    "AgentAction",
    "AgentStep",
    "AgentConfig",
    "ActionType",
    
    # Base Pipeline
    "BasePipeline",
    "PipelineStage",
    "PipelineState",
    "PipelineConfig",
    "PipelineType",
    "StageStatus",
    "StageResult",
    
    # Base Provider
    "BaseProvider",
    "ProviderConfig",
    "ProviderMetrics",
    "ProviderStatus",
    "Message",
    "ChatRequest",
    "ChatResponse",
    "StreamChunk",
    "ToolDefinition",
    "ToolCall",
    "Usage",
    "RateLimiter",
    "CircuitBreaker",
    
    # Base Tool
    "BaseTool",
    "ToolConfig",
    "ToolSchema",
    "ToolParameter",
    "ToolResult",
    "ToolMetrics",
    "ToolCategory",
    "ToolRiskLevel",
    "CalculatorTool",
    "CurrentTimeTool",
]
