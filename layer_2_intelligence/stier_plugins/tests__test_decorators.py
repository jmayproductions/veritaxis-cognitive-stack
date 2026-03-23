"""
Unit Tests for Plugin Registration Decorators
==============================================

Tests:
- @register_plugin decorator
- @plugin_capability decorator
- @plugin_dependency decorator
- @plugin_metadata decorator
- Global registry management
- Auto-registration with PluginManager
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, MagicMock

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from S_TIER_LLM_CORE.plugins.decorators import (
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
from S_TIER_LLM_CORE.plugins.base_plugin import BasePlugin, PluginCapability
from S_TIER_LLM_CORE.plugins.manager import PluginTier, PluginCategory, PluginMetadata


# ═══════════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════════

class TestRegisterPluginDecorator(unittest.TestCase):
    """Test @register_plugin decorator."""
    
    def setUp(self):
        """Clear registry before each test."""
        clear_registry()
    
    def tearDown(self):
        """Clear registry after each test."""
        clear_registry()
    
    def test_register_plugin_basic(self):
        """Test basic plugin registration."""
        @register_plugin(
            name="test_plugin",
            version="1.0.0",
            description="Test plugin"
        )
        class TestPlugin(BasePlugin):
            pass
        
        # Check class attributes
        self.assertEqual(TestPlugin.PLUGIN_NAME, "test_plugin")
        self.assertEqual(TestPlugin.PLUGIN_VERSION, "1.0.0")
        self.assertEqual(TestPlugin.PLUGIN_DESCRIPTION, "Test plugin")
        
        # Check in global registry
        plugins = get_registered_plugins()
        self.assertIn("test_plugin", plugins)
        self.assertEqual(plugins["test_plugin"], TestPlugin)
    
    def test_register_plugin_defaults(self):
        """Test plugin registration with defaults."""
        @register_plugin()
        class MyPlugin(BasePlugin):
            pass
        
        # Should use class name as plugin name
        self.assertEqual(MyPlugin.PLUGIN_NAME, "MyPlugin")
        self.assertEqual(MyPlugin.PLUGIN_VERSION, "0.0.1")
        self.assertEqual(MyPlugin.PLUGIN_DESCRIPTION, "")
    
    def test_register_plugin_full_metadata(self):
        """Test plugin registration with full metadata."""
        @register_plugin(
            name="full_plugin",
            version="2.0.0",
            description="Full metadata plugin",
            tier="pro",
            category="vision",
            author="Test Author",
            license="Apache-2.0",
            price=9.99,
            dependencies=["dep1", "dep2"],
            tags=["tag1", "tag2"],
            documentation_url="https://docs.example.com",
            homepage="https://example.com"
        )
        class FullPlugin(BasePlugin):
            pass
        
        # Check metadata
        metadata = get_plugin_metadata("full_plugin")
        self.assertIsNotNone(metadata)
        self.assertEqual(metadata.name, "full_plugin")
        self.assertEqual(metadata.version, "2.0.0")
        self.assertEqual(metadata.tier, PluginTier.PRO)
        self.assertEqual(metadata.category, PluginCategory.VISION)
        self.assertEqual(metadata.author, "Test Author")
        self.assertEqual(metadata.license, "Apache-2.0")
        self.assertEqual(metadata.price, 9.99)
        self.assertEqual(metadata.dependencies, ["dep1", "dep2"])
        self.assertEqual(metadata.tags, ["tag1", "tag2"])
        self.assertEqual(metadata.documentation_url, "https://docs.example.com")
        self.assertEqual(metadata.homepage, "https://example.com")
    
    def test_register_plugin_no_auto_register(self):
        """Test plugin registration without auto-register."""
        @register_plugin(
            name="no_auto",
            auto_register=False
        )
        class NoAutoPlugin(BasePlugin):
            pass
        
        # Should have class attributes
        self.assertEqual(NoAutoPlugin.PLUGIN_NAME, "no_auto")
        
        # Should NOT be in global registry
        plugins = get_registered_plugins()
        self.assertNotIn("no_auto", plugins)
    
    def test_register_plugin_tier_enum(self):
        """Test plugin registration with PluginTier enum."""
        @register_plugin(
            name="tier_enum",
            tier=PluginTier.UNLIMITED
        )
        class TierEnumPlugin(BasePlugin):
            pass
        
        metadata = get_plugin_metadata("tier_enum")
        self.assertEqual(metadata.tier, PluginTier.UNLIMITED)
    
    def test_register_plugin_category_enum(self):
        """Test plugin registration with PluginCategory enum."""
        @register_plugin(
            name="cat_enum",
            category=PluginCategory.AGENTS
        )
        class CategoryEnumPlugin(BasePlugin):
            pass
        
        metadata = get_plugin_metadata("cat_enum")
        self.assertEqual(metadata.category, PluginCategory.AGENTS)


class TestPluginCapabilityDecorator(unittest.TestCase):
    """Test @plugin_capability decorator."""
    
    def test_plugin_capability_single(self):
        """Test declaring single capability."""
        @plugin_capability(PluginCapability.TOOL)
        class ToolPlugin(BasePlugin):
            pass
        
        self.assertEqual(ToolPlugin.CAPABILITIES, {PluginCapability.TOOL})
    
    def test_plugin_capability_multiple(self):
        """Test declaring multiple capabilities."""
        @plugin_capability(PluginCapability.TOOL, PluginCapability.MEMORY)
        class MultiCapPlugin(BasePlugin):
            pass
        
        self.assertEqual(
            MultiCapPlugin.CAPABILITIES,
            {PluginCapability.TOOL, PluginCapability.MEMORY}
        )
    
    def test_plugin_capability_stacking(self):
        """Test stacking capability decorators."""
        @plugin_capability(PluginCapability.TOOL)
        @plugin_capability(PluginCapability.MEMORY)
        @plugin_capability(PluginCapability.PROVIDER)
        class StackedPlugin(BasePlugin):
            pass
        
        self.assertEqual(
            StackedPlugin.CAPABILITIES,
            {PluginCapability.TOOL, PluginCapability.MEMORY, PluginCapability.PROVIDER}
        )
    
    def test_plugin_capability_with_existing(self):
        """Test adding capabilities to existing set."""
        class ExistingPlugin(BasePlugin):
            CAPABILITIES = {PluginCapability.EMBEDDER}
        
        @plugin_capability(PluginCapability.TOOL)
        class ExtendedPlugin(ExistingPlugin):
            pass
        
        self.assertEqual(
            ExtendedPlugin.CAPABILITIES,
            {PluginCapability.EMBEDDER, PluginCapability.TOOL}
        )


class TestPluginDependencyDecorator(unittest.TestCase):
    """Test @plugin_dependency decorator."""
    
    def test_plugin_dependency_single(self):
        """Test declaring single dependency."""
        @plugin_dependency("dep1")
        class DepPlugin(BasePlugin):
            pass
        
        self.assertEqual(DepPlugin.DEPENDENCIES, ["dep1"])
    
    def test_plugin_dependency_multiple(self):
        """Test declaring multiple dependencies."""
        @plugin_dependency("dep1", "dep2", "dep3")
        class MultiDepPlugin(BasePlugin):
            pass
        
        self.assertEqual(set(MultiDepPlugin.DEPENDENCIES), {"dep1", "dep2", "dep3"})
    
    def test_plugin_dependency_stacking(self):
        """Test stacking dependency decorators."""
        @plugin_dependency("dep1")
        @plugin_dependency("dep2")
        class StackedDepPlugin(BasePlugin):
            pass
        
        self.assertEqual(set(StackedDepPlugin.DEPENDENCIES), {"dep1", "dep2"})
    
    def test_plugin_dependency_no_duplicates(self):
        """Test that duplicate dependencies are removed."""
        @plugin_dependency("dep1", "dep2", "dep1")
        class NoDupPlugin(BasePlugin):
            pass
        
        self.assertEqual(set(NoDupPlugin.DEPENDENCIES), {"dep1", "dep2"})


class TestPluginMetadataDecorator(unittest.TestCase):
    """Test @plugin_metadata decorator."""
    
    def setUp(self):
        """Clear registry before each test."""
        clear_registry()
    
    def tearDown(self):
        """Clear registry after each test."""
        clear_registry()
    
    def test_plugin_metadata_decorator(self):
        """Test attaching full metadata."""
        metadata = PluginMetadata(
            id="meta_plugin",
            name="Meta Plugin",
            version="3.0.0",
            description="Plugin with full metadata",
            category=PluginCategory.CORE,
            tier=PluginTier.ENTERPRISE,
            author="Meta Author",
            license="GPL-3.0",
            dependencies=["dep1"],
        )
        
        @plugin_metadata(metadata)
        class MetaPlugin(BasePlugin):
            pass
        
        # Check class attributes
        self.assertEqual(MetaPlugin.PLUGIN_NAME, "Meta Plugin")
        self.assertEqual(MetaPlugin.PLUGIN_VERSION, "3.0.0")
        self.assertEqual(MetaPlugin.DEPENDENCIES, ["dep1"])
        
        # Check stored metadata
        self.assertEqual(MetaPlugin._plugin_metadata, metadata)
        
        # Check in global registry
        retrieved = get_plugin_metadata("Meta Plugin")
        self.assertEqual(retrieved, metadata)


class TestGlobalRegistry(unittest.TestCase):
    """Test global plugin registry."""
    
    def setUp(self):
        """Clear registry before each test."""
        clear_registry()
    
    def tearDown(self):
        """Clear registry after each test."""
        clear_registry()
    
    def test_get_registered_plugins_empty(self):
        """Test getting plugins from empty registry."""
        plugins = get_registered_plugins()
        self.assertEqual(plugins, {})
    
    def test_get_registered_plugins(self):
        """Test getting registered plugins."""
        @register_plugin(name="plugin1")
        class Plugin1(BasePlugin):
            pass
        
        @register_plugin(name="plugin2")
        class Plugin2(BasePlugin):
            pass
        
        plugins = get_registered_plugins()
        self.assertEqual(len(plugins), 2)
        self.assertIn("plugin1", plugins)
        self.assertIn("plugin2", plugins)
    
    def test_get_plugin_metadata_not_found(self):
        """Test getting metadata for nonexistent plugin."""
        metadata = get_plugin_metadata("nonexistent")
        self.assertIsNone(metadata)
    
    def test_clear_registry(self):
        """Test clearing registry."""
        @register_plugin(name="temp_plugin")
        class TempPlugin(BasePlugin):
            pass
        
        self.assertEqual(len(get_registered_plugins()), 1)
        
        clear_registry()
        
        self.assertEqual(len(get_registered_plugins()), 0)


class TestAutoRegistration(unittest.TestCase):
    """Test auto-registration with PluginManager."""
    
    def setUp(self):
        """Clear registry before each test."""
        clear_registry()
    
    def tearDown(self):
        """Clear registry after each test."""
        clear_registry()
    
    def test_auto_register_plugins(self):
        """Test auto-registering plugins with manager."""
        @register_plugin(name="auto1", version="1.0.0")
        class Auto1(BasePlugin):
            pass
        
        @register_plugin(name="auto2", version="2.0.0")
        class Auto2(BasePlugin):
            pass
        
        # Create mock manager
        manager = Mock()
        manager.register = Mock(side_effect=lambda cls, metadata=None: Mock(is_ok=lambda: True))
        
        count = auto_register_plugins(manager)
        
        self.assertEqual(count, 2)
        self.assertEqual(manager.register.call_count, 2)
    
    def test_auto_register_plugins_with_failures(self):
        """Test auto-registration with some failures."""
        @register_plugin(name="success")
        class SuccessPlugin(BasePlugin):
            pass
        
        @register_plugin(name="fail")
        class FailPlugin(BasePlugin):
            pass
        
        # Mock manager that fails for "fail" plugin
        manager = Mock()
        def mock_register(cls, metadata=None):
            if cls.PLUGIN_NAME == "fail":
                result = Mock()
                result.is_ok.return_value = False
                result.error = "Test error"
                return result
            else:
                result = Mock()
                result.is_ok.return_value = True
                return result
        
        manager.register = Mock(side_effect=mock_register)
        
        count = auto_register_plugins(manager)
        
        # Should register successfully only for success plugin
        self.assertEqual(count, 1)
        self.assertEqual(manager.register.call_count, 2)


class TestPluginInfo(unittest.TestCase):
    """Test plugin_info helper."""
    
    def test_plugin_info_basic(self):
        """Test getting basic plugin info."""
        @register_plugin(
            name="info_plugin",
            version="1.0.0",
            description="Info test"
        )
        @plugin_capability(PluginCapability.TOOL)
        @plugin_dependency("dep1")
        class InfoPlugin(BasePlugin):
            pass
        
        info = plugin_info(InfoPlugin)
        
        self.assertEqual(info['name'], "info_plugin")
        self.assertEqual(info['version'], "1.0.0")
        self.assertEqual(info['description'], "Info test")
        self.assertEqual(set(info['dependencies']), {"dep1"})
        self.assertIn(PluginCapability.TOOL, info['capabilities'])
        self.assertIsNotNone(info['metadata'])
    
    def test_plugin_info_defaults(self):
        """Test plugin info with defaults."""
        class PlainPlugin(BasePlugin):
            # Override the base_plugin default
            PLUGIN_NAME = "PlainPlugin"
        
        info = plugin_info(PlainPlugin)
        
        self.assertEqual(info['name'], "PlainPlugin")
        self.assertEqual(info['version'], "0.0.0")
        self.assertEqual(info['description'], "")
        self.assertEqual(info['dependencies'], [])
        self.assertEqual(info['capabilities'], [])


# ═══════════════════════════════════════════════════════════════════════════════
# TEST RUNNER
# ═══════════════════════════════════════════════════════════════════════════════

def run_tests():
    """Run all tests and return results."""
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Pass rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    
    return result


if __name__ == "__main__":
    result = run_tests()
    sys.exit(0 if result.wasSuccessful() else 1)
