"""
Tests for plugin loader and discovery.
"""

import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
import tempfile
import yaml

from mayskull.core.plugins.loader import PluginLoader, PluginDiscoveryService
from mayskull.core.plugins.types import PluginLoadError
from mayskull.core.plugins.base import PluginManifest, PluginType, Plugin


@pytest.fixture
def loader():
    """Create a PluginLoader instance."""
    return PluginLoader()


@pytest.fixture
def discovery_service():
    """Create a PluginDiscoveryService instance."""
    return PluginDiscoveryService()


@pytest.fixture
def temp_plugin_dir():
    """Create a temporary plugin directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        plugin_dir = Path(tmpdir) / "test_plugin"
        plugin_dir.mkdir()
        yield plugin_dir


@pytest.fixture
def valid_manifest():
    """Create a valid plugin manifest."""
    return {
        "name": "test-plugin",
        "version": "1.0.0",
        "type": "provider",
        "entry_point": "test_plugin:TestPlugin",
        "description": "Test plugin",
        "author": "Test Author",
    }


class TestPluginDiscovery:
    """Test plugin discovery."""
    
    def test_discover_plugins_empty_dir(self, loader, temp_plugin_dir):
        """Test discovering plugins in empty directory."""
        manifests = loader.discover_plugins(temp_plugin_dir.parent)
        assert manifests == []
    
    def test_discover_plugins_with_yaml(self, loader, temp_plugin_dir, valid_manifest):
        """Test discovering plugins with plugin.yaml."""
        manifest_path = temp_plugin_dir / "plugin.yaml"
        with open(manifest_path, 'w') as f:
            yaml.dump(valid_manifest, f)
        
        manifests = loader.discover_plugins(temp_plugin_dir.parent)
        assert len(manifests) == 1
        assert manifests[0].name == "test-plugin"
    
    def test_discover_plugins_with_yml(self, loader, temp_plugin_dir, valid_manifest):
        """Test discovering plugins with plugin.yml."""
        manifest_path = temp_plugin_dir / "plugin.yml"
        with open(manifest_path, 'w') as f:
            yaml.dump(valid_manifest, f)
        
        manifests = loader.discover_plugins(temp_plugin_dir.parent)
        assert len(manifests) == 1
    
    def test_discover_plugins_nonexistent_dir(self, loader):
        """Test discovering plugins in nonexistent directory."""
        nonexistent = Path("/nonexistent/directory")
        manifests = loader.discover_plugins(nonexistent)
        assert manifests == []


class TestManifestLoading:
    """Test manifest loading."""
    
    def test_load_manifest_valid(self, loader, temp_plugin_dir, valid_manifest):
        """Test loading valid manifest."""
        manifest_path = temp_plugin_dir / "plugin.yaml"
        with open(manifest_path, 'w') as f:
            yaml.dump(valid_manifest, f)
        
        loaded = loader.load_manifest(manifest_path)
        assert loaded.name == "test-plugin"
        assert loaded.version == "1.0.0"
    
    def test_load_manifest_invalid_yaml(self, loader, temp_plugin_dir):
        """Test loading invalid YAML."""
        manifest_path = temp_plugin_dir / "plugin.yaml"
        with open(manifest_path, 'w') as f:
            f.write("invalid: yaml: content:")
        
        with pytest.raises(PluginLoadError, match="Invalid YAML"):
            loader.load_manifest(manifest_path)
    
    def test_load_manifest_nonexistent(self, loader):
        """Test loading nonexistent manifest."""
        nonexistent = Path("/nonexistent/plugin.yaml")
        with pytest.raises(PluginLoadError, match="Failed to load manifest"):
            loader.load_manifest(nonexistent)


class TestPluginClassLoading:
    """Test plugin class loading."""
    
    @patch('importlib.import_module')
    def test_load_plugin_class_success(self, mock_import, loader, temp_plugin_dir):
        """Test successfully loading plugin class."""
        # Create a real subclass of Plugin for testing
        class TestPlugin(Plugin):
            def validate_config(self):
                pass
        
        # Create mock module with the test plugin
        mock_module = Mock()
        mock_module.TestPlugin = TestPlugin
        mock_import.return_value = mock_module
        
        # Create manifest
        manifest = PluginManifest(
            name="test-plugin",
            version="1.0.0",
            type=PluginType.PROVIDER,
            entry_point="test_plugin:TestPlugin",
            description="Test",
            author="Test"
        )
        
        result = loader.load_plugin_class(manifest, temp_plugin_dir)
        assert result == TestPlugin
    
    @patch('importlib.import_module')
    def test_load_plugin_class_module_not_found(self, mock_import, loader, temp_plugin_dir):
        """Test loading plugin with missing module."""
        mock_import.side_effect = ModuleNotFoundError("Module not found")
        
        manifest = PluginManifest(
            name="test-plugin",
            version="1.0.0",
            type=PluginType.PROVIDER,
            entry_point="nonexistent:Class",
            description="Test",
            author="Test"
        )
        
        with pytest.raises(PluginLoadError, match="Failed to load plugin class"):
            loader.load_plugin_class(manifest, temp_plugin_dir)
    
    def test_load_plugin_class_invalid_entry_point(self, loader, temp_plugin_dir):
        """Test loading plugin with invalid entry point."""
        manifest = PluginManifest(
            name="test-plugin",
            version="1.0.0",
            type=PluginType.PROVIDER,
            entry_point="invalid_entry_point",
            description="Test",
            author="Test"
        )
        
        with pytest.raises(PluginLoadError, match="Invalid entry point format"):
            loader.load_plugin_class(manifest, temp_plugin_dir)
    
    @patch('importlib.import_module')
    def test_load_plugin_class_missing_class(self, mock_import, loader, temp_plugin_dir):
        """Test loading plugin with missing class."""
        mock_module = Mock(spec=[])
        mock_import.return_value = mock_module
        
        manifest = PluginManifest(
            name="test-plugin",
            version="1.0.0",
            type=PluginType.PROVIDER,
            entry_point="test_plugin:MissingClass",
            description="Test",
            author="Test"
        )
        
        with pytest.raises(PluginLoadError, match="does not have|Failed to load"):
            loader.load_plugin_class(manifest, temp_plugin_dir)


class TestPluginInstantiation:
    """Test plugin instantiation."""
    
    def test_instantiate_plugin_success(self, loader):
        """Test successfully instantiating plugin."""
        # Create a mock plugin class
        mock_instance = Mock(spec=Plugin)
        mock_instance.validate_config = Mock()
        mock_class = Mock(return_value=mock_instance)
        
        manifest = PluginManifest(
            name="test-plugin",
            version="1.0.0",
            type=PluginType.PROVIDER,
            entry_point="test_plugin:TestPlugin",
            description="Test",
            author="Test"
        )
        config = {"test": "config"}
        result = loader.instantiate_plugin(mock_class, manifest, config)
        
        assert result == mock_instance
        mock_class.assert_called_once_with(manifest, config)
        mock_instance.validate_config.assert_called_once()
    
    def test_instantiate_plugin_init_error(self, loader):
        """Test plugin instantiation with init error."""
        mock_class = Mock(side_effect=Exception("Init failed"))
        
        manifest = PluginManifest(
            name="test-plugin",
            version="1.0.0",
            type=PluginType.PROVIDER,
            entry_point="test_plugin:TestPlugin",
            description="Test",
            author="Test"
        )
        
        with pytest.raises(PluginLoadError, match="Failed to instantiate"):
            loader.instantiate_plugin(mock_class, manifest, {})
    
    def test_instantiate_plugin_validation_error(self, loader):
        """Test plugin instantiation with validation error."""
        mock_instance = Mock(spec=Plugin)
        mock_instance.validate_config.side_effect = ValueError("Invalid config")
        mock_class = Mock(return_value=mock_instance)
        
        manifest = PluginManifest(
            name="test-plugin",
            version="1.0.0",
            type=PluginType.PROVIDER,
            entry_point="test_plugin:TestPlugin",
            description="Test",
            author="Test"
        )
        
        with pytest.raises(PluginLoadError, match="Failed to instantiate"):
            loader.instantiate_plugin(mock_class, manifest, {})


class TestDependencyChecking:
    """Test dependency checking."""
    
    @patch('importlib.import_module')
    def test_check_dependencies_all_available(self, mock_import, loader):
        """Test checking dependencies when all are available."""
        manifest = PluginManifest(
            name="test-plugin",
            version="1.0.0",
            type=PluginType.PROVIDER,
            entry_point="test_plugin:TestPlugin",
            description="Test",
            author="Test",
            dependencies=["requests>=2.0.0", "numpy>=1.20.0"]
        )
        missing = loader.check_dependencies(manifest)
        assert missing == []
    
    @patch('importlib.import_module')
    def test_check_dependencies_some_missing(self, mock_import, loader):
        """Test checking dependencies with some missing."""
        def import_side_effect(module_name):
            if module_name == "missing_package":
                raise ModuleNotFoundError()
            return Mock()
        
        mock_import.side_effect = import_side_effect
        
        manifest = PluginManifest(
            name="test-plugin",
            version="1.0.0",
            type=PluginType.PROVIDER,
            entry_point="test_plugin:TestPlugin",
            description="Test",
            author="Test",
            dependencies=["requests>=2.0.0", "missing_package>=1.0.0"]
        )
        missing = loader.check_dependencies(manifest)
        assert "missing_package>=1.0.0" in missing
    
    def test_check_dependencies_empty(self, loader):
        """Test checking empty dependency list."""
        manifest = PluginManifest(
            name="test-plugin",
            version="1.0.0",
            type=PluginType.PROVIDER,
            entry_point="test_plugin:TestPlugin",
            description="Test",
            author="Test",
            dependencies=[]
        )
        missing = loader.check_dependencies(manifest)
        assert missing == []


class TestModuleUnloading:
    """Test module unloading."""
    
    def test_unload_plugin_module(self, loader):
        """Test unloading plugin module."""
        import sys
        
        # Create and cache a fake module
        fake_module = Mock()
        fake_module.__name__ = 'fake_plugin'
        sys.modules['fake_plugin'] = fake_module
        
        # Add to loader's cache
        loader._loaded_modules['fake_plugin'] = fake_module
        
        loader.unload_plugin_module('fake_plugin')
        
        assert 'fake_plugin' not in sys.modules
        assert 'fake_plugin' not in loader._loaded_modules
    
    def test_unload_nonexistent_module(self, loader):
        """Test unloading nonexistent module."""
        # Should not raise
        loader.unload_plugin_module('nonexistent_module')


class TestPluginDiscoveryService:
    """Test PluginDiscoveryService."""
    
    def test_add_discovery_path(self, discovery_service, temp_plugin_dir):
        """Test adding discovery path."""
        discovery_service.add_discovery_path(temp_plugin_dir)
        assert temp_plugin_dir in discovery_service.discovery_paths
    
    def test_discover_all_empty(self, discovery_service):
        """Test discovering all with no paths."""
        plugins = discovery_service.discover_all()
        assert plugins == []
    
    def test_discover_all_with_paths(self, discovery_service, temp_plugin_dir, valid_manifest):
        """Test discovering all with paths."""
        manifest_path = temp_plugin_dir / "plugin.yaml"
        with open(manifest_path, 'w') as f:
            yaml.dump(valid_manifest, f)
        
        discovery_service.add_discovery_path(temp_plugin_dir.parent)
        plugins = discovery_service.discover_all()
        
        assert len(plugins) == 1
        assert plugins[0].name == "test-plugin"
    
    def test_discover_all_deduplication(self, discovery_service, temp_plugin_dir, valid_manifest):
        """Test plugin deduplication."""
        manifest_path = temp_plugin_dir / "plugin.yaml"
        with open(manifest_path, 'w') as f:
            yaml.dump(valid_manifest, f)
        
        # Add same path twice
        discovery_service.add_discovery_path(temp_plugin_dir.parent)
        discovery_service.add_discovery_path(temp_plugin_dir.parent)
        
        plugins = discovery_service.discover_all()
        
        # Should deduplicate by name
        assert len(plugins) == 1
    
    def test_find_plugin_directory(self, discovery_service, temp_plugin_dir, valid_manifest):
        """Test finding plugin directory by name."""
        manifest_path = temp_plugin_dir / "plugin.yaml"
        with open(manifest_path, 'w') as f:
            yaml.dump(valid_manifest, f)
        
        discovery_service.add_discovery_path(temp_plugin_dir.parent)
        
        # Create a properly named directory: the manifest name is "test-plugin"
        # The fixture creates "test_plugin", so we need to check with the actual directory name
        found = discovery_service.find_plugin_directory("test_plugin")
        assert found == temp_plugin_dir
    
    def test_find_plugin_directory_not_found(self, discovery_service, temp_plugin_dir):
        """Test finding nonexistent plugin."""
        discovery_service.add_discovery_path(temp_plugin_dir.parent)
        
        found = discovery_service.find_plugin_directory("nonexistent")
        assert found is None
