"""
Plugin Registration Decorators
================================

Decorators for easy plugin registration and capability declaration.

Features:
- @register_plugin - Auto-register plugins with manager
- @plugin_capability - Declare plugin capabilities
- Global plugin registry for deferred registration
- Metadata declaration helpers

Usage:
    from S_TIER_LLM_CORE.plugins.decorators import register_plugin, plugin_capability
    from S_TIER_LLM_CORE.plugins import BasePlugin, PluginCapability
    
    @register_plugin(
        name="my_plugin",
        version="1.0.0",
        description="My awesome plugin",
        tier="pro",
        category="tools"
    )
    @plugin_capability(PluginCapability.TOOL)
    class MyPlugin(BasePlugin):
        pass
"""

from __future__ import annotations

import functools
import logging
from typing import Any, Callable, Dict, List, Optional, Set, Type, TypeVar, Union

from .base_plugin import BasePlugin, PluginCapability
from .manager import PluginTier, PluginCategory, PluginMetadata

logger = logging.getLogger(__name__)

T = TypeVar('T', bound=Type[BasePlugin])

# ═══════════════════════════════════════════════════════════════════════════════
# GLOBAL REGISTRY
# ═══════════════════════════════════════════════════════════════════════════════

# Global registry for plugins registered via decorators
# This allows deferred registration - plugins can be registered before
# a PluginManager instance exists
_GLOBAL_PLUGIN_REGISTRY: Dict[str, Type[BasePlugin]] = {}
_GLOBAL_PLUGIN_METADATA: Dict[str, PluginMetadata] = {}


def get_registered_plugins() -> Dict[str, Type[BasePlugin]]:
    """
    Get all plugins registered via decorators.
    
    Returns:
        Dictionary mapping plugin names to plugin classes
    """
    return _GLOBAL_PLUGIN_REGISTRY.copy()


def get_plugin_metadata(plugin_name: str) -> Optional[PluginMetadata]:
    """
    Get metadata for a registered plugin.
    
    Args:
        plugin_name: Name of the plugin
        
    Returns:
        PluginMetadata if found, None otherwise
    """
    return _GLOBAL_PLUGIN_METADATA.get(plugin_name)


def clear_registry() -> None:
    """Clear the global plugin registry (mainly for testing)."""
    _GLOBAL_PLUGIN_REGISTRY.clear()
    _GLOBAL_PLUGIN_METADATA.clear()


# ═══════════════════════════════════════════════════════════════════════════════
# DECORATORS
# ═══════════════════════════════════════════════════════════════════════════════

def register_plugin(
    name: Optional[str] = None,
    version: str = "0.0.1",
    description: str = "",
    tier: Union[str, PluginTier] = PluginTier.FREE,
    category: Union[str, PluginCategory] = PluginCategory.CUSTOM,
    author: str = "",
    license: str = "MIT",
    price: float = 0.0,
    dependencies: Optional[List[str]] = None,
    tags: Optional[List[str]] = None,
    documentation_url: Optional[str] = None,
    homepage: Optional[str] = None,
    auto_register: bool = True,
) -> Callable[[T], T]:
    """
    Decorator to register a plugin with metadata.
    
    This decorator:
    1. Sets class attributes (PLUGIN_NAME, PLUGIN_VERSION, etc.)
    2. Creates PluginMetadata
    3. Optionally registers in global registry
    
    Args:
        name: Plugin name (defaults to class name)
        version: Plugin version
        description: Plugin description
        tier: Minimum tier required (free/starter/pro/unlimited/enterprise)
        category: Plugin category
        author: Plugin author
        license: License type
        price: À la carte price
        dependencies: Required plugin names
        tags: Search tags
        documentation_url: Documentation URL
        homepage: Project homepage
        auto_register: Automatically register in global registry
        
    Returns:
        Decorated class with metadata
        
    Example:
        @register_plugin(
            name="vision_plugin",
            version="1.0.0",
            description="Computer vision plugin",
            tier="pro",
            category="vision"
        )
        class VisionPlugin(BasePlugin):
            pass
    """
    def decorator(cls: T) -> T:
        # Set plugin name (default to class name)
        plugin_name = name or cls.__name__
        
        # Set class attributes
        cls.PLUGIN_NAME = plugin_name
        cls.PLUGIN_VERSION = version
        cls.PLUGIN_DESCRIPTION = description
        
        # Ensure DEPENDENCIES and CAPABILITIES are set
        if not hasattr(cls, 'DEPENDENCIES'):
            cls.DEPENDENCIES = dependencies or []
        elif dependencies:
            cls.DEPENDENCIES = dependencies
            
        if not hasattr(cls, 'CAPABILITIES'):
            cls.CAPABILITIES = set()
        
        # Convert tier and category to enums
        if isinstance(tier, str):
            tier_enum = PluginTier(tier.lower())
        else:
            tier_enum = tier
            
        if isinstance(category, str):
            category_enum = PluginCategory(category.lower())
        else:
            category_enum = category
        
        # Create metadata
        metadata = PluginMetadata(
            id=plugin_name,
            name=plugin_name,
            version=version,
            description=description,
            category=category_enum,
            tier=tier_enum,
            author=author,
            license=license,
            price=price,
            dependencies=dependencies or [],
            tags=tags or [],
            documentation_url=documentation_url,
            homepage=homepage,
        )
        
        # Store metadata on class
        cls._plugin_metadata = metadata
        
        # Register in global registry
        if auto_register:
            _GLOBAL_PLUGIN_REGISTRY[plugin_name] = cls
            _GLOBAL_PLUGIN_METADATA[plugin_name] = metadata
            logger.debug(f"Registered plugin: {plugin_name} v{version}")
        
        return cls
    
    return decorator


def plugin_capability(
    *capabilities: PluginCapability
) -> Callable[[T], T]:
    """
    Decorator to declare plugin capabilities.
    
    Args:
        *capabilities: One or more PluginCapability values
        
    Returns:
        Decorated class with capabilities
        
    Example:
        @plugin_capability(PluginCapability.TOOL, PluginCapability.MEMORY)
        class MyPlugin(BasePlugin):
            pass
    """
    def decorator(cls: T) -> T:
        # Get existing capabilities
        existing = getattr(cls, 'CAPABILITIES', set())
        
        # Add new capabilities
        if isinstance(existing, (list, tuple)):
            existing = set(existing)
        elif not isinstance(existing, set):
            existing = {existing}
        
        cls.CAPABILITIES = existing | set(capabilities)
        
        return cls
    
    return decorator


def plugin_dependency(
    *dependencies: str
) -> Callable[[T], T]:
    """
    Decorator to declare plugin dependencies.
    
    Args:
        *dependencies: One or more plugin names this plugin depends on
        
    Returns:
        Decorated class with dependencies
        
    Example:
        @plugin_dependency("core_plugin", "utils_plugin")
        class MyPlugin(BasePlugin):
            pass
    """
    def decorator(cls: T) -> T:
        # Get existing dependencies
        existing = getattr(cls, 'DEPENDENCIES', [])
        
        # Add new dependencies
        if isinstance(existing, set):
            existing = list(existing)
        
        cls.DEPENDENCIES = list(set(existing + list(dependencies)))
        
        return cls
    
    return decorator


def plugin_metadata(
    metadata: PluginMetadata
) -> Callable[[T], T]:
    """
    Decorator to attach full PluginMetadata to a plugin class.
    
    Args:
        metadata: PluginMetadata instance
        
    Returns:
        Decorated class with metadata
        
    Example:
        meta = PluginMetadata(
            id="my_plugin",
            name="My Plugin",
            version="1.0.0",
            description="...",
            category=PluginCategory.TOOLS,
            tier=PluginTier.PRO,
            author="...",
        )
        
        @plugin_metadata(meta)
        class MyPlugin(BasePlugin):
            pass
    """
    def decorator(cls: T) -> T:
        # Set class attributes from metadata
        cls.PLUGIN_NAME = metadata.name
        cls.PLUGIN_VERSION = metadata.version
        cls.PLUGIN_DESCRIPTION = metadata.description
        cls.DEPENDENCIES = metadata.dependencies
        
        # Store metadata
        cls._plugin_metadata = metadata
        
        # Register in global registry
        _GLOBAL_PLUGIN_REGISTRY[metadata.name] = cls
        _GLOBAL_PLUGIN_METADATA[metadata.name] = metadata
        
        return cls
    
    return decorator


# ═══════════════════════════════════════════════════════════════════════════════
# REGISTRATION HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

def auto_register_plugins(manager: Any) -> int:
    """
    Auto-register all plugins from global registry with a PluginManager.
    
    Args:
        manager: PluginManager instance
        
    Returns:
        Number of plugins registered
        
    Example:
        from S_TIER_LLM_CORE.plugins import PluginManager
        from S_TIER_LLM_CORE.plugins.decorators import auto_register_plugins
        
        manager = PluginManager()
        count = auto_register_plugins(manager)
        print(f"Registered {count} plugins")
    """
    count = 0
    
    for plugin_name, plugin_class in _GLOBAL_PLUGIN_REGISTRY.items():
        metadata = _GLOBAL_PLUGIN_METADATA.get(plugin_name)
        
        try:
            result = manager.register(plugin_class, metadata=metadata)
            if result.is_ok:
                count += 1
                logger.debug(f"Auto-registered: {plugin_name}")
            else:
                logger.warning(f"Failed to register {plugin_name}: {result.error}")
        except Exception as e:
            logger.warning(f"Failed to register {plugin_name}: {e}")
    
    return count


def plugin_info(cls: Type[BasePlugin]) -> Dict[str, Any]:
    """
    Get information about a plugin class.
    
    Args:
        cls: Plugin class
        
    Returns:
        Dictionary with plugin information
    """
    return {
        'name': getattr(cls, 'PLUGIN_NAME', cls.__name__),
        'version': getattr(cls, 'PLUGIN_VERSION', '0.0.0'),
        'description': getattr(cls, 'PLUGIN_DESCRIPTION', ''),
        'dependencies': getattr(cls, 'DEPENDENCIES', []),
        'capabilities': list(getattr(cls, 'CAPABILITIES', set())),
        'metadata': getattr(cls, '_plugin_metadata', None),
    }
