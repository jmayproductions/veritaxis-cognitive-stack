"""
Plugin type definitions and protocols for S_TIER_LLM_CORE.

Defines the types, enums, and protocols used throughout the plugin system.
"""

from enum import Enum
from typing import Any, Dict, List, Optional, Protocol, runtime_checkable


class PluginType(str, Enum):
    """Types of plugins supported by the framework."""
    
    PROVIDER = "provider"  # Custom LLM providers
    TOOL = "tool"  # Custom tool implementations
    STRATEGY = "strategy"  # Custom reasoning strategies
    CACHE = "cache"  # Custom caching backends
    OBSERVABILITY = "observability"  # Custom metrics/logging
    SECURITY = "security"  # Custom security checks


class PluginState(str, Enum):
    """Plugin lifecycle states."""
    
    DISCOVERED = "discovered"  # Plugin discovered but not loaded
    LOADING = "loading"  # Plugin currently loading
    LOADED = "loaded"  # Plugin loaded and initialized
    ACTIVE = "active"  # Plugin active and running
    INACTIVE = "inactive"  # Plugin loaded but not active
    ERROR = "error"  # Plugin in error state
    UNLOADING = "unloading"  # Plugin being unloaded
    UNLOADED = "unloaded"  # Plugin unloaded


class HookPoint(str, Enum):
    """Framework hook points where plugins can register callbacks."""
    
    # Provider hooks
    ON_PROVIDER_INIT = "on_provider_init"
    ON_PROVIDER_REQUEST = "on_provider_request"
    ON_PROVIDER_RESPONSE = "on_provider_response"
    ON_PROVIDER_ERROR = "on_provider_error"
    
    # Request/response hooks
    ON_REQUEST_START = "on_request_start"
    ON_REQUEST_COMPLETE = "on_request_complete"
    ON_REQUEST_ERROR = "on_request_error"
    
    # Tool hooks
    ON_TOOL_REGISTER = "on_tool_register"
    ON_TOOL_EXECUTE = "on_tool_execute"
    ON_TOOL_COMPLETE = "on_tool_complete"
    
    # Agent hooks
    ON_AGENT_START = "on_agent_start"
    ON_AGENT_STEP = "on_agent_step"
    ON_AGENT_COMPLETE = "on_agent_complete"
    
    # Cache hooks
    ON_CACHE_HIT = "on_cache_hit"
    ON_CACHE_MISS = "on_cache_miss"
    ON_CACHE_SET = "on_cache_set"
    
    # System hooks
    ON_FRAMEWORK_INIT = "on_framework_init"
    ON_FRAMEWORK_SHUTDOWN = "on_framework_shutdown"
    ON_CONFIG_CHANGE = "on_config_change"


class PluginPermission(str, Enum):
    """Permissions that plugins can request."""
    
    # Configuration permissions
    CONFIG_READ = "config.read"
    CONFIG_WRITE = "config.write"
    
    # Network permissions
    NETWORK_HTTP = "network.http"
    NETWORK_HTTPS = "network.https"
    NETWORK_WEBSOCKET = "network.websocket"
    
    # Filesystem permissions
    FILESYSTEM_READ = "filesystem.read"
    FILESYSTEM_WRITE = "filesystem.write"
    FILESYSTEM_EXECUTE = "filesystem.execute"
    
    # Database permissions
    DATABASE_READ = "database.read"
    DATABASE_WRITE = "database.write"
    
    # Framework permissions
    FRAMEWORK_REGISTER_HOOK = "framework.register_hook"
    FRAMEWORK_REGISTER_PROVIDER = "framework.register_provider"
    FRAMEWORK_REGISTER_TOOL = "framework.register_tool"
    FRAMEWORK_REGISTER_STRATEGY = "framework.register_strategy"
    
    # Observability permissions
    OBSERVABILITY_METRICS = "observability.metrics"
    OBSERVABILITY_LOGGING = "observability.logging"
    OBSERVABILITY_TRACING = "observability.tracing"
    
    # Memory permissions
    MEMORY_READ = "memory.read"
    MEMORY_WRITE = "memory.write"
    
    # Execution permissions
    EXECUTION_SHELL = "execution.shell"
    EXECUTION_SUBPROCESS = "execution.subprocess"
    
    # Resource permissions
    RESOURCE_CPU = "resource.cpu"
    RESOURCE_MEMORY = "resource.memory"
    RESOURCE_STORAGE = "resource.storage"


@runtime_checkable
class PluginManifestProtocol(Protocol):
    """Protocol for plugin manifests."""
    
    name: str
    version: str
    author: str
    description: str
    type: PluginType
    entry_point: str
    
    @property
    def s_tier_version(self) -> str:
        """Compatible S_TIER version range."""
        ...
    
    @property
    def dependencies(self) -> List[str]:
        """Plugin dependencies."""
        ...
    
    @property
    def permissions(self) -> List[PluginPermission]:
        """Required permissions."""
        ...


@runtime_checkable
class PluginProtocol(Protocol):
    """Protocol that all plugins must implement."""
    
    @property
    def manifest(self) -> PluginManifestProtocol:
        """Plugin manifest."""
        ...
    
    @property
    def state(self) -> PluginState:
        """Current plugin state."""
        ...
    
    def validate_config(self) -> None:
        """Validate plugin configuration."""
        ...
    
    def on_load(self) -> None:
        """Called when plugin is loaded."""
        ...
    
    def on_activate(self) -> None:
        """Called when plugin is activated."""
        ...
    
    def on_deactivate(self) -> None:
        """Called when plugin is deactivated."""
        ...
    
    def on_unload(self) -> None:
        """Called when plugin is unloaded."""
        ...
    
    def get_info(self) -> Dict[str, Any]:
        """Get plugin information."""
        ...


@runtime_checkable
class ProviderPluginProtocol(PluginProtocol, Protocol):
    """Protocol for LLM provider plugins."""
    
    async def generate(
        self,
        prompt: str,
        max_tokens: int = 1000,
        temperature: float = 0.7,
        **kwargs: Any
    ) -> str:
        """Generate text from prompt."""
        ...
    
    async def generate_stream(
        self,
        prompt: str,
        max_tokens: int = 1000,
        temperature: float = 0.7,
        **kwargs: Any
    ):
        """Generate text with streaming."""
        ...
    
    async def embed(self, text: str) -> List[float]:
        """Generate embeddings for text."""
        ...


@runtime_checkable
class ToolPluginProtocol(PluginProtocol, Protocol):
    """Protocol for tool plugins."""
    
    @property
    def tool_name(self) -> str:
        """Name of the tool."""
        ...
    
    @property
    def tool_description(self) -> str:
        """Description of what the tool does."""
        ...
    
    async def execute(self, *args: Any, **kwargs: Any) -> Any:
        """Execute the tool."""
        ...


@runtime_checkable
class StrategyPluginProtocol(PluginProtocol, Protocol):
    """Protocol for reasoning strategy plugins."""
    
    @property
    def strategy_name(self) -> str:
        """Name of the strategy."""
        ...
    
    async def apply(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Apply the reasoning strategy."""
        ...


@runtime_checkable
class CachePluginProtocol(PluginProtocol, Protocol):
    """Protocol for cache backend plugins."""
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        ...
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set value in cache."""
        ...
    
    async def delete(self, key: str) -> None:
        """Delete value from cache."""
        ...
    
    async def clear(self) -> None:
        """Clear all cache entries."""
        ...


@runtime_checkable
class ObservabilityPluginProtocol(PluginProtocol, Protocol):
    """Protocol for observability plugins."""
    
    def record_metric(self, name: str, value: float, tags: Optional[Dict[str, str]] = None) -> None:
        """Record a metric."""
        ...
    
    def log(self, level: str, message: str, **kwargs: Any) -> None:
        """Log a message."""
        ...
    
    def start_trace(self, name: str) -> Any:
        """Start a trace span."""
        ...
    
    def end_trace(self, span: Any) -> None:
        """End a trace span."""
        ...


@runtime_checkable
class SecurityPluginProtocol(PluginProtocol, Protocol):
    """Protocol for security plugins."""
    
    async def check_input(self, text: str) -> bool:
        """Check if input is safe."""
        ...
    
    async def check_output(self, text: str) -> bool:
        """Check if output is safe."""
        ...
    
    async def sanitize(self, text: str) -> str:
        """Sanitize text."""
        ...


class PluginError(Exception):
    """Base exception for plugin-related errors."""
    pass


class PluginNotFoundError(PluginError):
    """Raised when a plugin is not found."""
    pass


class PluginLoadError(PluginError):
    """Raised when a plugin fails to load."""
    pass


class PluginValidationError(PluginError):
    """Raised when plugin validation fails."""
    pass


class PluginConfigError(PluginError):
    """Raised when plugin configuration is invalid."""
    pass


class PluginDependencyError(PluginError):
    """Raised when plugin dependencies are not met."""
    pass


class PluginPermissionError(PluginError):
    """Raised when plugin lacks required permissions."""
    pass


class PluginVersionError(PluginError):
    """Raised when plugin version is incompatible."""
    pass
