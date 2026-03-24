"""
Enterprise Reliability - Graceful Degradation Engine

Integrated from Graceful Degradation Engine v1.7.0 - production-grade
reliability for mission-critical applications.

Features:
  • Graceful failover management
  • Multi-tenant safety boundaries
  • Service health monitoring
  • Capacity-aware degradation
  • Circuit breaker patterns
  • Retry policies with backoff
  • Fallback cascades
  • Load shedding

Use Cases:
  • High-availability LLM services
  • Multi-tenant AI platforms
  • Production API reliability
  • Resource-constrained environments
"""

__version__ = "1.0.0"

# Core graceful degradation engine
try:
    from .gde.engine import GracefulDegradationEngine
    from .gde.config import EngineConfig
except ImportError:
    GracefulDegradationEngine = None

# Failover management
try:
    from .gde.failover import FailoverManager, FailoverPolicy
except ImportError:
    FailoverManager = None

# Circuit breaker
try:
    from .gde.circuit_breaker import CircuitBreaker, CircuitState
except ImportError:
    CircuitBreaker = None

# Health monitoring
try:
    from .gde.health import HealthMonitor, HealthStatus
except ImportError:
    HealthMonitor = None

# Load shedding
try:
    from .gde.load_shedder import LoadShedder, LoadPolicy
except ImportError:
    LoadShedder = None


def get_degradation_engine(config=None):
    """Get a configured graceful degradation engine."""
    if GracefulDegradationEngine is None:
        raise ImportError("GracefulDegradationEngine not available")
    return GracefulDegradationEngine(config or EngineConfig())


def get_circuit_breaker(name: str, threshold: int = 5):
    """Get a circuit breaker instance."""
    if CircuitBreaker is None:
        raise ImportError("CircuitBreaker not available")
    return CircuitBreaker(name=name, failure_threshold=threshold)


__all__ = [
    # Core
    "GracefulDegradationEngine",
    "EngineConfig",
    # Failover
    "FailoverManager",
    "FailoverPolicy",
    # Circuit Breaker
    "CircuitBreaker",
    "CircuitState",
    # Health
    "HealthMonitor",
    "HealthStatus",
    # Load Shedding
    "LoadShedder",
    "LoadPolicy",
    # Factory functions
    "get_degradation_engine",
    "get_circuit_breaker",
]
