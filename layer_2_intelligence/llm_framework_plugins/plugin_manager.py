"""
Plugin Manager - Dynamic Module Loading System
=============================================

⚠️ DEPRECATED: This module is deprecated and will be removed in a future version.
Please use S_TIER_LLM_CORE.plugins.manager instead.

Manages plugin lifecycle: discovery, loading, validation, and access control.
"""

import warnings
warnings.warn(
    "llm_framework.plugins.plugin_manager is deprecated. "
    "Use S_TIER_LLM_CORE.plugins.manager instead. "
    "This module will be removed in a future version.",
    DeprecationWarning,
    stacklevel=2
)

import importlib
import inspect
from pathlib import Path
from typing import Dict, List, Optional, Any, Type, Callable
from dataclasses import dataclass, field
from enum import Enum
import json
import logging

logger = logging.getLogger(__name__)


class PluginTier(Enum):
    """Subscription tiers that control plugin access."""
    FREE = "free"
    STARTER = "starter"
    PRO = "pro"
    UNLIMITED = "unlimited"
    ENTERPRISE = "enterprise"


class PluginCategory(Enum):
    """Plugin categories for organization."""
    CORE = "core"                    # Core framework (always included)
    AGENTS = "agents"                # AI agents
    VISION = "vision"                # Computer vision, image generation
    AUDIO = "audio"                  # Audio processing
    VIDEO = "video"                  # Video processing
    DATA = "data"                    # Data processing pipelines
    WORKFLOWS = "workflows"          # Workflow orchestration
    INTEGRATIONS = "integrations"    # Third-party integrations
    ANALYTICS = "analytics"          # Analytics and reporting
    SECURITY = "security"            # Security enhancements
    CUSTOM = "custom"                # Custom enterprise plugins


@dataclass
class PluginMetadata:
    """Metadata describing a plugin."""
    id: str                                    # Unique plugin identifier
    name: str                                  # Display name
    version: str                               # Semantic version
    description: str                           # Short description
    category: PluginCategory                   # Plugin category
    tier: PluginTier                          # Minimum tier required
    author: str                                # Plugin author
    license: str = "MIT"                       # License type
    price: float = 0.0                        # À la carte price (if applicable)
    dependencies: List[str] = field(default_factory=list)  # Required plugins
    tags: List[str] = field(default_factory=list)          # Search tags
    documentation_url: Optional[str] = None    # Documentation link
    homepage: Optional[str] = None             # Project homepage
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "category": self.category.value,
            "tier": self.tier.value,
            "author": self.author,
            "license": self.license,
            "price": self.price,
            "dependencies": self.dependencies,
            "tags": self.tags,
            "documentation_url": self.documentation_url,
            "homepage": self.homepage,
        }


class Plugin:
    """Base class for all plugins."""
    
    # Plugins must define metadata
    metadata: PluginMetadata
    
    def __init__(self):
        """Initialize plugin."""
        if not hasattr(self, "metadata"):
            raise ValueError("Plugin must define metadata attribute")
    
    def load(self) -> None:
        """Load plugin resources (override in subclass)."""
        pass
    
    def unload(self) -> None:
        """Unload plugin resources (override in subclass)."""
        pass
    
    def health_check(self) -> bool:
        """Check if plugin is healthy (override in subclass)."""
        return True
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Return plugin capabilities (override in subclass)."""
        return {}


class PluginRegistry:
    """Central registry of available plugins."""
    
    def __init__(self):
        self.plugins: Dict[str, PluginMetadata] = {}
        self._load_registry()
    
    def _load_registry(self) -> None:
        """Load plugin registry from disk."""
        registry_path = Path(__file__).parent / "registry.json"
        if registry_path.exists():
            with open(registry_path, "r") as f:
                data = json.load(f)
                for plugin_data in data.get("plugins", []):
                    metadata = PluginMetadata(
                        id=plugin_data["id"],
                        name=plugin_data["name"],
                        version=plugin_data["version"],
                        description=plugin_data["description"],
                        category=PluginCategory(plugin_data["category"]),
                        tier=PluginTier(plugin_data["tier"]),
                        author=plugin_data["author"],
                        license=plugin_data.get("license", "MIT"),
                        price=plugin_data.get("price", 0.0),
                        dependencies=plugin_data.get("dependencies", []),
                        tags=plugin_data.get("tags", []),
                        documentation_url=plugin_data.get("documentation_url"),
                        homepage=plugin_data.get("homepage"),
                    )
                    self.plugins[metadata.id] = metadata
    
    def register(self, metadata: PluginMetadata) -> None:
        """Register a new plugin."""
        self.plugins[metadata.id] = metadata
        logger.info(f"Registered plugin: {metadata.name} ({metadata.id})")
    
    def get(self, plugin_id: str) -> Optional[PluginMetadata]:
        """Get plugin metadata by ID."""
        return self.plugins.get(plugin_id)
    
    def list_all(self) -> List[PluginMetadata]:
        """List all registered plugins."""
        return list(self.plugins.values())
    
    def list_by_category(self, category: PluginCategory) -> List[PluginMetadata]:
        """List plugins by category."""
        return [p for p in self.plugins.values() if p.category == category]
    
    def list_by_tier(self, tier: PluginTier) -> List[PluginMetadata]:
        """List plugins available for a tier."""
        tier_hierarchy = {
            PluginTier.FREE: [PluginTier.FREE],
            PluginTier.STARTER: [PluginTier.FREE, PluginTier.STARTER],
            PluginTier.PRO: [PluginTier.FREE, PluginTier.STARTER, PluginTier.PRO],
            PluginTier.UNLIMITED: [PluginTier.FREE, PluginTier.STARTER, PluginTier.PRO, PluginTier.UNLIMITED],
            PluginTier.ENTERPRISE: list(PluginTier),
        }
        allowed_tiers = tier_hierarchy.get(tier, [PluginTier.FREE])
        return [p for p in self.plugins.values() if p.tier in allowed_tiers]
    
    def search(self, query: str) -> List[PluginMetadata]:
        """Search plugins by name, description, or tags."""
        query = query.lower()
        results = []
        for plugin in self.plugins.values():
            if (query in plugin.name.lower() or
                query in plugin.description.lower() or
                any(query in tag.lower() for tag in plugin.tags)):
                results.append(plugin)
        return results


class PluginManager:
    """
    Manages plugin lifecycle and access control.
    
    Example:
        >>> manager = PluginManager(tier="pro")
        >>> manager.load_plugin("pixelsynth")
        >>> plugin = manager.get_plugin("pixelsynth")
        >>> plugin.generate_image(prompt="a cat")
    """
    
    def __init__(
        self,
        tier: str = "free",
        license_key: Optional[str] = None,
        plugin_dir: Optional[Path] = None,
    ):
        """
        Initialize plugin manager.
        
        Args:
            tier: Subscription tier (free/starter/pro/unlimited/enterprise)
            license_key: License key for validation
            plugin_dir: Custom plugin directory
        """
        self.tier = PluginTier(tier.lower())
        self.license_key = license_key
        self.plugin_dir = plugin_dir or Path(__file__).parent
        
        self.registry = PluginRegistry()
        self.loaded_plugins: Dict[str, Plugin] = {}
        
        # Load core plugins automatically
        self._load_core_plugins()
    
    def _load_core_plugins(self) -> None:
        """Load core plugins (always available)."""
        core_plugins = self.registry.list_by_category(PluginCategory.CORE)
        for metadata in core_plugins:
            try:
                self.load_plugin(metadata.id, skip_tier_check=True)
            except Exception as e:
                logger.warning(f"Failed to load core plugin {metadata.id}: {e}")
    
    def can_access_plugin(self, plugin_id: str) -> bool:
        """Check if current tier can access a plugin."""
        metadata = self.registry.get(plugin_id)
        if not metadata:
            return False
        
        # Check tier access
        tier_hierarchy = {
            PluginTier.FREE: 0,
            PluginTier.STARTER: 1,
            PluginTier.PRO: 2,
            PluginTier.UNLIMITED: 3,
            PluginTier.ENTERPRISE: 4,
        }
        
        current_level = tier_hierarchy.get(self.tier, 0)
        required_level = tier_hierarchy.get(metadata.tier, 0)
        
        return current_level >= required_level
    
    def load_plugin(self, plugin_id: str, skip_tier_check: bool = False) -> Plugin:
        """
        Load a plugin by ID.
        
        Args:
            plugin_id: Plugin identifier
            skip_tier_check: Skip tier validation (for core plugins)
        
        Returns:
            Loaded plugin instance
        
        Raises:
            ValueError: If plugin not found or access denied
        """
        # Check if already loaded
        if plugin_id in self.loaded_plugins:
            return self.loaded_plugins[plugin_id]
        
        # Get metadata
        metadata = self.registry.get(plugin_id)
        if not metadata:
            raise ValueError(f"Plugin not found: {plugin_id}")
        
        # Check tier access
        if not skip_tier_check and not self.can_access_plugin(plugin_id):
            raise ValueError(
                f"Plugin '{metadata.name}' requires {metadata.tier.value} tier or higher. "
                f"Current tier: {self.tier.value}"
            )
        
        # Load dependencies first
        for dep_id in metadata.dependencies:
            if dep_id not in self.loaded_plugins:
                self.load_plugin(dep_id)
        
        # Import plugin module
        try:
            module_path = f"llm_framework.plugins.available.{plugin_id}"
            module = importlib.import_module(module_path)
            
            # Find plugin class
            plugin_class = None
            for name, obj in inspect.getmembers(module):
                if (inspect.isclass(obj) and 
                    issubclass(obj, Plugin) and 
                    obj != Plugin and
                    hasattr(obj, "metadata")):
                    plugin_class = obj
                    break
            
            if not plugin_class:
                raise ValueError(f"No plugin class found in {module_path}")
            
            # Instantiate and load
            plugin = plugin_class()
            plugin.load()
            
            self.loaded_plugins[plugin_id] = plugin
            logger.info(f"Loaded plugin: {metadata.name} ({plugin_id})")
            
            return plugin
            
        except ImportError as e:
            raise ValueError(f"Failed to import plugin {plugin_id}: {e}")
    
    def unload_plugin(self, plugin_id: str) -> None:
        """Unload a plugin."""
        if plugin_id in self.loaded_plugins:
            plugin = self.loaded_plugins[plugin_id]
            plugin.unload()
            del self.loaded_plugins[plugin_id]
            logger.info(f"Unloaded plugin: {plugin_id}")
    
    def get_plugin(self, plugin_id: str) -> Optional[Plugin]:
        """Get a loaded plugin by ID."""
        return self.loaded_plugins.get(plugin_id)
    
    def list_loaded(self) -> List[str]:
        """List all loaded plugin IDs."""
        return list(self.loaded_plugins.keys())
    
    def list_available(self) -> List[PluginMetadata]:
        """List all plugins available for current tier."""
        return self.registry.list_by_tier(self.tier)
    
    def upgrade_tier(self, new_tier: str) -> None:
        """Upgrade to a new tier."""
        new_tier_enum = PluginTier(new_tier.lower())
        
        tier_hierarchy = {
            PluginTier.FREE: 0,
            PluginTier.STARTER: 1,
            PluginTier.PRO: 2,
            PluginTier.UNLIMITED: 3,
            PluginTier.ENTERPRISE: 4,
        }
        
        if tier_hierarchy[new_tier_enum] < tier_hierarchy[self.tier]:
            logger.warning(f"Cannot downgrade from {self.tier.value} to {new_tier}")
            return
        
        self.tier = new_tier_enum
        logger.info(f"Upgraded to {new_tier} tier")
    
    def get_tier_info(self) -> Dict[str, Any]:
        """Get information about current tier."""
        available = self.list_available()
        
        return {
            "current_tier": self.tier.value,
            "available_plugins": len(available),
            "loaded_plugins": len(self.loaded_plugins),
            "plugins": [p.to_dict() for p in available],
        }


# Convenience functions

def load_plugin(plugin_id: str, tier: str = "free") -> Plugin:
    """Quick function to load a plugin."""
    manager = PluginManager(tier=tier)
    return manager.load_plugin(plugin_id)


def list_available_plugins(tier: str = "free") -> List[PluginMetadata]:
    """List plugins available for a tier."""
    manager = PluginManager(tier=tier)
    return manager.list_available()


def get_plugins_for_tier(tier: str) -> List[str]:
    """Get plugin IDs available for a tier."""
    manager = PluginManager(tier=tier)
    return [p.id for p in manager.list_available()]
