"""
LLM Router with Strategy-Aware Routing

Deterministic LLM routing integrated with Graceful Degradation Engine.
No cascading retries, no cost explosions, no vendor lock-in.

This is how real platforms do AI reliability.
"""

import time
from typing import List, Optional, Dict, Any
from enum import Enum

from gde.providers.base import LLMProvider, ProviderStatus
from gde.config import StrategyType
from gde.audit import audit_log, audit_metric


class RoutingPolicy(Enum):
    """Routing policy for provider selection"""
    LOWEST_COST = "lowest_cost"
    LOWEST_LATENCY = "lowest_latency"
    HIGHEST_CONTEXT = "highest_context"
    ROUND_ROBIN = "round_robin"
    FAILOVER = "failover"


class LLMRouter:
    """
    Strategy-aware LLM router for graceful degradation.
    
    Key Features:
    - Zero cascading retries (fail fast, route deterministically)
    - Cost-aware routing (prevent cost explosions)
    - Health-aware fallback (deterministic provider selection)
    - Strategy integration (GDE strategies drive routing decisions)
    - Full auditability (every routing decision logged)
    
    Design Philosophy:
    - Routing is deterministic, not reactive
    - Strategies are enforced, not suggested
    - Failures are terminal, not retried
    - Providers are stateless, health is cached
    - Audit logs capture full decision context
    
    Example:
        >>> from gde import GracefulDegradationEngine
        >>> from gde.router import LLMRouter
        >>> from gde.providers import OpenAIProvider, AnthropicProvider
        >>> 
        >>> engine = GracefulDegradationEngine(config)
        >>> router = LLMRouter([
        ...     OpenAIProvider(api_key="..."),
        ...     AnthropicProvider(api_key="..."),
        ... ])
        >>> 
        >>> signals = collect_signals()
        >>> decision = engine.evaluate(signals)
        >>> 
        >>> if decision.action == "hard_stop":
        ...     return 503, "Service unavailable"
        >>> 
        >>> response = router.route(
        ...     prompt="Explain AI",
        ...     strategy=decision.strategy
        ... )
    """
    
    def __init__(
        self,
        providers: List[LLMProvider],
        default_policy: RoutingPolicy = RoutingPolicy.LOWEST_COST
    ):
        """
        Initialize router with providers.
        
        Args:
            providers: List of LLM providers (order matters for FAILOVER)
            default_policy: Default routing policy when no strategy specified
        """
        if not providers:
            raise ValueError("At least one provider required")
        
        self.providers = providers
        self.default_policy = default_policy
        self._round_robin_index = 0
        
        audit_log("router_initialized", {
            "providers": [p.name for p in providers],
            "default_policy": default_policy.value
        })
    
    def route(
        self,
        prompt: str,
        strategy: Optional[StrategyType] = None,
        max_tokens: Optional[int] = None,
        temperature: float = 0.7,
        estimated_output_tokens: int = 500,
        **kwargs
    ) -> str:
        """
        Route request to appropriate provider based on strategy.
        
        This is the main entry point. It:
        1. Validates hard stop enforcement (fail-secure)
        2. Filters available providers
        3. Applies strategy-specific routing logic
        4. Selects optimal provider
        5. Executes generation (no retries)
        6. Audits decision and result
        
        Args:
            prompt: Input text to generate from
            strategy: GDE strategy to enforce (None = default routing)
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            estimated_output_tokens: Estimated output size (for cost calculation)
            **kwargs: Provider-specific parameters
            
        Returns:
            Generated text from selected provider
            
        Raises:
            RuntimeError: On hard stop or no available providers
            Exception: On provider generation failure (no automatic retry)
        """
        start_time = time.time()
        
        audit_log("router_invoked", {
            "strategy": strategy.value if strategy else "none",
            "prompt_length": len(prompt),
            "max_tokens": max_tokens,
            "temperature": temperature
        })
        
        # HARD STOP enforcement (fail-secure)
        if strategy == StrategyType.HARD_STOP:
            audit_log("router_hard_stop", {"reason": "strategy_enforced"})
            raise RuntimeError("Hard stop enforced - all providers unavailable")
        
        # Get available providers
        available = self._get_available_providers()
        
        if not available:
            audit_log("router_no_providers", {"total_providers": len(self.providers)})
            raise RuntimeError("No LLM providers available")
        
        # Strategy-driven provider selection
        provider = self._select_provider(
            available,
            strategy,
            prompt,
            estimated_output_tokens
        )
        
        audit_log("router_selected", {
            "provider": provider.name,
            "strategy": strategy.value if strategy else "default",
            "available_count": len(available)
        })
        
        # Apply strategy modifications
        modified_prompt = self._apply_strategy_modifications(
            prompt,
            strategy,
            provider
        )
        
        # Execute generation (no automatic retries)
        try:
            response = provider.generate(
                modified_prompt,
                max_tokens=max_tokens,
                temperature=temperature,
                **kwargs
            )
            
            duration_ms = (time.time() - start_time) * 1000
            
            audit_log("router_success", {
                "provider": provider.name,
                "duration_ms": duration_ms,
                "response_length": len(response)
            })
            
            audit_metric("router_request_duration_ms", duration_ms, {
                "provider": provider.name,
                "strategy": strategy.value if strategy else "default"
            })
            
            return response
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            
            audit_log("router_failure", {
                "provider": provider.name,
                "error": str(e),
                "duration_ms": duration_ms
            })
            
            audit_metric("router_failures_total", 1, {
                "provider": provider.name,
                "error_type": type(e).__name__
            })
            
            # NO AUTOMATIC RETRY - fail fast
            raise
    
    def _get_available_providers(self) -> List[LLMProvider]:
        """Get providers that are currently available"""
        available = []
        
        for provider in self.providers:
            health = provider.health()
            
            if health.status != ProviderStatus.UNAVAILABLE:
                available.append(provider)
            else:
                audit_log("provider_unavailable", {
                    "provider": provider.name,
                    "reason": health.message
                })
        
        return available
    
    def _select_provider(
        self,
        available: List[LLMProvider],
        strategy: Optional[StrategyType],
        prompt: str,
        estimated_output_tokens: int
    ) -> LLMProvider:
        """
        Select optimal provider based on strategy.
        
        Strategy mapping:
        - SWITCH_MODEL → Lowest cost provider
        - TRUNCATE_CONTEXT → Highest context provider
        - REDUCE_OUTPUT → Provider with sufficient output capacity
        - CACHE_RESPONSE → Lowest latency provider
        - DEFER_BACKGROUND → Highest throughput provider
        - None → Default policy
        """
        # Strategy-specific routing
        if strategy == StrategyType.MODEL_SWITCH_FALLBACK:
            # Route to lowest cost provider
            return min(
                available,
                key=lambda p: p.metrics().cost_per_1k_input_tokens
            )
        
        elif strategy == StrategyType.CONTEXT_TRUNCATE:
            # Route to highest context provider
            return max(
                available,
                key=lambda p: p.metrics().max_context_tokens
            )
        
        elif strategy == StrategyType.OUTPUT_LENGTH_REDUCE:
            # Route to provider with sufficient output capacity
            # Prefer lower cost among providers with enough capacity
            sufficient = [
                p for p in available
                if p.metrics().max_output_tokens >= estimated_output_tokens
            ]
            
            if sufficient:
                return min(
                    sufficient,
                    key=lambda p: p.metrics().cost_per_1k_output_tokens
                )
            else:
                # Fallback: highest output capacity
                return max(
                    available,
                    key=lambda p: p.metrics().max_output_tokens
                )
        
        elif strategy == StrategyType.CACHE_STALE:
            # Route to lowest latency provider
            return min(
                available,
                key=lambda p: p.health().latency_ms
            )
        
        elif strategy == StrategyType.LATENCY_QUEUE:
            # Route to highest throughput provider
            return max(
                available,
                key=lambda p: p.metrics().requests_per_minute
            )
        
        else:
            # Default policy routing
            return self._apply_default_policy(available)
    
    def _apply_default_policy(
        self,
        available: List[LLMProvider]
    ) -> LLMProvider:
        """Apply default routing policy"""
        if self.default_policy == RoutingPolicy.LOWEST_COST:
            return min(
                available,
                key=lambda p: p.metrics().cost_per_1k_input_tokens
            )
        
        elif self.default_policy == RoutingPolicy.LOWEST_LATENCY:
            return min(
                available,
                key=lambda p: p.health().latency_ms
            )
        
        elif self.default_policy == RoutingPolicy.HIGHEST_CONTEXT:
            return max(
                available,
                key=lambda p: p.metrics().max_context_tokens
            )
        
        elif self.default_policy == RoutingPolicy.ROUND_ROBIN:
            provider = available[self._round_robin_index % len(available)]
            self._round_robin_index += 1
            return provider
        
        else:  # FAILOVER
            # Return first available provider (order matters)
            return available[0]
    
    def _apply_strategy_modifications(
        self,
        prompt: str,
        strategy: Optional[StrategyType],
        provider: LLMProvider
    ) -> str:
        """
        Apply strategy-specific prompt modifications.
        
        Note: Most strategies are enforced by routing, but some
        require prompt modifications (like context truncation).
        """
        if strategy == StrategyType.CONTEXT_TRUNCATE:
            # Truncate to provider's max context
            max_context = provider.metrics().max_context_tokens
            
            # Rough token estimation: 4 chars per token
            estimated_tokens = len(prompt) // 4
            
            if estimated_tokens > max_context:
                # Truncate prompt (keep first part)
                target_chars = max_context * 4
                truncated = prompt[:target_chars]
                
                audit_log("router_truncated_prompt", {
                    "original_tokens": estimated_tokens,
                    "max_context": max_context,
                    "truncated_tokens": max_context
                })
                
                return truncated
        
        return prompt
    
    def get_provider_stats(self) -> List[Dict[str, Any]]:
        """
        Get current status of all providers.
        
        Useful for observability and debugging.
        
        Returns:
            List of provider stats with health, metrics, and status
        """
        stats = []
        
        for provider in self.providers:
            health = provider.health()
            metrics = provider.metrics()
            
            stats.append({
                "name": provider.name,
                "available": health.status != ProviderStatus.UNAVAILABLE,
                "status": health.status.value,
                "latency_ms": health.latency_ms,
                "error_rate": health.error_rate,
                "cost_per_1k_input": metrics.cost_per_1k_input_tokens,
                "cost_per_1k_output": metrics.cost_per_1k_output_tokens,
                "max_context": metrics.max_context_tokens,
                "max_output": metrics.max_output_tokens,
                "last_check": health.last_check
            })
        
        return stats
