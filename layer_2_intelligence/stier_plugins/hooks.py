"""
Plugin Lifecycle Hooks System
==============================

Advanced lifecycle management with hooks for plugin events.

Features:
- on_load - Called when plugin is loaded/discovered
- on_unload - Called when plugin is unloaded
- on_error - Called when plugin encounters error
- on_configure - Called when plugin is configured
- on_activate - Called when plugin is activated
- on_deactivate - Called when plugin is deactivated

Hook registration:
- Decorator-based (@on_load, @on_unload, @on_error)
- Programmatic registration (register_hook)
- Global and per-plugin hooks

Usage:
    from S_TIER_LLM_CORE.plugins.hooks import HookManager, on_load, on_unload
    
    # Using decorators
    @on_load
    async def setup_database(plugin, context):
        await plugin.db.connect()
    
    @on_unload
    async def cleanup_database(plugin, context):
        await plugin.db.disconnect()
    
    # Programmatic
    hook_manager = HookManager()
    hook_manager.register_hook('on_load', 'my_plugin', setup_database)
"""

from __future__ import annotations

import asyncio
import functools
import logging
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Callable, Coroutine, Dict, List, Optional, Set, Union

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class HookType(Enum):
    """Types of lifecycle hooks."""
    ON_LOAD = "on_load"                # Plugin loaded/discovered
    ON_UNLOAD = "on_unload"            # Plugin unloaded
    ON_CONFIGURE = "on_configure"      # Plugin configured
    ON_ACTIVATE = "on_activate"        # Plugin activated
    ON_DEACTIVATE = "on_deactivate"    # Plugin deactivated
    ON_ERROR = "on_error"              # Plugin error occurred
    ON_READY = "on_ready"              # Plugin ready for use


@dataclass
class HookContext:
    """Context passed to hooks."""
    plugin_name: str
    hook_type: HookType
    plugin_instance: Optional[Any] = None
    config: Optional[Dict[str, Any]] = None
    error: Optional[Exception] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


HookFunction = Callable[[Any, HookContext], Union[None, Coroutine[Any, Any, None]]]


# ═══════════════════════════════════════════════════════════════════════════════
# HOOK MANAGER
# ═══════════════════════════════════════════════════════════════════════════════

class HookManager:
    """
    Manages plugin lifecycle hooks.
    
    Features:
    - Register hooks for specific plugins or globally
    - Execute hooks in registration order
    - Support sync and async hooks
    - Error handling with error hooks
    - Hook priorities
    """
    
    def __init__(self):
        """Initialize hook manager."""
        # Hooks: {hook_type: {plugin_name: [hook_functions]}}
        # plugin_name can be '*' for global hooks
        self._hooks: Dict[HookType, Dict[str, List[HookFunction]]] = {
            hook_type: {} for hook_type in HookType
        }
        
        # Hook priorities: {(hook_type, plugin_name, hook_fn): priority}
        self._priorities: Dict[tuple, int] = {}
    
    def register_hook(
        self,
        hook_type: Union[HookType, str],
        plugin_name: str,
        hook_function: HookFunction,
        priority: int = 0
    ) -> None:
        """
        Register a lifecycle hook.
        
        Args:
            hook_type: Type of hook (HookType or string)
            plugin_name: Plugin name ('*' for global hooks)
            hook_function: Function to call (sync or async)
            priority: Hook priority (higher = earlier execution)
        """
        # Convert string to enum
        if isinstance(hook_type, str):
            hook_type = HookType(hook_type)
        
        # Initialize plugin hooks list if needed
        if plugin_name not in self._hooks[hook_type]:
            self._hooks[hook_type][plugin_name] = []
        
        # Add hook
        self._hooks[hook_type][plugin_name].append(hook_function)
        
        # Store priority
        key = (hook_type, plugin_name, id(hook_function))
        self._priorities[key] = priority
        
        # Sort by priority (highest first)
        self._hooks[hook_type][plugin_name].sort(
            key=lambda fn: self._priorities.get((hook_type, plugin_name, id(fn)), 0),
            reverse=True
        )
        
        logger.debug(
            f"Registered {hook_type.value} hook for '{plugin_name}' "
            f"(priority={priority})"
        )
    
    def unregister_hook(
        self,
        hook_type: Union[HookType, str],
        plugin_name: str,
        hook_function: Optional[HookFunction] = None
    ) -> int:
        """
        Unregister lifecycle hook(s).
        
        Args:
            hook_type: Type of hook
            plugin_name: Plugin name
            hook_function: Specific function to remove (None = all)
            
        Returns:
            Number of hooks removed
        """
        if isinstance(hook_type, str):
            hook_type = HookType(hook_type)
        
        if plugin_name not in self._hooks[hook_type]:
            return 0
        
        if hook_function is None:
            # Remove all hooks for this plugin/type
            count = len(self._hooks[hook_type][plugin_name])
            del self._hooks[hook_type][plugin_name]
            return count
        else:
            # Remove specific hook
            hooks = self._hooks[hook_type][plugin_name]
            try:
                hooks.remove(hook_function)
                return 1
            except ValueError:
                return 0
    
    async def execute_hooks(
        self,
        hook_type: Union[HookType, str],
        plugin_name: str,
        plugin_instance: Optional[Any] = None,
        config: Optional[Dict[str, Any]] = None,
        error: Optional[Exception] = None,
        **metadata
    ) -> List[Any]:
        """
        Execute hooks for a plugin.
        
        Executes both plugin-specific and global hooks.
        
        Args:
            hook_type: Type of hook to execute
            plugin_name: Plugin name
            plugin_instance: Plugin instance (if available)
            config: Plugin configuration
            error: Error that occurred (for error hooks)
            **metadata: Additional context metadata
            
        Returns:
            List of hook return values
        """
        if isinstance(hook_type, str):
            hook_type = HookType(hook_type)
        
        # Create context
        context = HookContext(
            plugin_name=plugin_name,
            hook_type=hook_type,
            plugin_instance=plugin_instance,
            config=config or {},
            error=error,
            metadata=metadata
        )
        
        results = []
        
        # Get hooks to execute (global + plugin-specific)
        hooks_to_run = []
        
        # Global hooks (apply to all plugins)
        if '*' in self._hooks[hook_type]:
            hooks_to_run.extend(self._hooks[hook_type]['*'])
        
        # Plugin-specific hooks
        if plugin_name in self._hooks[hook_type]:
            hooks_to_run.extend(self._hooks[hook_type][plugin_name])
        
        # Execute hooks
        for hook_fn in hooks_to_run:
            try:
                # Check if async or sync
                if asyncio.iscoroutinefunction(hook_fn):
                    result = await hook_fn(plugin_instance, context)
                else:
                    result = hook_fn(plugin_instance, context)
                
                results.append(result)
                
            except Exception as e:
                logger.error(
                    f"Hook {hook_fn.__name__} failed for {plugin_name} "
                    f"({hook_type.value}): {e}"
                )
                
                # If this isn't already an error hook, trigger error hooks
                if hook_type != HookType.ON_ERROR:
                    await self.execute_hooks(
                        HookType.ON_ERROR,
                        plugin_name,
                        plugin_instance=plugin_instance,
                        error=e,
                        original_hook_type=hook_type.value
                    )
        
        return results
    
    def get_hooks(
        self,
        hook_type: Union[HookType, str],
        plugin_name: Optional[str] = None
    ) -> Dict[str, List[HookFunction]]:
        """
        Get registered hooks.
        
        Args:
            hook_type: Type of hook
            plugin_name: Plugin name (None = all plugins)
            
        Returns:
            Dictionary of plugin_name -> hook functions
        """
        if isinstance(hook_type, str):
            hook_type = HookType(hook_type)
        
        if plugin_name is None:
            return self._hooks[hook_type].copy()
        else:
            return {plugin_name: self._hooks[hook_type].get(plugin_name, [])}
    
    def clear_hooks(
        self,
        hook_type: Optional[Union[HookType, str]] = None,
        plugin_name: Optional[str] = None
    ) -> None:
        """
        Clear hooks.
        
        Args:
            hook_type: Type of hook (None = all types)
            plugin_name: Plugin name (None = all plugins)
        """
        if hook_type is None:
            # Clear all hooks
            for ht in HookType:
                if plugin_name is None:
                    self._hooks[ht].clear()
                elif plugin_name in self._hooks[ht]:
                    del self._hooks[ht][plugin_name]
        else:
            if isinstance(hook_type, str):
                hook_type = HookType(hook_type)
            
            if plugin_name is None:
                self._hooks[hook_type].clear()
            elif plugin_name in self._hooks[hook_type]:
                del self._hooks[hook_type][plugin_name]


# ═══════════════════════════════════════════════════════════════════════════════
# GLOBAL HOOK MANAGER
# ═══════════════════════════════════════════════════════════════════════════════

_global_hook_manager: Optional[HookManager] = None


def get_hook_manager() -> HookManager:
    """Get or create global hook manager."""
    global _global_hook_manager
    if _global_hook_manager is None:
        _global_hook_manager = HookManager()
    return _global_hook_manager


def set_hook_manager(manager: HookManager) -> None:
    """Set global hook manager."""
    global _global_hook_manager
    _global_hook_manager = manager


# ═══════════════════════════════════════════════════════════════════════════════
# DECORATORS
# ═══════════════════════════════════════════════════════════════════════════════

def _create_hook_decorator(hook_type: HookType):
    """Create a hook decorator for a specific hook type."""
    def decorator(
        plugin_name: str = '*',
        priority: int = 0
    ):
        """
        Decorator to register a hook function.
        
        Args:
            plugin_name: Plugin name ('*' for global)
            priority: Hook priority
        """
        def wrapper(func: HookFunction):
            # Register with global manager
            manager = get_hook_manager()
            manager.register_hook(hook_type, plugin_name, func, priority)
            
            # Return original function
            return func
        
        # Support both @on_load and @on_load()
        if callable(plugin_name):
            # Called as @on_load (without parentheses)
            func = plugin_name
            plugin_name_actual = '*'
            manager = get_hook_manager()
            manager.register_hook(hook_type, plugin_name_actual, func, 0)
            return func
        else:
            # Called as @on_load('plugin_name')
            return wrapper
    
    return decorator


# Create decorators for each hook type
on_load = _create_hook_decorator(HookType.ON_LOAD)
on_unload = _create_hook_decorator(HookType.ON_UNLOAD)
on_configure = _create_hook_decorator(HookType.ON_CONFIGURE)
on_activate = _create_hook_decorator(HookType.ON_ACTIVATE)
on_deactivate = _create_hook_decorator(HookType.ON_DEACTIVATE)
on_error = _create_hook_decorator(HookType.ON_ERROR)
on_ready = _create_hook_decorator(HookType.ON_READY)


# ═══════════════════════════════════════════════════════════════════════════════
# CONVENIENCE FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

async def trigger_hook(
    hook_type: Union[HookType, str],
    plugin_name: str,
    **kwargs
) -> List[Any]:
    """
    Convenience function to trigger hooks.
    
    Args:
        hook_type: Type of hook
        plugin_name: Plugin name
        **kwargs: Context parameters
        
    Returns:
        List of hook results
    """
    manager = get_hook_manager()
    return await manager.execute_hooks(hook_type, plugin_name, **kwargs)


def register_global_hook(
    hook_type: Union[HookType, str],
    hook_function: HookFunction,
    priority: int = 0
) -> None:
    """
    Register a global hook (applies to all plugins).
    
    Args:
        hook_type: Type of hook
        hook_function: Hook function
        priority: Hook priority
    """
    manager = get_hook_manager()
    manager.register_hook(hook_type, '*', hook_function, priority)
