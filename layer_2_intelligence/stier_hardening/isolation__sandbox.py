# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Base Sandbox
# ═══════════════════════════════════════════════════════════════════════════════
# Foundation for isolation and sandboxing.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set, TypeVar

from ...core import BaseModule, Result, Ok, Err, CoreException


T = TypeVar('T')


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class SandboxPolicy(Enum):
    """Sandbox security policies."""
    PERMISSIVE = auto()    # Log violations, allow execution
    RESTRICTIVE = auto()   # Block violations, fail execution
    ISOLATED = auto()      # Full isolation, no external access
    MONITORED = auto()     # Allow with full monitoring


class IsolationViolation(Exception):
    """Exception for sandbox policy violations."""
    
    def __init__(
        self,
        message: str,
        violation_type: str,
        sandbox_id: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.violation_type = violation_type
        self.sandbox_id = sandbox_id
        self.details = details or {}
        self.timestamp = datetime.utcnow()


@dataclass
class ResourceLimits:
    """Resource limits for sandboxed execution."""
    max_memory_mb: int = 256
    max_cpu_time_seconds: float = 30.0
    max_execution_time: timedelta = field(default_factory=lambda: timedelta(minutes=5))
    max_network_calls: int = 100
    max_file_operations: int = 1000
    max_concurrent_tasks: int = 10


@dataclass
class SandboxConfig:
    """Configuration for sandbox."""
    policy: SandboxPolicy = SandboxPolicy.RESTRICTIVE
    limits: ResourceLimits = field(default_factory=ResourceLimits)
    allowed_modules: Set[str] = field(default_factory=set)
    blocked_modules: Set[str] = field(default_factory=lambda: {
        "os", "subprocess", "sys", "importlib",
        "ctypes", "multiprocessing", "__builtins__",
    })
    allowed_paths: Set[str] = field(default_factory=set)
    blocked_paths: Set[str] = field(default_factory=lambda: {
        "/etc", "/var", "/root", "/home",
        "C:\\Windows", "C:\\Users",
    })
    network_allowed: bool = False
    file_write_allowed: bool = False


@dataclass
class SandboxMetrics:
    """Metrics from sandbox execution."""
    memory_used_mb: float = 0.0
    cpu_time_seconds: float = 0.0
    execution_time: timedelta = field(default_factory=lambda: timedelta())
    network_calls: int = 0
    file_operations: int = 0
    violations: List[Dict[str, Any]] = field(default_factory=list)


# ═══════════════════════════════════════════════════════════════════════════════
# BASE SANDBOX
# ═══════════════════════════════════════════════════════════════════════════════

class Sandbox(BaseModule, ABC):
    """
    Base class for sandboxed execution environments.
    
    Provides:
    - Resource limiting
    - Policy enforcement
    - Violation tracking
    - Metrics collection
    
    Subclass to create specific sandbox types.
    """
    
    MODULE_NAME: ClassVar[str] = "Sandbox"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"isolation", "sandboxing", "security"}
    
    def __init__(
        self,
        sandbox_id: Optional[str] = None,
        config: Optional[SandboxConfig] = None,
        **kwargs,
    ):
        """
        Initialize the sandbox.
        
        Args:
            sandbox_id: Unique sandbox identifier
            config: Sandbox configuration
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        import uuid
        self._sandbox_id = sandbox_id or f"sandbox-{uuid.uuid4().hex[:8]}"
        self._config = config or SandboxConfig()
        self._metrics = SandboxMetrics()
        self._is_active = False
        self._violation_handlers: List[Callable[[IsolationViolation], None]] = []
    
    @property
    def sandbox_id(self) -> str:
        """Get sandbox ID."""
        return self._sandbox_id
    
    @property
    def is_active(self) -> bool:
        """Check if sandbox is active."""
        return self._is_active
    
    @property
    def metrics(self) -> SandboxMetrics:
        """Get sandbox metrics."""
        return self._metrics
    
    def add_violation_handler(
        self,
        handler: Callable[[IsolationViolation], None],
    ) -> None:
        """Add a handler for violations."""
        self._violation_handlers.append(handler)
    
    def _record_violation(
        self,
        violation_type: str,
        details: Dict[str, Any],
    ) -> IsolationViolation:
        """Record a violation."""
        violation = IsolationViolation(
            message=f"{violation_type}: {details}",
            violation_type=violation_type,
            sandbox_id=self._sandbox_id,
            details=details,
        )
        
        self._metrics.violations.append({
            "type": violation_type,
            "details": details,
            "timestamp": violation.timestamp.isoformat(),
        })
        
        # Notify handlers
        for handler in self._violation_handlers:
            try:
                handler(violation)
            except Exception:
                pass
        
        return violation
    
    def _check_limits(self) -> Optional[IsolationViolation]:
        """Check if resource limits are exceeded."""
        limits = self._config.limits
        
        if self._metrics.memory_used_mb > limits.max_memory_mb:
            return self._record_violation("memory_limit", {
                "used": self._metrics.memory_used_mb,
                "limit": limits.max_memory_mb,
            })
        
        if self._metrics.cpu_time_seconds > limits.max_cpu_time_seconds:
            return self._record_violation("cpu_limit", {
                "used": self._metrics.cpu_time_seconds,
                "limit": limits.max_cpu_time_seconds,
            })
        
        if self._metrics.execution_time > limits.max_execution_time:
            return self._record_violation("execution_time_limit", {
                "used": str(self._metrics.execution_time),
                "limit": str(limits.max_execution_time),
            })
        
        if self._metrics.network_calls > limits.max_network_calls:
            return self._record_violation("network_limit", {
                "used": self._metrics.network_calls,
                "limit": limits.max_network_calls,
            })
        
        return None
    
    def _check_module_access(self, module_name: str) -> Optional[IsolationViolation]:
        """Check if module access is allowed."""
        # Check blocklist
        for blocked in self._config.blocked_modules:
            if module_name == blocked or module_name.startswith(f"{blocked}."):
                return self._record_violation("blocked_module", {
                    "module": module_name,
                    "blocked": blocked,
                })
        
        # Check allowlist if configured
        if self._config.allowed_modules:
            allowed = False
            for allow in self._config.allowed_modules:
                if module_name == allow or module_name.startswith(f"{allow}."):
                    allowed = True
                    break
            
            if not allowed:
                return self._record_violation("module_not_allowed", {
                    "module": module_name,
                })
        
        return None
    
    def _check_path_access(
        self,
        path: str,
        write: bool = False,
    ) -> Optional[IsolationViolation]:
        """Check if path access is allowed."""
        # Check write permission
        if write and not self._config.file_write_allowed:
            return self._record_violation("write_not_allowed", {
                "path": path,
            })
        
        # Check blocked paths
        for blocked in self._config.blocked_paths:
            if path.startswith(blocked):
                return self._record_violation("blocked_path", {
                    "path": path,
                    "blocked": blocked,
                })
        
        # Check allowed paths if configured
        if self._config.allowed_paths:
            allowed = False
            for allow in self._config.allowed_paths:
                if path.startswith(allow):
                    allowed = True
                    break
            
            if not allowed:
                return self._record_violation("path_not_allowed", {
                    "path": path,
                })
        
        return None
    
    def _check_network_access(self) -> Optional[IsolationViolation]:
        """Check if network access is allowed."""
        if not self._config.network_allowed:
            return self._record_violation("network_not_allowed", {})
        
        return None
    
    @abstractmethod
    async def enter(self) -> None:
        """Enter the sandbox."""
        pass
    
    @abstractmethod
    async def exit(self) -> None:
        """Exit the sandbox."""
        pass
    
    @abstractmethod
    async def execute(
        self,
        func: Callable[..., T],
        *args,
        **kwargs,
    ) -> Result[T, Exception]:
        """Execute a function in the sandbox."""
        pass
    
    async def __aenter__(self) -> 'Sandbox':
        """Async context manager entry."""
        await self.enter()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Async context manager exit."""
        await self.exit()
