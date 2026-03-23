# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Plugin Sandbox
# ═══════════════════════════════════════════════════════════════════════════════
# Sandboxed execution environment for plugins.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set, TypeVar

from ...core import Result, Ok, Err, CoreException
from ...plugins import BasePlugin, PluginCapability
from .sandbox import Sandbox, SandboxConfig, SandboxPolicy, IsolationViolation


T = TypeVar('T')


@dataclass
class PluginSandboxConfig(SandboxConfig):
    """Configuration for plugin sandbox."""
    # Capability restrictions
    allowed_capabilities: Set[PluginCapability] = field(default_factory=set)
    blocked_capabilities: Set[PluginCapability] = field(default_factory=set)
    
    # API access
    allowed_apis: Set[str] = field(default_factory=set)
    blocked_apis: Set[str] = field(default_factory=lambda: {
        "system.shutdown",
        "system.config",
        "security.*",
    })
    
    # Resource limits
    max_memory_mb: int = 128
    max_cpu_percent: float = 25.0
    max_execution_time: timedelta = field(default_factory=lambda: timedelta(seconds=60))
    
    # Lifecycle
    restart_on_crash: bool = True
    max_restarts: int = 3
    restart_cooldown: timedelta = field(default_factory=lambda: timedelta(seconds=30))


@dataclass
class PluginExecutionMetrics:
    """Metrics for plugin execution."""
    activations: int = 0
    deactivations: int = 0
    crashes: int = 0
    restarts: int = 0
    api_calls: int = 0
    violations: int = 0
    total_execution_time: timedelta = field(default_factory=lambda: timedelta())


class PluginSandbox(Sandbox):
    """
    Sandbox for plugin execution.
    
    Provides:
    - Capability restrictions
    - API access control
    - Resource limiting
    - Crash isolation
    - Automatic restart
    
    Example:
        config = PluginSandboxConfig(
            allowed_capabilities={PluginCapability.TOOL},
            max_memory_mb=64,
        )
        
        sandbox = PluginSandbox(config=config)
        
        async with sandbox:
            await sandbox.load_plugin(my_plugin)
            result = await sandbox.call_plugin("method", args)
    """
    
    MODULE_NAME: ClassVar[str] = "PluginSandbox"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    
    def __init__(
        self,
        config: Optional[PluginSandboxConfig] = None,
        **kwargs,
    ):
        """Initialize plugin sandbox."""
        super().__init__(config=config or PluginSandboxConfig(), **kwargs)
        
        self._plugin_config: PluginSandboxConfig = self._config  # type: ignore
        self._plugin_metrics = PluginExecutionMetrics()
        
        self._loaded_plugin: Optional[BasePlugin] = None
        self._restart_count = 0
        self._last_restart: Optional[datetime] = None
    
    @property
    def plugin_metrics(self) -> PluginExecutionMetrics:
        """Get plugin execution metrics."""
        return self._plugin_metrics
    
    @property
    def loaded_plugin(self) -> Optional[BasePlugin]:
        """Get the loaded plugin."""
        return self._loaded_plugin
    
    async def enter(self) -> None:
        """Enter the plugin sandbox."""
        self._is_active = True
        self._restart_count = 0
        self._last_restart = None
        self._plugin_metrics = PluginExecutionMetrics()
    
    async def exit(self) -> None:
        """Exit the plugin sandbox."""
        # Deactivate plugin if loaded
        if self._loaded_plugin:
            try:
                await self._loaded_plugin.deactivate()
                self._plugin_metrics.deactivations += 1
            except Exception:
                pass
        
        self._loaded_plugin = None
        self._is_active = False
    
    async def execute(
        self,
        func: Callable[..., T],
        *args,
        **kwargs,
    ) -> Result[T, Exception]:
        """Execute a function in the plugin sandbox."""
        if not self._is_active:
            return Err(CoreException("Sandbox not active"))
        
        start_time = datetime.utcnow()
        
        try:
            result = await asyncio.wait_for(
                self._run_func(func, *args, **kwargs),
                timeout=self._plugin_config.max_execution_time.total_seconds(),
            )
            
            elapsed = datetime.utcnow() - start_time
            self._plugin_metrics.total_execution_time += elapsed
            
            return Ok(result)
            
        except asyncio.TimeoutError:
            violation = self._record_violation("execution_timeout", {
                "timeout": str(self._plugin_config.max_execution_time),
            })
            return Err(violation)
            
        except Exception as e:
            self._plugin_metrics.crashes += 1
            
            # Attempt restart if configured
            if self._plugin_config.restart_on_crash:
                await self._attempt_restart()
            
            return Err(e)
    
    async def _run_func(
        self,
        func: Callable[..., T],
        *args,
        **kwargs,
    ) -> T:
        """Run function."""
        result = func(*args, **kwargs)
        if hasattr(result, '__await__'):
            result = await result
        return result
    
    def _check_capability(
        self,
        capability: PluginCapability,
    ) -> Optional[IsolationViolation]:
        """Check if capability is allowed."""
        # Check blocked
        if capability in self._plugin_config.blocked_capabilities:
            return self._record_violation("blocked_capability", {
                "capability": capability.name,
            })
        
        # Check allowed
        if self._plugin_config.allowed_capabilities:
            if capability not in self._plugin_config.allowed_capabilities:
                return self._record_violation("capability_not_allowed", {
                    "capability": capability.name,
                    "allowed": [c.name for c in self._plugin_config.allowed_capabilities],
                })
        
        return None
    
    def _check_api_access(self, api_path: str) -> Optional[IsolationViolation]:
        """Check if API access is allowed."""
        # Check blocked (supports wildcards)
        for blocked in self._plugin_config.blocked_apis:
            if blocked.endswith("*"):
                if api_path.startswith(blocked[:-1]):
                    return self._record_violation("blocked_api", {
                        "api": api_path,
                        "pattern": blocked,
                    })
            elif api_path == blocked:
                return self._record_violation("blocked_api", {
                    "api": api_path,
                })
        
        # Check allowed (if configured)
        if self._plugin_config.allowed_apis:
            allowed = False
            for allow in self._plugin_config.allowed_apis:
                if allow.endswith("*"):
                    if api_path.startswith(allow[:-1]):
                        allowed = True
                        break
                elif api_path == allow:
                    allowed = True
                    break
            
            if not allowed:
                return self._record_violation("api_not_allowed", {
                    "api": api_path,
                })
        
        return None
    
    async def load_plugin(
        self,
        plugin: BasePlugin,
    ) -> Result[bool, Exception]:
        """
        Load a plugin into the sandbox.
        
        Args:
            plugin: Plugin to load
            
        Returns:
            Result indicating success
        """
        if not self._is_active:
            return Err(CoreException("Sandbox not active"))
        
        # Check capabilities
        for capability in plugin.CAPABILITIES:
            violation = self._check_capability(capability)
            if violation and self._plugin_config.policy == SandboxPolicy.RESTRICTIVE:
                return Err(violation)
        
        try:
            # Initialize and activate
            await plugin.initialize()
            result = await plugin.activate()
            
            if result.is_err():
                return Err(result.error)
            
            self._loaded_plugin = plugin
            self._plugin_metrics.activations += 1
            
            return Ok(True)
            
        except Exception as e:
            return Err(e)
    
    async def call_plugin(
        self,
        method: str,
        *args,
        **kwargs,
    ) -> Result[Any, Exception]:
        """
        Call a method on the loaded plugin.
        
        Args:
            method: Method name to call
            *args: Positional arguments
            **kwargs: Keyword arguments
            
        Returns:
            Result containing method return value
        """
        if not self._loaded_plugin:
            return Err(CoreException("No plugin loaded"))
        
        # Check API access
        api_path = f"plugin.{method}"
        violation = self._check_api_access(api_path)
        if violation and self._plugin_config.policy == SandboxPolicy.RESTRICTIVE:
            self._plugin_metrics.violations += 1
            return Err(violation)
        
        self._plugin_metrics.api_calls += 1
        
        # Get method
        if not hasattr(self._loaded_plugin, method):
            return Err(CoreException(f"Plugin has no method: {method}"))
        
        func = getattr(self._loaded_plugin, method)
        
        return await self.execute(func, *args, **kwargs)
    
    async def _attempt_restart(self) -> bool:
        """Attempt to restart the crashed plugin."""
        if not self._loaded_plugin:
            return False
        
        # Check restart limit
        if self._restart_count >= self._plugin_config.max_restarts:
            self._logger.warning(
                f"Plugin exceeded max restarts ({self._plugin_config.max_restarts})"
            )
            return False
        
        # Check cooldown
        if self._last_restart:
            elapsed = datetime.utcnow() - self._last_restart
            if elapsed < self._plugin_config.restart_cooldown:
                return False
        
        try:
            # Deactivate
            try:
                await self._loaded_plugin.deactivate()
            except Exception:
                pass
            
            # Reactivate
            result = await self._loaded_plugin.activate()
            
            if result.is_ok():
                self._restart_count += 1
                self._last_restart = datetime.utcnow()
                self._plugin_metrics.restarts += 1
                self._logger.info(f"Plugin restarted ({self._restart_count}/{self._plugin_config.max_restarts})")
                return True
            
            return False
            
        except Exception as e:
            self._logger.error(f"Failed to restart plugin: {e}")
            return False
    
    async def unload_plugin(self) -> Result[bool, Exception]:
        """Unload the current plugin."""
        if not self._loaded_plugin:
            return Ok(True)
        
        try:
            await self._loaded_plugin.deactivate()
            await self._loaded_plugin.shutdown()
            
            self._loaded_plugin = None
            self._plugin_metrics.deactivations += 1
            
            return Ok(True)
            
        except Exception as e:
            return Err(e)
