# ═══════════════════════════════════════════════════════════════════════════════
# mayskull.core - Base Module
# ═══════════════════════════════════════════════════════════════════════════════
# Foundation class for ALL framework modules. Protocol-based, observable, 
# lifecycle-managed, and fully instrumented.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
import logging
import time
import uuid
from abc import ABC, abstractmethod
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import (
    Any,
    AsyncIterator,
    Callable,
    ClassVar,
    Dict,
    Generic,
    List,
    Optional,
    Set,
    TypeVar,
)

from .protocols import Module, Observable, Executable
from .types import Result, Ok, Err, ExecutionContext, ConfidenceEnvelope
from .exceptions import (
    ModuleError,
    ModuleNotInitializedError,
    ModuleAlreadyInitializedError,
    ModuleShutdownError,
    ValidationError,
    ErrorCode,
)

# ═══════════════════════════════════════════════════════════════════════════════
# TYPE DEFINITIONS
# ═══════════════════════════════════════════════════════════════════════════════

T = TypeVar('T')
InputT = TypeVar('InputT')
OutputT = TypeVar('OutputT')


class ModuleStatus(Enum):
    """Module lifecycle status."""
    UNINITIALIZED = auto()
    INITIALIZING = auto()
    READY = auto()
    RUNNING = auto()
    PAUSED = auto()
    STOPPING = auto()
    STOPPED = auto()
    ERROR = auto()
    DEGRADED = auto()


@dataclass
class ModuleMetadata:
    """Metadata for a module instance."""
    module_id: str
    module_type: str
    version: str
    created_at: datetime
    dependencies: List[str] = field(default_factory=list)
    capabilities: Set[str] = field(default_factory=set)
    tags: Dict[str, str] = field(default_factory=dict)


@dataclass
class ModuleMetrics:
    """Runtime metrics for a module."""
    invocation_count: int = 0
    success_count: int = 0
    error_count: int = 0
    total_latency_ms: float = 0.0
    last_invocation: Optional[datetime] = None
    last_error: Optional[str] = None
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate."""
        if self.invocation_count == 0:
            return 1.0
        return self.success_count / self.invocation_count
    
    @property
    def average_latency_ms(self) -> float:
        """Calculate average latency."""
        if self.invocation_count == 0:
            return 0.0
        return self.total_latency_ms / self.invocation_count


# ═══════════════════════════════════════════════════════════════════════════════
# EVENT SYSTEM
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class ModuleEvent:
    """Event emitted by a module."""
    event_type: str
    module_id: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    data: Dict[str, Any] = field(default_factory=dict)
    correlation_id: Optional[str] = None


EventHandler = Callable[[ModuleEvent], None]
AsyncEventHandler = Callable[[ModuleEvent], Any]


# ═══════════════════════════════════════════════════════════════════════════════
# BASE MODULE IMPLEMENTATION
# ═══════════════════════════════════════════════════════════════════════════════

class BaseModule(ABC, Generic[InputT, OutputT]):
    """
    Foundation base class for all mayskull.core modules.
    
    Provides:
    - Lifecycle management (init, start, stop, shutdown)
    - Event emission and subscription
    - Metrics collection
    - Health checks
    - Dependency declaration
    - Graceful degradation support
    
    All concrete modules should inherit from this class.
    
    Example:
        class MyModule(BaseModule[str, int]):
            async def _execute(self, input: str, context: ExecutionContext) -> Result[int, Exception]:
                return Ok(len(input))
    """
    
    # Class-level metadata
    MODULE_NAME: ClassVar[str] = "BaseModule"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    REQUIRED_CAPABILITIES: ClassVar[Set[str]] = set()
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = set()
    
    def __init__(
        self,
        module_id: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None,
        logger: Optional[logging.Logger] = None,
    ):
        """
        Initialize the base module.
        
        Args:
            module_id: Unique identifier for this module instance
            config: Module configuration dictionary
            logger: Optional logger instance
        """
        self._module_id = module_id or f"{self.MODULE_NAME}-{uuid.uuid4().hex[:8]}"
        self._config = config or {}
        self._logger = logger or logging.getLogger(f"s_tier.{self.MODULE_NAME}")
        
        # Lifecycle state
        self._status = ModuleStatus.UNINITIALIZED
        self._status_lock = asyncio.Lock()
        
        # Metrics
        self._metrics = ModuleMetrics()
        
        # Event system
        self._event_handlers: Dict[str, List[AsyncEventHandler]] = {}
        
        # Metadata
        self._metadata = ModuleMetadata(
            module_id=self._module_id,
            module_type=self.MODULE_NAME,
            version=self.MODULE_VERSION,
            created_at=datetime.utcnow(),
            dependencies=list(self.REQUIRED_CAPABILITIES),
            capabilities=self.PROVIDED_CAPABILITIES.copy(),
        )
        
        # Health state
        self._health_checks: List[Callable[[], bool]] = []
        self._degraded_reason: Optional[str] = None
    
    # ═══════════════════════════════════════════════════════════════════════════
    # PROPERTIES
    # ═══════════════════════════════════════════════════════════════════════════
    
    @property
    def module_id(self) -> str:
        """Get the unique module identifier."""
        return self._module_id
    
    @property
    def status(self) -> ModuleStatus:
        """Get the current module status."""
        return self._status
    
    @property
    def is_ready(self) -> bool:
        """Check if the module is ready to process requests."""
        return self._status in (ModuleStatus.READY, ModuleStatus.RUNNING, ModuleStatus.DEGRADED)
    
    @property
    def metrics(self) -> ModuleMetrics:
        """Get the module metrics."""
        return self._metrics
    
    @property
    def metadata(self) -> ModuleMetadata:
        """Get the module metadata."""
        return self._metadata
    
    @property
    def config(self) -> Dict[str, Any]:
        """Get the module configuration."""
        return self._config.copy()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # LIFECYCLE MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def initialize(self) -> Result[None, Exception]:
        """
        Initialize the module. Must be called before use.
        
        Returns:
            Result indicating success or failure
        """
        async with self._status_lock:
            if self._status != ModuleStatus.UNINITIALIZED:
                return Err(ModuleAlreadyInitializedError(
                    f"Module {self._module_id} is already initialized (status: {self._status})"
                ))
            
            self._status = ModuleStatus.INITIALIZING
        
        try:
            # Call subclass initialization
            await self._on_initialize()
            
            async with self._status_lock:
                self._status = ModuleStatus.READY
            
            await self._emit_event("initialized")
            self._logger.info(f"Module {self._module_id} initialized successfully")
            return Ok(None)
            
        except Exception as e:
            async with self._status_lock:
                self._status = ModuleStatus.ERROR
            self._logger.error(f"Module {self._module_id} initialization failed: {e}")
            return Err(ModuleError(f"Initialization failed: {e}", cause=e))
    
    async def shutdown(self) -> Result[None, Exception]:
        """
        Gracefully shutdown the module.
        
        Returns:
            Result indicating success or failure
        """
        async with self._status_lock:
            if self._status == ModuleStatus.STOPPED:
                return Ok(None)
            
            if self._status == ModuleStatus.UNINITIALIZED:
                return Err(ModuleNotInitializedError(
                    f"Cannot shutdown uninitialized module {self._module_id}"
                ))
            
            self._status = ModuleStatus.STOPPING
        
        try:
            # Call subclass shutdown
            await self._on_shutdown()
            
            async with self._status_lock:
                self._status = ModuleStatus.STOPPED
            
            await self._emit_event("shutdown")
            self._logger.info(f"Module {self._module_id} shutdown successfully")
            return Ok(None)
            
        except Exception as e:
            async with self._status_lock:
                self._status = ModuleStatus.ERROR
            self._logger.error(f"Module {self._module_id} shutdown failed: {e}")
            return Err(ModuleShutdownError(f"Shutdown failed: {e}", cause=e))
    
    @asynccontextmanager
    async def lifecycle(self) -> AsyncIterator[BaseModule[InputT, OutputT]]:
        """
        Context manager for automatic lifecycle management.
        
        Example:
            async with module.lifecycle() as m:
                result = await m.execute(input, context)
        """
        init_result = await self.initialize()
        if isinstance(init_result, Err):
            raise init_result.error
        
        try:
            yield self
        finally:
            await self.shutdown()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # EXECUTION
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def execute(
        self,
        input: InputT,
        context: Optional[ExecutionContext] = None,
    ) -> Result[OutputT, Exception]:
        """
        Execute the module with the given input.
        
        Args:
            input: The input to process
            context: Optional execution context
            
        Returns:
            Result containing the output or an error
        """
        if not self.is_ready:
            return Err(ModuleNotInitializedError(
                f"Module {self._module_id} is not ready (status: {self._status})"
            ))
        
        # Create context if not provided
        if context is None:
            context = ExecutionContext(
                request_id=str(uuid.uuid4()),
                correlation_id=str(uuid.uuid4()),
                timestamp=datetime.utcnow(),
            )
        
        # Track metrics
        start_time = time.perf_counter()
        self._metrics.invocation_count += 1
        self._metrics.last_invocation = datetime.utcnow()
        
        try:
            # Validate input
            validation_result = await self._validate_input(input)
            if isinstance(validation_result, Err):
                return validation_result
            
            # Set status to running
            async with self._status_lock:
                previous_status = self._status
                self._status = ModuleStatus.RUNNING
            
            await self._emit_event("execution_started", {"input_type": type(input).__name__})
            
            # Execute the actual logic
            result = await self._execute(input, context)
            
            # Track success/failure
            if isinstance(result, Ok):
                self._metrics.success_count += 1
                await self._emit_event("execution_completed", {"success": True})
            else:
                self._metrics.error_count += 1
                self._metrics.last_error = str(result.error)
                await self._emit_event("execution_completed", {"success": False, "error": str(result.error)})
            
            return result
            
        except Exception as e:
            self._metrics.error_count += 1
            self._metrics.last_error = str(e)
            self._logger.exception(f"Unexpected error in {self._module_id}")
            await self._emit_event("execution_error", {"error": str(e)})
            return Err(e)
            
        finally:
            # Track latency
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            self._metrics.total_latency_ms += elapsed_ms
            
            # Restore status
            async with self._status_lock:
                if self._status == ModuleStatus.RUNNING:
                    self._status = previous_status if previous_status != ModuleStatus.RUNNING else ModuleStatus.READY
    
    # ═══════════════════════════════════════════════════════════════════════════
    # HEALTH CHECKS
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Perform a health check on the module.
        
        Returns:
            Dictionary containing health status information
        """
        is_healthy = self.is_ready and self._metrics.success_rate >= 0.5
        
        # Run custom health checks
        for check in self._health_checks:
            try:
                if not check():
                    is_healthy = False
                    break
            except Exception:
                is_healthy = False
                break
        
        return {
            "module_id": self._module_id,
            "module_type": self.MODULE_NAME,
            "status": self._status.name,
            "healthy": is_healthy,
            "degraded": self._status == ModuleStatus.DEGRADED,
            "degraded_reason": self._degraded_reason,
            "metrics": {
                "invocation_count": self._metrics.invocation_count,
                "success_rate": self._metrics.success_rate,
                "average_latency_ms": self._metrics.average_latency_ms,
            },
            "timestamp": datetime.utcnow().isoformat(),
        }
    
    def add_health_check(self, check: Callable[[], bool]) -> None:
        """Add a custom health check function."""
        self._health_checks.append(check)
    
    async def set_degraded(self, reason: str) -> None:
        """Set the module to degraded mode."""
        async with self._status_lock:
            self._status = ModuleStatus.DEGRADED
            self._degraded_reason = reason
        await self._emit_event("degraded", {"reason": reason})
        self._logger.warning(f"Module {self._module_id} entered degraded mode: {reason}")
    
    async def clear_degraded(self) -> None:
        """Clear degraded mode."""
        async with self._status_lock:
            if self._status == ModuleStatus.DEGRADED:
                self._status = ModuleStatus.READY
                self._degraded_reason = None
        await self._emit_event("recovered")
        self._logger.info(f"Module {self._module_id} recovered from degraded mode")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # EVENT SYSTEM
    # ═══════════════════════════════════════════════════════════════════════════
    
    def on(self, event_type: str, handler: AsyncEventHandler) -> None:
        """
        Subscribe to a module event.
        
        Args:
            event_type: The event type to subscribe to
            handler: Async handler function
        """
        if event_type not in self._event_handlers:
            self._event_handlers[event_type] = []
        self._event_handlers[event_type].append(handler)
    
    def off(self, event_type: str, handler: AsyncEventHandler) -> None:
        """
        Unsubscribe from a module event.
        
        Args:
            event_type: The event type to unsubscribe from
            handler: The handler to remove
        """
        if event_type in self._event_handlers:
            self._event_handlers[event_type] = [
                h for h in self._event_handlers[event_type] if h != handler
            ]
    
    async def _emit_event(self, event_type: str, data: Optional[Dict[str, Any]] = None) -> None:
        """Emit an event to all subscribers."""
        event = ModuleEvent(
            event_type=event_type,
            module_id=self._module_id,
            data=data or {},
        )
        
        handlers = self._event_handlers.get(event_type, [])
        handlers.extend(self._event_handlers.get("*", []))  # Wildcard handlers
        
        for handler in handlers:
            try:
                result = handler(event)
                if asyncio.iscoroutine(result):
                    await result
            except Exception as e:
                self._logger.warning(f"Event handler error for {event_type}: {e}")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ABSTRACT METHODS - TO BE IMPLEMENTED BY SUBCLASSES
    # ═══════════════════════════════════════════════════════════════════════════
    
    @abstractmethod
    async def _execute(
        self,
        input: InputT,
        context: ExecutionContext,
    ) -> Result[OutputT, Exception]:
        """
        Execute the module's core logic.
        
        This method must be implemented by subclasses.
        
        Args:
            input: The validated input
            context: The execution context
            
        Returns:
            Result containing the output or an error
        """
        ...
    
    async def _on_initialize(self) -> None:
        """
        Called during initialization.
        
        Override this method to perform custom initialization logic.
        """
        pass
    
    async def _on_shutdown(self) -> None:
        """
        Called during shutdown.
        
        Override this method to perform custom cleanup logic.
        """
        pass
    
    async def _validate_input(self, input: InputT) -> Result[None, Exception]:
        """
        Validate the input before execution.
        
        Override this method to add custom validation logic.
        
        Args:
            input: The input to validate
            
        Returns:
            Result indicating validation success or failure
        """
        return Ok(None)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STRING REPRESENTATION
    # ═══════════════════════════════════════════════════════════════════════════
    
    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"id={self._module_id!r}, "
            f"status={self._status.name}, "
            f"invocations={self._metrics.invocation_count}"
            f")"
        )
