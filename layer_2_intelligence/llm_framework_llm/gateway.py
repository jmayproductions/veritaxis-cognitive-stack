"""
LLM Gateway - Unified Entry Point for All LLM Operations.

⚠️ DEPRECATED: This module is deprecated and will be removed in a future version.
Please use S_TIER_LLM_CORE.providers.gateway_enhanced instead.

This module provides a high-level API that integrates:
- Multi-provider LLM access (OpenAI, Anthropic, Google)
- Intelligent routing with cost/quality/latency optimization
- Budget tracking and alerts
- Security (PII detection, content moderation)
- Comprehensive audit trails

Extracted from: llm_logic/llm_gateway.py, llm_logic/intent_router.py
"""

from __future__ import annotations

import warnings
warnings.warn(
    "llm_framework.llm.gateway is deprecated. "
    "Use S_TIER_LLM_CORE.providers.gateway_enhanced instead. "
    "This module will be removed in a future version.",
    DeprecationWarning,
    stacklevel=2
)

import asyncio
import logging
import time
from dataclasses import dataclass, field
from typing import Any, AsyncIterator, Callable, Dict, List, Optional, Union
from enum import Enum

from .providers import (
    BaseProvider,
    OpenAIProvider,
    AnthropicProvider,
    GoogleProvider,
    Message,
    ProviderResponse,
    StreamChunk,
)
from .router import ModelRouter, RoutingStrategy, RouteDecision
from .cost_tracker import CostTracker, BudgetAlert
from .security import SecurityManager, SecurityCheckResult
from .audit import AuditTrail, AuditEvent

logger = logging.getLogger(__name__)


class GatewayError(Exception):
    """Base exception for gateway errors."""
    pass


class ProviderUnavailableError(GatewayError):
    """All configured providers are unavailable."""
    pass


class BudgetExceededError(GatewayError):
    """Request would exceed budget limits."""
    pass


class SecurityViolationError(GatewayError):
    """Request failed security checks."""
    pass


@dataclass
class GatewayConfig:
    """Configuration for LLM Gateway."""
    
    # Provider settings
    default_provider: str = "openai"
    default_model: str = "gpt-4o-mini"
    fallback_providers: List[str] = field(default_factory=lambda: ["anthropic", "google"])
    
    # Routing settings
    routing_strategy: RoutingStrategy = RoutingStrategy.BALANCED
    enable_auto_routing: bool = True
    
    # Cost settings
    enable_cost_tracking: bool = True
    budget_limit_daily: Optional[float] = None
    budget_limit_monthly: Optional[float] = None
    cost_alert_threshold: float = 0.8  # Alert at 80% of budget
    
    # Security settings
    enable_pii_detection: bool = True
    enable_content_moderation: bool = True
    block_on_security_failure: bool = True
    
    # Audit settings
    enable_audit_trail: bool = True
    audit_retention_days: int = 90
    
    # Performance settings
    max_retries: int = 3
    retry_delay: float = 1.0
    timeout: float = 60.0
    enable_caching: bool = True
    cache_ttl: int = 3600


@dataclass
class GatewayRequest:
    """Structured request to the LLM Gateway."""
    
    messages: List[Message]
    model: Optional[str] = None
    provider: Optional[str] = None
    
    # Generation parameters
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    stream: bool = False
    
    # Routing hints
    priority: str = "normal"  # low, normal, high, critical
    task_type: Optional[str] = None  # classification, generation, analysis, etc.
    quality_requirement: str = "standard"  # fast, standard, high
    
    # Context
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GatewayResponse:
    """Response from the LLM Gateway."""
    
    content: str
    provider: str
    model: str
    
    # Usage
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    cost: float
    
    # Timing
    latency_ms: float
    
    # Metadata
    request_id: str
    cached: bool = False
    fallback_used: bool = False
    security_flags: List[str] = field(default_factory=list)


class LLMGateway:
    """
    Unified gateway for all LLM operations.
    
    Provides:
    - Multi-provider abstraction with automatic failover
    - Intelligent model routing based on task requirements
    - Cost tracking with budget limits
    - Security checks (PII, content moderation)
    - Comprehensive audit trails
    
    Example:
        gateway = LLMGateway()
        
        response = await gateway.complete([
            Message(role="user", content="Explain quantum computing")
        ])
        
        print(f"Response: {response.content}")
        print(f"Cost: ${response.cost:.4f}")
    """
    
    def __init__(
        self,
        config: Optional[GatewayConfig] = None,
        providers: Optional[Dict[str, BaseProvider]] = None,
    ):
        self.config = config or GatewayConfig()
        self._providers = providers or self._init_default_providers()
        
        # Initialize components
        self._router = ModelRouter(strategy=self.config.routing_strategy)
        self._cost_tracker = CostTracker(
            daily_limit=self.config.budget_limit_daily,
            monthly_limit=self.config.budget_limit_monthly,
            alert_threshold=self.config.cost_alert_threshold,
        ) if self.config.enable_cost_tracking else None
        
        self._security = SecurityManager(
            enable_pii=self.config.enable_pii_detection,
            enable_moderation=self.config.enable_content_moderation,
        ) if (self.config.enable_pii_detection or self.config.enable_content_moderation) else None
        
        self._audit = AuditTrail(
            retention_days=self.config.audit_retention_days,
        ) if self.config.enable_audit_trail else None
        
        # Request counter for IDs
        self._request_counter = 0
        self._cache: Dict[str, GatewayResponse] = {}
        
        logger.info(f"LLM Gateway initialized with providers: {list(self._providers.keys())}")
    
    def _init_default_providers(self) -> Dict[str, BaseProvider]:
        """Initialize default providers."""
        return {
            "openai": OpenAIProvider(),
            "anthropic": AnthropicProvider(),
            "google": GoogleProvider(),
        }
    
    def _generate_request_id(self) -> str:
        """Generate unique request ID."""
        self._request_counter += 1
        return f"req_{int(time.time())}_{self._request_counter}"
    
    def _get_cache_key(self, request: GatewayRequest, model: str) -> str:
        """Generate cache key for request."""
        import hashlib
        content = str([m.content for m in request.messages]) + model + str(request.temperature)
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    async def complete(
        self,
        messages: Union[List[Message], List[Dict[str, str]]],
        model: Optional[str] = None,
        provider: Optional[str] = None,
        **kwargs,
    ) -> GatewayResponse:
        """
        Execute a completion request through the gateway.
        
        Args:
            messages: List of conversation messages
            model: Optional specific model to use
            provider: Optional specific provider to use
            **kwargs: Additional parameters (temperature, max_tokens, etc.)
        
        Returns:
            GatewayResponse with content and metadata
        
        Raises:
            ProviderUnavailableError: If no providers are available
            BudgetExceededError: If request would exceed budget
            SecurityViolationError: If security checks fail
        """
        # Normalize messages
        if messages and isinstance(messages[0], dict):
            messages = [Message(**m) for m in messages]
        
        # Build request
        request = GatewayRequest(
            messages=messages,
            model=model or self.config.default_model,
            provider=provider or self.config.default_provider,
            **kwargs,
        )
        
        request_id = self._generate_request_id()
        start_time = time.time()
        
        # Security checks
        if self._security:
            security_result = await self._security.check_request(request)
            if not security_result.passed and self.config.block_on_security_failure:
                if self._audit:
                    await self._audit.log(AuditEvent(
                        request_id=request_id,
                        event_type="security_blocked",
                        details={"flags": security_result.flags},
                    ))
                raise SecurityViolationError(f"Security check failed: {security_result.flags}")
        
        # Budget check
        if self._cost_tracker:
            estimated_cost = self._estimate_cost(request)
            if not await self._cost_tracker.can_afford(estimated_cost):
                if self._audit:
                    await self._audit.log(AuditEvent(
                        request_id=request_id,
                        event_type="budget_blocked",
                        details={"estimated_cost": estimated_cost},
                    ))
                raise BudgetExceededError("Request would exceed budget limit")
        
        # Check cache
        if self.config.enable_caching:
            cache_key = self._get_cache_key(request, request.model)
            if cache_key in self._cache:
                cached = self._cache[cache_key]
                cached.cached = True
                return cached
        
        # Route to appropriate model/provider
        if self.config.enable_auto_routing and not provider:
            route = await self._router.route(request)
            selected_provider = route.provider
            selected_model = route.model
        else:
            selected_provider = request.provider
            selected_model = request.model
        
        # Execute with retry and failover
        response = await self._execute_with_failover(
            request=request,
            request_id=request_id,
            provider=selected_provider,
            model=selected_model,
        )
        
        # Calculate latency
        latency_ms = (time.time() - start_time) * 1000
        response.latency_ms = latency_ms
        response.request_id = request_id
        
        # Track cost
        if self._cost_tracker:
            await self._cost_tracker.record_usage(
                provider=response.provider,
                model=response.model,
                prompt_tokens=response.prompt_tokens,
                completion_tokens=response.completion_tokens,
                cost=response.cost,
            )
        
        # Audit
        if self._audit:
            await self._audit.log(AuditEvent(
                request_id=request_id,
                event_type="completion",
                provider=response.provider,
                model=response.model,
                prompt_tokens=response.prompt_tokens,
                completion_tokens=response.completion_tokens,
                cost=response.cost,
                latency_ms=latency_ms,
            ))
        
        # Cache response
        if self.config.enable_caching:
            self._cache[cache_key] = response
        
        return response
    
    async def _execute_with_failover(
        self,
        request: GatewayRequest,
        request_id: str,
        provider: str,
        model: str,
    ) -> GatewayResponse:
        """Execute request with retry and provider failover."""
        providers_to_try = [provider] + [
            p for p in self.config.fallback_providers if p != provider
        ]
        
        last_error = None
        fallback_used = False
        
        for i, provider_name in enumerate(providers_to_try):
            if provider_name not in self._providers:
                continue
            
            provider_instance = self._providers[provider_name]
            current_model = model if i == 0 else self._get_default_model(provider_name)
            
            for attempt in range(self.config.max_retries):
                try:
                    response = await provider_instance.complete(
                        messages=request.messages,
                        model=current_model,
                        temperature=request.temperature,
                        max_tokens=request.max_tokens,
                    )
                    
                    # Calculate cost
                    cost = provider_instance.calculate_cost(
                        model=current_model,
                        prompt_tokens=response.prompt_tokens,
                        completion_tokens=response.completion_tokens,
                    )
                    
                    return GatewayResponse(
                        content=response.content,
                        provider=provider_name,
                        model=current_model,
                        prompt_tokens=response.prompt_tokens,
                        completion_tokens=response.completion_tokens,
                        total_tokens=response.prompt_tokens + response.completion_tokens,
                        cost=cost,
                        latency_ms=0,  # Set by caller
                        request_id=request_id,
                        fallback_used=fallback_used,
                    )
                    
                except Exception as e:
                    last_error = e
                    logger.warning(
                        f"Provider {provider_name} attempt {attempt + 1} failed: {e}"
                    )
                    if attempt < self.config.max_retries - 1:
                        await asyncio.sleep(self.config.retry_delay * (attempt + 1))
            
            fallback_used = True
            logger.info(f"Falling back from {provider_name} to next provider")
        
        raise ProviderUnavailableError(
            f"All providers failed. Last error: {last_error}"
        )
    
    def _get_default_model(self, provider: str) -> str:
        """Get default model for a provider."""
        defaults = {
            "openai": "gpt-4o-mini",
            "anthropic": "claude-3-haiku-20240307",
            "google": "gemini-1.5-flash",
        }
        return defaults.get(provider, "gpt-4o-mini")
    
    def _estimate_cost(self, request: GatewayRequest) -> float:
        """Estimate cost of request before execution."""
        # Rough estimate: 1 token per 4 characters
        total_chars = sum(len(m.content) for m in request.messages)
        estimated_tokens = total_chars // 4 + 500  # Add completion estimate
        
        # Use average cost
        return estimated_tokens * 0.00001  # Very rough estimate
    
    async def stream(
        self,
        messages: Union[List[Message], List[Dict[str, str]]],
        model: Optional[str] = None,
        provider: Optional[str] = None,
        **kwargs,
    ) -> AsyncIterator[StreamChunk]:
        """
        Stream completion response.
        
        Args:
            messages: List of conversation messages
            model: Optional specific model to use
            provider: Optional specific provider to use
            **kwargs: Additional parameters
        
        Yields:
            StreamChunk with incremental content
        """
        # Normalize messages
        if messages and isinstance(messages[0], dict):
            messages = [Message(**m) for m in messages]
        
        provider_name = provider or self.config.default_provider
        model_name = model or self.config.default_model
        
        if provider_name not in self._providers:
            raise ProviderUnavailableError(f"Provider {provider_name} not available")
        
        provider_instance = self._providers[provider_name]
        
        async for chunk in provider_instance.stream(
            messages=messages,
            model=model_name,
            **kwargs,
        ):
            yield chunk
    
    async def get_usage_stats(self) -> Dict[str, Any]:
        """Get current usage statistics."""
        if not self._cost_tracker:
            return {"tracking_enabled": False}
        
        return await self._cost_tracker.get_stats()
    
    async def get_audit_logs(
        self,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None,
        event_type: Optional[str] = None,
    ) -> List[AuditEvent]:
        """Get audit logs with optional filters."""
        if not self._audit:
            return []
        
        return await self._audit.query(
            start_time=start_time,
            end_time=end_time,
            event_type=event_type,
        )
    
    def add_provider(self, name: str, provider: BaseProvider) -> None:
        """Add a new provider to the gateway."""
        self._providers[name] = provider
        logger.info(f"Added provider: {name}")
    
    def remove_provider(self, name: str) -> None:
        """Remove a provider from the gateway."""
        if name in self._providers:
            del self._providers[name]
            logger.info(f"Removed provider: {name}")


# Convenience function for simple usage
async def complete(
    prompt: str,
    model: str = "gpt-4o-mini",
    **kwargs,
) -> str:
    """
    Simple completion function.
    
    Args:
        prompt: The prompt to complete
        model: Model to use
        **kwargs: Additional parameters
    
    Returns:
        The completion text
    """
    gateway = LLMGateway()
    response = await gateway.complete(
        messages=[Message(role="user", content=prompt)],
        model=model,
        **kwargs,
    )
    return response.content


__all__ = [
    "LLMGateway",
    "GatewayConfig",
    "GatewayRequest",
    "GatewayResponse",
    "GatewayError",
    "ProviderUnavailableError",
    "BudgetExceededError",
    "SecurityViolationError",
    "complete",
]
