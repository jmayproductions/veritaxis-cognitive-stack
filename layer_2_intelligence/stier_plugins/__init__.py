# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Plugins Package
# ═══════════════════════════════════════════════════════════════════════════════

"""
Plugin System (Enhanced v2.0)

This package provides:
- Plugin lifecycle management
- Dynamic loading
- Dependency resolution
- Configuration management
- Tier-based access control (NEW)
- Plugin categories and metadata (NEW)
- Plugin registry with search (NEW)
- Auto-discovery from directories and entry points (NEW)
- Registration decorators for easy plugin creation (NEW)
"""

from .manager import (
    PluginManager,
    PluginRegistry,
    PluginInfo,
    PluginState,
    PluginTier,
    PluginCategory,
    PluginMetadata,
)
from .base_plugin import BasePlugin, PluginConfig, PluginCapability
from .discovery import (
    PluginDiscovery,
    DiscoveredPlugin,
    discover_plugins,
)
from .decorators import (
    register_plugin,
    plugin_capability,
    plugin_dependency,
    plugin_metadata,
    get_registered_plugins,
    get_plugin_metadata,
    clear_registry,
    auto_register_plugins,
    plugin_info,
)
from .hooks import (
    HookManager,
    HookType,
    HookContext,
    on_load,
    on_unload,
    on_configure,
    on_activate,
    on_deactivate,
    on_error,
    on_ready,
    get_hook_manager,
    set_hook_manager,
    trigger_hook,
    register_global_hook,
)
from .dependency_resolver import (
    DependencyResolver,
    DependencyError,
    PluginNode,
    resolve_plugin_order,
)

__all__ = [
    # Manager
    "PluginManager",
    "PluginRegistry",
    
    # Enums
    "PluginState",
    "PluginTier",
    "PluginCategory",
    "PluginCapability",
    
    # Data structures
    "PluginInfo",
    "PluginMetadata",
    "PluginConfig",
    "DiscoveredPlugin",
    
    # Base
    "BasePlugin",
    
    # Discovery
    "PluginDiscovery",
    "discover_plugins",
    
    # Decorators
    "register_plugin",
    "plugin_capability",
    "plugin_dependency",
    "plugin_metadata",
    "get_registered_plugins",
    "get_plugin_metadata",
    "clear_registry",
    "auto_register_plugins",
    "plugin_info",
    
    # Hooks
    "HookManager",
    "HookType",
    "HookContext",
    "on_load",
    "on_unload",
    "on_configure",
    "on_activate",
    "on_deactivate",
    "on_error",
    "on_ready",
    "get_hook_manager",
    "set_hook_manager",
    "trigger_hook",
    "register_global_hook",
    
    # Dependency Resolution
    "DependencyResolver",
    "DependencyError",
    "PluginNode",
    "resolve_plugin_order",
]
