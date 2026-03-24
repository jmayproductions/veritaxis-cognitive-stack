"""
LLM Framework - Modular Plugin System
====================================

A composable architecture where tools, agents, and capabilities can be layered
into the system based on subscription tier or à la carte purchases.

Architecture:
    - Core Framework: Always included (free tier)
    - Plugin Modules: Tier-gated or marketplace purchases
    - Plugin Loader: Dynamic module loading with license validation
    - Module Registry: Available plugins with metadata
    
Pricing Model:
    - Free Tier: Core framework only
    - Starter Tier: Core + essential plugins
    - Pro Tier: Core + pro plugins + advanced features
    - Unlimited Tier: Full toolkit - all plugins unlocked
    - Enterprise: Custom plugin development + support

Example:
    >>> from llm_framework.plugins import PluginManager
    >>> manager = PluginManager(tier="pro")
    >>> manager.load_plugin("pixelsynth")
    >>> pixelsynth = manager.get_plugin("pixelsynth")
"""

from .plugin_manager import (
    PluginManager,
    Plugin,
    PluginMetadata,
    PluginTier,
    PluginCategory,
    PluginRegistry,
    load_plugin,
    list_available_plugins,
    get_plugins_for_tier,
)

__all__ = [
    "PluginManager",
    "Plugin",
    "PluginMetadata",
    "PluginTier",
    "PluginCategory",
    "PluginRegistry",
    "load_plugin",
    "list_available_plugins",
    "get_plugins_for_tier",
]

__version__ = "1.0.0"
