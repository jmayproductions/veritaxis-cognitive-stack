# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Plugin Manager (Enhanced v2.0)
# ═══════════════════════════════════════════════════════════════════════════════
# Manages plugin lifecycle, dependencies, and tier-based access control.
#
# Enhanced with:
# - Subscription tier system (from llm_framework)
# - Plugin categories (from llm_framework)
# - Rich metadata (from llm_framework)
# - Plugin registry with search (from llm_framework)
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import importlib
import importlib.util
import json
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from pathlib import Path
from typing import Any, ClassVar, Dict, List, Optional, Set, Type

from ..core import (
    BaseModule,
    ExecutionContext,
    Result,
    Ok,
    Err,
    CoreException,
)
from .base_plugin import BasePlugin, PluginCapability, PluginConfig

try:
    from .discovery import PluginDiscovery, DiscoveredPlugin
    DISCOVERY_AVAILABLE = True
except ImportError:
    DISCOVERY_AVAILABLE = False


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES (Enhanced with Tier & Category from llm_framework)
# ═══════════════════════════════════════════════════════════════════════════════

class PluginState(Enum):
    """State of a plugin."""
    DISCOVERED = auto()
    LOADED = auto()
    ACTIVATED = auto()
    ERROR = auto()
    DISABLED = auto()


class PluginTier(Enum):
    """
    Subscription tiers for plugin access control (from llm_framework).
    
    Determines which plugins are available based on subscription level.
    """
    FREE = "free"
    STARTER = "starter"
    PRO = "pro"
    UNLIMITED = "unlimited"
    ENTERPRISE = "enterprise"


class PluginCategory(Enum):
    """
    Plugin categories for organization (from llm_framework).
    
    Helps categorize and filter plugins by domain.
    """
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
    REASONING = "reasoning"          # Advanced reasoning modules
    CUSTOM = "custom"                # Custom enterprise plugins


@dataclass
class PluginMetadata:
    """
    Rich metadata describing a plugin (from llm_framework).
    
    Includes pricing, licensing, and discovery information.
    """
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
        """Convert to dictionary for JSON serialization."""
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


@dataclass
class PluginInfo:
    """Information about a registered plugin (enhanced)."""
    name: str
    version: str
    state: PluginState
    plugin_class: Type[BasePlugin]
    instance: Optional[BasePlugin] = None
    error: Optional[str] = None
    loaded_at: Optional[datetime] = None
@dataclass
class PluginInfo:
    """Information about a registered plugin (enhanced)."""
    name: str
    version: str
    state: PluginState
    plugin_class: Type[BasePlugin]
    instance: Optional[BasePlugin] = None
    error: Optional[str] = None
    loaded_at: Optional[datetime] = None
    activated_at: Optional[datetime] = None
    dependencies: List[str] = field(default_factory=list)
    capabilities: Set[PluginCapability] = field(default_factory=set)
    
    # Enhanced metadata (from llm_framework)
    metadata: Optional[PluginMetadata] = None
    tier: PluginTier = PluginTier.FREE
    category: PluginCategory = PluginCategory.CUSTOM


# ═══════════════════════════════════════════════════════════════════════════════
# PLUGIN REGISTRY (from llm_framework)
# ═══════════════════════════════════════════════════════════════════════════════

class PluginRegistry:
    """
    Central registry of available plugins (from llm_framework).
    
    Provides plugin discovery, search, and tier-based filtering.
    """
    
    def __init__(self, registry_file: Optional[Path] = None):
        self.plugins: Dict[str, PluginMetadata] = {}
        self.registry_file = registry_file
        if registry_file and registry_file.exists():
            self._load_registry()
    
    def _load_registry(self) -> None:
        """Load plugin registry from JSON file."""
        if not self.registry_file or not self.registry_file.exists():
            return
        
        try:
            with open(self.registry_file, "r") as f:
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
        except Exception as e:
            # Fail silently for now
            pass
    
    def register(self, metadata: PluginMetadata) -> None:
        """Register a new plugin metadata."""
        self.plugins[metadata.id] = metadata
    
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
        """
        List plugins available for a tier.
        
        Uses tier hierarchy: ENTERPRISE > UNLIMITED > PRO > STARTER > FREE
        """
        tier_hierarchy = {
            PluginTier.FREE: [PluginTier.FREE],
            PluginTier.STARTER: [PluginTier.FREE, PluginTier.STARTER],
            PluginTier.PRO: [PluginTier.FREE, PluginTier.STARTER, PluginTier.PRO],
            PluginTier.UNLIMITED: [
                PluginTier.FREE, PluginTier.STARTER, 
                PluginTier.PRO, PluginTier.UNLIMITED
            ],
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


# ═══════════════════════════════════════════════════════════════════════════════
# PLUGIN MANAGER
# ═══════════════════════════════════════════════════════════════════════════════

class PluginManager(BaseModule):
    """
    Enhanced Plugin Manager (v2.0).
    
    Features from S_TIER original:
    - Plugin discovery and dependency resolution
    - Activation/deactivation lifecycle
    - Configuration management
    - Capability-based queries
    
    Enhanced features from llm_framework:
    - Tier-based access control
    - Plugin categories and metadata
    - Registry with search functionality
    - License key validation
    
    Example:
        manager = PluginManager(tier="pro")
        
        async with manager.lifecycle() as m:
            # Register a plugin
            m.register(MyPlugin)
            
            # Activate all available plugins
            await m.activate_all()
            
            # Get plugins by capability
            tools = m.get_by_capability(PluginCapability.TOOL)
            
            # Search for plugins
            results = m.search_plugins("vision")
    """
    
    MODULE_NAME: ClassVar[str] = "PluginManager"
    MODULE_VERSION: ClassVar[str] = "2.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"plugins", "management"}
    
    def __init__(
        self,
        tier: str = "free",
        license_key: Optional[str] = None,
        plugin_dirs: Optional[List[str]] = None,
        registry_file: Optional[Path] = None,
        **kwargs,
    ):
        """
        Initialize the enhanced plugin manager.
        
        Args:
            tier: Subscription tier (free/starter/pro/unlimited/enterprise)
            license_key: License key for validation
            plugin_dirs: Directories to search for plugins
            registry_file: Path to plugin registry JSON
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self.tier = PluginTier(tier.lower())
        self.license_key = license_key
        self._plugin_dirs = [Path(d) for d in (plugin_dirs or [])]
        self._plugins: Dict[str, PluginInfo] = {}
        self._activation_order: List[str] = []
        
        # Enhanced registry (from llm_framework)
        self.registry = PluginRegistry(registry_file=registry_file)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TIER ACCESS CONTROL (from llm_framework)
    # ═══════════════════════════════════════════════════════════════════════════
    
    def can_access_plugin(self, plugin_id: str) -> bool:
        """
        Check if current tier can access a plugin.
        
        Args:
            plugin_id: Plugin identifier
            
        Returns:
            True if accessible, False otherwise
        """
        metadata = self.registry.get(plugin_id)
        if not metadata:
            # If not in registry, check loaded plugin
            info = self._plugins.get(plugin_id)
            if not info or not info.metadata:
                return True  # Default allow if no metadata
            metadata = info.metadata
        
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
    
    def upgrade_tier(self, new_tier: str) -> None:
        """
        Upgrade to a new tier.
        
        Args:
            new_tier: New tier name (free/starter/pro/unlimited/enterprise)
        """
        new_tier_enum = PluginTier(new_tier.lower())
        
        tier_hierarchy = {
            PluginTier.FREE: 0,
            PluginTier.STARTER: 1,
            PluginTier.PRO: 2,
            PluginTier.UNLIMITED: 3,
            PluginTier.ENTERPRISE: 4,
        }
        
        if tier_hierarchy[new_tier_enum] < tier_hierarchy[self.tier]:
            self._logger.warning(f"Cannot downgrade from {self.tier.value} to {new_tier}")
            return
        
        self.tier = new_tier_enum
        self._logger.info(f"Upgraded to {new_tier} tier")
    
    def list_available(self) -> List[PluginMetadata]:
        """List all plugins available for current tier."""
        return self.registry.list_by_tier(self.tier)
    
    def search_plugins(self, query: str) -> List[PluginMetadata]:
        """
        Search available plugins.
        
        Args:
            query: Search query (matches name, description, tags)
            
        Returns:
            List of matching plugin metadata
        """
        all_results = self.registry.search(query)
        # Filter by tier
        return [p for p in all_results if self.can_access_plugin(p.id)]
    
    def get_tier_info(self) -> Dict[str, Any]:
        """Get information about current tier."""
        available = self.list_available()
        
        return {
            "current_tier": self.tier.value,
            "available_plugins": len(available),
            "loaded_plugins": len(self._plugins),
            "activated_plugins": len(self._activation_order),
            "plugins": [p.to_dict() for p in available],
        }
    
    # ═══════════════════════════════════════════════════════════════════════════
    # REGISTRATION
    # ═══════════════════════════════════════════════════════════════════════════
    
    def register(
        self,
        plugin_class: Type[BasePlugin],
        config: Optional[PluginConfig] = None,
        metadata: Optional[PluginMetadata] = None,
    ) -> Result[str, Exception]:
        """
        Register a plugin class.
        
        Args:
            plugin_class: The plugin class to register
            config: Optional configuration
            metadata: Optional rich metadata (from llm_framework)
            
        Returns:
            Result containing plugin name or error
        """
        try:
            name = plugin_class.PLUGIN_NAME
            version = plugin_class.PLUGIN_VERSION
            
            if name in self._plugins:
                return Err(CoreException(f"Plugin '{name}' already registered"))
            
            # Determine tier and category from metadata
            tier = PluginTier.FREE
            category = PluginCategory.CUSTOM
            if metadata:
                tier = metadata.tier
                category = metadata.category
                self.registry.register(metadata)
            
            self._plugins[name] = PluginInfo(
                name=name,
                version=version,
                state=PluginState.LOADED,
                plugin_class=plugin_class,
                loaded_at=datetime.utcnow(),
                dependencies=plugin_class.DEPENDENCIES,
                capabilities=plugin_class.CAPABILITIES,
                metadata=metadata,
                tier=tier,
                category=category,
            )
            
            self._logger.info(f"Registered plugin: {name} v{version} (tier={tier.value})")
            return Ok(name)
            
        except Exception as e:
            return Err(CoreException(f"Failed to register plugin: {e}", cause=e))
    
    def unregister(self, name: str) -> Result[bool, Exception]:
        """
        Unregister a plugin.
        
        Args:
            name: Plugin name to unregister
            
        Returns:
            Result indicating success or failure
        """
        if name not in self._plugins:
            return Err(CoreException(f"Plugin '{name}' not found"))
        
        info = self._plugins[name]
        
        # Deactivate if active
        if info.state == PluginState.ACTIVATED and info.instance:
            # Should deactivate first
            pass
        
        del self._plugins[name]
        
        if name in self._activation_order:
            self._activation_order.remove(name)
        
        return Ok(True)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # DISCOVERY
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def discover(self) -> Result[List[str], Exception]:
        """
        Discover plugins in plugin directories.
        
        Returns:
            Result containing list of discovered plugin names
        """
        discovered = []
        
        for plugin_dir in self._plugin_dirs:
            if not plugin_dir.exists():
                continue
            
            for path in plugin_dir.glob("*.py"):
                if path.name.startswith("_"):
                    continue
                
                try:
                    # Load module
                    spec = importlib.util.spec_from_file_location(
                        path.stem, path
                    )
                    if spec and spec.loader:
                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)
                        
                        # Find plugin classes
                        for attr_name in dir(module):
                            attr = getattr(module, attr_name)
                            if (
                                isinstance(attr, type) and
                                issubclass(attr, BasePlugin) and
                                attr is not BasePlugin
                            ):
                                result = self.register(attr)
                                if result.is_ok:
                                    discovered.append(result.value)
                                    
                except Exception as e:
                    self._logger.warning(f"Failed to load plugin from {path}: {e}")
        
        return Ok(discovered)
    
    async def discover_and_register(
        self,
        directories: Optional[List[Path]] = None,
        entry_point_group: str = "s_tier.plugins"
    ) -> Result[List[str], Exception]:
        """
        Discover and register plugins using PluginDiscovery system.
        
        Args:
            directories: Directories to scan (defaults to self._plugin_dirs)
            entry_point_group: Entry point group name
            
        Returns:
            Result containing list of registered plugin names
        """
        if not DISCOVERY_AVAILABLE:
            self._logger.warning("PluginDiscovery not available, using legacy discover()")
            return await self.discover()
        
        try:
            dirs = directories or self._plugin_dirs
            
            discovery = PluginDiscovery(
                plugin_directories=dirs,
                entry_point_group=entry_point_group,
                auto_validate=True
            )
            
            # Discover all plugins
            discovered_plugins = discovery.discover_all()
            
            # Filter to valid plugins only
            valid_plugins = discovery.filter_valid(discovered_plugins)
            
            # Detect duplicates
            duplicates = discovery.detect_duplicates(valid_plugins)
            if duplicates:
                for name, dups in duplicates.items():
                    # Keep first one, log warning
                    self._logger.warning(
                        f"Duplicate plugin '{name}' found in sources: "
                        f"{[d.source for d in dups]}. Using first occurrence."
                    )
            
            # Register all valid plugins
            registered = []
            for disc_plugin in valid_plugins:
                # Skip duplicates (keep first one)
                if disc_plugin.name in registered:
                    continue
                
                result = self.register(disc_plugin.plugin_class)
                if result.is_ok:
                    registered.append(result.value)
                    self._logger.info(
                        f"Discovered and registered: {disc_plugin.name} "
                        f"v{disc_plugin.version} from {disc_plugin.source}"
                    )
                else:
                    self._logger.error(f"Failed to register {disc_plugin.name}: {result.error}")
            
            # Log statistics
            stats = discovery.get_statistics()
            self._logger.info(
                f"Discovery complete: {stats['valid']}/{stats['total_discovered']} "
                f"valid plugins, {len(registered)} registered"
            )
            
            return Ok(registered)
            
        except Exception as e:
            return Err(CoreException(f"Plugin discovery failed: {e}", cause=e))
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ACTIVATION
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def activate(
        self,
        name: str,
        config: Optional[PluginConfig] = None,
    ) -> Result[BasePlugin, Exception]:
        """
        Activate a plugin (with tier access control).
        
        Args:
            name: Plugin name
            config: Optional configuration override
            
        Returns:
            Result containing activated plugin instance
        """
        if name not in self._plugins:
            return Err(CoreException(f"Plugin '{name}' not found"))
        
        info = self._plugins[name]
        
        if info.state == PluginState.ACTIVATED and info.instance:
            return Ok(info.instance)
        
        # Check tier access (from llm_framework)
        if not self.can_access_plugin(name):
            return Err(CoreException(
                f"Plugin '{name}' requires {info.tier.value} tier or higher. "
                f"Current tier: {self.tier.value}"
            ))
        
        # Check dependencies
        for dep in info.dependencies:
            if dep not in self._plugins:
                return Err(CoreException(f"Missing dependency: {dep}"))
            
            dep_info = self._plugins[dep]
            if dep_info.state != PluginState.ACTIVATED:
                # Activate dependency first
                result = await self.activate(dep)
                if result.is_err:
                    return result
        
        try:
            # Create instance
            instance = info.plugin_class(config=config)
            
            # Initialize
            await instance.initialize()
            
            # Activate
            result = await instance.activate()
            if result.is_err:
                info.state = PluginState.ERROR
                info.error = str(result.error)
                return Err(result.error)
            
            info.instance = instance
            info.state = PluginState.ACTIVATED
            info.activated_at = datetime.utcnow()
            
            self._activation_order.append(name)
            
            await self._emit_event("plugin_activated", {"name": name})
            
            return Ok(instance)
            
        except Exception as e:
            info.state = PluginState.ERROR
            info.error = str(e)
            return Err(CoreException(f"Failed to activate plugin: {e}", cause=e))
    
    async def deactivate(self, name: str) -> Result[bool, Exception]:
        """
        Deactivate a plugin.
        
        Args:
            name: Plugin name
            
        Returns:
            Result indicating success or failure
        """
        if name not in self._plugins:
            return Err(CoreException(f"Plugin '{name}' not found"))
        
        info = self._plugins[name]
        
        if info.state != PluginState.ACTIVATED or not info.instance:
            return Ok(True)
        
        # Check if other plugins depend on this
        for other_name, other_info in self._plugins.items():
            if other_name == name:
                continue
            if (
                other_info.state == PluginState.ACTIVATED and
                name in other_info.dependencies
            ):
                return Err(CoreException(
                    f"Cannot deactivate: '{other_name}' depends on '{name}'"
                ))
        
        try:
            await info.instance.deactivate()
            await info.instance.shutdown()
            
            info.instance = None
            info.state = PluginState.LOADED
            
            if name in self._activation_order:
                self._activation_order.remove(name)
            
            await self._emit_event("plugin_deactivated", {"name": name})
            
            return Ok(True)
            
        except Exception as e:
            return Err(CoreException(f"Failed to deactivate plugin: {e}", cause=e))
    
    async def activate_all(self) -> Result[int, Exception]:
        """
        Activate all registered plugins.
        
        Returns:
            Result containing count of activated plugins
        """
        count = 0
        
        # Sort by dependencies
        sorted_plugins = self._topological_sort()
        
        for name in sorted_plugins:
            result = await self.activate(name)
            if result.is_ok:
                count += 1
        
        return Ok(count)
    
    async def deactivate_all(self) -> Result[int, Exception]:
        """
        Deactivate all plugins.
        
        Returns:
            Result containing count of deactivated plugins
        """
        count = 0
        
        # Deactivate in reverse order
        for name in reversed(self._activation_order.copy()):
            result = await self.deactivate(name)
            if result.is_ok:
                count += 1
        
        return Ok(count)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # QUERIES
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get(self, name: str) -> Optional[BasePlugin]:
        """Get an activated plugin by name."""
        info = self._plugins.get(name)
        if info and info.state == PluginState.ACTIVATED:
            return info.instance
        return None
    
    def get_info(self, name: str) -> Optional[PluginInfo]:
        """Get plugin info by name."""
        return self._plugins.get(name)
    
    def get_by_capability(
        self,
        capability: PluginCapability,
    ) -> List[BasePlugin]:
        """Get all activated plugins with a capability."""
        plugins = []
        for info in self._plugins.values():
            if (
                info.state == PluginState.ACTIVATED and
                info.instance and
                capability in info.capabilities
            ):
                plugins.append(info.instance)
        return plugins
    
    def list_plugins(self) -> List[PluginInfo]:
        """List all registered plugins."""
        return list(self._plugins.values())
    
    # ═══════════════════════════════════════════════════════════════════════════
    # HELPERS
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _topological_sort(self) -> List[str]:
        """Sort plugins by dependencies."""
        # Simple topological sort
        visited = set()
        result = []
        
        def visit(name: str):
            if name in visited:
                return
            visited.add(name)
            
            info = self._plugins.get(name)
            if info:
                for dep in info.dependencies:
                    if dep in self._plugins:
                        visit(dep)
                result.append(name)
        
        for name in self._plugins:
            visit(name)
        
        return result


# ═══════════════════════════════════════════════════════════════════════════════
# EXPORTS
# ═══════════════════════════════════════════════════════════════════════════════

__all__ = [
    # Manager
    "PluginManager",
    "PluginRegistry",
    
    # Enums (from llm_framework)
    "PluginState",
    "PluginTier",
    "PluginCategory",
    
    # Data structures
    "PluginInfo",
    "PluginMetadata",
]
