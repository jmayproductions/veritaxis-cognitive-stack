"""
Tests for plugin types, protocols, and exceptions.
"""

import pytest
from typing import runtime_checkable, Protocol
from mayskull.core.plugins.types import (
    PluginType,
    PluginState,
    HookPoint,
    PluginPermission,
    PluginError,
    PluginNotFoundError,
    PluginLoadError,
    PluginValidationError,
    PluginConfigError,
    PluginDependencyError,
    PluginPermissionError,
    PluginVersionError,
    PluginProtocol,
    ProviderPluginProtocol,
    ToolPluginProtocol,
    StrategyPluginProtocol,
    CachePluginProtocol,
    ObservabilityPluginProtocol,
    SecurityPluginProtocol,
)


class TestPluginType:
    """Test PluginType enum."""
    
    def test_plugin_type_values(self):
        """Test all plugin type values exist."""
        assert PluginType.PROVIDER.value == "provider"
        assert PluginType.TOOL.value == "tool"
        assert PluginType.STRATEGY.value == "strategy"
        assert PluginType.CACHE.value == "cache"
        assert PluginType.OBSERVABILITY.value == "observability"
        assert PluginType.SECURITY.value == "security"
    
    def test_plugin_type_count(self):
        """Test we have exactly 6 plugin types."""
        assert len(PluginType) == 6
    
    def test_plugin_type_iteration(self):
        """Test iterating over plugin types."""
        types = list(PluginType)
        assert len(types) == 6
        assert PluginType.PROVIDER in types


class TestPluginState:
    """Test PluginState enum."""
    
    def test_plugin_state_values(self):
        """Test all plugin state values exist."""
        assert PluginState.DISCOVERED.value == "discovered"
        assert PluginState.LOADING.value == "loading"
        assert PluginState.LOADED.value == "loaded"
        assert PluginState.ACTIVE.value == "active"
        assert PluginState.INACTIVE.value == "inactive"
        assert PluginState.ERROR.value == "error"
        assert PluginState.UNLOADING.value == "unloading"
        assert PluginState.UNLOADED.value == "unloaded"
    
    def test_plugin_state_count(self):
        """Test we have exactly 8 plugin states."""
        assert len(PluginState) == 8
    
    def test_plugin_state_lifecycle(self):
        """Test typical state progression."""
        states = [
            PluginState.DISCOVERED,
            PluginState.LOADING,
            PluginState.LOADED,
            PluginState.ACTIVE,
            PluginState.INACTIVE,
            PluginState.UNLOADING,
            PluginState.UNLOADED,
        ]
        for state in states:
            assert isinstance(state, PluginState)


class TestHookPoint:
    """Test HookPoint enum."""
    
    def test_hook_point_count(self):
        """Test we have 19 hook points."""
        assert len(HookPoint) == 19
    
    def test_provider_hooks(self):
        """Test provider-related hooks."""
        assert HookPoint.ON_PROVIDER_INIT.value == "on_provider_init"
        assert HookPoint.ON_PROVIDER_REQUEST.value == "on_provider_request"
    
    def test_request_response_hooks(self):
        """Test request/response hooks."""
        assert HookPoint.ON_REQUEST_START.value == "on_request_start"
        assert HookPoint.ON_REQUEST_COMPLETE.value == "on_request_complete"
        assert HookPoint.ON_REQUEST_ERROR.value == "on_request_error"
    
    def test_tool_hooks(self):
        """Test tool-related hooks."""
        assert HookPoint.ON_TOOL_REGISTER.value == "on_tool_register"
        assert HookPoint.ON_TOOL_EXECUTE.value == "on_tool_execute"
    
    def test_cache_hooks(self):
        """Test cache-related hooks."""
        assert HookPoint.ON_CACHE_HIT.value == "on_cache_hit"
        assert HookPoint.ON_CACHE_MISS.value == "on_cache_miss"
        assert HookPoint.ON_CACHE_SET.value == "on_cache_set"
    
    def test_system_hooks(self):
        """Test system-level hooks."""
        assert HookPoint.ON_FRAMEWORK_INIT.value == "on_framework_init"
        assert HookPoint.ON_FRAMEWORK_SHUTDOWN.value == "on_framework_shutdown"


class TestPluginPermission:
    """Test PluginPermission enum."""
    
    def test_permission_count(self):
        """Test we have 24 permissions."""
        assert len(PluginPermission) == 24
    
    def test_config_permissions(self):
        """Test config-related permissions."""
        assert PluginPermission.CONFIG_READ.value == "config.read"
        assert PluginPermission.CONFIG_WRITE.value == "config.write"
    
    def test_network_permissions(self):
        """Test network-related permissions."""
        assert PluginPermission.NETWORK_HTTP.value == "network.http"
        assert PluginPermission.NETWORK_HTTPS.value == "network.https"
    
    def test_filesystem_permissions(self):
        """Test filesystem-related permissions."""
        assert PluginPermission.FILESYSTEM_READ.value == "filesystem.read"
        assert PluginPermission.FILESYSTEM_WRITE.value == "filesystem.write"
    
    def test_database_permissions(self):
        """Test database-related permissions."""
        assert PluginPermission.DATABASE_READ.value == "database.read"
        assert PluginPermission.DATABASE_WRITE.value == "database.write"
    
    def test_framework_permissions(self):
        """Test framework-related permissions."""
        assert PluginPermission.FRAMEWORK_REGISTER_HOOK.value == "framework.register_hook"
        assert PluginPermission.FRAMEWORK_REGISTER_PROVIDER.value == "framework.register_provider"


class TestPluginExceptions:
    """Test plugin exception classes."""
    
    def test_plugin_error_base(self):
        """Test PluginError base exception."""
        error = PluginError("test error")
        assert str(error) == "test error"
        assert isinstance(error, Exception)
    
    def test_plugin_not_found_error(self):
        """Test PluginNotFoundError."""
        error = PluginNotFoundError("plugin not found")
        assert isinstance(error, PluginError)
        assert str(error) == "plugin not found"
    
    def test_plugin_load_error(self):
        """Test PluginLoadError."""
        error = PluginLoadError("load failed")
        assert isinstance(error, PluginError)
    
    def test_plugin_validation_error(self):
        """Test PluginValidationError."""
        error = PluginValidationError("validation failed")
        assert isinstance(error, PluginError)
    
    def test_plugin_config_error(self):
        """Test PluginConfigError."""
        error = PluginConfigError("config invalid")
        assert isinstance(error, PluginError)
    
    def test_plugin_dependency_error(self):
        """Test PluginDependencyError."""
        error = PluginDependencyError("dependency missing")
        assert isinstance(error, PluginError)
    
    def test_plugin_permission_error(self):
        """Test PluginPermissionError."""
        error = PluginPermissionError("permission denied")
        assert isinstance(error, PluginError)
    
    def test_plugin_version_error(self):
        """Test PluginVersionError."""
        error = PluginVersionError("version incompatible")
        assert isinstance(error, PluginError)
    
    def test_exception_hierarchy(self):
        """Test all exceptions inherit from PluginError."""
        exceptions = [
            PluginNotFoundError,
            PluginLoadError,
            PluginValidationError,
            PluginConfigError,
            PluginDependencyError,
            PluginPermissionError,
            PluginVersionError,
        ]
        for exc_class in exceptions:
            assert issubclass(exc_class, PluginError)


class TestPluginProtocols:
    """Test plugin protocols."""
    
    def test_plugin_protocol_runtime_checkable(self):
        """Test PluginProtocol is runtime checkable."""
        # Protocols should have _is_protocol attribute
        assert hasattr(PluginProtocol, '_is_protocol')
    
    def test_provider_protocol_methods(self):
        """Test ProviderPluginProtocol has required methods."""
        assert hasattr(ProviderPluginProtocol, 'generate')
        assert hasattr(ProviderPluginProtocol, 'generate_stream')
        assert hasattr(ProviderPluginProtocol, 'embed')
    
    def test_tool_protocol_methods(self):
        """Test ToolPluginProtocol has required methods."""
        assert hasattr(ToolPluginProtocol, 'execute')
    
    def test_strategy_protocol_methods(self):
        """Test StrategyPluginProtocol has required methods."""
        assert hasattr(StrategyPluginProtocol, 'apply')
    
    def test_cache_protocol_methods(self):
        """Test CachePluginProtocol has required methods."""
        assert hasattr(CachePluginProtocol, 'get')
        assert hasattr(CachePluginProtocol, 'set')
        assert hasattr(CachePluginProtocol, 'delete')
        assert hasattr(CachePluginProtocol, 'clear')
    
    def test_observability_protocol_methods(self):
        """Test ObservabilityPluginProtocol has required methods."""
        assert hasattr(ObservabilityPluginProtocol, 'record_metric')
        assert hasattr(ObservabilityPluginProtocol, 'log')
        assert hasattr(ObservabilityPluginProtocol, 'start_trace')
        assert hasattr(ObservabilityPluginProtocol, 'end_trace')
    
    def test_security_protocol_methods(self):
        """Test SecurityPluginProtocol has required methods."""
        assert hasattr(SecurityPluginProtocol, 'check_input')
        assert hasattr(SecurityPluginProtocol, 'check_output')
        assert hasattr(SecurityPluginProtocol, 'sanitize')
    
    def test_protocol_duck_typing(self):
        """Test protocols support duck typing."""
        
        class FakeProvider:
            @property
            def manifest(self):
                """Plugin manifest."""
                return None
            
            @property
            def state(self):
                """Current plugin state."""
                return PluginState.LOADED
            
            def validate_config(self) -> None:
                """Validate plugin configuration."""
                pass
            
            def on_load(self) -> None:
                """Called when plugin is loaded."""
                pass
            
            def on_activate(self) -> None:
                """Called when plugin is activated."""
                pass
            
            def on_deactivate(self) -> None:
                """Called when plugin is deactivated."""
                pass
            
            def on_unload(self) -> None:
                """Called when plugin is unloaded."""
                pass
            
            def get_info(self):
                """Get plugin information."""
                return {}
            
            async def generate(self, prompt: str) -> str:
                return "response"
            
            async def generate_stream(self, prompt: str):
                yield "chunk"
            
            async def embed(self, text: str):
                return [0.1, 0.2]
        
        # Should not raise - duck typing
        provider = FakeProvider()
        assert isinstance(provider, ProviderPluginProtocol)
