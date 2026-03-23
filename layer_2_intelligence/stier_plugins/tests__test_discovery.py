"""
Unit Tests for Plugin Discovery System
========================================

Tests:
- Directory scanning
- Entry point discovery
- Plugin validation
- Duplicate detection
- Manual registration
"""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from S_TIER_LLM_CORE.plugins.discovery import (
    PluginDiscovery,
    DiscoveredPlugin,
    discover_plugins
)
from S_TIER_LLM_CORE.plugins.base_plugin import BasePlugin, PluginCapability


# ═══════════════════════════════════════════════════════════════════════════════
# MOCK PLUGINS
# ═══════════════════════════════════════════════════════════════════════════════

class MockPlugin(BasePlugin):
    """Mock plugin for testing."""
    PLUGIN_NAME = "mock_plugin"
    PLUGIN_VERSION = "1.0.0"
    PLUGIN_DESCRIPTION = "Mock plugin"
    CAPABILITIES = {PluginCapability.PROVIDER}
    DEPENDENCIES = []


class MockPlugin2(BasePlugin):
    """Second mock plugin."""
    PLUGIN_NAME = "mock_plugin_2"
    PLUGIN_VERSION = "2.0.0"
    CAPABILITIES = {PluginCapability.TOOL}


class InvalidPlugin(BasePlugin):
    """Invalid plugin (missing required attributes)."""
    # Missing PLUGIN_NAME and PLUGIN_VERSION
    # Explicitly set to None to override BasePlugin defaults
    PLUGIN_NAME = None  # type: ignore
    PLUGIN_VERSION = None  # type: ignore


class DuplicatePlugin(BasePlugin):
    """Duplicate plugin (same name as MockPlugin)."""
    PLUGIN_NAME = "mock_plugin"  # Same name
    PLUGIN_VERSION = "1.0.1"


# ═══════════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════════

class TestDiscoveredPlugin(unittest.TestCase):
    """Test DiscoveredPlugin dataclass."""
    
    def test_discovered_plugin_properties(self):
        """Test DiscoveredPlugin properties."""
        discovered = DiscoveredPlugin(
            plugin_class=MockPlugin,
            module_name="test_module",
            source="manual"
        )
        
        self.assertEqual(discovered.name, "mock_plugin")
        self.assertEqual(discovered.version, "1.0.0")
        self.assertEqual(discovered.capabilities, {PluginCapability.PROVIDER})
        self.assertTrue(discovered.is_valid)
        self.assertEqual(discovered.validation_errors, [])
    
    def test_discovered_plugin_invalid(self):
        """Test invalid plugin properties."""
        discovered = DiscoveredPlugin(
            plugin_class=InvalidPlugin,
            module_name="test_module",
            source="manual",
            is_valid=False,
            validation_errors=["Missing PLUGIN_NAME"]
        )
        
        self.assertFalse(discovered.is_valid)
        self.assertIn("Missing PLUGIN_NAME", discovered.validation_errors)


class TestPluginDiscovery(unittest.TestCase):
    """Test PluginDiscovery class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.discovery = PluginDiscovery(auto_validate=True)
    
    def test_init(self):
        """Test initialization."""
        discovery = PluginDiscovery(
            plugin_directories=[Path("test")],
            entry_point_group="test.plugins",
            auto_validate=False
        )
        
        self.assertEqual(discovery.plugin_directories, [Path("test")])
        self.assertEqual(discovery.entry_point_group, "test.plugins")
        self.assertFalse(discovery.auto_validate)
        self.assertEqual(discovery.discovered, {})
        self.assertEqual(discovery.duplicates, {})
    
    def test_register_plugin(self):
        """Test manual plugin registration."""
        discovered = self.discovery.register_plugin(MockPlugin, validate=True)
        
        self.assertIsInstance(discovered, DiscoveredPlugin)
        self.assertEqual(discovered.plugin_class, MockPlugin)
        self.assertEqual(discovered.name, "mock_plugin")
        self.assertEqual(discovered.source, "manual")
        self.assertTrue(discovered.is_valid)
        
        # Check it's in discovered dict
        self.assertIn("mock_plugin", self.discovery.discovered)
    
    def test_validate_plugin_valid(self):
        """Test plugin validation (valid plugin)."""
        discovered = DiscoveredPlugin(
            plugin_class=MockPlugin,
            module_name="test"
        )
        
        self.discovery._validate_plugin(discovered)
        
        self.assertTrue(discovered.is_valid)
        self.assertEqual(discovered.validation_errors, [])
    
    def test_validate_plugin_invalid(self):
        """Test plugin validation (invalid plugin)."""
        discovered = DiscoveredPlugin(
            plugin_class=InvalidPlugin,
            module_name="test"
        )
        
        self.discovery._validate_plugin(discovered)
        
        self.assertFalse(discovered.is_valid)
        self.assertGreater(len(discovered.validation_errors), 0)
        self.assertTrue(
            any("PLUGIN_NAME" in err for err in discovered.validation_errors)
        )
    
    def test_detect_duplicates(self):
        """Test duplicate detection."""
        plugins = [
            DiscoveredPlugin(MockPlugin, "mod1", source="dir1"),
            DiscoveredPlugin(DuplicatePlugin, "mod2", source="dir2"),
            DiscoveredPlugin(MockPlugin2, "mod3", source="dir3"),
        ]
        
        duplicates = self.discovery.detect_duplicates(plugins)
        
        # Should detect mock_plugin as duplicate
        self.assertIn("mock_plugin", duplicates)
        self.assertEqual(len(duplicates["mock_plugin"]), 2)
        
        # mock_plugin_2 should not be duplicate
        self.assertNotIn("mock_plugin_2", duplicates)
    
    def test_filter_valid(self):
        """Test filtering valid plugins."""
        valid1 = DiscoveredPlugin(MockPlugin, "mod1", is_valid=True)
        valid2 = DiscoveredPlugin(MockPlugin2, "mod2", is_valid=True)
        invalid = DiscoveredPlugin(InvalidPlugin, "mod3", is_valid=False)
        
        plugins = [valid1, invalid, valid2]
        valid_plugins = self.discovery.filter_valid(plugins)
        
        self.assertEqual(len(valid_plugins), 2)
        self.assertIn(valid1, valid_plugins)
        self.assertIn(valid2, valid_plugins)
        self.assertNotIn(invalid, valid_plugins)
    
    def test_get_statistics_empty(self):
        """Test statistics with no plugins."""
        stats = self.discovery.get_statistics()
        
        self.assertEqual(stats['total_discovered'], 0)
        self.assertEqual(stats['valid'], 0)
        self.assertEqual(stats['invalid'], 0)
        self.assertEqual(stats['duplicates'], 0)
    
    def test_get_statistics_with_plugins(self):
        """Test statistics with plugins."""
        self.discovery.register_plugin(MockPlugin)
        self.discovery.register_plugin(MockPlugin2)
        
        # Add invalid plugin
        invalid = DiscoveredPlugin(
            InvalidPlugin,
            "mod",
            source="manual",
            is_valid=False
        )
        self.discovery.discovered["invalid"] = invalid
        
        stats = self.discovery.get_statistics()
        
        self.assertEqual(stats['total_discovered'], 3)
        self.assertEqual(stats['valid'], 2)
        self.assertEqual(stats['invalid'], 1)
        self.assertEqual(stats['by_source']['manual'], 3)
    
    def test_discover_from_directory_nonexistent(self):
        """Test directory discovery with nonexistent directory."""
        plugins = self.discovery.discover_from_directory(Path("nonexistent"))
        
        self.assertEqual(plugins, [])
    
    def test_discover_from_directory_empty(self):
        """Test directory discovery with empty directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            plugins = self.discovery.discover_from_directory(Path(tmpdir))
            self.assertEqual(plugins, [])
    
    def test_discover_from_directory_with_plugin(self):
        """Test directory discovery with plugin file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a plugin file
            plugin_file = Path(tmpdir) / "test_plugin.py"
            plugin_file.write_text("""
from S_TIER_LLM_CORE.plugins.base_plugin import BasePlugin

class TestPlugin(BasePlugin):
    PLUGIN_NAME = "test_plugin"
    PLUGIN_VERSION = "1.0.0"
""")
            
            plugins = self.discovery.discover_from_directory(Path(tmpdir))
            
            # Should discover the plugin
            self.assertGreater(len(plugins), 0)
            self.assertEqual(plugins[0].source, "directory")
            self.assertEqual(plugins[0].file_path, plugin_file)
    
    @patch('S_TIER_LLM_CORE.plugins.discovery.entry_points')
    def test_discover_from_entry_points(self, mock_entry_points):
        """Test entry point discovery."""
        # Mock entry point
        mock_ep = Mock()
        mock_ep.name = "mock_plugin"
        mock_ep.load.return_value = MockPlugin
        
        # Mock entry_points() return - Python 3.10+ style
        mock_eps = Mock()
        mock_eps.select.return_value = [mock_ep]
        mock_entry_points.return_value = mock_eps
        
        plugins = self.discovery.discover_from_entry_points()
        
        self.assertEqual(len(plugins), 1)
        self.assertEqual(plugins[0].plugin_class, MockPlugin)
        self.assertEqual(plugins[0].source, "entry_point")
    
    @patch('S_TIER_LLM_CORE.plugins.discovery.entry_points')
    def test_discover_from_entry_points_legacy(self, mock_entry_points):
        """Test entry point discovery (legacy dict API)."""
        # Mock entry point
        mock_ep = Mock()
        mock_ep.name = "mock_plugin"
        mock_ep.load.return_value = MockPlugin
        
        # Mock entry_points() return - dict style (Python 3.9)
        mock_entry_points.return_value = {
            "s_tier.plugins": [mock_ep]
        }
        
        plugins = self.discovery.discover_from_entry_points()
        
        self.assertEqual(len(plugins), 1)
        self.assertEqual(plugins[0].plugin_class, MockPlugin)
    
    @patch('S_TIER_LLM_CORE.plugins.discovery.entry_points')
    def test_discover_from_entry_points_invalid(self, mock_entry_points):
        """Test entry point discovery with invalid plugin."""
        # Mock entry point that returns non-plugin class
        mock_ep = Mock()
        mock_ep.name = "not_a_plugin"
        mock_ep.load.return_value = str  # Not a BasePlugin
        
        mock_eps = Mock()
        mock_eps.select.return_value = [mock_ep]
        mock_entry_points.return_value = mock_eps
        
        plugins = self.discovery.discover_from_entry_points()
        
        # Should not include invalid entry point
        self.assertEqual(len(plugins), 0)
    
    def test_discover_all_empty(self):
        """Test discover_all with no sources."""
        plugins = self.discovery.discover_all()
        
        self.assertEqual(plugins, [])
    
    @patch.object(PluginDiscovery, 'discover_from_entry_points')
    @patch.object(PluginDiscovery, 'discover_from_directory')
    def test_discover_all_multiple_sources(self, mock_dir, mock_ep):
        """Test discover_all combines sources."""
        mock_dir.return_value = [
            DiscoveredPlugin(MockPlugin, "mod1", source="directory")
        ]
        mock_ep.return_value = [
            DiscoveredPlugin(MockPlugin2, "mod2", source="entry_point")
        ]
        
        discovery = PluginDiscovery(plugin_directories=[Path("test")])
        plugins = discovery.discover_all()
        
        self.assertEqual(len(plugins), 2)
        sources = [p.source for p in plugins]
        self.assertIn("directory", sources)
        self.assertIn("entry_point", sources)


class TestConvenienceFunctions(unittest.TestCase):
    """Test convenience functions."""
    
    @patch.object(PluginDiscovery, 'discover_all')
    def test_discover_plugins(self, mock_discover):
        """Test discover_plugins convenience function."""
        mock_discover.return_value = [
            DiscoveredPlugin(MockPlugin, "mod1")
        ]
        
        plugins = discover_plugins(directories=[Path("test")])
        
        self.assertEqual(len(plugins), 1)
        mock_discover.assert_called_once()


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
