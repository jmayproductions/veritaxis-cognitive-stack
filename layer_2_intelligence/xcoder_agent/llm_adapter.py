"""
🔌 XCODER LLM Stack Adapter
============================

Plugs XCODER into the universal LLM framework stack, enabling:
- Unified LLM provider interface (OpenAI, Anthropic, Ollama, etc.)
- Cost tracking and token management
- Rate limiting and retry logic
- Caching and optimization
- Standardized error handling

This adapter makes XCODER compatible with the broader framework ecosystem.
"""

from typing import Optional, Dict, Any, Callable, List
from dataclasses import dataclass, field
from pathlib import Path
from datetime import datetime
import logging
import os
import sys

# Add parent directory to path for framework imports
parent_path = Path(__file__).parent.parent
if str(parent_path) not in sys.path:
    sys.path.insert(0, str(parent_path))

logger = logging.getLogger(__name__)


# =============================================================================
# LLM ADAPTER
# =============================================================================

@dataclass
class LLMConfig:
    """LLM configuration"""
    provider: str = "openai"  # openai, anthropic, ollama, mock
    model: str = "gpt-4"
    api_key: Optional[str] = None
    max_tokens: int = 4096
    temperature: float = 0.1
    timeout: int = 60
    max_retries: int = 3
    cache_enabled: bool = True
    cost_tracking_enabled: bool = True
    
    def __post_init__(self):
        """Load from environment if not provided"""
        if not self.api_key:
            if self.provider == "openai":
                self.api_key = os.getenv("OPENAI_API_KEY")
            elif self.provider == "anthropic":
                self.api_key = os.getenv("ANTHROPIC_API_KEY")


@dataclass
class LLMResponse:
    """LLM response with metadata"""
    content: str
    provider: str
    model: str
    tokens_used: int = 0
    cost: float = 0.0
    latency: float = 0.0
    cached: bool = False
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "content": self.content,
            "provider": self.provider,
            "model": self.model,
            "tokens_used": self.tokens_used,
            "cost": self.cost,
            "latency": self.latency,
            "cached": self.cached,
            "timestamp": self.timestamp.isoformat()
        }


class LLMStackAdapter:
    """
    Adapter to connect XCODER to the LLM framework stack.
    
    Provides a unified interface for LLM operations with:
    - Multiple provider support
    - Token and cost tracking
    - Caching and optimization
    - Error handling and retry logic
    - Compatibility with framework utilities
    
    Example:
        >>> adapter = LLMStackAdapter(config=LLMConfig(provider="openai"))
        >>> response = adapter.complete("Translate this code to Swift...")
        >>> print(response.content)
    """
    
    def __init__(self, config: Optional[LLMConfig] = None):
        """
        Initialize adapter with configuration.
        
        Args:
            config: LLM configuration (uses defaults if None)
        """
        self.config = config or LLMConfig()
        self._client = None
        self._cache: Dict[str, LLMResponse] = {}
        self._stats = {
            "requests": 0,
            "cache_hits": 0,
            "total_tokens": 0,
            "total_cost": 0.0
        }
        
        # Try to import LLM framework components (optional)
        self._llm_framework_available = self._check_llm_framework()
        
        logger.info(f"LLM Adapter initialized: {self.config.provider} / {self.config.model}")
    
    def _check_llm_framework(self) -> bool:
        """Check if LLM framework is available"""
        try:
            # Try importing from parent framework directory
            from llm_framework.core.exceptions import LLMFrameworkException
            from llm_framework.modules.observability.cost_tracking import ModelProvider
            logger.info("✅ LLM Framework detected - enhanced features enabled")
            return True
        except ImportError:
            logger.info("ℹ️  LLM Framework not detected - using standalone mode")
            return False
    
    def _init_client(self):
        """Initialize LLM provider client"""
        if self._client is not None:
            return
        
        provider = self.config.provider.lower()
        
        if provider == "openai":
            try:
                from openai import OpenAI
                self._client = OpenAI(
                    api_key=self.config.api_key,
                    timeout=self.config.timeout
                )
                logger.info("OpenAI client initialized")
            except ImportError:
                raise ImportError("OpenAI package not installed. Run: pip install openai")
        
        elif provider == "anthropic":
            try:
                from anthropic import Anthropic
                self._client = Anthropic(
                    api_key=self.config.api_key,
                    timeout=self.config.timeout
                )
                logger.info("Anthropic client initialized")
            except ImportError:
                raise ImportError("Anthropic package not installed. Run: pip install anthropic")
        
        elif provider == "ollama":
            try:
                import ollama
                self._client = ollama
                logger.info("Ollama client initialized")
            except ImportError:
                raise ImportError("Ollama package not installed. Run: pip install ollama")
        
        elif provider == "mock":
            self._client = MockLLMClient()
            logger.info("Mock LLM client initialized")
        
        else:
            raise ValueError(f"Unsupported provider: {provider}")
    
    def complete(self, prompt: str, **kwargs) -> LLMResponse:
        """
        Complete a prompt using the configured LLM provider.
        
        Args:
            prompt: The prompt to complete
            **kwargs: Additional provider-specific options
        
        Returns:
            LLMResponse with content and metadata
        """
        import time
        start_time = time.time()
        
        # Check cache
        if self.config.cache_enabled:
            cache_key = f"{self.config.provider}:{self.config.model}:{hash(prompt)}"
            if cache_key in self._cache:
                cached_response = self._cache[cache_key]
                cached_response.cached = True
                self._stats["cache_hits"] += 1
                logger.debug(f"Cache hit for prompt hash: {hash(prompt)}")
                return cached_response
        
        # Initialize client if needed
        self._init_client()
        
        # Make request with retry logic
        response_text = ""
        tokens_used = 0
        cost = 0.0
        
        for attempt in range(self.config.max_retries):
            try:
                provider = self.config.provider.lower()
                
                if provider == "openai":
                    response = self._client.chat.completions.create(
                        model=self.config.model,
                        messages=[{"role": "user", "content": prompt}],
                        temperature=self.config.temperature,
                        max_tokens=kwargs.get("max_tokens", self.config.max_tokens),
                    )
                    response_text = response.choices[0].message.content
                    tokens_used = response.usage.total_tokens if response.usage else 0
                    cost = self._estimate_cost(tokens_used, provider)
                
                elif provider == "anthropic":
                    response = self._client.messages.create(
                        model=self.config.model,
                        max_tokens=kwargs.get("max_tokens", self.config.max_tokens),
                        messages=[{"role": "user", "content": prompt}],
                        temperature=self.config.temperature,
                    )
                    response_text = response.content[0].text
                    tokens_used = response.usage.input_tokens + response.usage.output_tokens
                    cost = self._estimate_cost(tokens_used, provider)
                
                elif provider == "ollama":
                    response = self._client.generate(
                        model=self.config.model,
                        prompt=prompt,
                    )
                    response_text = response['response']
                    tokens_used = 0  # Ollama doesn't report tokens
                    cost = 0.0
                
                elif provider == "mock":
                    response_text = self._client.generate(prompt)
                    tokens_used = len(prompt.split()) * 2
                    cost = 0.0
                
                break  # Success
                
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                if attempt == self.config.max_retries - 1:
                    raise RuntimeError(f"LLM request failed after {self.config.max_retries} attempts: {e}")
                time.sleep(2 ** attempt)  # Exponential backoff
        
        # Build response
        latency = time.time() - start_time
        llm_response = LLMResponse(
            content=response_text,
            provider=self.config.provider,
            model=self.config.model,
            tokens_used=tokens_used,
            cost=cost,
            latency=latency,
            cached=False
        )
        
        # Update cache and stats
        if self.config.cache_enabled:
            self._cache[cache_key] = llm_response
        
        self._stats["requests"] += 1
        self._stats["total_tokens"] += tokens_used
        self._stats["total_cost"] += cost
        
        logger.debug(
            f"LLM request completed: {tokens_used} tokens, "
            f"${cost:.4f}, {latency:.2f}s"
        )
        
        return llm_response
    
    def _estimate_cost(self, tokens: int, provider: str) -> float:
        """Estimate cost based on tokens and provider"""
        # Rough cost estimates (per 1K tokens)
        costs = {
            "openai": {
                "gpt-4": 0.03,
                "gpt-4-turbo": 0.01,
                "gpt-3.5-turbo": 0.002,
            },
            "anthropic": {
                "claude-3-opus": 0.015,
                "claude-3-sonnet": 0.003,
                "claude-3-haiku": 0.00025,
            }
        }
        
        provider_costs = costs.get(provider, {})
        model_cost = provider_costs.get(self.config.model, 0.01)  # Default
        
        return (tokens / 1000.0) * model_cost
    
    def get_function(self) -> Callable[[str], str]:
        """
        Get a simple callable function for LLM completion.
        
        This is compatible with the XCODER translator's llm_func parameter.
        
        Returns:
            Function that takes a prompt and returns string response
        
        Example:
            >>> adapter = LLMStackAdapter()
            >>> llm_func = adapter.get_function()
            >>> translator = CodeTranslator(llm_func=llm_func)
        """
        def llm_func(prompt: str) -> str:
            response = self.complete(prompt)
            return response.content
        
        return llm_func
    
    def get_stats(self) -> Dict[str, Any]:
        """Get usage statistics"""
        cache_rate = 0.0
        if self._stats["requests"] > 0:
            cache_rate = self._stats["cache_hits"] / (
                self._stats["requests"] + self._stats["cache_hits"]
            )
        
        return {
            **self._stats,
            "cache_rate": cache_rate,
            "cache_size": len(self._cache),
            "provider": self.config.provider,
            "model": self.config.model
        }
    
    def clear_cache(self):
        """Clear the response cache"""
        self._cache.clear()
        logger.info("Cache cleared")
    
    def reset_stats(self):
        """Reset usage statistics"""
        self._stats = {
            "requests": 0,
            "cache_hits": 0,
            "total_tokens": 0,
            "total_cost": 0.0
        }
        logger.info("Stats reset")


class MockLLMClient:
    """Mock LLM client for testing without API calls"""
    
    def generate(self, prompt: str) -> str:
        """Generate mock response"""
        if "swift" in prompt.lower() or "translate" in prompt.lower():
            return """
func exampleFunction() {
    let result = "Translated by mock LLM"
    print(result)
}
"""
        return f"Mock response for: {prompt[:50]}..."


# =============================================================================
# UNIVERSAL ADAPTER REGISTRATION
# =============================================================================

try:
    from adapter import BaseAdapter, AdapterMetadata
    
    class XcoderLLMAdapter(BaseAdapter[str]):
        """
        Universal adapter for XCODER in the framework registry.
        
        Allows XCODER to be discovered and used by other frameworks.
        """
        
        def __init__(self):
            super().__init__(AdapterMetadata(
                name="XcoderLLMAdapter",
                version="1.0.0",
                source_format="code",
                target_format="swift",
                supported_types=["python", "csharp", "java", "cpp"],
                description="Windows-to-iOS/macOS code translation with LLM assistance"
            ))
            self.llm_adapter = None
        
        def convert(self, data: Any) -> str:
            """Convert source code to Swift"""
            from .translator import CodeTranslator
            
            if self.llm_adapter is None:
                self.llm_adapter = LLMStackAdapter()
            
            translator = CodeTranslator(
                source_lang="python",  # Auto-detect in real use
                target_lang="swift",
                llm_func=self.llm_adapter.get_function()
            )
            
            return translator.translate(data)
        
        def supports(self, data_type: str) -> bool:
            return data_type in self.metadata.supported_types
        
        def get_metadata(self) -> Dict[str, Any]:
            return self.metadata.to_dict()
    
    logger.info("✅ Universal adapter registration available")
    
except ImportError:
    logger.info("ℹ️  Universal adapter not registered (adapter.py not found)")
    XcoderLLMAdapter = None


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def create_llm_adapter(
    provider: str = "openai",
    model: Optional[str] = None,
    api_key: Optional[str] = None,
    **kwargs
) -> LLMStackAdapter:
    """
    Create an LLM adapter with simplified configuration.
    
    Args:
        provider: LLM provider (openai, anthropic, ollama, mock)
        model: Model name (uses provider default if None)
        api_key: API key (uses environment if None)
        **kwargs: Additional configuration options
    
    Returns:
        Configured LLMStackAdapter
    
    Example:
        >>> adapter = create_llm_adapter("openai", "gpt-4")
        >>> response = adapter.complete("Translate to Swift...")
    """
    # Set default model per provider
    if model is None:
        defaults = {
            "openai": "gpt-4",
            "anthropic": "claude-3-sonnet-20240229",
            "ollama": "llama2",
            "mock": "mock-model"
        }
        model = defaults.get(provider, "gpt-4")
    
    config = LLMConfig(
        provider=provider,
        model=model,
        api_key=api_key,
        **kwargs
    )
    
    return LLMStackAdapter(config=config)


def get_llm_function(
    provider: str = "openai",
    model: Optional[str] = None,
    api_key: Optional[str] = None
) -> Callable[[str], str]:
    """
    Get a simple LLM function for quick integration.
    
    Args:
        provider: LLM provider
        model: Model name
        api_key: API key
    
    Returns:
        Function that takes prompt and returns string
    
    Example:
        >>> llm_func = get_llm_function("openai")
        >>> translator = CodeTranslator(llm_func=llm_func)
    """
    adapter = create_llm_adapter(provider, model, api_key)
    return adapter.get_function()


# =============================================================================
# EXPORTS
# =============================================================================

__all__ = [
    "LLMConfig",
    "LLMResponse",
    "LLMStackAdapter",
    "MockLLMClient",
    "XcoderLLMAdapter",
    "create_llm_adapter",
    "get_llm_function",
]
