"""
Tests for ProviderPlugin base class.
"""

import pytest
from typing import AsyncIterator
from mayskull.core.plugins.provider_plugin import ProviderPlugin
from mayskull.core.plugins.types import PluginType


class ConcreteProvider(ProviderPlugin):
    """Concrete implementation for testing."""
    
    def generate(self, prompt, model=None, temperature=0.7, max_tokens=None, **kwargs):
        return f"Response to: {prompt}"
    
    async def generate_stream(self, prompt, model=None, temperature=0.7, max_tokens=None, **kwargs):
        for word in ["Hello", " ", "World"]:
            yield word


@pytest.fixture
def provider():
    """Create a provider plugin instance."""
    return ConcreteProvider()


@pytest.fixture
def provider_config():
    """Create provider configuration."""
    return {
        "provider": {
            "api_key": "test-key",
            "base_url": "https://api.test.com",
            "default_model": "test-model",
            "timeout": 60,
            "max_retries": 5
        }
    }


class TestProviderInitialization:
    """Test provider initialization."""
    
    def test_init_default(self, provider):
        """Test default initialization."""
        assert provider._plugin_type == PluginType.PROVIDER
        assert provider.api_key is None
        assert provider.timeout == 30
        assert provider.max_retries == 3
    
    def test_init_with_config(self, provider_config):
        """Test initialization with config."""
        provider = ConcreteProvider(config=provider_config)
        provider.validate_config(provider_config)
        
        assert provider.api_key == "test-key"
        assert provider.base_url == "https://api.test.com"
        assert provider.default_model == "test-model"
        assert provider.timeout == 60
        assert provider.max_retries == 5


class TestProviderConfig:
    """Test provider configuration."""
    
    def test_validate_config(self, provider, provider_config):
        """Test config validation."""
        provider.validate_config(provider_config)
        
        assert provider.api_key == "test-key"
        assert provider.default_model == "test-model"
    
    def test_validate_config_invalid_timeout(self, provider):
        """Test validation with invalid timeout."""
        config = {"provider": {"timeout": -1}}
        
        with pytest.raises(ValueError, match="timeout must be positive"):
            provider.validate_config(config)
    
    def test_validate_config_invalid_retries(self, provider):
        """Test validation with invalid retries."""
        config = {"provider": {"max_retries": -1}}
        
        with pytest.raises(ValueError, match="max_retries must be non-negative"):
            provider.validate_config(config)


class TestProviderGenerate:
    """Test text generation."""
    
    def test_generate(self, provider):
        """Test text generation."""
        result = provider.generate("Test prompt")
        assert result == "Response to: Test prompt"
    
    def test_generate_with_model(self, provider):
        """Test generation with specific model."""
        result = provider.generate("Test", model="custom-model")
        assert "Test" in result
    
    @pytest.mark.asyncio
    async def test_generate_stream(self, provider):
        """Test streaming generation."""
        chunks = []
        async for chunk in provider.generate_stream("Test"):
            chunks.append(chunk)
        
        assert chunks == ["Hello", " ", "World"]


class TestProviderEmbed:
    """Test embedding generation."""
    
    def test_embed_not_implemented(self, provider):
        """Test embed raises NotImplementedError by default."""
        with pytest.raises(NotImplementedError, match="does not support embeddings"):
            provider.embed(["test text"])


class TestProviderHelpers:
    """Test provider helper methods."""
    
    def test_get_model_with_default(self, provider, provider_config):
        """Test getting model with default."""
        provider.validate_config(provider_config)
        
        model = provider._get_model(None)
        assert model == "test-model"
    
    def test_get_model_explicit(self, provider):
        """Test getting explicit model."""
        model = provider._get_model("explicit-model")
        assert model == "explicit-model"
    
    def test_get_model_no_default(self, provider):
        """Test getting model with no default."""
        with pytest.raises(ValueError, match="No model specified"):
            provider._get_model(None)
    
    def test_prepare_request(self, provider):
        """Test preparing request parameters."""
        request = provider._prepare_request(
            prompt="test",
            model="test-model",
            temperature=0.5,
            max_tokens=100,
            custom_param="value"
        )
        
        assert request["prompt"] == "test"
        assert request["model"] == "test-model"
        assert request["temperature"] == 0.5
        assert request["max_tokens"] == 100
        assert request["custom_param"] == "value"


class TestProviderOptionalMethods:
    """Test optional provider methods."""
    
    def test_get_available_models(self, provider):
        """Test getting available models."""
        models = provider.get_available_models()
        assert models == []
    
    def test_get_model_info(self, provider):
        """Test getting model info."""
        info = provider.get_model_info("test-model")
        
        assert info["model"] == "test-model"
        assert "context_length" in info
        assert "cost_per_1k_tokens" in info
