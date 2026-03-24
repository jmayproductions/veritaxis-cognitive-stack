"""
Chaos Testing Module - Controlled Failure Injection

Provides:
- Fault primitives (atomic failure injections)
- Chaos scenarios (realistic failure chains)
- Chaos runner (deterministic, replayable)
- Resilience scoring (quantitative reliability metrics)

This enables:
- Testable reliability (not vibes)
- Regression detection
- SLA evidence
- Pre-production confidence
"""

from gde.chaos.faults import (
    Fault,
    latency_spike,
    dependency_outage,
    cost_explosion,
    error_rate_spike,
    token_overflow,
    auth_failure,
    rate_limit_hit,
    memory_pressure,
)

from gde.chaos.scenarios import SCENARIOS, create_scenario

from gde.chaos.runner import ChaosRunner, ChaosResult

from gde.chaos.scoring import (
    resilience_score,
    score_with_details,
    ScoreBreakdown,
)

__all__ = [
    # Fault primitives
    "Fault",
    "latency_spike",
    "dependency_outage",
    "cost_explosion",
    "error_rate_spike",
    "token_overflow",
    "auth_failure",
    "rate_limit_hit",
    "memory_pressure",
    
    # Scenarios
    "SCENARIOS",
    "create_scenario",
    
    # Runner
    "ChaosRunner",
    "ChaosResult",
    
    # Scoring
    "resilience_score",
    "score_with_details",
    "ScoreBreakdown",
]
