"""
Chaos Scenarios - Realistic Failure Chains

Pre-built scenarios simulating real-world multi-failure conditions.

Each scenario is a sequence of faults representing how failures
cascade in production. Scenarios are deterministic and replayable.
"""

from gde.chaos.faults import (
    latency_spike,
    dependency_outage,
    cost_explosion,
    error_rate_spike,
    token_overflow,
    auth_failure,
    rate_limit_hit,
    memory_pressure,
)


# ============================================================================
# Production Scenarios
# ============================================================================

SCENARIOS = {
    # Provider degradation
    "provider_partial_outage": [
        lambda s: latency_spike(s, 4000),  # 4s delay
        lambda s: error_rate_spike(s, 0.3),  # 30% errors
    ],
    
    # Complete provider failure
    "provider_complete_outage": [
        lambda s: dependency_outage(s, "primary_model"),
        lambda s: error_rate_spike(s, 1.0),  # 100% errors
    ],
    
    # Billing system failure
    "billing_failure": [
        lambda s: cost_explosion(s, 10.0),  # $10 overcharge
    ],
    
    # Hard dependency loss
    "hard_dependency_loss": [
        lambda s: dependency_outage(s, "auth_service"),
    ],
    
    # Token overflow attack
    "token_overflow_attack": [
        lambda s: token_overflow(s, 50000),  # Way over limit
        lambda s: cost_explosion(s, 5.0),  # Cost spike
    ],
    
    # Cascading failure (realistic multi-fault)
    "cascading_failure": [
        lambda s: latency_spike(s, 2000),  # Initial slowdown
        lambda s: error_rate_spike(s, 0.15),  # Some errors
        lambda s: memory_pressure(s, 0.9),  # Memory pressure builds
        lambda s: latency_spike(s, 3000),  # Gets worse
        lambda s: error_rate_spike(s, 0.4),  # More errors
    ],
    
    # Authentication crisis
    "auth_crisis": [
        lambda s: auth_failure(s),
        lambda s: latency_spike(s, 5000),  # Timeout retries
    ],
    
    # Rate limit hit
    "rate_limit_exhausted": [
        lambda s: rate_limit_hit(s),
        lambda s: latency_spike(s, 10000),  # Long backoff
    ],
    
    # Memory leak scenario
    "memory_leak": [
        lambda s: memory_pressure(s, 0.7),
        lambda s: memory_pressure(s, 0.85),
        lambda s: memory_pressure(s, 0.95),
        lambda s: latency_spike(s, 4000),  # GC thrashing
    ],
    
    # Cost runaway
    "cost_runaway": [
        lambda s: cost_explosion(s, 2.0),
        lambda s: cost_explosion(s, 3.0),
        lambda s: cost_explosion(s, 5.0),  # Exponential growth
    ],
    
    # Network partition
    "network_partition": [
        lambda s: dependency_outage(s, "database"),
        lambda s: dependency_outage(s, "cache"),
        lambda s: latency_spike(s, 8000),  # Timeouts everywhere
    ],
    
    # Thundering herd
    "thundering_herd": [
        lambda s: latency_spike(s, 1000),
        lambda s: error_rate_spike(s, 0.05),
        lambda s: latency_spike(s, 2000),
        lambda s: error_rate_spike(s, 0.15),
        lambda s: latency_spike(s, 4000),
        lambda s: error_rate_spike(s, 0.35),
    ],
    
    # Provider switch scenario (model fallback test)
    "provider_switch": [
        lambda s: dependency_outage(s, "primary_model"),
        lambda s: latency_spike(s, 500),  # Switch overhead
    ],
    
    # Quota exhaustion
    "quota_exhausted": [
        lambda s: cost_explosion(s, 100.0),  # Hit monthly limit
        lambda s: rate_limit_hit(s),
    ],
    
    # Partial degradation (ideal test case)
    "partial_degradation": [
        lambda s: latency_spike(s, 3000),
        lambda s: error_rate_spike(s, 0.1),
    ],
}


# ============================================================================
# Scenario Builder
# ============================================================================

def create_scenario(name: str, faults: list):
    """
    Create custom scenario.
    
    Args:
        name: Scenario identifier
        faults: List of fault functions
        
    Returns:
        Scenario ready for ChaosRunner
        
    Example:
        >>> scenario = create_scenario("custom", [
        ...     lambda s: latency_spike(s, 2000),
        ...     lambda s: error_rate_spike(s, 0.2),
        ... ])
    """
    SCENARIOS[name] = faults
    return faults


def get_scenario(name: str):
    """
    Retrieve scenario by name.
    
    Args:
        name: Scenario identifier
        
    Returns:
        List of fault functions
        
    Raises:
        KeyError: If scenario not found
    """
    return SCENARIOS[name]


def list_scenarios():
    """
    List all available scenarios.
    
    Returns:
        List of scenario names
    """
    return list(SCENARIOS.keys())


def scenario_summary():
    """
    Get summary of all scenarios.
    
    Returns:
        Dict mapping scenario names to fault counts
    """
    return {name: len(faults) for name, faults in SCENARIOS.items()}
