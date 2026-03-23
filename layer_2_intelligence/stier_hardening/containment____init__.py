# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Containment Package
# ═══════════════════════════════════════════════════════════════════════════════

"""
Failure Containment Layer

Provides:
- Circuit breakers
- Fallback routing
- Degraded mode execution
- Partial pipeline survival
"""

from .circuit_breaker import (
    CircuitBreaker,
    CircuitState,
    CircuitBreakerConfig,
    CircuitOpenError,
)
from .fallback_router import (
    FallbackRouter,
    FallbackRoute,
    FallbackStrategy,
)
from .degraded_mode import (
    DegradedModeExecutor,
    DegradedModeConfig,
    DegradationLevel,
)
from .pipeline_survivor import (
    PartialPipelineSurvivor,
    StageStatus,
    SurvivalResult,
)

__all__ = [
    "CircuitBreaker",
    "CircuitState",
    "CircuitBreakerConfig",
    "CircuitOpenError",
    "FallbackRouter",
    "FallbackRoute",
    "FallbackStrategy",
    "DegradedModeExecutor",
    "DegradedModeConfig",
    "DegradationLevel",
    "PartialPipelineSurvivor",
    "StageStatus",
    "SurvivalResult",
]
