"""
Unit Tests for Plugin Lifecycle Hooks System
=============================================

Tests:
- HookManager registration and execution
- Hook priorities
- Sync and async hooks
- Global vs plugin-specific hooks
- Error handling
- Hook decorators
"""

import asyncio
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, AsyncMock

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from S_TIER_LLM_CORE.plugins.hooks import (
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


# ═══════════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════════

class TestHookManager(unittest.TestCase):
    """Test HookManager class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.manager = HookManager()
    
    def test_init(self):
        """Test HookManager initialization."""
        manager = HookManager()
        
        # Should have hooks dict for all hook types
        for hook_type in HookType:
            self.assertIn(hook_type, manager._hooks)
            self.assertEqual(manager._hooks[hook_type], {})
    
    def test_register_hook_basic(self):
        """Test basic hook registration."""
        def my_hook(plugin, context):
            pass
        
        self.manager.register_hook(HookType.ON_LOAD, 'test_plugin', my_hook)
        
        hooks = self.manager.get_hooks(HookType.ON_LOAD, 'test_plugin')
        self.assertIn('test_plugin', hooks)
        self.assertIn(my_hook, hooks['test_plugin'])
    
    def test_register_hook_string(self):
        """Test hook registration with string hook type."""
        def my_hook(plugin, context):
            pass
        
        self.manager.register_hook('on_load', 'test_plugin', my_hook)
        
        hooks = self.manager.get_hooks(HookType.ON_LOAD, 'test_plugin')
        self.assertIn(my_hook, hooks['test_plugin'])
    
    def test_register_hook_priority(self):
        """Test hook registration with priorities."""
        def hook1(plugin, context):
            pass
        
        def hook2(plugin, context):
            pass
        
        def hook3(plugin, context):
            pass
        
        # Register with different priorities
        self.manager.register_hook(HookType.ON_LOAD, 'test', hook1, priority=1)
        self.manager.register_hook(HookType.ON_LOAD, 'test', hook2, priority=3)
        self.manager.register_hook(HookType.ON_LOAD, 'test', hook3, priority=2)
        
        # Should be sorted by priority (highest first)
        hooks = self.manager.get_hooks(HookType.ON_LOAD, 'test')['test']
        self.assertEqual(hooks, [hook2, hook3, hook1])
    
    def test_unregister_hook_specific(self):
        """Test unregistering specific hook."""
        def hook1(plugin, context):
            pass
        
        def hook2(plugin, context):
            pass
        
        self.manager.register_hook(HookType.ON_LOAD, 'test', hook1)
        self.manager.register_hook(HookType.ON_LOAD, 'test', hook2)
        
        # Unregister specific hook
        count = self.manager.unregister_hook(HookType.ON_LOAD, 'test', hook1)
        
        self.assertEqual(count, 1)
        hooks = self.manager.get_hooks(HookType.ON_LOAD, 'test')['test']
        self.assertNotIn(hook1, hooks)
        self.assertIn(hook2, hooks)
    
    def test_unregister_hook_all(self):
        """Test unregistering all hooks for plugin."""
        def hook1(plugin, context):
            pass
        
        def hook2(plugin, context):
            pass
        
        self.manager.register_hook(HookType.ON_LOAD, 'test', hook1)
        self.manager.register_hook(HookType.ON_LOAD, 'test', hook2)
        
        # Unregister all hooks
        count = self.manager.unregister_hook(HookType.ON_LOAD, 'test')
        
        self.assertEqual(count, 2)
        hooks = self.manager.get_hooks(HookType.ON_LOAD, 'test')
        self.assertEqual(hooks, {'test': []})
    
    def test_execute_hooks_sync(self):
        """Test executing synchronous hooks."""
        results_list = []
        
        def hook1(plugin, context):
            results_list.append('hook1')
            return 'result1'
        
        def hook2(plugin, context):
            results_list.append('hook2')
            return 'result2'
        
        self.manager.register_hook(HookType.ON_LOAD, 'test', hook1)
        self.manager.register_hook(HookType.ON_LOAD, 'test', hook2)
        
        # Execute hooks
        results = asyncio.run(
            self.manager.execute_hooks(HookType.ON_LOAD, 'test')
        )
        
        self.assertEqual(results_list, ['hook1', 'hook2'])
        self.assertEqual(results, ['result1', 'result2'])
    
    def test_execute_hooks_async(self):
        """Test executing asynchronous hooks."""
        results_list = []
        
        async def hook1(plugin, context):
            results_list.append('async_hook1')
            return 'async_result1'
        
        async def hook2(plugin, context):
            results_list.append('async_hook2')
            return 'async_result2'
        
        self.manager.register_hook(HookType.ON_LOAD, 'test', hook1)
        self.manager.register_hook(HookType.ON_LOAD, 'test', hook2)
        
        # Execute hooks
        results = asyncio.run(
            self.manager.execute_hooks(HookType.ON_LOAD, 'test')
        )
        
        self.assertEqual(results_list, ['async_hook1', 'async_hook2'])
        self.assertEqual(results, ['async_result1', 'async_result2'])
    
    def test_execute_hooks_mixed(self):
        """Test executing mixed sync/async hooks."""
        results_list = []
        
        def sync_hook(plugin, context):
            results_list.append('sync')
        
        async def async_hook(plugin, context):
            results_list.append('async')
        
        self.manager.register_hook(HookType.ON_LOAD, 'test', sync_hook)
        self.manager.register_hook(HookType.ON_LOAD, 'test', async_hook)
        
        asyncio.run(self.manager.execute_hooks(HookType.ON_LOAD, 'test'))
        
        self.assertEqual(results_list, ['sync', 'async'])
    
    def test_execute_hooks_global(self):
        """Test executing global hooks."""
        results_list = []
        
        def global_hook(plugin, context):
            results_list.append(f'global_{context.plugin_name}')
        
        def plugin_hook(plugin, context):
            results_list.append(f'plugin_{context.plugin_name}')
        
        # Register global hook
        self.manager.register_hook(HookType.ON_LOAD, '*', global_hook)
        
        # Register plugin-specific hook
        self.manager.register_hook(HookType.ON_LOAD, 'test', plugin_hook)
        
        # Execute for 'test' plugin
        asyncio.run(self.manager.execute_hooks(HookType.ON_LOAD, 'test'))
        
        # Both global and plugin-specific should execute
        self.assertIn('global_test', results_list)
        self.assertIn('plugin_test', results_list)
    
    def test_execute_hooks_with_context(self):
        """Test hooks receive correct context."""
        received_context = []
        
        def hook(plugin, context):
            received_context.append(context)
        
        self.manager.register_hook(HookType.ON_LOAD, 'test', hook)
        
        # Execute with context data
        asyncio.run(
            self.manager.execute_hooks(
                HookType.ON_LOAD,
                'test',
                plugin_instance='instance',
                config={'key': 'value'},
                custom_data='test'
            )
        )
        
        self.assertEqual(len(received_context), 1)
        context = received_context[0]
        
        self.assertEqual(context.plugin_name, 'test')
        self.assertEqual(context.hook_type, HookType.ON_LOAD)
        self.assertEqual(context.plugin_instance, 'instance')
        self.assertEqual(context.config, {'key': 'value'})
        self.assertEqual(context.metadata['custom_data'], 'test')
    
    def test_execute_hooks_error_handling(self):
        """Test hook error handling."""
        error_hooks_called = []
        
        def failing_hook(plugin, context):
            raise ValueError("Test error")
        
        def error_hook(plugin, context):
            error_hooks_called.append(context.error)
        
        self.manager.register_hook(HookType.ON_LOAD, 'test', failing_hook)
        self.manager.register_hook(HookType.ON_ERROR, 'test', error_hook)
        
        # Execute - should not raise, but trigger error hook
        asyncio.run(self.manager.execute_hooks(HookType.ON_LOAD, 'test'))
        
        # Error hook should have been called
        self.assertEqual(len(error_hooks_called), 1)
        self.assertIsInstance(error_hooks_called[0], ValueError)
    
    def test_get_hooks_all(self):
        """Test getting all hooks for hook type."""
        def hook1(plugin, context):
            pass
        
        def hook2(plugin, context):
            pass
        
        self.manager.register_hook(HookType.ON_LOAD, 'plugin1', hook1)
        self.manager.register_hook(HookType.ON_LOAD, 'plugin2', hook2)
        
        hooks = self.manager.get_hooks(HookType.ON_LOAD)
        
        self.assertIn('plugin1', hooks)
        self.assertIn('plugin2', hooks)
        self.assertIn(hook1, hooks['plugin1'])
        self.assertIn(hook2, hooks['plugin2'])
    
    def test_clear_hooks_specific(self):
        """Test clearing specific hooks."""
        def hook(plugin, context):
            pass
        
        self.manager.register_hook(HookType.ON_LOAD, 'test', hook)
        self.manager.register_hook(HookType.ON_UNLOAD, 'test', hook)
        
        # Clear only ON_LOAD
        self.manager.clear_hooks(HookType.ON_LOAD, 'test')
        
        # ON_LOAD should be cleared
        self.assertEqual(self.manager.get_hooks(HookType.ON_LOAD, 'test'), {'test': []})
        
        # ON_UNLOAD should remain
        self.assertIn(hook, self.manager.get_hooks(HookType.ON_UNLOAD, 'test')['test'])
    
    def test_clear_hooks_all(self):
        """Test clearing all hooks."""
        def hook(plugin, context):
            pass
        
        self.manager.register_hook(HookType.ON_LOAD, 'test', hook)
        self.manager.register_hook(HookType.ON_UNLOAD, 'test', hook)
        
        # Clear all
        self.manager.clear_hooks()
        
        # All should be cleared
        self.assertEqual(self.manager.get_hooks(HookType.ON_LOAD), {})
        self.assertEqual(self.manager.get_hooks(HookType.ON_UNLOAD), {})


class TestHookDecorators(unittest.TestCase):
    """Test hook decorators."""
    
    def setUp(self):
        """Set up fresh hook manager."""
        set_hook_manager(HookManager())
    
    def tearDown(self):
        """Clear hooks after test."""
        get_hook_manager().clear_hooks()
    
    def test_on_load_decorator_simple(self):
        """Test @on_load decorator without arguments."""
        @on_load
        def my_hook(plugin, context):
            pass
        
        manager = get_hook_manager()
        hooks = manager.get_hooks(HookType.ON_LOAD, '*')
        
        self.assertIn(my_hook, hooks['*'])
    
    def test_on_load_decorator_with_plugin(self):
        """Test @on_load decorator with plugin name."""
        @on_load('test_plugin')
        def my_hook(plugin, context):
            pass
        
        manager = get_hook_manager()
        hooks = manager.get_hooks(HookType.ON_LOAD, 'test_plugin')
        
        self.assertIn(my_hook, hooks['test_plugin'])
    
    def test_on_load_decorator_with_priority(self):
        """Test @on_load decorator with priority."""
        @on_load('test', priority=10)
        def high_priority(plugin, context):
            pass
        
        @on_load('test', priority=5)
        def low_priority(plugin, context):
            pass
        
        manager = get_hook_manager()
        hooks = manager.get_hooks(HookType.ON_LOAD, 'test')['test']
        
        # Higher priority should come first
        self.assertEqual(hooks[0], high_priority)
        self.assertEqual(hooks[1], low_priority)
    
    def test_all_hook_decorators(self):
        """Test all hook type decorators."""
        @on_load('test')
        def load_hook(plugin, context):
            pass
        
        @on_unload('test')
        def unload_hook(plugin, context):
            pass
        
        @on_configure('test')
        def configure_hook(plugin, context):
            pass
        
        @on_activate('test')
        def activate_hook(plugin, context):
            pass
        
        @on_deactivate('test')
        def deactivate_hook(plugin, context):
            pass
        
        @on_error('test')
        def error_hook(plugin, context):
            pass
        
        @on_ready('test')
        def ready_hook(plugin, context):
            pass
        
        manager = get_hook_manager()
        
        self.assertIn(load_hook, manager.get_hooks(HookType.ON_LOAD, 'test')['test'])
        self.assertIn(unload_hook, manager.get_hooks(HookType.ON_UNLOAD, 'test')['test'])
        self.assertIn(configure_hook, manager.get_hooks(HookType.ON_CONFIGURE, 'test')['test'])
        self.assertIn(activate_hook, manager.get_hooks(HookType.ON_ACTIVATE, 'test')['test'])
        self.assertIn(deactivate_hook, manager.get_hooks(HookType.ON_DEACTIVATE, 'test')['test'])
        self.assertIn(error_hook, manager.get_hooks(HookType.ON_ERROR, 'test')['test'])
        self.assertIn(ready_hook, manager.get_hooks(HookType.ON_READY, 'test')['test'])


class TestConvenienceFunctions(unittest.TestCase):
    """Test convenience functions."""
    
    def setUp(self):
        """Set up fresh hook manager."""
        set_hook_manager(HookManager())
    
    def tearDown(self):
        """Clear hooks after test."""
        get_hook_manager().clear_hooks()
    
    def test_trigger_hook(self):
        """Test trigger_hook convenience function."""
        results = []
        
        def my_hook(plugin, context):
            results.append('triggered')
        
        manager = get_hook_manager()
        manager.register_hook(HookType.ON_LOAD, 'test', my_hook)
        
        asyncio.run(trigger_hook(HookType.ON_LOAD, 'test'))
        
        self.assertEqual(results, ['triggered'])
    
    def test_register_global_hook(self):
        """Test register_global_hook convenience function."""
        def global_hook(plugin, context):
            pass
        
        register_global_hook(HookType.ON_LOAD, global_hook, priority=5)
        
        manager = get_hook_manager()
        hooks = manager.get_hooks(HookType.ON_LOAD, '*')
        
        self.assertIn(global_hook, hooks['*'])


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
