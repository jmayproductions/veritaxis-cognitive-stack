# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Fallback Router
# ═══════════════════════════════════════════════════════════════════════════════
# Routes requests to fallback providers when primary fails.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Any, Callable, ClassVar, Dict, Generic, List, Optional, Set, TypeVar

from ...core import BaseModule, Result, Ok, Err, CoreException


T = TypeVar('T')


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class FallbackStrategy(Enum):
    """Strategies for selecting fallbacks."""
    SEQUENTIAL = auto()      # Try in order
    ROUND_ROBIN = auto()     # Rotate through
    PRIORITY = auto()        # By priority score
    RANDOM = auto()          # Random selection
    LEAST_FAILURES = auto()  # Prefer lowest failure rate
    FASTEST = auto()         # Prefer fastest response time


@dataclass
class FallbackRoute:
    """A route to a fallback provider."""
    name: str
    handler: Callable[..., Any]
    priority: int = 0
    weight: float = 1.0
    timeout: timedelta = field(default_factory=lambda: timedelta(seconds=10))
    max_retries: int = 1
    
    # Health tracking
    is_healthy: bool = True
    failure_count: int = 0
    success_count: int = 0
    avg_response_ms: float = 0.0
    last_failure: Optional[datetime] = None
    cooldown_until: Optional[datetime] = None


@dataclass
class FallbackResult:
    """Result of fallback execution."""
    success: bool
    route_name: str
    value: Any = None
    error: Optional[Exception] = None
    attempts: int = 0
    total_time_ms: float = 0.0
    route_attempts: List[Dict[str, Any]] = field(default_factory=list)


# ═══════════════════════════════════════════════════════════════════════════════
# FALLBACK ROUTER
# ═══════════════════════════════════════════════════════════════════════════════

class FallbackRouter(BaseModule, Generic[T]):
    """
    Routes requests through fallback providers.
    
    Supports:
    - Multiple fallback strategies
    - Health-based routing
    - Automatic cooldown
    - Load balancing
    
    Example:
        router = FallbackRouter(strategy=FallbackStrategy.PRIORITY)
        
        router.add_route("primary", call_openai, priority=10)
        router.add_route("fallback1", call_anthropic, priority=5)
        router.add_route("fallback2", call_local, priority=1)
        
        result = await router.route(prompt="Hello")
    """
    
    MODULE_NAME: ClassVar[str] = "FallbackRouter"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"fallback", "routing"}
    
    def __init__(
        self,
        strategy: FallbackStrategy = FallbackStrategy.SEQUENTIAL,
        max_attempts: int = 3,
        cooldown_duration: timedelta = field(default_factory=lambda: timedelta(minutes=1)),
        **kwargs,
    ):
        """
        Initialize fallback router.
        
        Args:
            strategy: Fallback selection strategy
            max_attempts: Maximum total attempts
            cooldown_duration: Time to wait before retrying failed route
            **kwargs: BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._strategy = strategy
        self._max_attempts = max_attempts
        self._cooldown_duration = cooldown_duration
        self._routes: Dict[str, FallbackRoute] = {}
        self._round_robin_index = 0
    
    def add_route(
        self,
        name: str,
        handler: Callable[..., T],
        priority: int = 0,
        weight: float = 1.0,
        timeout: Optional[timedelta] = None,
    ) -> None:
        """
        Add a fallback route.
        
        Args:
            name: Route name
            handler: Function to call
            priority: Priority (higher = more preferred)
            weight: Weight for load balancing
            timeout: Call timeout
        """
        self._routes[name] = FallbackRoute(
            name=name,
            handler=handler,
            priority=priority,
            weight=weight,
            timeout=timeout or timedelta(seconds=10),
        )
    
    def remove_route(self, name: str) -> bool:
        """Remove a route."""
        if name in self._routes:
            del self._routes[name]
            return True
        return False
    
    def _get_available_routes(self) -> List[FallbackRoute]:
        """Get routes that are healthy and not in cooldown."""
        now = datetime.utcnow()
        available = []
        
        for route in self._routes.values():
            # Check cooldown
            if route.cooldown_until and route.cooldown_until > now:
                continue
            
            # Check health
            if route.is_healthy:
                available.append(route)
        
        return available
    
    def _select_routes(self) -> List[FallbackRoute]:
        """Select routes based on strategy."""
        available = self._get_available_routes()
        
        if not available:
            # All routes are down - return all and hope for recovery
            return list(self._routes.values())
        
        if self._strategy == FallbackStrategy.SEQUENTIAL:
            return sorted(available, key=lambda r: r.priority, reverse=True)
        
        elif self._strategy == FallbackStrategy.ROUND_ROBIN:
            # Rotate through available routes
            sorted_routes = sorted(available, key=lambda r: r.name)
            self._round_robin_index %= len(sorted_routes)
            # Rotate the list
            result = sorted_routes[self._round_robin_index:] + sorted_routes[:self._round_robin_index]
            self._round_robin_index = (self._round_robin_index + 1) % len(sorted_routes)
            return result
        
        elif self._strategy == FallbackStrategy.PRIORITY:
            return sorted(available, key=lambda r: r.priority, reverse=True)
        
        elif self._strategy == FallbackStrategy.RANDOM:
            import random
            shuffled = available.copy()
            random.shuffle(shuffled)
            return shuffled
        
        elif self._strategy == FallbackStrategy.LEAST_FAILURES:
            return sorted(available, key=lambda r: r.failure_count)
        
        elif self._strategy == FallbackStrategy.FASTEST:
            return sorted(available, key=lambda r: r.avg_response_ms)
        
        return available
    
    def _update_route_stats(
        self,
        route: FallbackRoute,
        success: bool,
        response_ms: float,
    ) -> None:
        """Update route statistics."""
        if success:
            route.success_count += 1
            # Update rolling average
            total = route.success_count + route.failure_count
            route.avg_response_ms = (
                (route.avg_response_ms * (total - 1) + response_ms) / total
            )
        else:
            route.failure_count += 1
            route.last_failure = datetime.utcnow()
            
            # Apply cooldown if too many failures
            if route.failure_count > 3:
                route.cooldown_until = datetime.utcnow() + self._cooldown_duration
                route.is_healthy = False
    
    async def route(
        self,
        *args,
        **kwargs,
    ) -> FallbackResult:
        """
        Route a request through fallback chain.
        
        Args:
            *args: Arguments for handlers
            **kwargs: Keyword arguments for handlers
            
        Returns:
            FallbackResult with outcome
        """
        routes = self._select_routes()
        
        if not routes:
            return FallbackResult(
                success=False,
                route_name="",
                error=CoreException("No routes available"),
            )
        
        start_time = datetime.utcnow()
        attempts = 0
        route_attempts = []
        last_error = None
        
        for route in routes:
            if attempts >= self._max_attempts:
                break
            
            for retry in range(route.max_retries):
                attempts += 1
                route_start = datetime.utcnow()
                
                try:
                    # Execute with timeout
                    result = await asyncio.wait_for(
                        self._execute_route(route, *args, **kwargs),
                        timeout=route.timeout.total_seconds(),
                    )
                    
                    response_ms = (datetime.utcnow() - route_start).total_seconds() * 1000
                    self._update_route_stats(route, success=True, response_ms=response_ms)
                    
                    route_attempts.append({
                        "route": route.name,
                        "success": True,
                        "duration_ms": response_ms,
                    })
                    
                    total_time = (datetime.utcnow() - start_time).total_seconds() * 1000
                    
                    return FallbackResult(
                        success=True,
                        route_name=route.name,
                        value=result,
                        attempts=attempts,
                        total_time_ms=total_time,
                        route_attempts=route_attempts,
                    )
                    
                except asyncio.TimeoutError:
                    response_ms = route.timeout.total_seconds() * 1000
                    self._update_route_stats(route, success=False, response_ms=response_ms)
                    last_error = TimeoutError(f"Route {route.name} timed out")
                    
                    route_attempts.append({
                        "route": route.name,
                        "success": False,
                        "error": "timeout",
                        "duration_ms": response_ms,
                    })
                    
                except Exception as e:
                    response_ms = (datetime.utcnow() - route_start).total_seconds() * 1000
                    self._update_route_stats(route, success=False, response_ms=response_ms)
                    last_error = e
                    
                    route_attempts.append({
                        "route": route.name,
                        "success": False,
                        "error": str(e),
                        "duration_ms": response_ms,
                    })
        
        total_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        return FallbackResult(
            success=False,
            route_name="",
            error=last_error or CoreException("All routes failed"),
            attempts=attempts,
            total_time_ms=total_time,
            route_attempts=route_attempts,
        )
    
    async def _execute_route(
        self,
        route: FallbackRoute,
        *args,
        **kwargs,
    ) -> Any:
        """Execute a route handler."""
        result = route.handler(*args, **kwargs)
        if hasattr(result, '__await__'):
            result = await result
        return result
    
    def reset_route(self, name: str) -> bool:
        """Reset a route's health status."""
        if name in self._routes:
            route = self._routes[name]
            route.is_healthy = True
            route.cooldown_until = None
            route.failure_count = 0
            return True
        return False
    
    def reset_all_routes(self) -> None:
        """Reset all routes."""
        for route in self._routes.values():
            route.is_healthy = True
            route.cooldown_until = None
            route.failure_count = 0
    
    def get_route_health(self) -> Dict[str, Dict[str, Any]]:
        """Get health status of all routes."""
        result = {}
        now = datetime.utcnow()
        
        for name, route in self._routes.items():
            total = route.success_count + route.failure_count
            success_rate = route.success_count / total if total > 0 else 1.0
            
            result[name] = {
                "is_healthy": route.is_healthy,
                "in_cooldown": route.cooldown_until is not None and route.cooldown_until > now,
                "success_rate": success_rate,
                "avg_response_ms": route.avg_response_ms,
                "failure_count": route.failure_count,
            }
        
        return result
