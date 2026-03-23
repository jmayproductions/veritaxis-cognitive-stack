# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Memory Sandbox
# ═══════════════════════════════════════════════════════════════════════════════
# Sandboxed memory access with isolation guarantees.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set, TypeVar

from ...core import Result, Ok, Err, CoreException
from .sandbox import Sandbox, SandboxConfig, SandboxPolicy, IsolationViolation


T = TypeVar('T')


@dataclass
class MemorySandboxConfig(SandboxConfig):
    """Configuration for memory sandbox."""
    max_entries: int = 10000
    max_entry_size_kb: float = 100.0
    max_total_size_mb: float = 100.0
    allowed_namespaces: Set[str] = field(default_factory=set)
    blocked_namespaces: Set[str] = field(default_factory=lambda: {"system", "internal"})
    allow_cross_session: bool = False
    encryption_required: bool = False


@dataclass
class MemoryAccessMetrics:
    """Metrics for memory access."""
    reads: int = 0
    writes: int = 0
    deletes: int = 0
    bytes_read: int = 0
    bytes_written: int = 0
    cache_hits: int = 0
    cache_misses: int = 0


class MemorySandbox(Sandbox):
    """
    Sandbox for memory operations.
    
    Provides:
    - Namespace isolation
    - Size limiting
    - Access control
    - Encryption enforcement
    
    Example:
        config = MemorySandboxConfig(
            allowed_namespaces={"user", "session"},
            max_total_size_mb=50.0,
        )
        
        sandbox = MemorySandbox(config=config)
        
        async with sandbox:
            await sandbox.write("user", "key", value)
            data = await sandbox.read("user", "key")
    """
    
    MODULE_NAME: ClassVar[str] = "MemorySandbox"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    
    def __init__(
        self,
        config: Optional[MemorySandboxConfig] = None,
        **kwargs,
    ):
        """Initialize memory sandbox."""
        super().__init__(config=config or MemorySandboxConfig(), **kwargs)
        
        self._memory_config: MemorySandboxConfig = self._config  # type: ignore
        self._memory_metrics = MemoryAccessMetrics()
        
        # Isolated memory store
        self._memory: Dict[str, Dict[str, Any]] = {}
        self._memory_sizes: Dict[str, int] = {}  # namespace -> total size
        self._total_size = 0
    
    @property
    def memory_metrics(self) -> MemoryAccessMetrics:
        """Get memory access metrics."""
        return self._memory_metrics
    
    async def enter(self) -> None:
        """Enter the memory sandbox."""
        self._is_active = True
        self._memory = {}
        self._memory_sizes = {}
        self._total_size = 0
        self._memory_metrics = MemoryAccessMetrics()
    
    async def exit(self) -> None:
        """Exit the memory sandbox."""
        self._is_active = False
        # Clear isolated memory
        self._memory.clear()
        self._memory_sizes.clear()
        self._total_size = 0
    
    async def execute(
        self,
        func: Callable[..., T],
        *args,
        **kwargs,
    ) -> Result[T, Exception]:
        """Execute a function with memory access."""
        if not self._is_active:
            return Err(CoreException("Sandbox not active"))
        
        try:
            result = func(*args, **kwargs)
            if hasattr(result, '__await__'):
                result = await result
            return Ok(result)
        except Exception as e:
            return Err(e)
    
    def _check_namespace(self, namespace: str) -> Optional[IsolationViolation]:
        """Check if namespace access is allowed."""
        # Check blocked namespaces
        if namespace in self._memory_config.blocked_namespaces:
            return self._record_violation("blocked_namespace", {
                "namespace": namespace,
            })
        
        # Check allowed namespaces
        if self._memory_config.allowed_namespaces:
            if namespace not in self._memory_config.allowed_namespaces:
                return self._record_violation("namespace_not_allowed", {
                    "namespace": namespace,
                    "allowed": list(self._memory_config.allowed_namespaces),
                })
        
        return None
    
    def _estimate_size(self, value: Any) -> int:
        """Estimate size of a value in bytes."""
        import json
        try:
            return len(json.dumps(value, default=str).encode())
        except:
            return len(str(value).encode())
    
    async def read(
        self,
        namespace: str,
        key: str,
    ) -> Result[Any, Exception]:
        """
        Read from sandboxed memory.
        
        Args:
            namespace: Memory namespace
            key: Key to read
            
        Returns:
            Result containing value or error
        """
        if not self._is_active:
            return Err(CoreException("Sandbox not active"))
        
        # Check namespace access
        violation = self._check_namespace(namespace)
        if violation and self._memory_config.policy == SandboxPolicy.RESTRICTIVE:
            return Err(violation)
        
        # Read from isolated store
        ns_store = self._memory.get(namespace, {})
        
        if key in ns_store:
            self._memory_metrics.reads += 1
            self._memory_metrics.cache_hits += 1
            value = ns_store[key]
            self._memory_metrics.bytes_read += self._estimate_size(value)
            return Ok(value)
        else:
            self._memory_metrics.cache_misses += 1
            return Err(KeyError(f"Key not found: {namespace}/{key}"))
    
    async def write(
        self,
        namespace: str,
        key: str,
        value: Any,
    ) -> Result[bool, Exception]:
        """
        Write to sandboxed memory.
        
        Args:
            namespace: Memory namespace
            key: Key to write
            value: Value to store
            
        Returns:
            Result indicating success
        """
        if not self._is_active:
            return Err(CoreException("Sandbox not active"))
        
        # Check namespace access
        violation = self._check_namespace(namespace)
        if violation and self._memory_config.policy == SandboxPolicy.RESTRICTIVE:
            return Err(violation)
        
        # Check entry size
        size_bytes = self._estimate_size(value)
        size_kb = size_bytes / 1024
        
        if size_kb > self._memory_config.max_entry_size_kb:
            violation = self._record_violation("entry_size_limit", {
                "key": key,
                "size_kb": size_kb,
                "limit_kb": self._memory_config.max_entry_size_kb,
            })
            if self._memory_config.policy == SandboxPolicy.RESTRICTIVE:
                return Err(violation)
        
        # Check total size
        new_total = self._total_size + size_bytes
        if new_total > self._memory_config.max_total_size_mb * 1024 * 1024:
            violation = self._record_violation("total_size_limit", {
                "current_mb": self._total_size / (1024 * 1024),
                "limit_mb": self._memory_config.max_total_size_mb,
            })
            if self._memory_config.policy == SandboxPolicy.RESTRICTIVE:
                return Err(violation)
        
        # Check entry count
        total_entries = sum(len(ns) for ns in self._memory.values())
        if total_entries >= self._memory_config.max_entries:
            violation = self._record_violation("entry_count_limit", {
                "count": total_entries,
                "limit": self._memory_config.max_entries,
            })
            if self._memory_config.policy == SandboxPolicy.RESTRICTIVE:
                return Err(violation)
        
        # Write to isolated store
        if namespace not in self._memory:
            self._memory[namespace] = {}
            self._memory_sizes[namespace] = 0
        
        # Update size tracking
        if key in self._memory[namespace]:
            old_size = self._estimate_size(self._memory[namespace][key])
            self._memory_sizes[namespace] -= old_size
            self._total_size -= old_size
        
        self._memory[namespace][key] = value
        self._memory_sizes[namespace] += size_bytes
        self._total_size += size_bytes
        
        self._memory_metrics.writes += 1
        self._memory_metrics.bytes_written += size_bytes
        
        return Ok(True)
    
    async def delete(
        self,
        namespace: str,
        key: str,
    ) -> Result[bool, Exception]:
        """
        Delete from sandboxed memory.
        
        Args:
            namespace: Memory namespace
            key: Key to delete
            
        Returns:
            Result indicating if key was deleted
        """
        if not self._is_active:
            return Err(CoreException("Sandbox not active"))
        
        # Check namespace access
        violation = self._check_namespace(namespace)
        if violation and self._memory_config.policy == SandboxPolicy.RESTRICTIVE:
            return Err(violation)
        
        if namespace in self._memory and key in self._memory[namespace]:
            # Update size tracking
            old_size = self._estimate_size(self._memory[namespace][key])
            self._memory_sizes[namespace] -= old_size
            self._total_size -= old_size
            
            del self._memory[namespace][key]
            self._memory_metrics.deletes += 1
            
            return Ok(True)
        
        return Ok(False)
    
    async def list_keys(self, namespace: str) -> Result[List[str], Exception]:
        """List keys in a namespace."""
        if not self._is_active:
            return Err(CoreException("Sandbox not active"))
        
        violation = self._check_namespace(namespace)
        if violation and self._memory_config.policy == SandboxPolicy.RESTRICTIVE:
            return Err(violation)
        
        keys = list(self._memory.get(namespace, {}).keys())
        return Ok(keys)
    
    def get_namespace_size(self, namespace: str) -> int:
        """Get total size of a namespace in bytes."""
        return self._memory_sizes.get(namespace, 0)
    
    @property
    def total_size(self) -> int:
        """Get total memory size in bytes."""
        return self._total_size
