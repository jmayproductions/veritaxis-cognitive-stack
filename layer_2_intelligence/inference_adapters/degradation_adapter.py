"""
Graceful Degradation Adapter
============================

Integrates the Graceful Degradation Engine with S_TIER_LLM_CORE.

Provides:
- DegradationAdapter: Wraps providers/agents with degradation
- Automatic failover and recovery
- Multi-tier fallback strategies
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Callable, TypeVar, Generic
from datetime import datetime
from enum import Enum
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

T = TypeVar('T')


class DegradationLevel(Enum):
    """Levels of degradation."""
    FULL = "full"  # Full functionality
    REDUCED = "reduced"  # Some features disabled
    MINIMAL = "minimal"  # Only essential features
    CACHED = "cached"  # Serving from cache only
    OFFLINE = "offline"  # Service unavailable


@dataclass
class DegradationConfig:
    """Configuration for degradation behavior."""
    
    # Failure thresholds
    max_failures_before_degradation: int = 5
    failure_window_seconds: int = 60
    
    # Recovery
    recovery_timeout_seconds: int = 60
    health_check_interval_seconds: int = 30
    
    # Fallback tiers
    fallback_chain: List[str] = field(default_factory=lambda: ["cache", "static", "error"])
    
    # Cache settings
    cache_ttl_seconds: int = 300
    stale_cache_acceptable: bool = True
    
    # Monitoring
    enable_metrics: bool = True
    enable_alerts: bool = True


@dataclass
class DegradedResponse(Generic[T]):
    """Response that may be degraded."""
    
    # The actual response
    data: Optional[T]
    
    # Degradation info
    is_degraded: bool
    degradation_level: DegradationLevel
    degradation_reason: Optional[str] = None
    
    # Source
    source: str = "live"  # live, cache, fallback, static
    cache_age_seconds: Optional[float] = None
    
    # Metadata
    original_error: Optional[str] = None
    recovery_eta_seconds: Optional[int] = None
    
    def is_usable(self) -> bool:
        """Check if response is usable (even if degraded)."""
        return self.data is not None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_degraded": self.is_degraded,
            "degradation_level": self.degradation_level.value,
            "degradation_reason": self.degradation_reason,
            "source": self.source,
            "cache_age_seconds": self.cache_age_seconds,
            "recovery_eta_seconds": self.recovery_eta_seconds,
        }


class DegradationAdapter:
    """
    Adapter that adds graceful degradation to any service.
    
    Tracks failures, manages fallback chains, and provides
    degraded responses when the primary service is unavailable.
    
    Example:
        from S_TIER_LLM_CORE import OpenAIProvider
        from integrations import DegradationAdapter
        
        provider = OpenAIProvider(api_key="...")
        
        # Wrap with degradation
        adapter = DegradationAdapter(config=DegradationConfig())
        degraded_provider = adapter.wrap(provider)
        
        # Now provider calls will gracefully degrade
        response = await degraded_provider.complete(prompt="...")
    """
    
    def __init__(self, config: Optional[DegradationConfig] = None):
        """
        Initialize the adapter.
        
        Args:
            config: Degradation configuration
        """
        self.config = config or DegradationConfig()
        self._failure_counts: Dict[str, int] = {}
        self._failure_timestamps: Dict[str, List[datetime]] = {}
        self._cache: Dict[str, Any] = {}
        self._cache_timestamps: Dict[str, datetime] = {}
        self._degradation_level = DegradationLevel.FULL
        self._gde = None
        self._initialized = False
    
    def _lazy_init(self):
        """Lazy initialization of GDE."""
        if self._initialized:
            return
        
        try:
            from graceful_degradation_engine import GracefulDegradationEngine, EngineConfig
            
            self._gde = GracefulDegradationEngine(
                config=EngineConfig(
                    max_failures_before_degradation=self.config.max_failures_before_degradation,
                    recovery_timeout_seconds=self.config.recovery_timeout_seconds,
                )
            )
            self._initialized = True
            
        except ImportError:
            # GDE not available - use built-in fallback
            self._gde = None
            self._initialized = True
    
    def record_failure(self, service_name: str, error: Exception):
        """Record a failure for a service."""
        now = datetime.now()
        
        if service_name not in self._failure_timestamps:
            self._failure_timestamps[service_name] = []
        
        # Add failure
        self._failure_timestamps[service_name].append(now)
        
        # Clean old failures
        cutoff = datetime.now().timestamp() - self.config.failure_window_seconds
        self._failure_timestamps[service_name] = [
            ts for ts in self._failure_timestamps[service_name]
            if ts.timestamp() > cutoff
        ]
        
        # Update count
        self._failure_counts[service_name] = len(self._failure_timestamps[service_name])
        
        # Check if we need to degrade
        if self._failure_counts[service_name] >= self.config.max_failures_before_degradation:
            self._trigger_degradation(service_name)
    
    def record_success(self, service_name: str):
        """Record a success for a service."""
        # Clear failures on success
        self._failure_counts[service_name] = 0
        self._failure_timestamps[service_name] = []
        
        # Potentially recover
        if self._degradation_level != DegradationLevel.FULL:
            self._check_recovery()
    
    def _trigger_degradation(self, service_name: str):
        """Trigger degradation mode."""
        if self._degradation_level == DegradationLevel.FULL:
            self._degradation_level = DegradationLevel.REDUCED
        elif self._degradation_level == DegradationLevel.REDUCED:
            self._degradation_level = DegradationLevel.MINIMAL
        elif self._degradation_level == DegradationLevel.MINIMAL:
            self._degradation_level = DegradationLevel.CACHED
    
    def _check_recovery(self):
        """Check if we can recover to a higher service level."""
        # Simple recovery: if no recent failures, upgrade
        total_failures = sum(self._failure_counts.values())
        if total_failures == 0:
            self._degradation_level = DegradationLevel.FULL
    
    def cache_response(self, key: str, response: Any):
        """Cache a response for fallback."""
        self._cache[key] = response
        self._cache_timestamps[key] = datetime.now()
    
    def get_cached_response(self, key: str) -> Optional[DegradedResponse]:
        """Get a cached response if available."""
        if key not in self._cache:
            return None
        
        cached = self._cache[key]
        timestamp = self._cache_timestamps[key]
        age = (datetime.now() - timestamp).total_seconds()
        
        # Check if cache is stale
        is_stale = age > self.config.cache_ttl_seconds
        
        if is_stale and not self.config.stale_cache_acceptable:
            return None
        
        return DegradedResponse(
            data=cached,
            is_degraded=True,
            degradation_level=DegradationLevel.CACHED,
            degradation_reason="Using cached response",
            source="cache",
            cache_age_seconds=age,
        )
    
    @property
    def current_level(self) -> DegradationLevel:
        """Get current degradation level."""
        return self._degradation_level
    
    def wrap(self, service: Any) -> "DegradedService":
        """
        Wrap a service with degradation handling.
        
        Args:
            service: The service to wrap
            
        Returns:
            DegradedService wrapper
        """
        return DegradedService(service, self)


class DegradedService:
    """
    Service wrapper that handles degradation automatically.
    """
    
    def __init__(self, service: Any, adapter: DegradationAdapter):
        self._service = service
        self._adapter = adapter
        self._service_name = type(service).__name__
    
    async def call_with_degradation(
        self,
        method_name: str,
        cache_key: Optional[str] = None,
        *args,
        **kwargs,
    ) -> DegradedResponse:
        """
        Call a service method with degradation handling.
        
        Args:
            method_name: Name of the method to call
            cache_key: Optional cache key for this call
            *args, **kwargs: Arguments for the method
            
        Returns:
            DegradedResponse with result or fallback
        """
        # Check if we should try the service
        if self._adapter.current_level == DegradationLevel.CACHED:
            # Only serve from cache
            if cache_key:
                cached = self._adapter.get_cached_response(cache_key)
                if cached:
                    return cached
            
            return DegradedResponse(
                data=None,
                is_degraded=True,
                degradation_level=DegradationLevel.CACHED,
                degradation_reason="Service degraded to cache-only mode",
                source="none",
            )
        
        # Try the service
        method = getattr(self._service, method_name, None)
        if not method:
            raise AttributeError(f"Service has no method '{method_name}'")
        
        try:
            if asyncio.iscoroutinefunction(method):
                result = await method(*args, **kwargs)
            else:
                result = method(*args, **kwargs)
            
            # Success - record and cache
            self._adapter.record_success(self._service_name)
            if cache_key:
                self._adapter.cache_response(cache_key, result)
            
            return DegradedResponse(
                data=result,
                is_degraded=False,
                degradation_level=self._adapter.current_level,
                source="live",
            )
            
        except Exception as e:
            # Failure - record and try fallback
            self._adapter.record_failure(self._service_name, e)
            
            # Try cache
            if cache_key:
                cached = self._adapter.get_cached_response(cache_key)
                if cached:
                    cached.original_error = str(e)
                    return cached
            
            # No cache - return error response
            return DegradedResponse(
                data=None,
                is_degraded=True,
                degradation_level=self._adapter.current_level,
                degradation_reason=f"Service failed: {str(e)}",
                source="none",
                original_error=str(e),
            )
    
    def __getattr__(self, name: str) -> Any:
        """Proxy other attributes to the wrapped service."""
        return getattr(self._service, name)


def create_degradation_wrapper(
    service: Any,
    config: Optional[DegradationConfig] = None,
) -> DegradedService:
    """
    Factory function to create a degradation-wrapped service.
    
    Args:
        service: The service to wrap
        config: Degradation configuration
        
    Returns:
        DegradedService wrapper
        
    Example:
        provider = OpenAIProvider(api_key="...")
        degraded = create_degradation_wrapper(provider)
        response = await degraded.call_with_degradation("complete", prompt="...")
    """
    adapter = DegradationAdapter(config=config)
    return adapter.wrap(service)
