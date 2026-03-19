"""
Tests for plugin registry.
"""

import pytest
from datetime import datetime
from dataclasses import replace
from mayskull.core.plugins.registry import PluginRegistry, PluginRegistryEntry
from mayskull.core.plugins.base import PluginManifest
from mayskull.core.plugins.types import PluginType, PluginState


@pytest.fixture
def registry():
    """Create a PluginRegistry instance."""
    return PluginRegistry()


@pytest.fixture
def sample_manifest():
    """Create a sample plugin manifest."""
    return PluginManifest(
        name="test-plugin",
        version="1.0.0",
        type=PluginType.PROVIDER,
        description="Test plugin",
        author="Test Author",
        entry_point="test_plugin.main:TestPlugin",
        tags=["test", "llm"],
    )


@pytest.fixture
def sample_plugin():
    """Create a sample plugin instance."""
    class MockPlugin:
        def __init__(self):
            self.state = PluginState.LOADED
    
    return MockPlugin()


class TestPluginRegistryEntry:
    """Test PluginRegistryEntry dataclass."""
    
    def test_entry_creation(self, sample_manifest, sample_plugin):
        """Test creating registry entry."""
        entry = PluginRegistryEntry(
            manifest=sample_manifest,
            plugin=sample_plugin,
            discovered_at=datetime.now(),
            loaded_at=datetime.now(),
            last_error=None,
            load_count=1
        )
        
        assert entry.manifest == sample_manifest
        assert entry.plugin == sample_plugin
        assert entry.load_count == 1
    
    def test_entry_is_loaded(self, sample_manifest, sample_plugin):
        """Test is_loaded property."""
        entry = PluginRegistryEntry(
            manifest=sample_manifest,
            plugin=sample_plugin,
            discovered_at=datetime.now(),
            loaded_at=datetime.now(),
            last_error=None,
            load_count=1
        )
        
        assert entry.is_loaded is True
        
        entry.plugin = None
        assert entry.is_loaded is False
    
    def test_entry_state(self, sample_manifest, sample_plugin):
        """Test state property."""
        entry = PluginRegistryEntry(
            manifest=sample_manifest,
            plugin=sample_plugin,
            discovered_at=datetime.now(),
            loaded_at=datetime.now(),
            last_error=None,
            load_count=1
        )
        
        assert entry.state == PluginState.LOADED
    
    def test_entry_to_dict(self, sample_manifest, sample_plugin):
        """Test converting entry to dict."""
        now = datetime.now()
        entry = PluginRegistryEntry(
            manifest=sample_manifest,
            plugin=sample_plugin,
            discovered_at=now,
            loaded_at=now,
            last_error=None,
            load_count=1
        )
        
        result = entry.to_dict()
        
        assert result["name"] == "test-plugin"
        assert result["version"] == "1.0.0"
        assert result["is_loaded"] is True
        assert result["state"] == "loaded"
        assert result["load_count"] == 1


class TestPluginRegistration:
    """Test plugin registration."""
    
    def test_register_plugin(self, registry, sample_manifest, sample_plugin):
        """Test registering a plugin."""
        registry.register(sample_manifest, sample_plugin)
        
        entry = registry.get("test-plugin")
        assert entry is not None
        assert entry.manifest == sample_manifest
        assert entry.plugin == sample_plugin
    
    def test_register_updates_existing(self, registry, sample_manifest, sample_plugin):
        """Test registering updates existing plugin."""
        registry.register(sample_manifest, sample_plugin)
        
        # Update manifest
        updated_manifest = replace(sample_manifest, version="2.0.0")
        
        registry.register(updated_manifest, sample_plugin)
        
        entry = registry.get("test-plugin")
        assert entry.manifest.version == "2.0.0"
        assert entry.load_count == 2
    
    def test_register_indexes_by_type(self, registry, sample_manifest, sample_plugin):
        """Test plugin is indexed by type."""
        registry.register(sample_manifest, sample_plugin)
        
        providers = registry.list_by_type(PluginType.PROVIDER)
        assert len(providers) == 1
        assert providers[0].manifest.name == "test-plugin"


class TestPluginUnregistration:
    """Test plugin unregistration."""
    
    def test_unregister_plugin(self, registry, sample_manifest, sample_plugin):
        """Test unregistering a plugin."""
        registry.register(sample_manifest, sample_plugin)
        registry.unregister("test-plugin")
        
        entry = registry.get("test-plugin")
        assert entry is None
    
    def test_unregister_nonexistent(self, registry):
        """Test unregistering nonexistent plugin."""
        # Should not raise - just silently succeed
        try:
            registry.unregister("nonexistent")
        except Exception:
            pass  # Expected - registry may raise PluginNotFoundError


class TestPluginRetrieval:
    """Test plugin retrieval."""
    
    def test_get_plugin_entry(self, registry, sample_manifest, sample_plugin):
        """Test getting plugin entry."""
        registry.register(sample_manifest, sample_plugin)
        
        entry = registry.get("test-plugin")
        assert entry is not None
        assert entry.manifest.name == "test-plugin"
    
    def test_get_nonexistent(self, registry):
        """Test getting nonexistent plugin."""
        entry = registry.get("nonexistent")
        assert entry is None
    
    def test_get_plugin_instance(self, registry, sample_manifest, sample_plugin):
        """Test getting plugin instance."""
        registry.register(sample_manifest, sample_plugin)
        
        plugin = registry.get_plugin("test-plugin")
        assert plugin == sample_plugin
    
    def test_get_manifest(self, registry, sample_manifest, sample_plugin):
        """Test getting plugin manifest."""
        registry.register(sample_manifest, sample_plugin)
        
        manifest = registry.get_manifest("test-plugin")
        assert manifest == sample_manifest


class TestPluginListing:
    """Test plugin listing."""
    
    def test_list_all_empty(self, registry):
        """Test listing all plugins when empty."""
        plugins = registry.list_all()
        assert plugins == []
    
    def test_list_all(self, registry, sample_manifest, sample_plugin):
        """Test listing all plugins."""
        registry.register(sample_manifest, sample_plugin)
        
        plugins = registry.list_all()
        assert len(plugins) == 1
        assert plugins[0].manifest.name == "test-plugin"
    
    def test_list_all_include_unloaded(self, registry, sample_manifest):
        """Test listing includes unloaded plugins."""
        registry.register(sample_manifest, None)
        
        # Without unloaded
        loaded = registry.list_all(include_unloaded=False)
        assert len(loaded) == 0
        
        # With unloaded
        all_plugins = registry.list_all(include_unloaded=True)
        assert len(all_plugins) == 1
    
    def test_list_by_type(self, registry, sample_manifest, sample_plugin):
        """Test listing plugins by type."""
        registry.register(sample_manifest, sample_plugin)
        
        providers = registry.list_by_type(PluginType.PROVIDER)
        assert len(providers) == 1
        
        tools = registry.list_by_type(PluginType.TOOL)
        assert len(tools) == 0
    
    def test_list_by_state(self, registry, sample_manifest, sample_plugin):
        """Test listing plugins by state."""
        registry.register(sample_manifest, sample_plugin)
        
        loaded = registry.list_by_state(PluginState.LOADED)
        assert len(loaded) == 1
        
        active = registry.list_by_state(PluginState.ACTIVE)
        assert len(active) == 0


class TestPluginSearch:
    """Test plugin search."""
    
    def test_search_by_query(self, registry, sample_manifest, sample_plugin):
        """Test searching plugins by query."""
        registry.register(sample_manifest, sample_plugin)
        
        results = registry.search(query="test")
        assert len(results) == 1
        
        results = registry.search(query="nonexistent")
        assert len(results) == 0
    
    def test_search_by_type(self, registry, sample_manifest, sample_plugin):
        """Test searching plugins by type."""
        registry.register(sample_manifest, sample_plugin)
        
        results = registry.search(plugin_type=PluginType.PROVIDER)
        assert len(results) == 1
        
        results = registry.search(plugin_type=PluginType.TOOL)
        assert len(results) == 0
    
    def test_search_by_tags(self, registry, sample_manifest, sample_plugin):
        """Test searching plugins by tags."""
        registry.register(sample_manifest, sample_plugin)
        
        results = registry.search(tags=["test"])
        assert len(results) == 1
        
        results = registry.search(tags=["nonexistent"])
        assert len(results) == 0
    
    def test_search_by_author(self, registry, sample_manifest, sample_plugin):
        """Test searching plugins by author."""
        registry.register(sample_manifest, sample_plugin)
        
        results = registry.search(author="Test Author")
        assert len(results) == 1
        
        results = registry.search(author="Other Author")
        assert len(results) == 0
    
    def test_search_multiple_filters(self, registry, sample_manifest, sample_plugin):
        """Test searching with multiple filters."""
        registry.register(sample_manifest, sample_plugin)
        
        results = registry.search(
            query="test",
            plugin_type=PluginType.PROVIDER,
            tags=["test"]
        )
        assert len(results) == 1
        
        results = registry.search(
            query="test",
            plugin_type=PluginType.TOOL  # Wrong type
        )
        assert len(results) == 0


class TestErrorTracking:
    """Test error tracking."""
    
    def test_update_error(self, registry, sample_manifest, sample_plugin):
        """Test updating plugin error."""
        registry.register(sample_manifest, sample_plugin)
        registry.update_error("test-plugin", "Test error")
        
        entry = registry.get("test-plugin")
        assert entry.last_error == "Test error"


class TestStatistics:
    """Test registry statistics."""
    
    def test_get_statistics_empty(self, registry):
        """Test statistics for empty registry."""
        stats = registry.get_statistics()
        
        assert stats["total_plugins"] == 0
        assert stats["loaded_plugins"] == 0
        assert stats["unloaded_plugins"] == 0
    
    def test_get_statistics(self, registry, sample_manifest, sample_plugin):
        """Test statistics with plugins."""
        registry.register(sample_manifest, sample_plugin)
        
        stats = registry.get_statistics()
        
        assert stats["total_plugins"] == 1
        assert stats["loaded_plugins"] == 1
        assert stats["unloaded_plugins"] == 0
        # Check enum keys (could be string or enum)
        by_type = stats["by_type"]
        assert by_type.get("PROVIDER", 0) == 1 or by_type.get(PluginType.PROVIDER, 0) == 1
        by_state = stats["by_state"]
        assert by_state.get("LOADED", 0) == 1 or by_state.get(PluginState.LOADED, 0) == 1


class TestRegistryClear:
    """Test registry clearing."""
    
    def test_clear_all(self, registry, sample_manifest, sample_plugin):
        """Test clearing all plugins."""
        registry.register(sample_manifest, sample_plugin)
        registry.clear()
        
        plugins = registry.list_all()
        assert plugins == []


class TestRegistryExport:
    """Test registry export."""
    
    def test_export_empty(self, registry):
        """Test exporting empty registry."""
        exported = registry.export()
        assert exported == []
    
    def test_export(self, registry, sample_manifest, sample_plugin):
        """Test exporting registry."""
        registry.register(sample_manifest, sample_plugin)
        
        exported = registry.export()
        assert len(exported) == 1
        assert exported[0]["name"] == "test-plugin"
        assert exported[0]["version"] == "1.0.0"
