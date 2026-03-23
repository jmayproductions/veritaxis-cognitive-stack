"""
Plugin Discovery System
=======================

Auto-discovery of plugins from multiple sources:
- Directory scanning (plugins/ directory)
- Entry point discovery (setuptools entry points)
- Manual registration
- Package scanning

Features:
- Recursive directory scanning
- Plugin validation and filtering
- Duplicate detection
- Dependency checking
- Error handling and logging

Usage:
    from S_TIER_LLM_CORE.plugins.discovery import PluginDiscovery
    
    discovery = PluginDiscovery()
    
    # Discover from directory
    plugins = discovery.discover_from_directory("plugins/")
    
    # Discover from entry points
    plugins = discovery.discover_from_entry_points("s_tier.plugins")
    
    # Discover all
    all_plugins = discovery.discover_all()
"""

from __future__ import annotations

import importlib
import importlib.util
import inspect
import logging
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set, Type, Any

from .base_plugin import BasePlugin, PluginCapability

try:
    from importlib.metadata import entry_points
except ImportError:
    # Python < 3.10
    from importlib_metadata import entry_points  # type: ignore

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class DiscoveredPlugin:
    """Information about a discovered plugin."""
    plugin_class: Type[BasePlugin]
    module_name: str
    file_path: Optional[Path] = None
    source: str = "unknown"  # directory, entry_point, manual
    is_valid: bool = True
    validation_errors: List[str] = field(default_factory=list)
    
    @property
    def name(self) -> str:
        """Get plugin name."""
        return getattr(self.plugin_class, 'PLUGIN_NAME', self.plugin_class.__name__)
    
    @property
    def version(self) -> str:
        """Get plugin version."""
        return getattr(self.plugin_class, 'PLUGIN_VERSION', '0.0.0')
    
    @property
    def capabilities(self) -> Set[PluginCapability]:
        """Get plugin capabilities."""
        return getattr(self.plugin_class, 'CAPABILITIES', set())


# ═══════════════════════════════════════════════════════════════════════════════
# PLUGIN DISCOVERY
# ═══════════════════════════════════════════════════════════════════════════════

class PluginDiscovery:
    """
    Auto-discovery system for plugins.
    
    Features:
    - Directory scanning with recursive search
    - Entry point discovery (setuptools)
    - Plugin validation
    - Duplicate detection
    - Dependency tracking
    """
    
    def __init__(
        self,
        plugin_directories: Optional[List[Path]] = None,
        entry_point_group: str = "s_tier.plugins",
        auto_validate: bool = True
    ):
        """
        Initialize plugin discovery.
        
        Args:
            plugin_directories: Directories to scan for plugins
            entry_point_group: Entry point group name for setuptools
            auto_validate: Automatically validate discovered plugins
        """
        self.plugin_directories = plugin_directories or []
        self.entry_point_group = entry_point_group
        self.auto_validate = auto_validate
        
        # Tracking
        self.discovered: Dict[str, DiscoveredPlugin] = {}
        self.duplicates: Dict[str, List[DiscoveredPlugin]] = {}
        
    def discover_all(self) -> List[DiscoveredPlugin]:
        """
        Discover plugins from all sources.
        
        Returns:
            List of discovered plugins
        """
        plugins = []
        
        # Discover from directories
        for directory in self.plugin_directories:
            plugins.extend(self.discover_from_directory(directory))
        
        # Discover from entry points
        plugins.extend(self.discover_from_entry_points())
        
        return plugins
    
    def discover_from_directory(
        self,
        directory: Path | str,
        recursive: bool = True
    ) -> List[DiscoveredPlugin]:
        """
        Discover plugins from directory.
        
        Scans for Python files containing BasePlugin subclasses.
        
        Args:
            directory: Directory to scan
            recursive: Recursively scan subdirectories
            
        Returns:
            List of discovered plugins
        """
        directory = Path(directory)
        
        if not directory.exists():
            logger.warning(f"Plugin directory not found: {directory}")
            return []
        
        logger.info(f"Scanning for plugins in: {directory}")
        
        plugins = []
        pattern = "**/*.py" if recursive else "*.py"
        
        for py_file in directory.glob(pattern):
            # Skip __init__.py and __pycache__
            if py_file.name.startswith('__'):
                continue
            
            try:
                discovered = self._load_plugins_from_file(py_file)
                for plugin in discovered:
                    plugin.source = "directory"
                    plugin.file_path = py_file
                plugins.extend(discovered)
                
            except Exception as e:
                logger.debug(f"Failed to load plugins from {py_file}: {e}")
        
        logger.info(f"Discovered {len(plugins)} plugins from {directory}")
        return plugins
    
    def discover_from_entry_points(
        self,
        group: Optional[str] = None
    ) -> List[DiscoveredPlugin]:
        """
        Discover plugins from entry points.
        
        Uses setuptools entry points for plugin distribution.
        
        Args:
            group: Entry point group (defaults to self.entry_point_group)
            
        Returns:
            List of discovered plugins
        """
        group = group or self.entry_point_group
        
        logger.info(f"Discovering plugins from entry points: {group}")
        
        plugins = []
        
        try:
            # Get entry points
            eps = entry_points()
            
            # Handle different versions of entry_points API
            if hasattr(eps, 'select'):
                # Python 3.10+
                plugin_eps = eps.select(group=group)
            elif isinstance(eps, dict):
                # Python 3.9
                plugin_eps = eps.get(group, [])
            else:
                # Fallback
                plugin_eps = [ep for ep in eps if ep.group == group]
            
            for ep in plugin_eps:
                try:
                    # Load entry point
                    plugin_class = ep.load()
                    
                    # Validate it's a BasePlugin subclass
                    if not inspect.isclass(plugin_class) or not issubclass(plugin_class, BasePlugin):
                        logger.warning(f"Entry point {ep.name} is not a BasePlugin subclass")
                        continue
                    
                    discovered = DiscoveredPlugin(
                        plugin_class=plugin_class,
                        module_name=plugin_class.__module__,
                        source="entry_point"
                    )
                    
                    if self.auto_validate:
                        self._validate_plugin(discovered)
                    
                    plugins.append(discovered)
                    logger.debug(f"Discovered plugin from entry point: {ep.name}")
                    
                except Exception as e:
                    logger.warning(f"Failed to load entry point {ep.name}: {e}")
        
        except Exception as e:
            logger.debug(f"Entry point discovery failed: {e}")
        
        logger.info(f"Discovered {len(plugins)} plugins from entry points")
        return plugins
    
    def register_plugin(
        self,
        plugin_class: Type[BasePlugin],
        validate: bool = True
    ) -> DiscoveredPlugin:
        """
        Manually register a plugin.
        
        Args:
            plugin_class: Plugin class to register
            validate: Validate the plugin
            
        Returns:
            DiscoveredPlugin instance
        """
        discovered = DiscoveredPlugin(
            plugin_class=plugin_class,
            module_name=plugin_class.__module__,
            source="manual"
        )
        
        if validate:
            self._validate_plugin(discovered)
        
        # Track in discovered dict
        self.discovered[discovered.name] = discovered
        
        return discovered
    
    def _load_plugins_from_file(self, file_path: Path) -> List[DiscoveredPlugin]:
        """
        Load plugins from a Python file.
        
        Args:
            file_path: Path to Python file
            
        Returns:
            List of discovered plugins
        """
        plugins = []
        
        # Create module name from file path
        module_name = file_path.stem
        
        # Import module
        spec = importlib.util.spec_from_file_location(module_name, file_path)
        if not spec or not spec.loader:
            return plugins
        
        try:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Find BasePlugin subclasses
            for name, obj in inspect.getmembers(module, inspect.isclass):
                if issubclass(obj, BasePlugin) and obj is not BasePlugin:
                    discovered = DiscoveredPlugin(
                        plugin_class=obj,
                        module_name=module_name,
                        file_path=file_path
                    )
                    
                    if self.auto_validate:
                        self._validate_plugin(discovered)
                    
                    plugins.append(discovered)
                    logger.debug(f"Discovered plugin: {name} from {file_path}")
        
        except Exception as e:
            logger.debug(f"Failed to load module {file_path}: {e}")
        
        return plugins
    
    def _validate_plugin(self, discovered: DiscoveredPlugin) -> None:
        """
        Validate a discovered plugin.
        
        Args:
            discovered: Plugin to validate
        """
        errors = []
        
        # Check required class attributes
        required_attrs = ['PLUGIN_NAME', 'PLUGIN_VERSION']
        for attr in required_attrs:
            if not hasattr(discovered.plugin_class, attr):
                errors.append(f"Missing required attribute: {attr}")
            else:
                value = getattr(discovered.plugin_class, attr)
                if value is None:
                    errors.append(f"Required attribute {attr} is None")
        
        # Check plugin name is valid
        name = getattr(discovered.plugin_class, 'PLUGIN_NAME', None)
        if name and not name.replace('_', '').replace('-', '').isalnum():
            errors.append(f"Invalid plugin name: {name}")
        
        # Check version is valid (basic check)
        version = getattr(discovered.plugin_class, 'PLUGIN_VERSION', None)
        if version and not any(char.isdigit() for char in str(version)):
            errors.append(f"Invalid plugin version: {version}")
        
        # Update validation status
        discovered.is_valid = len(errors) == 0
        discovered.validation_errors = errors
        
        if not discovered.is_valid:
            logger.warning(f"Plugin validation failed for {discovered.name}: {errors}")
    
    def detect_duplicates(
        self,
        plugins: List[DiscoveredPlugin]
    ) -> Dict[str, List[DiscoveredPlugin]]:
        """
        Detect duplicate plugins (same name, different sources).
        
        Args:
            plugins: List of plugins to check
            
        Returns:
            Dictionary of plugin_name -> list of duplicates
        """
        by_name: Dict[str, List[DiscoveredPlugin]] = {}
        
        for plugin in plugins:
            name = plugin.name
            if name not in by_name:
                by_name[name] = []
            by_name[name].append(plugin)
        
        # Filter to only duplicates
        duplicates = {
            name: plugins_list
            for name, plugins_list in by_name.items()
            if len(plugins_list) > 1
        }
        
        if duplicates:
            logger.warning(f"Detected {len(duplicates)} duplicate plugin names")
            for name, dups in duplicates.items():
                sources = [p.source for p in dups]
                logger.warning(f"  {name}: found in {sources}")
        
        self.duplicates = duplicates
        return duplicates
    
    def filter_valid(
        self,
        plugins: List[DiscoveredPlugin]
    ) -> List[DiscoveredPlugin]:
        """
        Filter to only valid plugins.
        
        Args:
            plugins: List of plugins to filter
            
        Returns:
            List of valid plugins
        """
        valid = [p for p in plugins if p.is_valid]
        invalid_count = len(plugins) - len(valid)
        
        if invalid_count > 0:
            logger.info(f"Filtered out {invalid_count} invalid plugins")
        
        return valid
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get discovery statistics.
        
        Returns:
            Statistics dictionary
        """
        all_plugins = list(self.discovered.values())
        
        by_source = {}
        for plugin in all_plugins:
            source = plugin.source
            by_source[source] = by_source.get(source, 0) + 1
        
        valid_count = sum(1 for p in all_plugins if p.is_valid)
        
        return {
            'total_discovered': len(all_plugins),
            'valid': valid_count,
            'invalid': len(all_plugins) - valid_count,
            'duplicates': len(self.duplicates),
            'by_source': by_source,
        }


# ═══════════════════════════════════════════════════════════════════════════════
# CONVENIENCE FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def discover_plugins(
    directories: Optional[List[Path]] = None,
    entry_point_group: str = "s_tier.plugins"
) -> List[DiscoveredPlugin]:
    """
    Convenience function to discover plugins from all sources.
    
    Args:
        directories: Directories to scan
        entry_point_group: Entry point group name
        
    Returns:
        List of discovered plugins
    """
    discovery = PluginDiscovery(
        plugin_directories=directories or [],
        entry_point_group=entry_point_group
    )
    
    return discovery.discover_all()
