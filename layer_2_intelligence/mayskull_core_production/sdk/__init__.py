"""
MaySkull SDK
============

Plugin development kit for extending MaySkull AI OS.

This module provides base classes, decorators, and utilities for:
- Creating custom plugins
- Extending routing strategies
- Adding custom cache layers
- Creating custom compliance checks
- Building custom deployment targets

Usage:
    from mayskull.sdk import Plugin, hook, MaySkullSDK
    
    class MyPlugin(Plugin):
        name = "my-plugin"
        version = "1.0.0"
        
        @hook("pre_inference")
        def before_inference(self, prompt, context):
            # Custom pre-processing
            return prompt
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Callable, Type
from dataclasses import dataclass, field
from enum import Enum
import logging
import importlib
import pkgutil
from pathlib import Path

logger = logging.getLogger(__name__)


class PluginHook(str, Enum):
    """Available plugin hooks"""
    PRE_INFERENCE = "pre_inference"
    POST_INFERENCE = "post_inference"
    PRE_ROUTE = "pre_route"
    POST_ROUTE = "post_route"
    PRE_CACHE = "pre_cache"
    POST_CACHE = "post_cache"
    ON_ERROR = "on_error"
    ON_STARTUP = "on_startup"
    ON_SHUTDOWN = "on_shutdown"


class PluginPriority(int, Enum):
    """Plugin execution priority"""
    CRITICAL = 1
    HIGH = 3
    NORMAL = 5
    LOW = 7
    BACKGROUND = 9


@dataclass
class PluginMetadata:
    """Plugin metadata"""
    name: str
    version: str
    description: str = ""
    author: str = ""
    dependencies: List[str] = field(default_factory=list)
    priority: PluginPriority = PluginPriority.NORMAL
    enabled: bool = True


class Plugin(ABC):
    """
    Base class for MaySkull plugins.
    
    Subclass this to create custom plugins that extend MaySkull functionality.
    
    Example:
        class LoggingPlugin(Plugin):
            name = "logging-plugin"
            version = "1.0.0"
            description = "Adds detailed logging to all operations"
            
            def on_startup(self):
                self.logger.info("Logging plugin started")
            
            @hook("pre_inference")
            def log_prompt(self, prompt, context):
                self.logger.info(f"Inference request: {prompt[:50]}...")
                return prompt
    """
    
    # Override these in subclass
    name: str = "base-plugin"
    version: str = "0.0.0"
    description: str = ""
    author: str = ""
    dependencies: List[str] = []
    priority: PluginPriority = PluginPriority.NORMAL
    
    def __init__(self):
        self.logger = logging.getLogger(f"mayskull.plugin.{self.name}")
        self._hooks: Dict[PluginHook, List[Callable]] = {}
        self._enabled = True
        self._register_hooks()
    
    def _register_hooks(self):
        """Auto-register methods decorated with @hook"""
        for attr_name in dir(self):
            attr = getattr(self, attr_name)
            if callable(attr) and hasattr(attr, '_hook_type'):
                hook_type = attr._hook_type
                if hook_type not in self._hooks:
                    self._hooks[hook_type] = []
                self._hooks[hook_type].append(attr)
    
    @property
    def metadata(self) -> PluginMetadata:
        """Get plugin metadata"""
        return PluginMetadata(
            name=self.name,
            version=self.version,
            description=self.description,
            author=self.author,
            dependencies=self.dependencies,
            priority=self.priority,
            enabled=self._enabled
        )
    
    def enable(self):
        """Enable the plugin"""
        self._enabled = True
        self.logger.info(f"Plugin {self.name} enabled")
    
    def disable(self):
        """Disable the plugin"""
        self._enabled = False
        self.logger.info(f"Plugin {self.name} disabled")
    
    def get_hooks(self, hook_type: PluginHook) -> List[Callable]:
        """Get all registered hooks of a type"""
        return self._hooks.get(hook_type, [])
    
    # Lifecycle methods - override as needed
    def on_startup(self):
        """Called when plugin is loaded"""
        pass
    
    def on_shutdown(self):
        """Called when plugin is unloaded"""
        pass
    
    def on_error(self, error: Exception, context: Dict[str, Any]):
        """Called when an error occurs"""
        pass


def hook(hook_type: str):
    """
    Decorator to register a method as a plugin hook.
    
    Usage:
        @hook("pre_inference")
        def my_hook(self, prompt, context):
            return modified_prompt
    """
    def decorator(func):
        func._hook_type = PluginHook(hook_type)
        return func
    return decorator


class PluginManager:
    """
    Manages plugin lifecycle and execution.
    
    Features:
    - Plugin discovery from directories
    - Dependency resolution
    - Hook execution with priority ordering
    - Plugin enable/disable
    """
    
    def __init__(self):
        self.plugins: Dict[str, Plugin] = {}
        self.discovery_paths: List[Path] = []
        self._initialized = False
    
    def add_discovery_path(self, path: str):
        """Add a path for plugin discovery"""
        self.discovery_paths.append(Path(path))
    
    def discover_plugins(self):
        """Discover and load plugins from discovery paths"""
        for path in self.discovery_paths:
            if not path.exists():
                continue
            
            for finder, name, ispkg in pkgutil.walk_packages([str(path)]):
                try:
                    module = importlib.import_module(name)
                    # Find Plugin subclasses
                    for attr_name in dir(module):
                        attr = getattr(module, attr_name)
                        if (isinstance(attr, type) and 
                            issubclass(attr, Plugin) and 
                            attr is not Plugin):
                            self.register_plugin(attr())
                except Exception as e:
                    logger.warning(f"Failed to load plugin from {name}: {e}")
    
    def register_plugin(self, plugin: Plugin):
        """Register a plugin instance"""
        if plugin.name in self.plugins:
            logger.warning(f"Plugin {plugin.name} already registered, replacing")
        
        # Check dependencies
        for dep in plugin.dependencies:
            if dep not in self.plugins:
                logger.warning(f"Plugin {plugin.name} requires {dep} which is not loaded")
        
        self.plugins[plugin.name] = plugin
        logger.info(f"Registered plugin: {plugin.name} v{plugin.version}")
        
        # Call startup hook
        try:
            plugin.on_startup()
        except Exception as e:
            logger.error(f"Error in plugin {plugin.name} startup: {e}")
    
    def unregister_plugin(self, name: str):
        """Unregister a plugin"""
        if name in self.plugins:
            plugin = self.plugins[name]
            try:
                plugin.on_shutdown()
            except Exception as e:
                logger.error(f"Error in plugin {name} shutdown: {e}")
            del self.plugins[name]
            logger.info(f"Unregistered plugin: {name}")
    
    def execute_hook(
        self,
        hook_type: PluginHook,
        *args,
        **kwargs
    ) -> List[Any]:
        """
        Execute all registered hooks of a type.
        
        Hooks are executed in priority order (lower priority number = earlier execution).
        """
        results = []
        
        # Sort plugins by priority
        sorted_plugins = sorted(
            self.plugins.values(),
            key=lambda p: p.priority.value
        )
        
        for plugin in sorted_plugins:
            if not plugin._enabled:
                continue
            
            for hook_func in plugin.get_hooks(hook_type):
                try:
                    result = hook_func(*args, **kwargs)
                    results.append(result)
                except Exception as e:
                    logger.error(f"Error in hook {hook_type} from {plugin.name}: {e}")
                    plugin.on_error(e, {'hook': hook_type, 'args': args, 'kwargs': kwargs})
        
        return results
    
    def get_plugin(self, name: str) -> Optional[Plugin]:
        """Get plugin by name"""
        return self.plugins.get(name)
    
    def list_plugins(self) -> List[PluginMetadata]:
        """List all registered plugins"""
        return [p.metadata for p in self.plugins.values()]
    
    def enable_plugin(self, name: str):
        """Enable a plugin"""
        if name in self.plugins:
            self.plugins[name].enable()
    
    def disable_plugin(self, name: str):
        """Disable a plugin"""
        if name in self.plugins:
            self.plugins[name].disable()


class MaySkullSDK:
    """
    Main SDK entry point for plugin development.
    
    Provides access to all MaySkull components in a unified interface.
    
    Usage:
        sdk = MaySkullSDK()
        
        # Access components
        cache = sdk.cache
        router = sdk.router
        tracer = sdk.tracer
        
        # Register plugins
        sdk.plugins.register_plugin(MyPlugin())
        
        # Execute hooks
        sdk.plugins.execute_hook(PluginHook.PRE_INFERENCE, prompt, context)
    """
    
    _instance: Optional['MaySkullSDK'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._plugin_manager = PluginManager()
        self._initialized = True
    
    @property
    def plugins(self) -> PluginManager:
        """Access plugin manager"""
        return self._plugin_manager
    
    @property
    def cache(self):
        """Get cache manager"""
        from mayskull.caching import get_cache
        return get_cache()
    
    @property
    def router(self):
        """Get router instance"""
        from mayskull.routing import get_router
        return get_router()
    
    @property
    def tracer(self):
        """Get tracer instance"""
        from mayskull.observability import get_tracer
        return get_tracer()
    
    @property
    def profiler(self):
        """Get profiler instance"""
        from mayskull.performance import get_profiler
        return get_profiler()
    
    @property
    def regions(self):
        """Get region manager"""
        from mayskull.deployment import get_region_manager
        return get_region_manager()
    
    @property
    def secrets(self):
        """Get secrets manager"""
        from mayskull.security import SecretsManager
        return SecretsManager()
    
    @property
    def compliance(self):
        """Get compliance verifier"""
        from mayskull.compliance import ComplianceVerifier
        return ComplianceVerifier()
    
    @property
    def version(self) -> str:
        """Get MaySkull version"""
        from mayskull import __version__
        return __version__


# Global SDK instance
_sdk: Optional[MaySkullSDK] = None


def get_sdk() -> MaySkullSDK:
    """Get or create SDK instance"""
    global _sdk
    if _sdk is None:
        _sdk = MaySkullSDK()
    return _sdk


# Convenience exports
__all__ = [
    "Plugin",
    "PluginHook",
    "PluginPriority",
    "PluginMetadata",
    "PluginManager",
    "MaySkullSDK",
    "hook",
    "get_sdk",
]
