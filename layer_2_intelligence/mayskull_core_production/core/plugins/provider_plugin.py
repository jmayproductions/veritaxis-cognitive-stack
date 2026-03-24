"""
Provider Plugin Base Class

Base class for LLM provider plugins (e.g., Anthropic, OpenAI, Cohere).
"""

from typing import Any, Dict, List, Optional, AsyncIterator
from abc import abstractmethod
import logging

from .base import Plugin
from .types import PluginType, ProviderPluginProtocol

logger = logging.getLogger(__name__)


class ProviderPlugin(Plugin, ProviderPluginProtocol):
    """Base class for LLM provider plugins.
    
    Provider plugins wrap LLM APIs and provide unified interfaces for:
    - Text generation
    - Streaming generation
    - Text embeddings
    
    Subclasses must implement:
    - generate(): Synchronous text generation
    - generate_stream(): Streaming text generation
    - embed(): Text embedding generation (optional)
    """
    
    def __init__(self, manifest: Optional[Any] = None, config: Optional[Dict[str, Any]] = None):
        """Initialize provider plugin.
        
        Args:
            manifest: Plugin manifest (can be None for testing)
            config: Plugin configuration dict
        """
        if manifest is None:
            from .base import PluginManifest, PluginType as PT
            manifest = PluginManifest(
                name="test-provider",
                version="1.0.0",
                author="test",
                description="Test provider plugin",
                type=PT.PROVIDER,
                entry_point="test:TestProvider"
            )
        config = config or {}
        super().__init__(manifest, config)
        self._plugin_type = PluginType.PROVIDER
        
        # Provider-specific config
        self.api_key: Optional[str] = None
        self.base_url: Optional[str] = None
        self.default_model: Optional[str] = None
        self.timeout: int = 30
        self.max_retries: int = 3
        
    def validate_config(self, config: Optional[Dict[str, Any]] = None) -> None:
        """Validate provider configuration.
        
        Args:
            config: Configuration dict (optional, uses self.config if not provided)
        
        Raises:
            PluginConfigError: If configuration is invalid
        """
        if config is not None:
            self.config = config
        
        super().validate_config()
        
        # Extract provider config
        provider_config = self.config.get('provider', {})
        
        # API key (optional - may use env var)
        self.api_key = provider_config.get('api_key')
        
        # Base URL (optional - provider-specific default)
        self.base_url = provider_config.get('base_url')
        
        # Default model
        self.default_model = provider_config.get('default_model')
        
        # Timeout
        timeout = provider_config.get('timeout', 30)
        if not isinstance(timeout, int) or timeout <= 0:
            raise ValueError(f"timeout must be positive integer, got: {timeout}")
        self.timeout = timeout
        
        # Max retries
        max_retries = provider_config.get('max_retries', 3)
        if not isinstance(max_retries, int) or max_retries < 0:
            raise ValueError(f"max_retries must be non-negative integer, got: {max_retries}")
        self.max_retries = max_retries
        
        logger.debug(
            f"Provider config validated: model={self.default_model}, "
            f"timeout={self.timeout}s, retries={self.max_retries}"
        )
    
    @abstractmethod
    def generate(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs: Any
    ) -> str:
        """Generate text completion.
        
        Args:
            prompt: Input prompt
            model: Model name (uses default_model if None)
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum tokens to generate
            **kwargs: Additional provider-specific parameters
            
        Returns:
            Generated text
            
        Raises:
            PluginError: If generation fails
        """
        pass
    
    @abstractmethod
    async def generate_stream(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs: Any
    ) -> AsyncIterator[str]:
        """Generate text completion with streaming.
        
        Args:
            prompt: Input prompt
            model: Model name (uses default_model if None)
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum tokens to generate
            **kwargs: Additional provider-specific parameters
            
        Yields:
            Text chunks as they are generated
            
        Raises:
            PluginError: If generation fails
        """
        pass
    
    def embed(
        self,
        texts: List[str],
        model: Optional[str] = None,
        **kwargs: Any
    ) -> List[List[float]]:
        """Generate text embeddings.
        
        Optional method - not all providers support embeddings.
        
        Args:
            texts: List of texts to embed
            model: Embedding model name
            **kwargs: Additional provider-specific parameters
            
        Returns:
            List of embedding vectors
            
        Raises:
            NotImplementedError: If provider doesn't support embeddings
            PluginError: If embedding fails
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} does not support embeddings"
        )
    
    def get_available_models(self) -> List[str]:
        """Get list of available models from provider.
        
        Optional method for model discovery.
        
        Returns:
            List of model names
        """
        return []
    
    def get_model_info(self, model: str) -> Dict[str, Any]:
        """Get information about a specific model.
        
        Optional method for model introspection.
        
        Args:
            model: Model name
            
        Returns:
            Dict with model info (context_length, cost, etc.)
        """
        return {
            "model": model,
            "context_length": None,
            "cost_per_1k_tokens": None,
        }
    
    def _get_model(self, model: Optional[str]) -> str:
        """Get model name, falling back to default.
        
        Args:
            model: Requested model name
            
        Returns:
            Model name to use
            
        Raises:
            ValueError: If no model specified and no default
        """
        if model:
            return model
        if self.default_model:
            return self.default_model
        raise ValueError("No model specified and no default_model configured")
    
    def _prepare_request(
        self,
        prompt: str,
        model: str,
        temperature: float,
        max_tokens: Optional[int],
        **kwargs: Any
    ) -> Dict[str, Any]:
        """Prepare request parameters.
        
        Args:
            prompt: Input prompt
            model: Model name
            temperature: Sampling temperature
            max_tokens: Maximum tokens
            **kwargs: Additional parameters
            
        Returns:
            Request parameters dict
        """
        request = {
            "model": model,
            "prompt": prompt,
            "temperature": temperature,
        }
        
        if max_tokens is not None:
            request["max_tokens"] = max_tokens
        
        # Merge additional kwargs
        request.update(kwargs)
        
        return request
