"""
mayskull.core - Core Protocols
================================

Protocol-based type definitions enabling structural subtyping.

These protocols define the contracts for the entire framework:
- No inheritance required (duck typing with type safety)
- Static type checking support (mypy, pylance)
- Runtime type checking with @runtime_checkable
- Third-party compatibility without coupling

Design Philosophy:
- Protocols over ABCs for flexibility
- Explicit methods over implicit behavior
- Minimal required methods
- Optional extensions via composition
"""

from typing import (
    Protocol,
    Dict,
    List,
    Any,
    Optional,
    TypeVar,
    Generic,
    Callable,
    Awaitable,
    Union,
    runtime_checkable,
)
from dataclasses import dataclass
from datetime import datetime

T = TypeVar("T")
TInput = TypeVar("TInput")
TOutput = TypeVar("TOutput")
TConfig = TypeVar("TConfig")


# ═══════════════════════════════════════════════════════════════════════════════
# CORE EXECUTION PROTOCOLS
# ═══════════════════════════════════════════════════════════════════════════════


@runtime_checkable
class Executable(Protocol[TInput, TOutput]):
    """
    Protocol for executable components.
    
    Any class implementing execute() is a valid Executable.
    Supports both sync and async execution patterns.
    
    Example:
        class MyExecutor:
            def execute(self, input_data: dict) -> dict:
                return {"result": "success"}
        
        def run(executor: Executable) -> None:
            result = executor.execute({"query": "test"})
    """
    
    def execute(self, input_data: TInput) -> TOutput:
        """Execute the component's main logic."""
        ...


@runtime_checkable
class AsyncExecutable(Protocol[TInput, TOutput]):
    """
    Protocol for async executable components.
    
    Example:
        class MyAsyncExecutor:
            async def execute(self, input_data: dict) -> dict:
                return {"result": "success"}
    """
    
    async def execute(self, input_data: TInput) -> TOutput:
        """Execute the component's main logic asynchronously."""
        ...


@runtime_checkable
class Module(Protocol):
    """
    Core module protocol for framework components.
    
    Defines the fundamental contract for all pluggable modules:
    - Schema-based input/output validation
    - Execution with structured data
    - Introspection capabilities
    
    This protocol enables:
    - Duck typing with static type safety
    - Third-party modules without inheritance
    - Clear API contracts
    - Runtime type checking
    
    Example:
        class ReasoningModule:
            def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
                return {"conclusion": "derived", "confidence": 0.9}
            
            def get_input_schema(self) -> Dict[str, Any]:
                return {"type": "object", "properties": {"query": {"type": "string"}}}
            
            def get_output_schema(self) -> Dict[str, Any]:
                return {"type": "object", "properties": {"conclusion": {"type": "string"}}}
            
            def validate_input(self, data: Dict[str, Any]) -> None:
                if "query" not in data:
                    raise ValueError("Missing query")
        
        def process(module: Module) -> Dict[str, Any]:
            module.validate_input({"query": "test"})
            return module.execute({"query": "test"})
    """
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the module's main logic.
        
        Args:
            input_data: Input conforming to input schema
            
        Returns:
            Output conforming to output schema
        """
        ...
    
    def get_input_schema(self) -> Dict[str, Any]:
        """Return JSON Schema for input validation."""
        ...
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Return JSON Schema for output validation."""
        ...
    
    def validate_input(self, data: Dict[str, Any]) -> None:
        """
        Validate input data against schema.
        
        Raises:
            ValidationError: If validation fails
        """
        ...


# ═══════════════════════════════════════════════════════════════════════════════
# LIFECYCLE PROTOCOLS
# ═══════════════════════════════════════════════════════════════════════════════


@runtime_checkable
class Lifecycle(Protocol):
    """
    Protocol for components with lifecycle management.
    
    Enables proper resource initialization and cleanup.
    """
    
    def initialize(self) -> None:
        """Initialize the component and acquire resources."""
        ...
    
    def shutdown(self) -> None:
        """Shutdown the component and release resources."""
        ...
    
    def health_check(self) -> bool:
        """Check if the component is healthy."""
        ...


@runtime_checkable
class AsyncLifecycle(Protocol):
    """Async lifecycle management protocol."""
    
    async def initialize(self) -> None:
        """Initialize the component asynchronously."""
        ...
    
    async def shutdown(self) -> None:
        """Shutdown the component asynchronously."""
        ...
    
    async def health_check(self) -> bool:
        """Check health asynchronously."""
        ...


# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION PROTOCOLS
# ═══════════════════════════════════════════════════════════════════════════════


@runtime_checkable
class Configurable(Protocol[TConfig]):
    """
    Protocol for configurable components.
    
    Enables dynamic configuration management.
    """
    
    def configure(self, config: TConfig) -> None:
        """Apply configuration to the component."""
        ...
    
    def get_config(self) -> TConfig:
        """Get current configuration."""
        ...
    
    def validate_config(self, config: TConfig) -> bool:
        """Validate configuration before applying."""
        ...


# ═══════════════════════════════════════════════════════════════════════════════
# OBSERVABILITY PROTOCOLS
# ═══════════════════════════════════════════════════════════════════════════════


@runtime_checkable
class Observable(Protocol):
    """
    Protocol for observable components.
    
    Enables monitoring, tracing, and metrics collection.
    """
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get current metrics for the component."""
        ...
    
    def get_trace_context(self) -> Dict[str, str]:
        """Get distributed tracing context."""
        ...
    
    def record_event(self, event_type: str, data: Dict[str, Any]) -> None:
        """Record an observable event."""
        ...


@runtime_checkable
class Auditable(Protocol):
    """
    Protocol for auditable components.
    
    Enables audit trail generation for compliance.
    """
    
    def get_audit_log(self) -> List[Dict[str, Any]]:
        """Get audit log entries."""
        ...
    
    def record_audit_event(
        self,
        action: str,
        actor: str,
        details: Dict[str, Any],
    ) -> None:
        """Record an audit event."""
        ...


# ═══════════════════════════════════════════════════════════════════════════════
# SERIALIZATION PROTOCOLS
# ═══════════════════════════════════════════════════════════════════════════════


@runtime_checkable
class Serializable(Protocol):
    """
    Protocol for serializable components.
    
    Enables persistence and transport.
    """
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        ...
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Serializable":
        """Deserialize from dictionary."""
        ...


@runtime_checkable
class JsonSerializable(Protocol):
    """Protocol for JSON serializable components."""
    
    def to_json(self) -> str:
        """Serialize to JSON string."""
        ...
    
    @classmethod
    def from_json(cls, json_str: str) -> "JsonSerializable":
        """Deserialize from JSON string."""
        ...


# ═══════════════════════════════════════════════════════════════════════════════
# EVENT PROTOCOLS
# ═══════════════════════════════════════════════════════════════════════════════


@runtime_checkable
class EventEmitter(Protocol):
    """
    Protocol for event-emitting components.
    
    Enables event-driven architecture patterns.
    """
    
    def emit(self, event_type: str, payload: Dict[str, Any]) -> None:
        """Emit an event."""
        ...
    
    def subscribe(
        self,
        event_type: str,
        handler: Callable[[Dict[str, Any]], None],
    ) -> str:
        """Subscribe to events. Returns subscription ID."""
        ...
    
    def unsubscribe(self, subscription_id: str) -> None:
        """Unsubscribe from events."""
        ...


# ═══════════════════════════════════════════════════════════════════════════════
# PROVIDER PROTOCOLS
# ═══════════════════════════════════════════════════════════════════════════════


@runtime_checkable
class LLMProvider(Protocol):
    """
    Protocol for LLM providers.
    
    Defines the contract for multi-provider abstraction.
    """
    
    @property
    def name(self) -> str:
        """Provider name (e.g., 'openai', 'anthropic')."""
        ...
    
    @property
    def available_models(self) -> List[str]:
        """List of available models."""
        ...
    
    async def complete(
        self,
        messages: List[Dict[str, str]],
        model: str,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Generate a completion."""
        ...
    
    async def stream(
        self,
        messages: List[Dict[str, str]],
        model: str,
        **kwargs: Any,
    ) -> Any:  # AsyncIterator
        """Stream a completion."""
        ...


@runtime_checkable
class EmbeddingProvider(Protocol):
    """Protocol for embedding providers."""
    
    @property
    def dimensions(self) -> int:
        """Embedding dimensions."""
        ...
    
    async def embed(
        self,
        texts: List[str],
        model: Optional[str] = None,
    ) -> List[List[float]]:
        """Generate embeddings for texts."""
        ...


# ═══════════════════════════════════════════════════════════════════════════════
# MEMORY PROTOCOLS
# ═══════════════════════════════════════════════════════════════════════════════


@runtime_checkable
class MemoryStore(Protocol):
    """
    Protocol for memory storage backends.
    
    Defines the contract for pluggable memory systems.
    """
    
    async def store(
        self,
        key: str,
        value: Any,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Store a value."""
        ...
    
    async def retrieve(self, key: str) -> Optional[Any]:
        """Retrieve a value."""
        ...
    
    async def search(
        self,
        query: str,
        top_k: int = 5,
        filter: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """Search for similar items."""
        ...
    
    async def delete(self, key: str) -> bool:
        """Delete a value."""
        ...


# ═══════════════════════════════════════════════════════════════════════════════
# AGENT PROTOCOLS
# ═══════════════════════════════════════════════════════════════════════════════


@runtime_checkable
class Agent(Protocol):
    """
    Protocol for autonomous agents.
    
    Defines the contract for agent implementations.
    """
    
    @property
    def agent_id(self) -> str:
        """Unique agent identifier."""
        ...
    
    @property
    def capabilities(self) -> List[str]:
        """Agent capabilities."""
        ...
    
    async def perceive(self, observation: Dict[str, Any]) -> None:
        """Process an observation from the environment."""
        ...
    
    async def decide(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Make a decision based on current state."""
        ...
    
    async def act(self, action: Dict[str, Any]) -> Dict[str, Any]:
        """Execute an action."""
        ...


# ═══════════════════════════════════════════════════════════════════════════════
# TOOL PROTOCOLS
# ═══════════════════════════════════════════════════════════════════════════════


@runtime_checkable
class Tool(Protocol):
    """
    Protocol for callable tools.
    
    Defines the contract for tool/function calling.
    """
    
    @property
    def name(self) -> str:
        """Tool name."""
        ...
    
    @property
    def description(self) -> str:
        """Tool description for LLM."""
        ...
    
    def get_schema(self) -> Dict[str, Any]:
        """Get JSON Schema for parameters."""
        ...
    
    async def execute(self, **kwargs: Any) -> Any:
        """Execute the tool with given parameters."""
        ...
