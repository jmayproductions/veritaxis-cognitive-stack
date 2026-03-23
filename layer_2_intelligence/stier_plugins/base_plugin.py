# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Base Plugin
# ═══════════════════════════════════════════════════════════════════════════════
# Foundation class for plugin implementations.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from abc import abstractmethod
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, ClassVar, Dict, List, Optional, Set

from ..core import BaseModule, ExecutionContext, Result


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class PluginCapability(Enum):
    """Plugin capabilities."""
    PROVIDER = auto()      # LLM provider
    TOOL = auto()          # Agent tool
    MEMORY = auto()        # Memory backend
    EMBEDDER = auto()      # Embedding generator
    TRANSFORMER = auto()   # Input/output transformer
    MIDDLEWARE = auto()    # Request middleware
    EXPORTER = auto()      # Metrics/traces exporter
    AUTH = auto()          # Authentication provider


@dataclass
class PluginConfig:
    """Configuration for a plugin."""
    enabled: bool = True
    priority: int = 0
    settings: Dict[str, Any] = field(default_factory=dict)
    required_capabilities: Set[PluginCapability] = field(default_factory=set)


@dataclass
class PluginMetadata:
    """Metadata about a plugin."""
    name: str
    version: str
    description: str
    author: str = ""
    license: str = ""
    homepage: str = ""
    dependencies: List[str] = field(default_factory=list)
    capabilities: Set[PluginCapability] = field(default_factory=set)


# ═══════════════════════════════════════════════════════════════════════════════
# BASE PLUGIN
# ═══════════════════════════════════════════════════════════════════════════════

class BasePlugin(BaseModule):
    """
    Foundation base class for plugins.
    
    Plugins extend the framework with:
    - New providers
    - Custom tools
    - Memory backends
    - Transformers
    - Middleware
    
    Example:
        class MyPlugin(BasePlugin):
            PLUGIN_NAME = "my_plugin"
            PLUGIN_VERSION = "1.0.0"
            PLUGIN_DESCRIPTION = "My custom plugin"
            CAPABILITIES = {PluginCapability.TOOL}
            
            async def _on_activate(self):
                # Setup code
                pass
            
            async def _on_deactivate(self):
                # Cleanup code
                pass
    """
    
    PLUGIN_NAME: ClassVar[str] = "base_plugin"
    PLUGIN_VERSION: ClassVar[str] = "0.0.0"
    PLUGIN_DESCRIPTION: ClassVar[str] = ""
    PLUGIN_AUTHOR: ClassVar[str] = ""
    PLUGIN_LICENSE: ClassVar[str] = "MIT"
    CAPABILITIES: ClassVar[Set[PluginCapability]] = set()
    DEPENDENCIES: ClassVar[List[str]] = []
    
    def __init__(
        self,
        config: Optional[PluginConfig] = None,
        **kwargs,
    ):
        """
        Initialize the plugin.
        
        Args:
            config: Plugin configuration
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._plugin_config = config or PluginConfig()
        self._is_activated = False
    
    @property
    def metadata(self) -> PluginMetadata:
        """Get plugin metadata."""
        return PluginMetadata(
            name=self.PLUGIN_NAME,
            version=self.PLUGIN_VERSION,
            description=self.PLUGIN_DESCRIPTION,
            author=self.PLUGIN_AUTHOR,
            license=self.PLUGIN_LICENSE,
            dependencies=self.DEPENDENCIES,
            capabilities=self.CAPABILITIES,
        )
    
    @property
    def is_activated(self) -> bool:
        """Check if plugin is activated."""
        return self._is_activated
    
    @property
    def plugin_config(self) -> PluginConfig:
        """Get plugin configuration."""
        return self._plugin_config
    
    async def activate(self) -> Result[bool, Exception]:
        """
        Activate the plugin.
        
        Returns:
            Result indicating success or failure
        """
        if self._is_activated:
            from ..core import Ok
            return Ok(True)
        
        try:
            await self._on_activate()
            self._is_activated = True
            
            await self._emit_event("plugin_activated", {
                "name": self.PLUGIN_NAME,
                "version": self.PLUGIN_VERSION,
            })
            
            from ..core import Ok
            return Ok(True)
            
        except Exception as e:
            from ..core import Err
            return Err(e)
    
    async def deactivate(self) -> Result[bool, Exception]:
        """
        Deactivate the plugin.
        
        Returns:
            Result indicating success or failure
        """
        if not self._is_activated:
            from ..core import Ok
            return Ok(True)
        
        try:
            await self._on_deactivate()
            self._is_activated = False
            
            await self._emit_event("plugin_deactivated", {
                "name": self.PLUGIN_NAME,
            })
            
            from ..core import Ok
            return Ok(True)
            
        except Exception as e:
            from ..core import Err
            return Err(e)
    
    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get a plugin setting."""
        return self._plugin_config.settings.get(key, default)
    
    def set_setting(self, key: str, value: Any) -> None:
        """Set a plugin setting."""
        self._plugin_config.settings[key] = value
    
    # ═══════════════════════════════════════════════════════════════════════════
    # HOOKS - Override in subclasses
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _on_activate(self) -> None:
        """Called when plugin is activated. Override in subclass."""
        pass
    
    async def _on_deactivate(self) -> None:
        """Called when plugin is deactivated. Override in subclass."""
        pass
    
    async def _on_config_changed(self, key: str, value: Any) -> None:
        """Called when a config value changes. Override in subclass."""
        pass
