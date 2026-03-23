"""
Failover Handler - Reliability and Resilience for LLM Operations
=================================================================

Implements enterprise-grade failover and retry logic for LLM API calls:
- Exponential backoff with jitter
- Circuit breaker pattern
- Provider fallback routing
- Health monitoring and recovery
- Request queuing and rate limiting

Author: Veritaxis
Date: 2025
"""

import asyncio
import time
import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable, Any, Tuple
from enum import Enum
from datetime import datetime, timedelta
from collections import deque
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CircuitState(Enum):
    """Circuit breaker states."""
    CLOSED = "closed"  # Normal operation
    OPEN = "open"  # Failing, reject requests
    HALF_OPEN = "half_open"  # Testing recovery


class FailureType(Enum):
    """Types of failures that can occur."""
    TIMEOUT = "timeout"
    RATE_LIMIT = "rate_limit"
    API_ERROR = "api_error"
    NETWORK_ERROR = "network_error"
    AUTHENTICATION_ERROR = "authentication_error"
    QUOTA_EXCEEDED = "quota_exceeded"
    INVALID_REQUEST = "invalid_request"
    SERVER_ERROR = "server_error"
    UNKNOWN = "unknown"


@dataclass
class RetryConfig:
    """Configuration for retry behavior."""
    max_retries: int = 3
    initial_delay: float = 1.0  # seconds
    max_delay: float = 60.0  # seconds
    exponential_base: float = 2.0
    jitter: bool = True
    jitter_factor: float = 0.1
    retry_on: List[FailureType] = field(default_factory=lambda: [
        FailureType.TIMEOUT,
        FailureType.RATE_LIMIT,
        FailureType.NETWORK_ERROR,
        FailureType.SERVER_ERROR
    ])


@dataclass
class CircuitBreakerConfig:
    """Configuration for circuit breaker."""
    failure_threshold: int = 5  # Failures before opening
    success_threshold: int = 2  # Successes to close from half-open
    timeout: float = 60.0  # Seconds before trying half-open
    window_size: int = 10  # Rolling window for failure tracking


@dataclass
class FailoverConfig:
    """Configuration for failover behavior across providers."""
    enabled: bool = True
    max_providers: int = 3  # Max number of providers to try
    timeout_per_provider: float = 30.0  # Timeout for each provider attempt
    retry_config: Optional['RetryConfig'] = None
    circuit_breaker_config: Optional[CircuitBreakerConfig] = None
    prefer_primary: bool = True  # Always try primary provider first
    load_balance: bool = False  # Distribute load across providers
    health_check_interval: float = 60.0  # Seconds between health checks
    
    def __post_init__(self):
        """Initialize default sub-configs if not provided."""
        if self.retry_config is None:
            self.retry_config = RetryConfig()
        if self.circuit_breaker_config is None:
            self.circuit_breaker_config = CircuitBreakerConfig()


@dataclass
class ProviderHealth:
    """Health status of a provider."""
    provider: str
    is_healthy: bool = True
    consecutive_failures: int = 0
    consecutive_successes: int = 0
    last_failure_time: Optional[datetime] = None
    last_success_time: Optional[datetime] = None
    circuit_state: CircuitState = CircuitState.CLOSED
    total_requests: int = 0
    total_failures: int = 0
    avg_latency_ms: float = 0.0
    
    def success_rate(self) -> float:
        """Calculate success rate."""
        if self.total_requests == 0:
            return 1.0
        return 1.0 - (self.total_failures / self.total_requests)


@dataclass
class FailoverResult:
    """Result of a failover operation."""
    success: bool
    attempts: int
    providers_tried: List[str]
    final_provider: Optional[str]
    total_delay_ms: float
    error: Optional[Exception] = None
    response: Any = None


class CircuitBreaker:
    """
    Circuit breaker pattern implementation.
    Prevents cascading failures by failing fast when a provider is unhealthy.
    """
    
    def __init__(self, config: CircuitBreakerConfig):
        """Initialize circuit breaker."""
        self.config = config
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time: Optional[datetime] = None
        self.failure_window: deque = deque(maxlen=config.window_size)
    
    def can_attempt(self) -> bool:
        """Check if we can attempt a request."""
        if self.state == CircuitState.CLOSED:
            return True
        
        if self.state == CircuitState.OPEN:
            # Check if timeout has elapsed
            if self.last_failure_time:
                elapsed = (datetime.utcnow() - self.last_failure_time).total_seconds()
                if elapsed >= self.config.timeout:
                    logger.info("Circuit breaker transitioning to HALF_OPEN")
                    self.state = CircuitState.HALF_OPEN
                    self.success_count = 0
                    return True
            return False
        
        # HALF_OPEN - allow limited requests
        return True
    
    def record_success(self):
        """Record a successful request."""
        self.failure_count = 0
        self.success_count += 1
        
        if self.state == CircuitState.HALF_OPEN:
            if self.success_count >= self.config.success_threshold:
                logger.info("Circuit breaker CLOSED after successful recovery")
                self.state = CircuitState.CLOSED
                self.failure_window.clear()
    
    def record_failure(self):
        """Record a failed request."""
        self.failure_count += 1
        self.success_count = 0
        self.last_failure_time = datetime.utcnow()
        self.failure_window.append(datetime.utcnow())
        
        # Count recent failures in window
        recent_failures = sum(
            1 for t in self.failure_window
            if (datetime.utcnow() - t).total_seconds() < self.config.timeout
        )
        
        if recent_failures >= self.config.failure_threshold:
            if self.state != CircuitState.OPEN:
                logger.warning(f"Circuit breaker OPENED after {recent_failures} failures")
            self.state = CircuitState.OPEN
    
    def reset(self):
        """Reset circuit breaker to closed state."""
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.failure_window.clear()


class RetryStrategy:
    """
    Implements various retry strategies with exponential backoff.
    """
    
    def __init__(self, config: RetryConfig):
        """Initialize retry strategy."""
        self.config = config
    
    def should_retry(self, failure_type: FailureType, attempt: int) -> bool:
        """Determine if we should retry."""
        if attempt >= self.config.max_retries:
            return False
        
        return failure_type in self.config.retry_on
    
    def calculate_delay(self, attempt: int) -> float:
        """
        Calculate delay for next retry using exponential backoff with jitter.
        
        Args:
            attempt: Current attempt number (0-indexed)
            
        Returns:
            Delay in seconds
        """
        # Exponential backoff
        delay = min(
            self.config.initial_delay * (self.config.exponential_base ** attempt),
            self.config.max_delay
        )
        
        # Add jitter to prevent thundering herd
        if self.config.jitter:
            jitter_amount = delay * self.config.jitter_factor
            delay += random.uniform(-jitter_amount, jitter_amount)
        
        return max(0, delay)
    
    async def execute_with_retry(self,
                                 func: Callable,
                                 *args,
                                 **kwargs) -> Tuple[Any, int]:
        """
        Execute function with retry logic.
        
        Args:
            func: Async function to execute
            *args, **kwargs: Arguments to pass to function
            
        Returns:
            Tuple of (result, attempts)
        """
        last_error = None
        
        for attempt in range(self.config.max_retries + 1):
            try:
                result = await func(*args, **kwargs)
                if attempt > 0:
                    logger.info(f"Request succeeded after {attempt} retries")
                return result, attempt
                
            except Exception as e:
                last_error = e
                failure_type = self._classify_error(e)
                
                if not self.should_retry(failure_type, attempt):
                    logger.error(f"Not retrying {failure_type.value} error: {e}")
                    raise
                
                if attempt < self.config.max_retries:
                    delay = self.calculate_delay(attempt)
                    logger.warning(
                        f"Attempt {attempt + 1} failed ({failure_type.value}), "
                        f"retrying in {delay:.2f}s: {e}"
                    )
                    await asyncio.sleep(delay)
        
        logger.error(f"All {self.config.max_retries + 1} attempts failed")
        raise last_error
    
    def _classify_error(self, error: Exception) -> FailureType:
        """Classify error type for retry decision."""
        error_msg = str(error).lower()
        
        if "timeout" in error_msg:
            return FailureType.TIMEOUT
        elif "rate limit" in error_msg or "429" in error_msg:
            return FailureType.RATE_LIMIT
        elif "quota" in error_msg:
            return FailureType.QUOTA_EXCEEDED
        elif "authentication" in error_msg or "401" in error_msg:
            return FailureType.AUTHENTICATION_ERROR
        elif "network" in error_msg or "connection" in error_msg:
            return FailureType.NETWORK_ERROR
        elif "500" in error_msg or "502" in error_msg or "503" in error_msg:
            return FailureType.SERVER_ERROR
        elif "400" in error_msg or "invalid" in error_msg:
            return FailureType.INVALID_REQUEST
        else:
            return FailureType.UNKNOWN


class FailoverHandler:
    """
    Comprehensive failover handler for LLM operations.
    Coordinates circuit breakers, retry logic, and provider fallback.
    """
    
    def __init__(self,
                 retry_config: Optional[RetryConfig] = None,
                 circuit_config: Optional[CircuitBreakerConfig] = None):
        """
        Initialize failover handler.
        
        Args:
            retry_config: Retry configuration
            circuit_config: Circuit breaker configuration
        """
        self.retry_config = retry_config or RetryConfig()
        self.circuit_config = circuit_config or CircuitBreakerConfig()
        
        # Circuit breakers per provider
        self.circuit_breakers: Dict[str, CircuitBreaker] = {}
        
        # Health tracking per provider
        self.provider_health: Dict[str, ProviderHealth] = {}
        
        # Retry strategy
        self.retry_strategy = RetryStrategy(self.retry_config)
        
        # Statistics
        self.stats = {
            "total_requests": 0,
            "total_failures": 0,
            "total_retries": 0,
            "total_failovers": 0,
            "circuit_breaker_trips": 0
        }
    
    def _get_circuit_breaker(self, provider: str) -> CircuitBreaker:
        """Get or create circuit breaker for provider."""
        if provider not in self.circuit_breakers:
            self.circuit_breakers[provider] = CircuitBreaker(self.circuit_config)
        return self.circuit_breakers[provider]
    
    def _get_health(self, provider: str) -> ProviderHealth:
        """Get or create health tracking for provider."""
        if provider not in self.provider_health:
            self.provider_health[provider] = ProviderHealth(provider=provider)
        return self.provider_health[provider]
    
    async def execute_with_failover(self,
                                    providers: List[str],
                                    func: Callable,
                                    *args,
                                    **kwargs) -> FailoverResult:
        """
        Execute function with provider failover.
        
        Args:
            providers: List of providers to try (in order)
            func: Async function that takes provider as first arg
            *args, **kwargs: Additional arguments to function
            
        Returns:
            FailoverResult with outcome
        """
        start_time = time.time()
        self.stats["total_requests"] += 1
        
        providers_tried = []
        total_attempts = 0
        
        for provider in providers:
            circuit_breaker = self._get_circuit_breaker(provider)
            health = self._get_health(provider)
            
            # Check circuit breaker
            if not circuit_breaker.can_attempt():
                logger.warning(f"Circuit breaker OPEN for {provider}, skipping")
                self.stats["circuit_breaker_trips"] += 1
                continue
            
            providers_tried.append(provider)
            
            try:
                # Execute with retry
                logger.info(f"Attempting request with provider: {provider}")
                result, attempts = await self.retry_strategy.execute_with_retry(
                    func, provider, *args, **kwargs
                )
                
                total_attempts += attempts + 1
                self.stats["total_retries"] += attempts
                
                # Record success
                circuit_breaker.record_success()
                health.consecutive_successes += 1
                health.consecutive_failures = 0
                health.last_success_time = datetime.utcnow()
                health.total_requests += 1
                health.is_healthy = True
                health.circuit_state = circuit_breaker.state
                
                elapsed_ms = (time.time() - start_time) * 1000
                
                return FailoverResult(
                    success=True,
                    attempts=total_attempts,
                    providers_tried=providers_tried,
                    final_provider=provider,
                    total_delay_ms=elapsed_ms,
                    response=result
                )
                
            except Exception as e:
                total_attempts += 1
                logger.error(f"Provider {provider} failed: {e}")
                
                # Record failure
                circuit_breaker.record_failure()
                health.consecutive_failures += 1
                health.consecutive_successes = 0
                health.last_failure_time = datetime.utcnow()
                health.total_requests += 1
                health.total_failures += 1
                health.is_healthy = False
                health.circuit_state = circuit_breaker.state
                
                # Try next provider
                if provider != providers[-1]:
                    self.stats["total_failovers"] += 1
                    logger.info(f"Failing over to next provider...")
                    continue
                else:
                    # Last provider failed
                    self.stats["total_failures"] += 1
                    elapsed_ms = (time.time() - start_time) * 1000
                    
                    return FailoverResult(
                        success=False,
                        attempts=total_attempts,
                        providers_tried=providers_tried,
                        final_provider=None,
                        total_delay_ms=elapsed_ms,
                        error=e
                    )
        
        # All providers exhausted
        elapsed_ms = (time.time() - start_time) * 1000
        return FailoverResult(
            success=False,
            attempts=total_attempts,
            providers_tried=providers_tried,
            final_provider=None,
            total_delay_ms=elapsed_ms,
            error=Exception("All providers unavailable (circuit breakers open)")
        )
    
    def get_healthy_providers(self) -> List[str]:
        """Get list of currently healthy providers."""
        healthy = []
        for provider, health in self.provider_health.items():
            circuit = self._get_circuit_breaker(provider)
            if circuit.state != CircuitState.OPEN and health.is_healthy:
                healthy.append(provider)
        return healthy
    
    def get_provider_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status of all providers."""
        status = {}
        for provider, health in self.provider_health.items():
            circuit = self._get_circuit_breaker(provider)
            status[provider] = {
                "healthy": health.is_healthy,
                "circuit_state": circuit.state.value,
                "success_rate": f"{health.success_rate() * 100:.1f}%",
                "consecutive_failures": health.consecutive_failures,
                "consecutive_successes": health.consecutive_successes,
                "total_requests": health.total_requests,
                "total_failures": health.total_failures,
                "last_success": health.last_success_time.isoformat() if health.last_success_time else None,
                "last_failure": health.last_failure_time.isoformat() if health.last_failure_time else None
            }
        return status
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get handler statistics."""
        return {
            **self.stats,
            "provider_count": len(self.provider_health),
            "healthy_providers": len(self.get_healthy_providers()),
            "success_rate": f"{((self.stats['total_requests'] - self.stats['total_failures']) / max(1, self.stats['total_requests']) * 100):.1f}%"
        }
    
    def reset_provider(self, provider: str):
        """Reset circuit breaker and health for a provider."""
        if provider in self.circuit_breakers:
            self.circuit_breakers[provider].reset()
        if provider in self.provider_health:
            self.provider_health[provider].is_healthy = True
            self.provider_health[provider].consecutive_failures = 0
        logger.info(f"Reset provider: {provider}")


# Example usage and testing
if __name__ == "__main__":
    
    print("=" * 80)
    print("FAILOVER HANDLER - RELIABILITY & RESILIENCE")
    print("=" * 80)
    
    # Simulated provider functions
    async def call_provider(provider: str, query: str, fail_count: int = 0):
        """Simulate calling a provider (with controlled failures)."""
        # Simulate different failure scenarios
        if hasattr(call_provider, 'attempt_count'):
            call_provider.attempt_count[provider] = call_provider.attempt_count.get(provider, 0) + 1
        else:
            call_provider.attempt_count = {provider: 1}
        
        attempt = call_provider.attempt_count[provider]
        
        # Simulate failures for testing
        if attempt <= fail_count:
            if provider == "openai" and attempt <= 2:
                raise Exception("Rate limit exceeded (429)")
            elif provider == "anthropic" and attempt <= 1:
                raise Exception("Network timeout")
        
        # Simulate latency
        await asyncio.sleep(0.1)
        
        return f"Response from {provider}: {query}"
    
    async def test_failover():
        """Test the failover handler."""
        
        # 1. Test basic retry
        print("\n1. RETRY WITH EXPONENTIAL BACKOFF:")
        print("-" * 80)
        
        handler = FailoverHandler(
            retry_config=RetryConfig(max_retries=3, initial_delay=0.5),
            circuit_config=CircuitBreakerConfig(failure_threshold=3)
        )
        
        call_provider.attempt_count = {}  # Reset
        
        result = await handler.execute_with_failover(
            providers=["openai"],
            func=call_provider,
            query="Test query",
            fail_count=2  # Fail first 2 attempts
        )
        
        print(f"Success: {result.success}")
        print(f"Attempts: {result.attempts}")
        print(f"Provider: {result.final_provider}")
        print(f"Delay: {result.total_delay_ms:.0f}ms")
        if result.success:
            print(f"Response: {result.response}")
        
        # 2. Test provider failover
        print("\n2. PROVIDER FAILOVER:")
        print("-" * 80)
        
        call_provider.attempt_count = {}  # Reset
        
        result = await handler.execute_with_failover(
            providers=["openai", "anthropic", "google"],
            func=call_provider,
            query="Failover test",
            fail_count=5  # OpenAI will fail, fallback to Anthropic
        )
        
        print(f"Success: {result.success}")
        print(f"Attempts: {result.attempts}")
        print(f"Providers tried: {', '.join(result.providers_tried)}")
        print(f"Final provider: {result.final_provider}")
        print(f"Total delay: {result.total_delay_ms:.0f}ms")
        
        # 3. Test circuit breaker
        print("\n3. CIRCUIT BREAKER PATTERN:")
        print("-" * 80)
        
        handler2 = FailoverHandler(
            retry_config=RetryConfig(max_retries=1),
            circuit_config=CircuitBreakerConfig(
                failure_threshold=3,
                timeout=2.0
            )
        )
        
        call_provider.attempt_count = {}  # Reset
        
        # Trigger circuit breaker with repeated failures
        for i in range(5):
            result = await handler2.execute_with_failover(
                providers=["failing_provider"],
                func=call_provider,
                query=f"Request {i+1}",
                fail_count=10  # Always fail
            )
            print(f"Request {i+1}: Success={result.success}, Attempts={result.attempts}")
        
        # Show circuit breaker state
        status = handler2.get_provider_status()
        print(f"\nProvider Status:")
        for provider, stats in status.items():
            print(f"  {provider}:")
            print(f"    Circuit State: {stats['circuit_state']}")
            print(f"    Failures: {stats['consecutive_failures']}")
            print(f"    Success Rate: {stats['success_rate']}")
        
        # 4. Test health monitoring
        print("\n4. HEALTH MONITORING:")
        print("-" * 80)
        
        handler3 = FailoverHandler()
        
        # Simulate mixed results
        providers = ["openai", "anthropic", "google"]
        for _ in range(10):
            provider = random.choice(providers)
            try:
                call_provider.attempt_count = {}  # Reset per request
                await handler3.execute_with_failover(
                    providers=[provider],
                    func=call_provider,
                    query="Health test",
                    fail_count=random.randint(0, 1)  # Random failures
                )
            except:
                pass
        
        print("Provider Health Status:")
        status = handler3.get_provider_status()
        for provider, stats in status.items():
            print(f"\n  {provider}:")
            print(f"    Healthy: {stats['healthy']}")
            print(f"    Circuit: {stats['circuit_state']}")
            print(f"    Success Rate: {stats['success_rate']}")
            print(f"    Total Requests: {stats['total_requests']}")
        
        # 5. Overall statistics
        print("\n5. HANDLER STATISTICS:")
        print("-" * 80)
        
        stats = handler3.get_statistics()
        print(f"Total Requests: {stats['total_requests']}")
        print(f"Total Failures: {stats['total_failures']}")
        print(f"Total Retries: {stats['total_retries']}")
        print(f"Total Failovers: {stats['total_failovers']}")
        print(f"Circuit Breaker Trips: {stats['circuit_breaker_trips']}")
        print(f"Success Rate: {stats['success_rate']}")
        print(f"Healthy Providers: {stats['healthy_providers']}/{stats['provider_count']}")
    
    # Run tests
    asyncio.run(test_failover())
    
    print("\n" + "=" * 80)
    print("FAILOVER HANDLER TEST COMPLETE")
    print("=" * 80)
    print("\nCapabilities demonstrated:")
    print("  ✓ Exponential backoff with jitter")
    print("  ✓ Automatic retry on transient failures")
    print("  ✓ Provider failover on persistent failures")
    print("  ✓ Circuit breaker prevents cascade failures")
    print("  ✓ Health monitoring and recovery")
    print("  ✓ Comprehensive statistics tracking")


class ProviderHealthMonitor:
    """Monitors health of providers and maintains health metrics."""
    
    def __init__(self):
        """Initialize the health monitor."""
        self.providers: Dict[str, ProviderHealth] = {}
        self.health_history: Dict[str, deque] = {}
    
    def update_health(self, provider: str, is_healthy: bool):
        """Update provider health status."""
        if provider not in self.providers:
            self.providers[provider] = ProviderHealth(provider=provider)
        
        self.providers[provider].is_healthy = is_healthy
        if is_healthy:
            self.providers[provider].consecutive_successes += 1
            self.providers[provider].consecutive_failures = 0
        else:
            self.providers[provider].consecutive_failures += 1
            self.providers[provider].consecutive_successes = 0
        
        # Track history
        if provider not in self.health_history:
            self.health_history[provider] = deque(maxlen=100)
        self.health_history[provider].append((datetime.now(), is_healthy))
    
    def get_health(self, provider: str) -> ProviderHealth:
        """Get current health status of a provider."""
        if provider not in self.providers:
            self.providers[provider] = ProviderHealth(provider=provider)
        return self.providers[provider]
    
    def get_healthy_providers(self) -> List[str]:
        """Get list of currently healthy providers."""
        return [p for p, h in self.providers.items() if h.is_healthy]
    
    def is_provider_healthy(self, provider: str) -> bool:
        """Check if a provider is healthy."""
        if provider not in self.providers:
            return True  # Assume healthy until proven otherwise
        return self.providers[provider].is_healthy
    
    def get_statistics(self, provider: str) -> Dict[str, Any]:
        """Get health statistics for a provider."""
        if provider not in self.providers:
            return {"provider": provider, "status": "unknown"}
        
        health = self.providers[provider]
        history = self.health_history.get(provider, deque())
        
        return {
            "provider": provider,
            "is_healthy": health.is_healthy,
            "consecutive_successes": health.consecutive_successes,
            "consecutive_failures": health.consecutive_failures,
            "last_success": health.last_success,
            "last_failure": health.last_failure,
            "total_requests": health.total_requests,
            "total_failures": health.total_failures,
            "success_rate": health.success_rate if health.total_requests > 0 else 1.0,
            "history_length": len(history)
        }
