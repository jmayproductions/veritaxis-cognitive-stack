"""
Tests for ToolPlugin, StrategyPlugin, CachePlugin, ObservabilityPlugin, and SecurityPlugin base classes.
"""

import pytest
from mayskull.core.plugins.tool_plugin import ToolPlugin
from mayskull.core.plugins.strategy_plugin import StrategyPlugin
from mayskull.core.plugins.cache_plugin import CachePlugin
from mayskull.core.plugins.observability_plugin import ObservabilityPlugin
from mayskull.core.plugins.security_plugin import SecurityPlugin
from mayskull.core.plugins.types import PluginType


# ============================================================================
# TOOL PLUGIN TESTS
# ============================================================================

class ConcreteTool(ToolPlugin):
    """Concrete tool implementation for testing."""
    
    def execute(self, **kwargs):
        return {"result": kwargs.get("input", "default")}
    
    def get_schema(self):
        return {
            "name": "test_tool",
            "description": "Test tool",
            "parameters": {
                "type": "object",
                "properties": {
                    "input": {"type": "string"}
                },
                "required": ["input"]
            }
        }


class TestToolPlugin:
    """Test ToolPlugin base class."""
    
    def test_tool_init(self):
        """Test tool initialization."""
        tool = ConcreteTool()
        assert tool._plugin_type == PluginType.TOOL
    
    def test_tool_config(self):
        """Test tool configuration."""
        config = {
            "tool": {
                "name": "calculator",
                "description": "Math calculator",
                "requires_approval": True,
                "timeout": 5
            }
        }
        tool = ConcreteTool(None, config)
        tool.validate_config()
        
        assert tool.tool_name == "calculator"
        assert tool.tool_description == "Math calculator"
        assert tool.requires_approval is True
        assert tool.timeout == 5
    
    def test_tool_execute(self):
        """Test tool execution."""
        tool = ConcreteTool()
        result = tool.execute(input="test")
        assert result == {"result": "test"}
    
    def test_tool_get_schema(self):
        """Test getting tool schema."""
        tool = ConcreteTool()
        schema = tool.get_schema()
        
        assert schema["name"] == "test_tool"
        assert "parameters" in schema


# ============================================================================
# STRATEGY PLUGIN TESTS
# ============================================================================

class ConcreteStrategy(StrategyPlugin):
    """Concrete strategy implementation for testing."""
    
    def apply(self, query, context=None, **kwargs):
        return {
            "answer": f"Answer to: {query}",
            "steps": [{"step": 1, "thought": "thinking"}],
            "metadata": {"tokens": 100}
        }


class TestStrategyPlugin:
    """Test StrategyPlugin base class."""
    
    def test_strategy_init(self):
        """Test strategy initialization."""
        strategy = ConcreteStrategy()
        assert strategy._plugin_type == PluginType.STRATEGY
    
    def test_strategy_config(self):
        """Test strategy configuration."""
        config = {
            "strategy": {
                "name": "chain-of-thought",
                "max_steps": 5,
                "temperature": 0.8,
                "enable_reflection": True
            }
        }
        strategy = ConcreteStrategy(None, config)
        strategy.validate_config()
        
        assert strategy.strategy_name == "chain-of-thought"
        assert strategy.max_steps == 5
        assert strategy.temperature == 0.8
        assert strategy.enable_reflection is True
    
    def test_strategy_apply(self):
        """Test strategy application."""
        strategy = ConcreteStrategy()
        result = strategy.apply("What is 2+2?")
        
        assert "answer" in result
        assert "steps" in result
        assert "metadata" in result
    
    def test_strategy_should_continue(self):
        """Test should_continue logic."""
        strategy = ConcreteStrategy()
        
        # Under limit
        assert strategy.should_continue([{"step": 1}]) is True
        
        # At limit
        strategy.max_steps = 2
        assert strategy.should_continue([{"step": 1}, {"step": 2}]) is False


# ============================================================================
# CACHE PLUGIN TESTS
# ============================================================================

class ConcreteCache(CachePlugin):
    """Concrete cache implementation for testing."""
    
    def __init__(self, manifest=None, config=None):
        super().__init__(manifest, config)
        self._storage = {}
    
    def get(self, key, default=None):
        return self._storage.get(self._make_key(key), default)
    
    def set(self, key, value, ttl=None):
        self._storage[self._make_key(key)] = value
    
    def delete(self, key):
        namespaced = self._make_key(key)
        if namespaced in self._storage:
            del self._storage[namespaced]
            return True
        return False
    
    def clear(self):
        self._storage.clear()


class TestCachePlugin:
    """Test CachePlugin base class."""
    
    def test_cache_init(self):
        """Test cache initialization."""
        cache = ConcreteCache()
        assert cache._plugin_type == PluginType.CACHE
    
    def test_cache_config(self):
        """Test cache configuration."""
        config = {
            "cache": {
                "default_ttl": 3600,
                "max_size": 1000,
                "eviction_policy": "lfu",
                "namespace": "test"
            }
        }
        cache = ConcreteCache(None, config)
        cache.validate_config()
        
        assert cache.default_ttl == 3600
        assert cache.max_size == 1000
        assert cache.eviction_policy == "lfu"
        assert cache.namespace == "test"
    
    def test_cache_operations(self):
        """Test cache CRUD operations."""
        cache = ConcreteCache()
        
        # Set
        cache.set("key1", "value1")
        
        # Get
        assert cache.get("key1") == "value1"
        assert cache.get("missing") is None
        assert cache.get("missing", "default") == "default"
        
        # Delete
        assert cache.delete("key1") is True
        assert cache.get("key1") is None
        assert cache.delete("key1") is False
    
    def test_cache_clear(self):
        """Test cache clearing."""
        cache = ConcreteCache()
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        
        cache.clear()
        
        assert cache.get("key1") is None
        assert cache.get("key2") is None
    
    def test_cache_namespace(self):
        """Test cache namespace."""
        config = {"cache": {"namespace": "test"}}
        cache = ConcreteCache(None, config)
        cache.validate_config()
        
        key = cache._make_key("mykey")
        assert key == "test:mykey"


# ============================================================================
# OBSERVABILITY PLUGIN TESTS
# ============================================================================

class ConcreteObservability(ObservabilityPlugin):
    """Concrete observability implementation for testing."""
    
    def __init__(self, manifest=None, config=None):
        super().__init__(manifest, config)
        self.metrics = []
        self.logs = []
        self.traces = {}
    
    def record_metric(self, name, value, tags=None, metric_type="gauge"):
        self.metrics.append({
            "name": name,
            "value": value,
            "tags": tags,
            "type": metric_type
        })
    
    def log(self, level, message, extra=None):
        self.logs.append({
            "level": level,
            "message": message,
            "extra": extra
        })
    
    def start_trace(self, trace_id, operation, tags=None):
        self.traces[trace_id] = {
            "operation": operation,
            "tags": tags,
            "status": "started"
        }
        self._active_traces[trace_id] = self.traces[trace_id]
    
    def end_trace(self, trace_id, status="success", error=None):
        if trace_id in self.traces:
            self.traces[trace_id]["status"] = status
            self.traces[trace_id]["error"] = error
        if trace_id in self._active_traces:
            del self._active_traces[trace_id]


class TestObservabilityPlugin:
    """Test ObservabilityPlugin base class."""
    
    def test_observability_init(self):
        """Test observability initialization."""
        obs = ConcreteObservability()
        assert obs._plugin_type == PluginType.OBSERVABILITY
    
    def test_observability_config(self):
        """Test observability configuration."""
        config = {
            "observability": {
                "service_name": "test-service",
                "environment": "staging",
                "sample_rate": 0.5,
                "enable_metrics": False
            }
        }
        obs = ConcreteObservability(None, config)
        obs.validate_config()
        
        assert obs.service_name == "test-service"
        assert obs.environment == "staging"
        assert obs.sample_rate == 0.5
        assert obs.enable_metrics is False
    
    def test_record_metric(self):
        """Test recording metrics."""
        obs = ConcreteObservability()
        obs.record_metric("test.counter", 1.0, {"env": "test"}, "counter")
        
        assert len(obs.metrics) == 1
        assert obs.metrics[0]["name"] == "test.counter"
        assert obs.metrics[0]["value"] == 1.0
    
    def test_log(self):
        """Test logging."""
        obs = ConcreteObservability()
        obs.log("info", "Test message", {"key": "value"})
        
        assert len(obs.logs) == 1
        assert obs.logs[0]["level"] == "info"
        assert obs.logs[0]["message"] == "Test message"
    
    def test_tracing(self):
        """Test distributed tracing."""
        obs = ConcreteObservability()
        
        obs.start_trace("trace-1", "test_operation", {"tag": "value"})
        assert "trace-1" in obs.traces
        assert obs.traces["trace-1"]["status"] == "started"
        
        obs.end_trace("trace-1", "success")
        assert obs.traces["trace-1"]["status"] == "success"
    
    def test_trace_context(self):
        """Test trace context manager."""
        obs = ConcreteObservability()
        
        with obs.trace_operation("test_op", {"tag": "value"}):
            pass  # Do work
        
        # Trace should be recorded
        assert len(obs.metrics) > 0  # Duration metric


# ============================================================================
# SECURITY PLUGIN TESTS
# ============================================================================

class ConcreteSecurity(SecurityPlugin):
    """Concrete security implementation for testing."""
    
    def check_input(self, content, context=None):
        violations = []
        if "bad" in content.lower():
            violations.append("prohibited_content")
        
        return {
            "safe": len(violations) == 0,
            "violations": violations,
            "score": 1.0 if not violations else 0.5,
            "metadata": {}
        }
    
    def check_output(self, content, context=None):
        return self.check_input(content, context)
    
    def sanitize(self, content, mode="redact"):
        return content.replace("bad", "[REDACTED]")


class TestSecurityPlugin:
    """Test SecurityPlugin base class."""
    
    def test_security_init(self):
        """Test security initialization."""
        security = ConcreteSecurity()
        assert security._plugin_type == PluginType.SECURITY
    
    def test_security_config(self):
        """Test security configuration."""
        config = {
            "security": {
                "enforce_input": False,
                "enforce_output": True,
                "block_on_violation": True,
                "redact_pii": False,
                "allowed_domains": ["example.com"],
                "blocked_patterns": ["password"]
            }
        }
        security = ConcreteSecurity(None, config)
        security.validate_config()
        
        assert security.enforce_input is False
        assert security.block_on_violation is True
        assert "example.com" in security.allowed_domains
    
    def test_check_input_safe(self):
        """Test checking safe input."""
        security = ConcreteSecurity()
        result = security.check_input("This is safe content")
        
        assert result["safe"] is True
        assert len(result["violations"]) == 0
        assert result["score"] == 1.0
    
    def test_check_input_unsafe(self):
        """Test checking unsafe input."""
        security = ConcreteSecurity()
        result = security.check_input("This is bad content")
        
        assert result["safe"] is False
        assert "prohibited_content" in result["violations"]
        assert result["score"] < 1.0
    
    def test_sanitize(self):
        """Test content sanitization."""
        security = ConcreteSecurity()
        sanitized = security.sanitize("This is bad content")
        
        assert "bad" not in sanitized
        assert "[REDACTED]" in sanitized
    
    def test_validate_url(self):
        """Test URL validation."""
        config = {"security": {"allowed_domains": ["example.com"]}}
        security = ConcreteSecurity(None, config)
        security.validate_config()
        
        assert security.validate_url("https://example.com/page") is True
        assert security.validate_url("https://subdomain.example.com/page") is True
        assert security.validate_url("https://evil.com/page") is False
