# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Provider Gateway
# ═══════════════════════════════════════════════════════════════════════════════
# Unified gateway for routing requests to multiple LLM providers with
# automatic failover, load balancing, and smart routing.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
import random
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, AsyncIterator, ClassVar, Dict, List, Optional, Set

from ..core import (
    BaseModule,
    BaseProvider,
    ChatRequest,
    ChatResponse,
    StreamChunk,
    ExecutionContext,
    Result,
    Ok,
    Err,
    ProviderError,
    ProviderUnavailableError,
    ModuleStatus,
)


# ═══════════════════════════════════════════════════════════════════════════════
# ROUTING STRATEGIES
# ═══════════════════════════════════════════════════════════════════════════════

class RoutingStrategy(Enum):
    """Strategy for routing requests to providers."""
    PRIORITY = auto()       # Use first available provider in priority order
    ROUND_ROBIN = auto()    # Distribute evenly across providers
    RANDOM = auto()         # Random selection
    LEAST_LATENCY = auto()  # Route to provider with lowest average latency
    LEAST_COST = auto()     # Route to cheapest provider
    CAPABILITY = auto()     # Route based on required capabilities


@dataclass
class ProviderRoute:
    """Configuration for a provider in the gateway."""
    provider: BaseProvider
    priority: int = 0
    weight: float = 1.0
    max_concurrent: int = 100
    enabled: bool = True
    capabilities: Set[str] = field(default_factory=set)


@dataclass
class RouteMetrics:
    """Metrics for a provider route."""
    request_count: int = 0
    success_count: int = 0
    error_count: int = 0
    total_latency_ms: float = 0.0
    active_requests: int = 0
    last_error: Optional[datetime] = None
    
    @property
    def success_rate(self) -> float:
        if self.request_count == 0:
            return 1.0
        return self.success_count / self.request_count
    
    @property
    def average_latency_ms(self) -> float:
        if self.success_count == 0:
            return 0.0
        return self.total_latency_ms / self.success_count


# ═══════════════════════════════════════════════════════════════════════════════
# MODEL ROUTER
# ═══════════════════════════════════════════════════════════════════════════════

class ModelRouter:
    """
    Routes model requests to appropriate providers.
    
    Maps model names to provider instances based on:
    - Explicit model-to-provider mappings
    - Provider capability matching
    - Model name prefixes
    """
    
    # Default model prefixes to provider names
    MODEL_PREFIXES = {
        "gpt-": "openai",
        "o1": "openai",
        "claude": "anthropic",
        "gemini": "google",
    }
    
    def __init__(self):
        self._model_mappings: Dict[str, str] = {}
        self._providers: Dict[str, BaseProvider] = {}
    
    def register_provider(self, name: str, provider: BaseProvider) -> None:
        """Register a provider with a name."""
        self._providers[name] = provider
    
    def map_model(self, model: str, provider_name: str) -> None:
        """Map a specific model to a provider."""
        self._model_mappings[model] = provider_name
    
    def get_provider(self, model: str) -> Optional[BaseProvider]:
        """Get the provider for a model."""
        # Check explicit mapping
        if model in self._model_mappings:
            provider_name = self._model_mappings[model]
            return self._providers.get(provider_name)
        
        # Check prefixes
        for prefix, provider_name in self.MODEL_PREFIXES.items():
            if model.startswith(prefix):
                return self._providers.get(provider_name)
        
        # Default to first provider
        if self._providers:
            return next(iter(self._providers.values()))
        
        return None


# ═══════════════════════════════════════════════════════════════════════════════
# PROVIDER GATEWAY
# ═══════════════════════════════════════════════════════════════════════════════

class ProviderGateway(BaseModule[ChatRequest, ChatResponse]):
    """
    Unified gateway for multiple LLM providers.
    
    Features:
    - Multiple routing strategies
    - Automatic failover
    - Load balancing
    - Rate limit pooling
    - Unified metrics
    
    Example:
        gateway = ProviderGateway(
            strategy=RoutingStrategy.PRIORITY,
            failover_enabled=True,
        )
        gateway.add_provider(openai_provider, priority=1)
        gateway.add_provider(anthropic_provider, priority=2)
        
        async with gateway.lifecycle() as g:
            response = await g.execute(request, context)
    """
    
    MODULE_NAME: ClassVar[str] = "ProviderGateway"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"gateway", "llm", "chat"}
    
    def __init__(
        self,
        strategy: RoutingStrategy = RoutingStrategy.PRIORITY,
        failover_enabled: bool = True,
        max_failover_attempts: int = 3,
        **kwargs,
    ):
        """
        Initialize the gateway.
        
        Args:
            strategy: Routing strategy
            failover_enabled: Enable automatic failover
            max_failover_attempts: Maximum failover attempts
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._strategy = strategy
        self._failover_enabled = failover_enabled
        self._max_failover_attempts = max_failover_attempts
        
        self._routes: Dict[str, ProviderRoute] = {}
        self._route_metrics: Dict[str, RouteMetrics] = {}
        self._router = ModelRouter()
        
        # Round-robin state
        self._rr_index = 0
        self._rr_lock = asyncio.Lock()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # PROVIDER MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════════
    
    def add_provider(
        self,
        provider: BaseProvider,
        priority: int = 0,
        weight: float = 1.0,
        capabilities: Optional[Set[str]] = None,
    ) -> None:
        """
        Add a provider to the gateway.
        
        Args:
            provider: The provider to add
            priority: Priority (lower = higher priority)
            weight: Weight for load balancing
            capabilities: Additional capabilities
        """
        route = ProviderRoute(
            provider=provider,
            priority=priority,
            weight=weight,
            capabilities=capabilities or provider.PROVIDED_CAPABILITIES.copy(),
        )
        
        self._routes[provider.module_id] = route
        self._route_metrics[provider.module_id] = RouteMetrics()
        self._router.register_provider(provider.provider_name, provider)
        
        self._logger.info(f"Added provider {provider.provider_name} (id={provider.module_id})")
    
    def remove_provider(self, provider_id: str) -> bool:
        """Remove a provider from the gateway."""
        if provider_id in self._routes:
            del self._routes[provider_id]
            del self._route_metrics[provider_id]
            return True
        return False
    
    def get_provider(self, provider_id: str) -> Optional[BaseProvider]:
        """Get a provider by ID."""
        route = self._routes.get(provider_id)
        return route.provider if route else None
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ROUTING
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _select_provider(
        self,
        request: ChatRequest,
        excluded: Optional[Set[str]] = None,
    ) -> Optional[BaseProvider]:
        """Select a provider based on the routing strategy."""
        excluded = excluded or set()
        
        # Get available routes
        available = [
            (pid, route)
            for pid, route in self._routes.items()
            if route.enabled
            and pid not in excluded
            and route.provider.is_ready
            and self._route_metrics[pid].active_requests < route.max_concurrent
        ]
        
        if not available:
            return None
        
        # If model is specified, try to route to model's provider
        if request.model:
            provider = self._router.get_provider(request.model)
            if provider and provider.module_id in [p[0] for p in available]:
                return provider
        
        # Apply routing strategy
        if self._strategy == RoutingStrategy.PRIORITY:
            # Sort by priority, select first
            available.sort(key=lambda x: x[1].priority)
            return available[0][1].provider
        
        elif self._strategy == RoutingStrategy.ROUND_ROBIN:
            async with self._rr_lock:
                self._rr_index = (self._rr_index + 1) % len(available)
                return available[self._rr_index][1].provider
        
        elif self._strategy == RoutingStrategy.RANDOM:
            # Weighted random selection
            weights = [r[1].weight for r in available]
            total = sum(weights)
            r = random.uniform(0, total)
            cumulative = 0
            for pid, route in available:
                cumulative += route.weight
                if r <= cumulative:
                    return route.provider
            return available[-1][1].provider
        
        elif self._strategy == RoutingStrategy.LEAST_LATENCY:
            # Sort by average latency
            available.sort(
                key=lambda x: self._route_metrics[x[0]].average_latency_ms
            )
            return available[0][1].provider
        
        elif self._strategy == RoutingStrategy.LEAST_COST:
            # For now, just use priority (could be enhanced with cost tracking)
            available.sort(key=lambda x: x[1].priority)
            return available[0][1].provider
        
        # Default: first available
        return available[0][1].provider
    
    # ═══════════════════════════════════════════════════════════════════════════
    # EXECUTION
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _execute(
        self,
        input: ChatRequest,
        context: ExecutionContext,
    ) -> Result[ChatResponse, Exception]:
        """Execute request with routing and failover."""
        excluded: Set[str] = set()
        last_error: Optional[Exception] = None
        
        for attempt in range(self._max_failover_attempts if self._failover_enabled else 1):
            # Select provider
            provider = await self._select_provider(input, excluded)
            
            if provider is None:
                if last_error:
                    return Err(last_error)
                return Err(ProviderUnavailableError(
                    "No available providers",
                ))
            
            provider_id = provider.module_id
            metrics = self._route_metrics[provider_id]
            
            # Track active request
            metrics.active_requests += 1
            metrics.request_count += 1
            
            try:
                # Execute on provider
                result = await provider.execute(input, context)
                
                if isinstance(result, Ok):
                    metrics.success_count += 1
                    metrics.total_latency_ms += result.value.latency_ms
                    return result
                else:
                    # Provider returned error
                    metrics.error_count += 1
                    metrics.last_error = datetime.utcnow()
                    last_error = result.error
                    excluded.add(provider_id)
                    
            except Exception as e:
                metrics.error_count += 1
                metrics.last_error = datetime.utcnow()
                last_error = e
                excluded.add(provider_id)
                
            finally:
                metrics.active_requests -= 1
        
        return Err(last_error or ProviderError("All providers failed"))
    
    async def stream(
        self,
        request: ChatRequest,
        context: Optional[ExecutionContext] = None,
    ) -> AsyncIterator[StreamChunk]:
        """Stream response with routing."""
        provider = await self._select_provider(request)
        
        if provider is None:
            raise ProviderUnavailableError("No available providers")
        
        context = context or ExecutionContext(
            request_id=str(id(request)),
            correlation_id=str(id(request)),
            timestamp=datetime.utcnow(),
        )
        
        async for chunk in provider.stream(request, context):
            yield chunk
    
    # ═══════════════════════════════════════════════════════════════════════════
    # LIFECYCLE
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _on_initialize(self) -> None:
        """Initialize all registered providers."""
        for route in self._routes.values():
            if route.provider.status == ModuleStatus.UNINITIALIZED:
                await route.provider.initialize()
    
    async def _on_shutdown(self) -> None:
        """Shutdown all registered providers."""
        for route in self._routes.values():
            await route.provider.shutdown()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # METRICS
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_route_metrics(self) -> Dict[str, RouteMetrics]:
        """Get metrics for all routes."""
        return self._route_metrics.copy()
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform health check including all providers."""
        base_health = await super().health_check()
        
        provider_health = {}
        for pid, route in self._routes.items():
            provider_health[pid] = {
                "provider_name": route.provider.provider_name,
                "enabled": route.enabled,
                "ready": route.provider.is_ready,
                "metrics": {
                    "request_count": self._route_metrics[pid].request_count,
                    "success_rate": self._route_metrics[pid].success_rate,
                    "avg_latency_ms": self._route_metrics[pid].average_latency_ms,
                    "active_requests": self._route_metrics[pid].active_requests,
                },
            }
        
        base_health["providers"] = provider_health
        base_health["routing_strategy"] = self._strategy.name
        base_health["failover_enabled"] = self._failover_enabled
        
        return base_health
