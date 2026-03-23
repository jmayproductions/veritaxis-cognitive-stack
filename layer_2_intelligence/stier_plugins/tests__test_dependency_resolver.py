"""
Unit Tests for Plugin Dependency Resolver
==========================================

Tests:
- Dependency graph construction
- Topological sort (Kahn's algorithm)
- Circular dependency detection
- Missing dependency detection
- Load order resolution
"""

import sys
import unittest
from pathlib import Path

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from S_TIER_LLM_CORE.plugins.dependency_resolver import (
    DependencyResolver,
    DependencyError,
    PluginNode,
    resolve_plugin_order,
)


# ═══════════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════════

class TestPluginNode(unittest.TestCase):
    """Test PluginNode dataclass."""
    
    def test_plugin_node_basic(self):
        """Test basic PluginNode creation."""
        node = PluginNode(name="test", dependencies=["dep1"])
        
        self.assertEqual(node.name, "test")
        self.assertEqual(node.dependencies, ["dep1"])
        self.assertEqual(node.optional_dependencies, [])
        self.assertEqual(node.dependents, set())
    
    def test_plugin_node_full(self):
        """Test PluginNode with all fields."""
        node = PluginNode(
            name="test",
            dependencies=["dep1", "dep2"],
            optional_dependencies=["opt1"],
            dependents={"dependent1", "dependent2"}
        )
        
        self.assertEqual(node.dependencies, ["dep1", "dep2"])
        self.assertEqual(node.optional_dependencies, ["opt1"])
        self.assertEqual(node.dependents, {"dependent1", "dependent2"})


class TestDependencyResolver(unittest.TestCase):
    """Test DependencyResolver class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.resolver = DependencyResolver()
    
    def test_init(self):
        """Test resolver initialization."""
        resolver = DependencyResolver()
        self.assertEqual(len(resolver), 0)
    
    def test_add_plugin(self):
        """Test adding plugins."""
        self.resolver.add_plugin("plugin_a", dependencies=["plugin_b"])
        
        self.assertTrue(self.resolver.has_plugin("plugin_a"))
        self.assertEqual(self.resolver.get_dependencies("plugin_a"), ["plugin_b"])
    
    def test_add_plugin_updates_dependents(self):
        """Test that adding plugins updates dependents."""
        self.resolver.add_plugin("plugin_b")
        self.resolver.add_plugin("plugin_a", dependencies=["plugin_b"])
        
        dependents = self.resolver.get_dependents("plugin_b")
        self.assertIn("plugin_a", dependents)
    
    def test_remove_plugin(self):
        """Test removing plugins."""
        self.resolver.add_plugin("plugin_a")
        
        result = self.resolver.remove_plugin("plugin_a")
        
        self.assertTrue(result)
        self.assertFalse(self.resolver.has_plugin("plugin_a"))
    
    def test_remove_plugin_not_found(self):
        """Test removing nonexistent plugin."""
        result = self.resolver.remove_plugin("nonexistent")
        self.assertFalse(result)
    
    def test_simple_resolve(self):
        """Test simple dependency resolution."""
        self.resolver.add_plugin("plugin_a", dependencies=["plugin_b"])
        self.resolver.add_plugin("plugin_b", dependencies=[])
        
        order = self.resolver.resolve()
        
        # plugin_b should come before plugin_a
        self.assertEqual(order, ["plugin_b", "plugin_a"])
    
    def test_complex_resolve(self):
        """Test complex dependency resolution."""
        # Create dependency chain: c -> b -> a
        self.resolver.add_plugin("plugin_a", dependencies=[])
        self.resolver.add_plugin("plugin_b", dependencies=["plugin_a"])
        self.resolver.add_plugin("plugin_c", dependencies=["plugin_b"])
        
        order = self.resolver.resolve()
        
        # Should be in dependency order
        self.assertEqual(order, ["plugin_a", "plugin_b", "plugin_c"])
    
    def test_diamond_dependency(self):
        """Test diamond dependency pattern."""
        #     A
        #    / \\
        #   B   C
        #    \ /
        #     D
        self.resolver.add_plugin("A", dependencies=[])
        self.resolver.add_plugin("B", dependencies=["A"])
        self.resolver.add_plugin("C", dependencies=["A"])
        self.resolver.add_plugin("D", dependencies=["B", "C"])
        
        order = self.resolver.resolve()
        
        # A must come first, D must come last
        self.assertEqual(order[0], "A")
        self.assertEqual(order[-1], "D")
        
        # B and C must come before D
        self.assertLess(order.index("B"), order.index("D"))
        self.assertLess(order.index("C"), order.index("D"))
    
    def test_validate_dependencies_success(self):
        """Test validation with all dependencies present."""
        self.resolver.add_plugin("plugin_a", dependencies=["plugin_b"])
        self.resolver.add_plugin("plugin_b", dependencies=[])
        
        result = self.resolver.validate_dependencies()
        
        self.assertTrue(result)
        self.assertEqual(len(self.resolver.get_errors()), 0)
    
    def test_validate_dependencies_missing(self):
        """Test validation with missing dependencies."""
        self.resolver.add_plugin("plugin_a", dependencies=["plugin_missing"])
        
        result = self.resolver.validate_dependencies()
        
        self.assertFalse(result)
        errors = self.resolver.get_errors()
        self.assertGreater(len(errors), 0)
        self.assertEqual(errors[0].error_type, "missing")
    
    def test_circular_dependency_simple(self):
        """Test simple circular dependency detection."""
        # A -> B -> A
        self.resolver.add_plugin("A", dependencies=["B"])
        self.resolver.add_plugin("B", dependencies=["A"])
        
        self.assertTrue(self.resolver.has_circular_dependencies())
        
        cycles = self.resolver.find_circular_dependencies()
        self.assertGreater(len(cycles), 0)
    
    def test_circular_dependency_complex(self):
        """Test complex circular dependency."""
        # A -> B -> C -> A
        self.resolver.add_plugin("A", dependencies=["B"])
        self.resolver.add_plugin("B", dependencies=["C"])
        self.resolver.add_plugin("C", dependencies=["A"])
        
        cycles = self.resolver.find_circular_dependencies()
        self.assertGreater(len(cycles), 0)
        
        # Should contain all three plugins
        cycle = cycles[0]
        self.assertIn("A", cycle)
        self.assertIn("B", cycle)
        self.assertIn("C", cycle)
    
    def test_resolve_with_circular_raises(self):
        """Test that resolve raises on circular dependencies."""
        self.resolver.add_plugin("A", dependencies=["B"])
        self.resolver.add_plugin("B", dependencies=["A"])
        
        with self.assertRaises(ValueError) as ctx:
            self.resolver.resolve()
        
        self.assertIn("Circular", str(ctx.exception))
    
    def test_resolve_with_missing_raises(self):
        """Test that resolve raises on missing dependencies."""
        self.resolver.add_plugin("A", dependencies=["missing"])
        
        with self.assertRaises(ValueError) as ctx:
            self.resolver.resolve()
        
        self.assertIn("Missing", str(ctx.exception))
    
    def test_resolve_safe(self):
        """Test safe resolution."""
        self.resolver.add_plugin("A", dependencies=["B"])
        self.resolver.add_plugin("B", dependencies=[])
        
        order, errors = self.resolver.resolve_safe()
        
        self.assertEqual(order, ["B", "A"])
        self.assertEqual(errors, [])
    
    def test_resolve_safe_with_errors(self):
        """Test safe resolution with errors."""
        self.resolver.add_plugin("A", dependencies=["missing"])
        
        order, errors = self.resolver.resolve_safe()
        
        self.assertEqual(order, [])
        self.assertGreater(len(errors), 0)
    
    def test_get_load_order_for(self):
        """Test getting load order for specific plugin."""
        self.resolver.add_plugin("A", dependencies=[])
        self.resolver.add_plugin("B", dependencies=["A"])
        self.resolver.add_plugin("C", dependencies=["B"])
        self.resolver.add_plugin("D", dependencies=[])
        
        # Get load order for C (should include A, B, C but not D)
        order = self.resolver.get_load_order_for("C")
        
        self.assertIn("A", order)
        self.assertIn("B", order)
        self.assertIn("C", order)
        self.assertNotIn("D", order)
        
        # Should be in dependency order
        self.assertLess(order.index("A"), order.index("B"))
        self.assertLess(order.index("B"), order.index("C"))
    
    def test_get_dependency_graph(self):
        """Test getting dependency graph."""
        self.resolver.add_plugin("A", dependencies=["B"])
        self.resolver.add_plugin("B", dependencies=[])
        
        graph = self.resolver.get_dependency_graph()
        
        self.assertEqual(graph["A"], ["B"])
        self.assertEqual(graph["B"], [])
    
    def test_get_reverse_dependency_graph(self):
        """Test getting reverse dependency graph."""
        self.resolver.add_plugin("A", dependencies=[])
        self.resolver.add_plugin("B", dependencies=["A"])
        
        reverse_graph = self.resolver.get_reverse_dependency_graph()
        
        self.assertIn("B", reverse_graph["A"])
        self.assertEqual(len(reverse_graph["B"]), 0)
    
    def test_clear(self):
        """Test clearing resolver."""
        self.resolver.add_plugin("A", dependencies=[])
        self.resolver.add_plugin("B", dependencies=["missing"])
        self.resolver.validate_dependencies()  # Generate errors
        
        self.resolver.clear()
        
        self.assertEqual(len(self.resolver), 0)
        self.assertEqual(len(self.resolver.get_errors()), 0)
    
    def test_len(self):
        """Test length of resolver."""
        self.assertEqual(len(self.resolver), 0)
        
        self.resolver.add_plugin("A")
        self.assertEqual(len(self.resolver), 1)
        
        self.resolver.add_plugin("B")
        self.assertEqual(len(self.resolver), 2)
    
    def test_contains(self):
        """Test contains operator."""
        self.resolver.add_plugin("A")
        
        self.assertIn("A", self.resolver)
        self.assertNotIn("B", self.resolver)
    
    def test_optional_dependencies(self):
        """Test optional dependencies."""
        self.resolver.add_plugin(
            "A",
            dependencies=["B"],
            optional_dependencies=["optional"]
        )
        self.resolver.add_plugin("B", dependencies=[])
        
        # Should resolve successfully even without optional dep
        order = self.resolver.resolve()
        self.assertEqual(order, ["B", "A"])
    
    def test_multiple_independent_plugins(self):
        """Test multiple independent plugins."""
        self.resolver.add_plugin("A", dependencies=[])
        self.resolver.add_plugin("B", dependencies=[])
        self.resolver.add_plugin("C", dependencies=[])
        
        order = self.resolver.resolve()
        
        # All should be in result
        self.assertEqual(set(order), {"A", "B", "C"})


class TestConvenienceFunctions(unittest.TestCase):
    """Test convenience functions."""
    
    def test_resolve_plugin_order(self):
        """Test resolve_plugin_order function."""
        plugins = {
            "A": ["B"],
            "B": ["C"],
            "C": []
        }
        
        order = resolve_plugin_order(plugins)
        
        self.assertEqual(order, ["C", "B", "A"])
    
    def test_resolve_plugin_order_complex(self):
        """Test resolve_plugin_order with complex graph."""
        plugins = {
            "plugin1": [],
            "plugin2": ["plugin1"],
            "plugin3": ["plugin1"],
            "plugin4": ["plugin2", "plugin3"]
        }
        
        order = resolve_plugin_order(plugins)
        
        # plugin1 should be first, plugin4 should be last
        self.assertEqual(order[0], "plugin1")
        self.assertEqual(order[-1], "plugin4")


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
