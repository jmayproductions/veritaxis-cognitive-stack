"""
LLM Provider Abstractions for Graceful Degradation Engine

This module provides vendor-neutral interfaces for LLM providers,
enabling deterministic routing and fallback strategies without
cascading retries or vendor lock-in.

Key Design Principles:
- No automatic retries (deterministic behavior)
- Cost and latency awareness built-in
- Health checks without blocking
- Provider-agnostic interface
- Composable with GDE strategies

Example:
    >>> from gde.providers import OpenAIProvider, AnthropicProvider
    >>> from gde.router import LLMRouter
    >>> 
    >>> router = LLMRouter([
    ...     OpenAIProvider(api_key="..."),
    ...     AnthropicProvider(api_key="..."),
    ... ])
    >>> 
    >>> response = router.route("Explain AI", strategy=Strategy.SWITCH_MODEL)
"""

from gde.providers.base import LLMProvider, ProviderHealth, ProviderMetrics
from gde.providers.openai_provider import OpenAIProvider
from gde.providers.anthropic_provider import AnthropicProvider
from gde.providers.local_provider import LocalProvider

__all__ = [
    "LLMProvider",
    "ProviderHealth",
    "ProviderMetrics",
    "OpenAIProvider",
    "AnthropicProvider",
    "LocalProvider",
]
