"""
Enterprise Resilience - Failsafe System

Integrated from Failsafe System v3.0 - self-healing and resilient
logic modules for production systems.

Features:
  • Self-healing logic modules
  • Fault detection and recovery
  • Resilient state management
  • Automatic rollback mechanisms
  • Health check integration
  • Watchdog monitoring
  • Recovery planning

Core Components:
  • FailsafeManager - Central coordination
  • FaultDetector - Error detection
  • RecoveryPlanner - Recovery strategies
  • StateManager - Safe state transitions
  • HealthChecker - System health monitoring

Use Cases:
  • Production AI systems
  • High-availability services
  • Mission-critical applications
  • Autonomous recovery
"""

__version__ = "1.0.0"

# Core failsafe
try:
    from .core.failsafe import FailsafeManager, FailsafeConfig
except ImportError:
    FailsafeManager = None

# Fault detection
try:
    from .core.detector import FaultDetector, Fault, FaultType
except ImportError:
    FaultDetector = None

# Recovery planning
try:
    from .core.recovery import RecoveryPlanner, RecoveryPlan
except ImportError:
    RecoveryPlanner = None

# State management
try:
    from .core.state import StateManager, SafeState
except ImportError:
    StateManager = None

# Health checking
try:
    from .core.health import HealthChecker, HealthReport
except ImportError:
    HealthChecker = None

# Integration
try:
    from .integration import FailsafeIntegration
except ImportError:
    FailsafeIntegration = None


def get_failsafe_manager(config=None):
    """Get a configured failsafe manager."""
    if FailsafeManager is None:
        raise ImportError("FailsafeManager not available")
    return FailsafeManager(config or FailsafeConfig())


def get_fault_detector():
    """Get a fault detector instance."""
    if FaultDetector is None:
        raise ImportError("FaultDetector not available")
    return FaultDetector()


def get_recovery_planner():
    """Get a recovery planner instance."""
    if RecoveryPlanner is None:
        raise ImportError("RecoveryPlanner not available")
    return RecoveryPlanner()


__all__ = [
    # Core
    "FailsafeManager",
    "FailsafeConfig",
    # Detection
    "FaultDetector",
    "Fault",
    "FaultType",
    # Recovery
    "RecoveryPlanner",
    "RecoveryPlan",
    # State
    "StateManager",
    "SafeState",
    # Health
    "HealthChecker",
    "HealthReport",
    # Integration
    "FailsafeIntegration",
    # Factory functions
    "get_failsafe_manager",
    "get_fault_detector",
    "get_recovery_planner",
]
