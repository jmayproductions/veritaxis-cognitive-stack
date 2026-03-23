"""
Plugin registry for S_TIER_LLM_CORE.

Maintains a registry of all discovered and loaded plugins with search capabilities.
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import logging

from .base import Plugin, PluginManifest
from .types import PluginType, PluginState, PluginNotFoundError

logger = logging.getLogger(__name__)


@dataclass
class PluginRegistryEntry:
    """Entry in the plugin registry."""
    
    manifest: PluginManifest
    plugin: Optional[Plugin] = None
    discovered_at: datetime = field(default_factory=datetime.now)
    loaded_at: Optional[datetime] = None
    last_error: Optional[str] = None
    load_count: int = 0
    
    @property
    def is_loaded(self) -> bool:
        """Check if plugin is loaded."""
        return self.plugin is not None
    
    @property
    def state(self) -> PluginState:
        """Get plugin state."""
        if self.plugin:
            return self.plugin.state
        return PluginState.DISCOVERED
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "name": self.manifest.name,
            "version": self.manifest.version,
            "type": self.manifest.type.value,
            "author": self.manifest.author,
            "description": self.manifest.description,
            "is_loaded": self.is_loaded,
            "state": self.state.value,
            "discovered_at": self.discovered_at.isoformat(),
            "loaded_at": self.loaded_at.isoformat() if self.loaded_at else None,
            "load_count": self.load_count,
            "last_error": self.last_error,
        }


class PluginRegistry:
    """Registry for managing plugin metadata and search."""
    
    def __init__(self):
        """Initialize plugin registry."""
        self._entries: Dict[str, PluginRegistryEntry] = {}
        self._by_type: Dict[PluginType, List[str]] = {t: [] for t in PluginType}
    
    def register(self, manifest: PluginManifest, plugin: Optional[Plugin] = None) -> None:
        """Register a plugin.
        
        Args:
            manifest: Plugin manifest
            plugin: Optional plugin instance if loaded
        """
        if manifest.name in self._entries:
            entry = self._entries[manifest.name]
            
            # Update existing entry
            entry.manifest = manifest  # Update manifest (e.g., version changes)
            if plugin:
                entry.plugin = plugin
                entry.loaded_at = datetime.now()
                entry.load_count += 1
        else:
            # Create new entry
            entry = PluginRegistryEntry(
                manifest=manifest,
                plugin=plugin,
                loaded_at=datetime.now() if plugin else None,
                load_count=1 if plugin else 0
            )
            self._entries[manifest.name] = entry
            
            # Index by type
            if manifest.type not in self._by_type[manifest.type]:
                self._by_type[manifest.type].append(manifest.name)
        
        logger.debug(f"Registered plugin: {manifest.name}")
    
    def unregister(self, name: str) -> None:
        """Unregister a plugin.
        
        Args:
            name: Plugin name
        
        Raises:
            PluginNotFoundError: If plugin not found
        """
        if name not in self._entries:
            raise PluginNotFoundError(f"Plugin not registered: {name}")
        
        entry = self._entries[name]
        
        # Remove from type index
        if name in self._by_type[entry.manifest.type]:
            self._by_type[entry.manifest.type].remove(name)
        
        # Remove entry
        del self._entries[name]
        
        logger.debug(f"Unregistered plugin: {name}")
    
    def get(self, name: str) -> Optional[PluginRegistryEntry]:
        """Get a plugin registry entry.
        
        Args:
            name: Plugin name
        
        Returns:
            Registry entry or None if not found
        """
        return self._entries.get(name)
    
    def get_plugin(self, name: str) -> Optional[Plugin]:
        """Get a loaded plugin instance.
        
        Args:
            name: Plugin name
        
        Returns:
            Plugin instance or None if not loaded
        """
        entry = self.get(name)
        return entry.plugin if entry else None
    
    def get_manifest(self, name: str) -> Optional[PluginManifest]:
        """Get a plugin manifest.
        
        Args:
            name: Plugin name
        
        Returns:
            Plugin manifest or None if not found
        """
        entry = self.get(name)
        return entry.manifest if entry else None
    
    def list_all(self, include_unloaded: bool = True) -> List[PluginRegistryEntry]:
        """List all registered plugins.
        
        Args:
            include_unloaded: Include discovered but not loaded plugins
        
        Returns:
            List of registry entries
        """
        entries = list(self._entries.values())
        
        if not include_unloaded:
            entries = [e for e in entries if e.is_loaded]
        
        return entries
    
    def list_by_type(self, plugin_type: PluginType, include_unloaded: bool = True) -> List[PluginRegistryEntry]:
        """List plugins by type.
        
        Args:
            plugin_type: Plugin type to filter by
            include_unloaded: Include discovered but not loaded plugins
        
        Returns:
            List of registry entries
        """
        plugin_names = self._by_type.get(plugin_type, [])
        entries = [self._entries[name] for name in plugin_names if name in self._entries]
        
        if not include_unloaded:
            entries = [e for e in entries if e.is_loaded]
        
        return entries
    
    def list_by_state(self, state: PluginState) -> List[PluginRegistryEntry]:
        """List plugins by state.
        
        Args:
            state: Plugin state to filter by
        
        Returns:
            List of registry entries
        """
        return [e for e in self._entries.values() if e.state == state]
    
    def search(
        self,
        query: Optional[str] = None,
        plugin_type: Optional[PluginType] = None,
        tags: Optional[List[str]] = None,
        author: Optional[str] = None
    ) -> List[PluginRegistryEntry]:
        """Search for plugins.
        
        Args:
            query: Search query (matches name, description)
            plugin_type: Filter by plugin type
            tags: Filter by tags (all must match)
            author: Filter by author
        
        Returns:
            List of matching registry entries
        """
        results = list(self._entries.values())
        
        # Filter by type
        if plugin_type:
            results = [e for e in results if e.manifest.type == plugin_type]
        
        # Filter by author
        if author:
            author_lower = author.lower()
            results = [e for e in results if author_lower in e.manifest.author.lower()]
        
        # Filter by tags
        if tags:
            results = [
                e for e in results
                if all(tag in e.manifest.tags for tag in tags)
            ]
        
        # Filter by query
        if query:
            query_lower = query.lower()
            results = [
                e for e in results
                if query_lower in e.manifest.name.lower()
                or query_lower in e.manifest.description.lower()
            ]
        
        return results
    
    def update_error(self, name: str, error: str) -> None:
        """Update error message for a plugin.
        
        Args:
            name: Plugin name
            error: Error message
        """
        if name in self._entries:
            self._entries[name].last_error = error
            logger.debug(f"Updated error for plugin {name}: {error}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get registry statistics.
        
        Returns:
            Dictionary with statistics
        """
        total = len(self._entries)
        loaded = sum(1 for e in self._entries.values() if e.is_loaded)
        
        by_type = {
            t.value: len(self._by_type[t])
            for t in PluginType
        }
        
        by_state = {}
        for state in PluginState:
            count = len(self.list_by_state(state))
            if count > 0:
                by_state[state.value] = count
        
        return {
            "total_plugins": total,
            "loaded_plugins": loaded,
            "unloaded_plugins": total - loaded,
            "by_type": by_type,
            "by_state": by_state,
        }
    
    def clear(self) -> None:
        """Clear all entries from registry."""
        self._entries.clear()
        self._by_type = {t: [] for t in PluginType}
        logger.info("Cleared plugin registry")
    
    def export(self) -> List[Dict[str, Any]]:
        """Export registry as list of dictionaries.
        
        Returns:
            List of plugin entry dictionaries
        """
        return [entry.to_dict() for entry in self._entries.values()]
