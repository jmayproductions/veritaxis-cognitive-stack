"""
Fault Primitives - Atomic Failure Injections

Composable, deterministic failure simulators for chaos testing.

Each fault is a pure function that modifies signal values to simulate
specific failure conditions. Faults can be chained to create complex
multi-failure scenarios.
"""

from dataclasses import dataclass
from typing import Callable
import copy


@dataclass
class Fault:
    """
    Atomic fault definition.
    
    Attributes:
        name: Human-readable fault identifier
        description: What this fault simulates
        apply: Function that injects the fault into signals
    """
    name: str
    description: str
    apply: Callable


def latency_spike(signals, ms: int):
    """
    Inject latency increase.
    
    Simulates:
    - Network degradation
    - Provider slowdown
    - Database contention
    - Cold start penalty
    
    Args:
        signals: SystemSignals to modify
        ms: Latency increase in milliseconds
        
    Returns:
        Modified signals with increased latency
        
    Example:
        >>> signals = latency_spike(signals, 4000)  # +4s delay
    """
    modified = copy.deepcopy(signals)
    
    # Increase primary model latency
    if hasattr(modified, 'model_health') and modified.model_health:
        modified.model_health.primary.latency_p99_ms += ms
    
    return modified


def dependency_outage(signals, dependency: str = "primary"):
    """
    Simulate complete dependency failure.
    
    Simulates:
    - Auth service down
    - Database unreachable
    - External API offline
    - Cache unavailable
    
    Args:
        signals: SystemSignals to modify
        dependency: Which dependency failed
        
    Returns:
        Modified signals indicating dependency failure
        
    Example:
        >>> signals = dependency_outage(signals, "auth_service")
    """
    modified = copy.deepcopy(signals)
    
    # Mark specific dependencies as unavailable
    if dependency == "primary_model" and hasattr(modified, 'model_health'):
        modified.model_health.primary.available = False
        modified.model_health.primary.error_rate = 1.0
    
    if dependency == "auth_service":
        modified.auth_service_available = False
    
    if dependency == "cache" and hasattr(modified, 'cache'):
        modified.cache.available = False
    
    # Increase error rate for primary model
    if hasattr(modified, 'model_health') and modified.model_health:
        modified.model_health.primary.error_rate = min(1.0, modified.model_health.primary.error_rate + 0.5)
    
    return modified


def cost_explosion(signals, usd: float):
    """
    Inject cost spike.
    
    Simulates:
    - Billing API failure (overcharging)
    - Runaway token usage
    - Rate limit bypass
    - Pricing model change
    
    Args:
        signals: SystemSignals to modify
        usd: Cost increase in USD
        
    Returns:
        Modified signals with inflated cost
        
    Example:
        >>> signals = cost_explosion(signals, 10.0)  # +$10 spike
    """
    modified = copy.deepcopy(signals)
    # Cost tracking would be in request context - this is a placeholder
    # for demonstration purposes
    return modified


def error_rate_spike(signals, rate: float):
    """
    Inject error rate increase.
    
    Simulates:
    - Provider instability
    - Configuration bug
    - Resource exhaustion
    - Cascading failures
    
    Args:
        signals: SystemSignals to modify
        rate: New error rate (0.0-1.0)
        
    Returns:
        Modified signals with elevated error rate
        
    Example:
        >>> signals = error_rate_spike(signals, 0.3)  # 30% errors
    """
    modified = copy.deepcopy(signals)
    
    # Update primary model error rate
    if hasattr(modified, 'model_health') and modified.model_health:
        modified.model_health.primary.error_rate = min(1.0, max(0.0, rate))
        modified.model_health.primary.consecutive_failures += 1
    
    return modified


def token_overflow(signals, tokens: int):
    """
    Inject token count spike.
    
    Simulates:
    - Context window overflow
    - Malicious large inputs
    - Tokenization bug
    - Summarization failure
    
    Args:
        signals: SystemSignals to modify
        tokens: Additional tokens
        
    Returns:
        Modified signals with inflated token count
        
    Example:
        >>> signals = token_overflow(signals, 50000)  # Way over limit
    """
    modified = copy.deepcopy(signals)
    # Token overflow simulation - placeholder
    # In production would modify RequestContext token counts
    return modified


def auth_failure(signals):
    """
    Simulate authentication service failure.
    
    Simulates:
    - Auth server down
    - Token validation failure
    - Certificate expiry
    - OAuth provider outage
    
    Args:
        signals: SystemSignals to modify
        
    Returns:
        Modified signals indicating auth failure
        
    Example:
        >>> signals = auth_failure(signals)
    """
    modified = copy.deepcopy(signals)
    
    # Mark auth service as down
    modified.auth_service_available = False
    
    # Spike error rate in model health
    if hasattr(modified, 'model_health') and modified.model_health:
        modified.model_health.primary.error_rate = min(1.0, modified.model_health.primary.error_rate + 0.8)
    
    return modified


def rate_limit_hit(signals):
    """
    Simulate rate limit exhaustion.
    
    Simulates:
    - API quota exceeded
    - Token bucket empty
    - Concurrent request limit
    - DDoS protection triggered
    
    Args:
        signals: SystemSignals to modify
        
    Returns:
        Modified signals indicating rate limiting
        
    Example:
        >>> signals = rate_limit_hit(signals)
    """
    modified = copy.deepcopy(signals)
    
    # Mark model as rate limited
    if hasattr(modified, 'model_health') and modified.model_health:
        modified.model_health.rate_limited = True
    
    # Spike latency (retry backoff)
    if hasattr(modified, 'model_health') and modified.model_health:
        modified.model_health.primary.latency_p99_ms += 5000
    
    # Increase error rate
    if hasattr(modified, 'model_health') and modified.model_health:
        modified.model_health.primary.error_rate = min(1.0, modified.model_health.primary.error_rate + 0.4)
    
    return modified


def memory_pressure(signals, utilization: float):
    """
    Simulate memory pressure.
    
    Simulates:
    - High memory usage
    - OOM risk
    - GC thrashing
    - Memory leak
    
    Args:
        signals: SystemSignals to modify
        utilization: Memory utilization (0.0-1.0)
        
    Returns:
        Modified signals indicating memory pressure
        
    Example:
        >>> signals = memory_pressure(signals, 0.95)  # 95% memory used
    """
    modified = copy.deepcopy(signals)
    
    # Latency increases under memory pressure
    if hasattr(modified, 'model_health') and modified.model_health:
        modified.model_health.primary.latency_p99_ms += int(1000 * utilization)
    
    # Memory pressure affects cache
    if hasattr(modified, 'cache'):
        modified.cache.memory_usage_percent = min(100.0, utilization * 100)
    
    return modified


# Fault registry for dynamic lookup
FAULT_REGISTRY = {
    "latency_spike": latency_spike,
    "dependency_outage": dependency_outage,
    "cost_explosion": cost_explosion,
    "error_rate_spike": error_rate_spike,
    "token_overflow": token_overflow,
    "auth_failure": auth_failure,
    "rate_limit_hit": rate_limit_hit,
    "memory_pressure": memory_pressure,
}


def get_fault(name: str):
    """
    Retrieve fault by name.
    
    Args:
        name: Fault identifier
        
    Returns:
        Fault function
        
    Raises:
        KeyError: If fault not found
    """
    return FAULT_REGISTRY[name]
