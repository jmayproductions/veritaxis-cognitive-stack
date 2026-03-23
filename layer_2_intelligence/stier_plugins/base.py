"""
Plugin system base classes and core infrastructure.

This module provides the foundation for S_TIER_LLM_CORE's plugin system,
enabling developers to extend the framework with custom functionality.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Protocol, Type
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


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
    
    UNLOADED = "unloaded"  # Plugin discovered but not loaded
    LOADING = "loading"  # Plugin currently loading
    LOADED = "loaded"  # Plugin loaded and ready
    ACTIVE = "active"  # Plugin initialized and active
    ERROR = "error"  # Plugin failed to load
    UNLOADING = "unloading"  # Plugin being unloaded


@dataclass
class PluginManifest:
    """Plugin manifest containing metadata and configuration."""
    
    # Required fields
    name: str
    version: str
    author: str
    description: str
    type: PluginType
    entry_point: str  # e.g., "my_plugin.main:MyPlugin"
    
    # Optional fields
    homepage: Optional[str] = None
    license: Optional[str] = None
    s_tier_version: str = ">=1.1.0"
    tags: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    config_schema: Dict[str, Any] = field(default_factory=dict)
    hooks: List[str] = field(default_factory=list)
    permissions: List[str] = field(default_factory=list)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PluginManifest":
        """Create manifest from dictionary (loaded from YAML)."""
        return cls(
            name=data["name"],
            version=data["version"],
            author=data["author"],
            description=data["description"],
            type=PluginType(data["type"]),
            entry_point=data["entry_point"],
            homepage=data.get("homepage"),
            license=data.get("license"),
            s_tier_version=data.get("s_tier_version", ">=1.1.0"),
            tags=data.get("tags", []),
            dependencies=data.get("dependencies", []),
            config_schema=data.get("config_schema", {}),
            hooks=data.get("hooks", []),
            permissions=data.get("permissions", []),
        )


class Plugin(ABC):
    """Base class for all S_TIER plugins.
    
    All plugins must inherit from this class and implement the required methods.
    """
    
    def __init__(self, manifest: PluginManifest, config: Dict[str, Any]):
        """Initialize plugin with manifest and configuration.
        
        Args:
            manifest: Plugin manifest with metadata
            config: Plugin-specific configuration
        """
        self._manifest = manifest
        self._config = config
        self._state = PluginState.UNLOADED
        self.logger = logging.getLogger(f"plugin.{manifest.name}")
    
    @property
    def manifest(self) -> PluginManifest:
        """Get plugin manifest."""
        return self._manifest
    
    @manifest.setter
    def manifest(self, value: PluginManifest) -> None:
        """Set plugin manifest."""
        self._manifest = value
    
    @property
    def config(self) -> Dict[str, Any]:
        """Get plugin configuration."""
        return self._config
    
    @config.setter
    def config(self, value: Dict[str, Any]) -> None:
        """Set plugin configuration."""
        self._config = value
    
    @property
    def state(self) -> PluginState:
        """Get plugin state."""
        return self._state
    
    @state.setter
    def state(self, value: PluginState) -> None:
        """Set plugin state."""
        self._state = value
        
    @abstractmethod
    def validate_config(self) -> None:
        """Validate plugin configuration.
        
        Raises:
            ValueError: If configuration is invalid
        """
        pass
    
    def on_load(self) -> None:
        """Called when plugin is loaded.
        
        Override to perform one-time initialization.
        """
        self.logger.info(f"Plugin {self.manifest.name} loaded")
    
    def on_activate(self) -> None:
        """Called when plugin is activated.
        
        Override to start any background tasks or register with framework.
        """
        self.logger.info(f"Plugin {self.manifest.name} activated")
    
    def on_deactivate(self) -> None:
        """Called when plugin is deactivated.
        
        Override to stop background tasks or unregister from framework.
        """
        self.logger.info(f"Plugin {self.manifest.name} deactivated")
    
    def on_unload(self) -> None:
        """Called when plugin is unloaded.
        
        Override to perform cleanup.
        """
        self.logger.info(f"Plugin {self.manifest.name} unloaded")
    
    def get_info(self) -> Dict[str, Any]:
        """Get plugin information.
        
        Returns:
            Dictionary with plugin metadata
        """
        return {
            "name": self.manifest.name,
            "version": self.manifest.version,
            "author": self.manifest.author,
            "description": self.manifest.description,
            "type": self.manifest.type.value,
            "state": self.state.value,
            "homepage": self.manifest.homepage,
            "license": self.manifest.license,
        }


class PluginHook(Protocol):
    """Protocol for plugin hook functions."""
    
    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        """Execute hook function."""
        ...


@dataclass
class HookRegistration:
    """Registration of a plugin hook."""
    
    plugin_name: str
    hook_name: str
    callback: PluginHook
    priority: int = 100  # Lower number = higher priority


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
