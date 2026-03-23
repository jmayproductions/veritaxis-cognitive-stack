# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Tool Sandbox
# ═══════════════════════════════════════════════════════════════════════════════
# Sandboxed execution environment for tools.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set, TypeVar

from ...core import BaseTool, Result, Ok, Err, CoreException
from .sandbox import Sandbox, SandboxConfig, SandboxPolicy, IsolationViolation


T = TypeVar('T')


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class ToolSandboxConfig(SandboxConfig):
    """Configuration specific to tool sandboxing."""
    # Execution limits
    max_execution_time: timedelta = field(default_factory=lambda: timedelta(seconds=30))
    max_retries: int = 3
    
    # File access
    allowed_read_paths: Set[str] = field(default_factory=set)
    allowed_write_paths: Set[str] = field(default_factory=set)
    max_file_size_mb: float = 10.0
    
    # Network
    allowed_hosts: Set[str] = field(default_factory=set)
    blocked_hosts: Set[str] = field(default_factory=lambda: {
        "localhost", "127.0.0.1", "0.0.0.0",
        "169.254.169.254",  # AWS metadata
    })
    max_request_size_mb: float = 5.0
    max_response_size_mb: float = 50.0
    
    # Code execution
    allow_code_execution: bool = False
    allowed_languages: Set[str] = field(default_factory=lambda: {"python"})


@dataclass
class ToolExecutionMetrics:
    """Metrics from sandboxed tool execution."""
    executions: int = 0
    successes: int = 0
    failures: int = 0
    total_duration_ms: float = 0.0
    bytes_read: int = 0
    bytes_written: int = 0
    network_requests: int = 0


# ═══════════════════════════════════════════════════════════════════════════════
# TOOL SANDBOX
# ═══════════════════════════════════════════════════════════════════════════════

class ToolSandbox(Sandbox):
    """
    Sandbox for tool execution.
    
    Provides:
    - File access control
    - Network access control
    - Code execution sandboxing
    - Resource limiting
    
    Example:
        config = ToolSandboxConfig(
            allowed_read_paths={"/data"},
            allowed_hosts={"api.example.com"},
        )
        
        sandbox = ToolSandbox(config=config)
        
        async with sandbox:
            result = await sandbox.execute_tool(tool, args)
    """
    
    MODULE_NAME: ClassVar[str] = "ToolSandbox"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    
    def __init__(
        self,
        config: Optional[ToolSandboxConfig] = None,
        **kwargs,
    ):
        """Initialize tool sandbox."""
        super().__init__(config=config or ToolSandboxConfig(), **kwargs)
        
        self._tool_config: ToolSandboxConfig = self._config  # type: ignore
        self._tool_metrics = ToolExecutionMetrics()
    
    @property
    def tool_metrics(self) -> ToolExecutionMetrics:
        """Get tool-specific metrics."""
        return self._tool_metrics
    
    async def enter(self) -> None:
        """Enter the tool sandbox."""
        self._is_active = True
        self._tool_metrics = ToolExecutionMetrics()
        self._logger.info(f"Tool sandbox {self._sandbox_id} activated")
    
    async def exit(self) -> None:
        """Exit the tool sandbox."""
        self._is_active = False
        self._logger.info(
            f"Tool sandbox {self._sandbox_id} deactivated - "
            f"executions={self._tool_metrics.executions}, "
            f"success_rate={self._tool_metrics.successes}/{self._tool_metrics.executions}"
        )
    
    async def execute(
        self,
        func: Callable[..., T],
        *args,
        **kwargs,
    ) -> Result[T, Exception]:
        """Execute a function in the tool sandbox."""
        if not self._is_active:
            return Err(CoreException("Sandbox not active"))
        
        start_time = datetime.utcnow()
        self._tool_metrics.executions += 1
        
        try:
            # Apply timeout
            result = await asyncio.wait_for(
                self._run_func(func, *args, **kwargs),
                timeout=self._tool_config.max_execution_time.total_seconds(),
            )
            
            self._tool_metrics.successes += 1
            duration = (datetime.utcnow() - start_time).total_seconds() * 1000
            self._tool_metrics.total_duration_ms += duration
            
            return Ok(result)
            
        except asyncio.TimeoutError:
            self._tool_metrics.failures += 1
            violation = self._record_violation("execution_timeout", {
                "timeout": str(self._tool_config.max_execution_time),
            })
            return Err(violation)
            
        except Exception as e:
            self._tool_metrics.failures += 1
            return Err(e)
    
    async def _run_func(
        self,
        func: Callable[..., T],
        *args,
        **kwargs,
    ) -> T:
        """Run function with monitoring."""
        result = func(*args, **kwargs)
        if hasattr(result, '__await__'):
            result = await result
        return result
    
    def check_file_read(self, path: str) -> Result[bool, IsolationViolation]:
        """
        Check if file read is allowed.
        
        Args:
            path: File path to read
            
        Returns:
            Result indicating if read is allowed
        """
        # Normalize path
        normalized = str(Path(path).resolve())
        
        # Check blocked paths
        violation = self._check_path_access(normalized, write=False)
        if violation:
            if self._tool_config.policy == SandboxPolicy.RESTRICTIVE:
                return Err(violation)
        
        # Check allowed paths
        if self._tool_config.allowed_read_paths:
            allowed = False
            for allow_path in self._tool_config.allowed_read_paths:
                if normalized.startswith(str(Path(allow_path).resolve())):
                    allowed = True
                    break
            
            if not allowed:
                violation = self._record_violation("read_path_not_allowed", {
                    "path": path,
                })
                if self._tool_config.policy == SandboxPolicy.RESTRICTIVE:
                    return Err(violation)
        
        return Ok(True)
    
    def check_file_write(self, path: str, size_bytes: int = 0) -> Result[bool, IsolationViolation]:
        """
        Check if file write is allowed.
        
        Args:
            path: File path to write
            size_bytes: Size of data to write
            
        Returns:
            Result indicating if write is allowed
        """
        if not self._tool_config.file_write_allowed:
            violation = self._record_violation("write_not_allowed", {"path": path})
            if self._tool_config.policy == SandboxPolicy.RESTRICTIVE:
                return Err(violation)
        
        # Normalize path
        normalized = str(Path(path).resolve())
        
        # Check allowed write paths
        if self._tool_config.allowed_write_paths:
            allowed = False
            for allow_path in self._tool_config.allowed_write_paths:
                if normalized.startswith(str(Path(allow_path).resolve())):
                    allowed = True
                    break
            
            if not allowed:
                violation = self._record_violation("write_path_not_allowed", {
                    "path": path,
                })
                if self._tool_config.policy == SandboxPolicy.RESTRICTIVE:
                    return Err(violation)
        
        # Check file size
        size_mb = size_bytes / (1024 * 1024)
        if size_mb > self._tool_config.max_file_size_mb:
            violation = self._record_violation("file_size_limit", {
                "path": path,
                "size_mb": size_mb,
                "limit_mb": self._tool_config.max_file_size_mb,
            })
            if self._tool_config.policy == SandboxPolicy.RESTRICTIVE:
                return Err(violation)
        
        return Ok(True)
    
    def check_network_request(
        self,
        host: str,
        request_size_bytes: int = 0,
    ) -> Result[bool, IsolationViolation]:
        """
        Check if network request is allowed.
        
        Args:
            host: Target host
            request_size_bytes: Size of request
            
        Returns:
            Result indicating if request is allowed
        """
        if not self._tool_config.network_allowed:
            violation = self._record_violation("network_not_allowed", {"host": host})
            if self._tool_config.policy == SandboxPolicy.RESTRICTIVE:
                return Err(violation)
        
        # Check blocked hosts
        if host in self._tool_config.blocked_hosts:
            violation = self._record_violation("blocked_host", {"host": host})
            if self._tool_config.policy == SandboxPolicy.RESTRICTIVE:
                return Err(violation)
        
        # Check allowed hosts
        if self._tool_config.allowed_hosts:
            if host not in self._tool_config.allowed_hosts:
                violation = self._record_violation("host_not_allowed", {
                    "host": host,
                    "allowed": list(self._tool_config.allowed_hosts),
                })
                if self._tool_config.policy == SandboxPolicy.RESTRICTIVE:
                    return Err(violation)
        
        # Check request size
        size_mb = request_size_bytes / (1024 * 1024)
        if size_mb > self._tool_config.max_request_size_mb:
            violation = self._record_violation("request_size_limit", {
                "size_mb": size_mb,
                "limit_mb": self._tool_config.max_request_size_mb,
            })
            if self._tool_config.policy == SandboxPolicy.RESTRICTIVE:
                return Err(violation)
        
        return Ok(True)
    
    def record_file_read(self, size_bytes: int) -> None:
        """Record a file read."""
        self._tool_metrics.bytes_read += size_bytes
    
    def record_file_write(self, size_bytes: int) -> None:
        """Record a file write."""
        self._tool_metrics.bytes_written += size_bytes
    
    def record_network_request(self) -> None:
        """Record a network request."""
        self._tool_metrics.network_requests += 1
    
    async def execute_tool(
        self,
        tool: BaseTool,
        arguments: Dict[str, Any],
    ) -> Result[Any, Exception]:
        """
        Execute a tool in the sandbox.
        
        Args:
            tool: Tool to execute
            arguments: Tool arguments
            
        Returns:
            Result containing tool output
        """
        if not self._is_active:
            await self.enter()
        
        async def run_tool():
            return await tool.execute(**arguments)
        
        return await self.execute(run_tool)
