"""
Base Provider Interface

Zero vendor lock-in provider abstraction for LLM routing.
All providers implement this interface, enabling deterministic
routing, cost-aware decisions, and health-aware fallbacks.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Dict, Any, Optional


class ProviderStatus(Enum):
    """Provider availability status"""
    AVAILABLE = "available"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"


@dataclass
class ProviderHealth:
    """Provider health snapshot"""
    status: ProviderStatus
    latency_ms: float
    error_rate: float
    last_check: float  # Unix timestamp
    message: Optional[str] = None


@dataclass
class ProviderMetrics:
    """Provider cost and capacity metrics"""
    cost_per_1k_input_tokens: float
    cost_per_1k_output_tokens: float
    max_context_tokens: int
    max_output_tokens: int
    requests_per_minute: int
    supports_streaming: bool = False
    supports_function_calling: bool = False


class LLMProvider(ABC):
    """
    Abstract base class for LLM providers.
    
    All providers must implement this interface to participate
    in GDE routing. No automatic retries - routing is deterministic
    based on health, cost, and strategy.
    
    Design Philosophy:
    - No hidden network calls in property access
    - Health checks are explicit and cacheable
    - Cost is transparent and queryable
    - Capabilities are declared upfront
    - Generate is the only I/O operation
    
    Example Implementation:
        >>> class MyProvider(LLMProvider):
        ...     name = "myprovider"
        ...     
        ...     def health(self) -> ProviderHealth:
        ...         return ProviderHealth(
        ...             status=ProviderStatus.AVAILABLE,
        ...             latency_ms=50.0,
        ...             error_rate=0.01,
        ...             last_check=time.time()
        ...         )
        ...     
        ...     def metrics(self) -> ProviderMetrics:
        ...         return ProviderMetrics(
        ...             cost_per_1k_input_tokens=0.01,
        ...             cost_per_1k_output_tokens=0.03,
        ...             max_context_tokens=128000,
        ...             max_output_tokens=4096,
        ...             requests_per_minute=500
        ...         )
        ...     
        ...     def generate(self, prompt: str, **kwargs) -> str:
        ...         return call_api(prompt, **kwargs)
    """
    
    # Provider identifier (must be unique)
    name: str
    
    @abstractmethod
    def health(self) -> ProviderHealth:
        """
        Get current provider health status.
        
        This should be fast (<100ms) and cacheable. Avoid blocking
        network calls. Use background health checks if needed.
        
        Returns:
            ProviderHealth with current status, latency, error rate
        """
        pass
    
    @abstractmethod
    def metrics(self) -> ProviderMetrics:
        """
        Get provider cost and capacity metrics.
        
        This should be instantaneous - return static configuration.
        Cost changes should trigger metric updates.
        
        Returns:
            ProviderMetrics with cost, limits, and capabilities
        """
        pass
    
    @abstractmethod
    def generate(
        self,
        prompt: str,
        max_tokens: Optional[int] = None,
        temperature: float = 0.7,
        **kwargs
    ) -> str:
        """
        Generate completion from prompt.
        
        This is the ONLY method that performs I/O. No automatic
        retries - if it fails, it fails. Router handles fallback.
        
        Args:
            prompt: Input text to generate from
            max_tokens: Maximum tokens to generate (None = provider default)
            temperature: Sampling temperature (0.0-1.0)
            **kwargs: Provider-specific parameters
            
        Returns:
            Generated text completion
            
        Raises:
            Exception: On any error (no automatic retries)
        """
        pass
    
    def available(self) -> bool:
        """
        Quick availability check.
        
        Default implementation checks health status. Override
        for faster checks if needed.
        
        Returns:
            True if provider is available (not UNAVAILABLE status)
        """
        health = self.health()
        return health.status != ProviderStatus.UNAVAILABLE
    
    def estimate_cost(
        self,
        input_tokens: int,
        output_tokens: int
    ) -> float:
        """
        Estimate cost for given token counts.
        
        Args:
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            
        Returns:
            Estimated cost in USD
        """
        metrics = self.metrics()
        input_cost = (input_tokens / 1000) * metrics.cost_per_1k_input_tokens
        output_cost = (output_tokens / 1000) * metrics.cost_per_1k_output_tokens
        return input_cost + output_cost
    
    def supports_context(self, tokens: int) -> bool:
        """
        Check if provider supports given context length.
        
        Args:
            tokens: Total context tokens (input + output)
            
        Returns:
            True if provider can handle this context size
        """
        metrics = self.metrics()
        return tokens <= metrics.max_context_tokens
    
    def __repr__(self) -> str:
        """String representation for debugging"""
        return f"<{self.__class__.__name__}: {self.name}>"
