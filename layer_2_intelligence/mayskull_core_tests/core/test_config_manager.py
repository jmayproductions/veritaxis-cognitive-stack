"""
Unit tests for config_manager.py (GAP 2 - Centralized Configuration)

Tests cover:
- ConfigManager singleton pattern
- Pydantic model validation
- Environment variable loading
- .env file loading
- YAML configuration loading
- Hierarchical override system
- Configuration get/set/reload/validate
- Type conversion (string to bool/int/float)
- Nested path access with dot notation
- Deep merge functionality
"""

import os
import tempfile
from pathlib import Path
from typing import Any, Dict
import pytest
from unittest.mock import patch, MagicMock

# Import config_manager components
from mayskull.core.core.config_manager import (
    ConfigManager,
    get_config,
    FrameworkConfig,
    ProvidersConfig,
    OpenAIConfig,
    AnthropicConfig,
    CacheConfig,
    ObservabilityConfig,
    SecurityConfig,
    PerformanceConfig,
)


class TestSingletonPattern:
    """Test ConfigManager singleton behavior."""

    def test_singleton_returns_same_instance(self):
        """Test that get_config() always returns the same instance."""
        config1 = get_config()
        config2 = get_config()
        assert config1 is config2

    def test_direct_instantiation_returns_same_instance(self):
        """Test that ConfigManager() returns singleton."""
        config1 = ConfigManager()
        config2 = ConfigManager()
        assert config1 is config2

    def test_singleton_persists_state(self):
        """Test that configuration changes persist across get_config() calls."""
        config1 = get_config()
        config1.set("test_key", "test_value")
        
        config2 = get_config()
        assert config2.get("test_key") == "test_value"


class TestPydanticModels:
    """Test pydantic configuration models."""

    def test_openai_config_validation(self):
        """Test OpenAI configuration model validation."""
        config = OpenAIConfig(
            api_key="sk-test123",
            model="gpt-4",
            max_tokens=2000,
            temperature=0.7
        )
        assert config.api_key == "sk-test123"
        assert config.model == "gpt-4"
        assert config.max_tokens == 2000
        assert config.temperature == 0.7

    def test_openai_config_defaults(self):
        """Test OpenAI configuration defaults."""
        config = OpenAIConfig()
        assert config.model == "gpt-4"
        assert config.max_tokens == 4000
        assert config.temperature == 0.0

    def test_anthropic_config_validation(self):
        """Test Anthropic configuration model validation."""
        config = AnthropicConfig(
            api_key="sk-ant-test",
            model="claude-3-opus-20240229",
            max_tokens=1000
        )
        assert config.api_key == "sk-ant-test"
        assert config.model == "claude-3-opus-20240229"
        assert config.max_tokens == 1000

    def test_cache_config_validation(self):
        """Test cache configuration model validation."""
        config = CacheConfig(
            enabled=True,
            type="redis",
            ttl=7200,
            max_size=2000
        )
        assert config.enabled is True
        assert config.type == "redis"
        assert config.ttl == 7200
        assert config.max_size == 2000

    def test_cache_config_defaults(self):
        """Test cache configuration defaults."""
        config = CacheConfig()
        assert config.enabled is True
        assert config.type == "memory"
        assert config.ttl == 3600

    def test_framework_config_nested_structure(self):
        """Test FrameworkConfig with nested models."""
        config = FrameworkConfig(
            environment="production",
            providers=ProvidersConfig(
                openai=OpenAIConfig(api_key="sk-test"),
                anthropic=AnthropicConfig(api_key="sk-ant-test")
            ),
            cache=CacheConfig(enabled=True, type="redis")
        )
        assert config.environment == "production"
        assert config.providers.openai.api_key == "sk-test"
        assert config.providers.anthropic.api_key == "sk-ant-test"
        assert config.cache.enabled is True
        assert config.cache.type == "redis"


class TestEnvironmentVariables:
    """Test environment variable loading and parsing."""

    @patch.dict(os.environ, {
        "S_TIER_PROVIDERS_OPENAI_API_KEY": "sk-env-test",
        "S_TIER_PROVIDERS_OPENAI_MODEL": "gpt-4-turbo",
        "S_TIER_CACHE_ENABLED": "true",
        "S_TIER_CACHE_TTL": "7200",
    }, clear=False)
    def test_load_from_environment_variables(self):
        """Test loading configuration from environment variables."""
        config = ConfigManager()
        config.reload()
        
        assert config.get("providers.openai.api_key") == "sk-env-test"
        assert config.get("providers.openai.model") == "gpt-4-turbo"
        assert config.get("cache.enabled") is True
        assert config.get("cache.ttl") == 7200

    @patch.dict(os.environ, {
        "S_TIER_CACHE_ENABLED": "false",
        "S_TIER_CACHE_MAX_SIZE": "5000",
    }, clear=False)
    def test_boolean_type_conversion(self):
        """Test string to boolean conversion from env vars."""
        config = ConfigManager()
        config.reload()
        
        assert config.get("cache.enabled") is False
        assert isinstance(config.get("cache.enabled"), bool)

    @patch.dict(os.environ, {
        "S_TIER_CACHE_TTL": "3600",
        "S_TIER_CACHE_MAX_SIZE": "1000",
    }, clear=False)
    def test_integer_type_conversion(self):
        """Test string to integer conversion from env vars."""
        config = ConfigManager()
        config.reload()
        
        assert config.get("cache.ttl") == 3600
        assert isinstance(config.get("cache.ttl"), int)
        assert config.get("cache.max_size") == 1000
        assert isinstance(config.get("cache.max_size"), int)

    @patch.dict(os.environ, {
        "S_TIER_PROVIDERS_OPENAI_TEMPERATURE": "0.7",
    }, clear=False)
    def test_float_type_conversion(self):
        """Test string to float conversion from env vars."""
        config = ConfigManager()
        config.reload()
        
        temp = config.get("providers.openai.temperature")
        assert temp == 0.7
        assert isinstance(temp, float)


class TestDotEnvFile:
    """Test .env file loading."""

    def test_load_from_dotenv_file(self):
        """Test loading configuration from .env file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            env_file = Path(tmpdir) / ".env"
            env_file.write_text(
                "S_TIER_PROVIDERS_OPENAI_API_KEY=sk-dotenv-test\n"
                "S_TIER_PROVIDERS_OPENAI_MODEL=gpt-3.5-turbo\n"
                "S_TIER_CACHE_ENABLED=true\n"
            )
            
            with patch.object(Path, "cwd", return_value=Path(tmpdir)):
                config = ConfigManager()
                config.reload()
                
                assert config.get("providers.openai.api_key") == "sk-dotenv-test"
                assert config.get("providers.openai.model") == "gpt-3.5-turbo"
                assert config.get("cache.enabled") is True


class TestYAMLConfiguration:
    """Test YAML configuration loading."""

    def test_load_from_yaml_file(self):
        """Test loading configuration from YAML file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yaml_file = Path(tmpdir) / ".s_tier.yaml"
            yaml_file.write_text("""
providers:
  openai:
    api_key: sk-yaml-test
    model: gpt-4
    max_tokens: 2000
    temperature: 0.8

cache:
  enabled: true
  type: redis
  ttl: 7200
""")
            
            config = ConfigManager()
            config.load_yaml(str(yaml_file))
            
            assert config.get("providers.openai.api_key") == "sk-yaml-test"
            assert config.get("providers.openai.model") == "gpt-4"
            assert config.get("providers.openai.max_tokens") == 2000
            assert config.get("providers.openai.temperature") == 0.8
            assert config.get("cache.enabled") is True
            assert config.get("cache.type") == "redis"
            assert config.get("cache.ttl") == 7200

    def test_yaml_auto_discovery(self):
        """Test automatic YAML file discovery."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yaml_file = Path(tmpdir) / ".s_tier.yaml"
            yaml_file.write_text("""
providers:
  openai:
    model: gpt-4-turbo
""")
            
            with patch.object(Path, "cwd", return_value=Path(tmpdir)):
                config = ConfigManager()
                config.reload()
                
                # Should find .s_tier.yaml in current directory
                assert config.get("providers.openai.model") == "gpt-4-turbo"


class TestHierarchicalOverrides:
    """Test hierarchical configuration override system."""

    @patch.dict(os.environ, {
        "S_TIER_PROVIDERS_OPENAI_MODEL": "gpt-4-from-env",
    }, clear=False)
    def test_environment_overrides_yaml(self):
        """Test that environment variables override YAML configuration."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yaml_file = Path(tmpdir) / "test_config.yaml"
            yaml_file.write_text("""
providers:
  openai:
    model: gpt-4-from-yaml
    max_tokens: 2000
""")
            
            config = ConfigManager()
            config.load_yaml(str(yaml_file))
            config._load_environment_variables()
            
            # Environment variable should override YAML
            assert config.get("providers.openai.model") == "gpt-4-from-env"
            # But other YAML values should remain
            assert config.get("providers.openai.max_tokens") == 2000

    def test_yaml_overrides_defaults(self):
        """Test that YAML configuration overrides defaults."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yaml_file = Path(tmpdir) / "test_config.yaml"
            yaml_file.write_text("""
providers:
  openai:
    model: gpt-4-from-yaml
""")
            
            config = ConfigManager()
            # Get default value
            default_model = config.get("providers.openai.model")
            
            # Load YAML
            config.load_yaml(str(yaml_file))
            
            # YAML should override default
            assert config.get("providers.openai.model") == "gpt-4-from-yaml"
            assert config.get("providers.openai.model") != default_model


class TestConfigurationAPI:
    """Test ConfigManager API methods."""

    def test_get_with_default(self):
        """Test get() with default value."""
        config = ConfigManager()
        value = config.get("nonexistent.key", default="default_value")
        assert value == "default_value"

    def test_get_nested_path(self):
        """Test get() with nested dot notation path."""
        config = ConfigManager()
        config.set("providers.openai.model", "gpt-4")
        
        assert config.get("providers.openai.model") == "gpt-4"

    def test_set_nested_path(self):
        """Test set() with nested dot notation path."""
        config = ConfigManager()
        config.set("custom.nested.value", "test")
        
        assert config.get("custom.nested.value") == "test"

    def test_set_overwrites_existing(self):
        """Test that set() overwrites existing values."""
        config = ConfigManager()
        config.set("test_key", "value1")
        assert config.get("test_key") == "value1"
        
        config.set("test_key", "value2")
        assert config.get("test_key") == "value2"

    def test_export_yaml(self):
        """Test export_yaml() method."""
        with tempfile.TemporaryDirectory() as tmpdir:
            export_file = Path(tmpdir) / "exported_config.yaml"
            
            config = ConfigManager()
            config.set("providers.openai.model", "gpt-4-turbo")
            config.set("cache.enabled", True)
            
            config.export_yaml(str(export_file))
            
            # Verify file was created
            assert export_file.exists()
            
            # Verify content can be loaded back
            content = export_file.read_text()
            assert "providers" in content
            assert "openai" in content

    def test_reload(self):
        """Test reload() method."""
        config = ConfigManager()
        config.set("test_key", "test_value")
        
        # Reload should reset to defaults + env + yaml
        config.reload()
        
        # Custom value should be gone
        assert config.get("test_key", default=None) is None

    def test_validate_success(self):
        """Test validate() with valid configuration."""
        config = ConfigManager()
        config.set("providers.openai.api_key", "sk-test")
        config.set("providers.openai.model", "gpt-4")
        
        # Should not raise exception
        try:
            config.validate()
            assert True
        except Exception as e:
            pytest.fail(f"validate() raised unexpected exception: {e}")


class TestDeepMerge:
    """Test deep dictionary merging functionality."""

    def test_deep_merge_simple(self):
        """Test deep merge with simple nested dicts."""
        config = ConfigManager()
        
        # Set base structure
        config.set("providers.openai.model", "gpt-4")
        config.set("providers.openai.max_tokens", 4000)
        
        # Merge new values
        new_config = {
            "providers": {
                "openai": {
                    "temperature": 0.7
                }
            }
        }
        result = config._deep_merge(config._config.model_dump(), new_config)
        
        # Verify merge result
        assert result["providers"]["openai"]["model"] == "gpt-4"
        assert result["providers"]["openai"]["max_tokens"] == 4000
        assert result["providers"]["openai"]["temperature"] == 0.7

    def test_deep_merge_overwrites_conflicts(self):
        """Test that deep merge overwrites conflicting values."""
        config = ConfigManager()
        
        config.set("providers.openai.model", "gpt-4")
        
        new_config = {
            "providers": {
                "openai": {
                    "model": "gpt-4-turbo"
                }
            }
        }
        result = config._deep_merge(config._config.model_dump(), new_config)
        
        # New value should overwrite old
        assert result["providers"]["openai"]["model"] == "gpt-4-turbo"


class TestEdgeCases:
    """Test edge cases and error handling."""

    def test_get_nonexistent_key_returns_none(self):
        """Test get() with nonexistent key returns None."""
        config = ConfigManager()
        value = config.get("nonexistent.key.path")
        assert value is None

    def test_get_nonexistent_key_with_default(self):
        """Test get() with nonexistent key returns default."""
        config = ConfigManager()
        value = config.get("nonexistent.key", default="default")
        assert value == "default"

    def test_set_empty_path(self):
        """Test set() with empty path."""
        config = ConfigManager()
        # Should handle gracefully
        config.set("", "value")

    def test_load_nonexistent_yaml(self):
        """Test load_yaml() with nonexistent file."""
        config = ConfigManager()
        # Should handle gracefully without crashing
        try:
            config.load_yaml("/nonexistent/path/config.yaml")
            # Should either succeed silently or log warning
            assert True
        except FileNotFoundError:
            # This is also acceptable behavior
            assert True

    def test_export_to_invalid_path(self):
        """Test export_yaml() with invalid path."""
        config = ConfigManager()
        with pytest.raises(Exception):
            config.export_yaml("/invalid/path/that/does/not/exist/config.yaml")


class TestIntegration:
    """Integration tests for complete workflows."""

    @patch.dict(os.environ, {
        "S_TIER_PROVIDERS_OPENAI_API_KEY": "sk-env-key",
    }, clear=False)
    def test_complete_configuration_workflow(self):
        """Test complete configuration workflow with all sources."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create YAML config
            yaml_file = Path(tmpdir) / ".s_tier.yaml"
            yaml_file.write_text("""
providers:
  openai:
    model: gpt-4-turbo
    max_tokens: 2000
  anthropic:
    model: claude-3-opus-20240229

cache:
  enabled: true
  type: redis
  ttl: 7200
""")
            
            # Create .env file
            env_file = Path(tmpdir) / ".env"
            env_file.write_text("S_TIER_CACHE_TTL=3600\n")
            
            with patch.object(Path, "cwd", return_value=Path(tmpdir)):
                config = ConfigManager()
                config.reload()
                
                # Environment variable should override YAML
                assert config.get("providers.openai.api_key") == "sk-env-key"
                
                # YAML values should load
                assert config.get("providers.openai.model") == "gpt-4-turbo"
                assert config.get("providers.openai.max_tokens") == 2000
                assert config.get("cache.enabled") is True
                assert config.get("cache.type") == "redis"
                
                # .env should override YAML for TTL
                assert config.get("cache.ttl") == 3600


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
