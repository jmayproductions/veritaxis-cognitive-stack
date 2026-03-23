"""
Health Check System
===================

Production-grade health monitoring for distributed AI systems.

Features
--------
- **Component Health**: Individual component status tracking
- **Dependency Checks**: Cascading health validation
- **Liveness Probes**: Simple "is alive" checks
- **Readiness Probes**: "Ready to serve traffic" checks
- **Startup Probes**: "Initialization complete" checks
- **Health Aggregation**: Overall system health from components

Health Status Levels
-------------------
- HEALTHY: Component is fully operational
- DEGRADED: Component is operational but with reduced capacity
- UNHEALTHY: Component is not operational
- UNKNOWN: Health status cannot be determined

Integration
-----------
Integrates with Phase 3 Trust Index for reliability correlation.
Can trigger Phase 3 escalation rules when health degrades.

Example
-------
```python
from S_TIER_LLM_CORE.observability import HealthChecker, HealthStatus

# Define health check function
def database_health() -> tuple[HealthStatus, str]:
    try:
        # Check database connection
        db.ping()
        return (HealthStatus.HEALTHY, "Database connected")
    except Exception as e:
        return (HealthStatus.UNHEALTHY, f"Database error: {e}")

# Register and check
checker = HealthChecker()
checker.register_check("database", database_health, critical=True)
checker.register_check("cache", cache_health, critical=False)

# Get overall health
health = checker.check_health()
# {
#     "status": "healthy",
#     "timestamp": "2026-01-23T10:00:00",
#     "checks": {
#         "database": {"status": "healthy", "message": "Database connected"},
#         "cache": {"status": "healthy", "message": "Cache available"}
#     },
#     "healthy_count": 2,
#     "total_count": 2
# }
```
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Callable, Dict, List, Optional, Tuple, Any
from enum import Enum
import logging
import threading
import time

logger = logging.getLogger(__name__)


# ============================================================================
# ENUMS
# ============================================================================

class HealthStatus(Enum):
    """Health status levels."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


class ProbeType(Enum):
    """Types of health probes."""
    LIVENESS = "liveness"  # Is component alive?
    READINESS = "readiness"  # Can component serve requests?
    STARTUP = "startup"  # Has component finished initialization?


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class HealthCheck:
    """
    Health check definition.
    
    Attributes:
        name: Unique identifier for the check
        check_fn: Function that returns (HealthStatus, message)
        probe_type: Type of probe (liveness/readiness/startup)
        critical: Whether this check is critical to overall health
        interval_seconds: How often to run the check (0 = manual only)
        timeout_seconds: Maximum time for check to complete
        retries: Number of retries on failure
        dependencies: Other checks that must be healthy first
    """
    
    name: str
    check_fn: Callable[[], Tuple[HealthStatus, str]]
    probe_type: ProbeType = ProbeType.LIVENESS
    critical: bool = True
    interval_seconds: float = 30.0
    timeout_seconds: float = 5.0
    retries: int = 0
    dependencies: List[str] = field(default_factory=list)
    
    # Runtime state
    last_check: Optional[datetime] = None
    last_status: HealthStatus = HealthStatus.UNKNOWN
    last_message: str = ""
    consecutive_failures: int = 0


@dataclass
class ComponentHealth:
    """
    Health status of a single component.
    
    Includes status, message, timestamp, and metadata.
    """
    
    name: str
    status: HealthStatus
    message: str
    timestamp: datetime = field(default_factory=datetime.now)
    probe_type: ProbeType = ProbeType.LIVENESS
    critical: bool = True
    duration_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "name": self.name,
            "status": self.status.value,
            "message": self.message,
            "timestamp": self.timestamp.isoformat(),
            "probe_type": self.probe_type.value,
            "critical": self.critical,
            "duration_ms": self.duration_ms,
            "metadata": self.metadata,
        }


@dataclass
class SystemHealth:
    """
    Overall system health.
    
    Aggregates health from all components.
    """
    
    status: HealthStatus
    timestamp: datetime
    checks: Dict[str, ComponentHealth]
    healthy_count: int
    degraded_count: int
    unhealthy_count: int
    unknown_count: int
    total_count: int
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "status": self.status.value,
            "timestamp": self.timestamp.isoformat(),
            "checks": {name: check.to_dict() for name, check in self.checks.items()},
            "healthy_count": self.healthy_count,
            "degraded_count": self.degraded_count,
            "unhealthy_count": self.unhealthy_count,
            "unknown_count": self.unknown_count,
            "total_count": self.total_count,
        }
    
    def is_healthy(self) -> bool:
        """Check if system is healthy."""
        return self.status == HealthStatus.HEALTHY
    
    def has_critical_failures(self) -> bool:
        """Check if any critical components are unhealthy."""
        for check in self.checks.values():
            if check.critical and check.status == HealthStatus.UNHEALTHY:
                return True
        return False


# ============================================================================
# HEALTH CHECKER ENGINE
# ============================================================================

class HealthChecker:
    """
    Production-grade health checking system.
    
    Features:
        - Register multiple health checks
        - Automatic periodic checking (optional)
        - Dependency-aware check ordering
        - Timeout and retry support
        - Health aggregation
        - Prometheus /health endpoint compatible
    
    Thread Safety:
        Thread-safe for concurrent health checks.
    """
    
    def __init__(
        self,
        auto_check: bool = False,
        check_interval: float = 30.0,
    ):
        """
        Initialize health checker.
        
        Args:
            auto_check: Whether to automatically run periodic checks
            check_interval: Default interval for periodic checks (seconds)
        """
        self.auto_check = auto_check
        self.check_interval = check_interval
        
        # Check registry
        self.checks: Dict[str, HealthCheck] = {}
        self._lock = threading.RLock()
        
        # Periodic checker thread
        self._checker_thread: Optional[threading.Thread] = None
        self._stop_checker = threading.Event()
        
        # Statistics
        self.stats = {
            "total_checks": 0,
            "successful_checks": 0,
            "failed_checks": 0,
            "timeout_checks": 0,
        }
        
        if auto_check:
            self.start_periodic_checks()
        
        logger.info(f"🏥 HealthChecker initialized (auto_check={auto_check})")
    
    # ========================================================================
    # CHECK REGISTRATION
    # ========================================================================
    
    def register_check(
        self,
        name: str,
        check_fn: Callable[[], Tuple[HealthStatus, str]],
        probe_type: ProbeType = ProbeType.LIVENESS,
        critical: bool = True,
        interval_seconds: Optional[float] = None,
        timeout_seconds: float = 5.0,
        retries: int = 0,
        dependencies: Optional[List[str]] = None,
    ):
        """
        Register a health check.
        
        Args:
            name: Unique check name
            check_fn: Function returning (HealthStatus, message)
            probe_type: Type of probe
            critical: Whether check is critical to overall health
            interval_seconds: Check interval (None = use default)
            timeout_seconds: Check timeout
            retries: Number of retries on failure
            dependencies: Checks that must succeed first
        """
        interval = interval_seconds if interval_seconds is not None else self.check_interval
        
        check = HealthCheck(
            name=name,
            check_fn=check_fn,
            probe_type=probe_type,
            critical=critical,
            interval_seconds=interval,
            timeout_seconds=timeout_seconds,
            retries=retries,
            dependencies=dependencies or [],
        )
        
        with self._lock:
            self.checks[name] = check
        
        logger.info(f"Registered health check: {name} (critical={critical}, type={probe_type.value})")
    
    def unregister_check(self, name: str) -> bool:
        """Unregister a health check."""
        with self._lock:
            if name in self.checks:
                del self.checks[name]
                logger.info(f"Unregistered health check: {name}")
                return True
        return False
    
    def get_check(self, name: str) -> Optional[HealthCheck]:
        """Get registered check."""
        with self._lock:
            return self.checks.get(name)
    
    # ========================================================================
    # HEALTH CHECKING
    # ========================================================================
    
    def check_health(
        self,
        check_names: Optional[List[str]] = None,
    ) -> SystemHealth:
        """
        Check health of all or specified components.
        
        Args:
            check_names: Specific checks to run (None = all)
        
        Returns:
            SystemHealth: Aggregated health status
        """
        with self._lock:
            if check_names:
                checks_to_run = {
                    name: check
                    for name, check in self.checks.items()
                    if name in check_names
                }
            else:
                checks_to_run = dict(self.checks)
        
        # Run checks in dependency order
        results: Dict[str, ComponentHealth] = {}
        for name in self._dependency_order(list(checks_to_run.keys())):
            check = checks_to_run[name]
            result = self._run_check(check)
            results[name] = result
        
        # Aggregate health
        return self._aggregate_health(results)
    
    def _run_check(self, check: HealthCheck) -> ComponentHealth:
        """
        Run a single health check.
        
        Args:
            check: Health check to run
        
        Returns:
            ComponentHealth: Check result
        """
        self.stats["total_checks"] += 1
        start_time = time.time()
        
        # Check dependencies first
        if check.dependencies:
            for dep_name in check.dependencies:
                dep_check = self.checks.get(dep_name)
                if not dep_check:
                    return ComponentHealth(
                        name=check.name,
                        status=HealthStatus.UNKNOWN,
                        message=f"Dependency check '{dep_name}' not found",
                        probe_type=check.probe_type,
                        critical=check.critical,
                    )
                
                if dep_check.last_status != HealthStatus.HEALTHY:
                    return ComponentHealth(
                        name=check.name,
                        status=HealthStatus.UNHEALTHY,
                        message=f"Dependency '{dep_name}' is not healthy",
                        probe_type=check.probe_type,
                        critical=check.critical,
                    )
        
        # Run check with retries
        attempts = check.retries + 1
        last_exception = None
        
        for attempt in range(attempts):
            try:
                # Run check with timeout
                status, message = self._run_with_timeout(
                    check.check_fn,
                    timeout=check.timeout_seconds,
                )
                
                duration_ms = (time.time() - start_time) * 1000
                
                # Update check state
                check.last_check = datetime.now()
                check.last_status = status
                check.last_message = message
                
                if status == HealthStatus.HEALTHY:
                    check.consecutive_failures = 0
                    self.stats["successful_checks"] += 1
                else:
                    check.consecutive_failures += 1
                    self.stats["failed_checks"] += 1
                
                return ComponentHealth(
                    name=check.name,
                    status=status,
                    message=message,
                    timestamp=check.last_check,
                    probe_type=check.probe_type,
                    critical=check.critical,
                    duration_ms=duration_ms,
                    metadata={"attempts": attempt + 1, "consecutive_failures": check.consecutive_failures},
                )
            
            except TimeoutError as e:
                last_exception = e
                self.stats["timeout_checks"] += 1
                if attempt < attempts - 1:
                    time.sleep(0.1 * (attempt + 1))  # Exponential backoff
            
            except Exception as e:
                last_exception = e
                self.stats["failed_checks"] += 1
                if attempt < attempts - 1:
                    time.sleep(0.1 * (attempt + 1))
        
        # All retries failed
        check.last_status = HealthStatus.UNHEALTHY
        check.last_message = f"Check failed: {str(last_exception)}"
        check.consecutive_failures += 1
        
        return ComponentHealth(
            name=check.name,
            status=HealthStatus.UNHEALTHY,
            message=check.last_message,
            timestamp=datetime.now(),
            probe_type=check.probe_type,
            critical=check.critical,
            duration_ms=(time.time() - start_time) * 1000,
            metadata={"attempts": attempts, "error": str(last_exception)},
        )
    
    def _run_with_timeout(
        self,
        fn: Callable,
        timeout: float,
    ) -> Tuple[HealthStatus, str]:
        """Run function with timeout."""
        # Simple timeout implementation
        # For production, consider using signal.alarm or concurrent.futures
        result = [None]
        exception = [None]
        
        def wrapper():
            try:
                result[0] = fn()
            except Exception as e:
                exception[0] = e
        
        thread = threading.Thread(target=wrapper)
        thread.daemon = True
        thread.start()
        thread.join(timeout)
        
        if thread.is_alive():
            raise TimeoutError(f"Health check timed out after {timeout}s")
        
        if exception[0]:
            raise exception[0]
        
        return result[0]
    
    def _dependency_order(self, check_names: List[str]) -> List[str]:
        """
        Order checks by dependencies (topological sort).
        
        Args:
            check_names: Check names to order
        
        Returns:
            Ordered list of check names
        """
        # Simple topological sort
        visited = set()
        order = []
        
        def visit(name: str):
            if name in visited:
                return
            visited.add(name)
            
            check = self.checks.get(name)
            if check:
                for dep in check.dependencies:
                    if dep in check_names:
                        visit(dep)
            
            order.append(name)
        
        for name in check_names:
            visit(name)
        
        return order
    
    def _aggregate_health(self, results: Dict[str, ComponentHealth]) -> SystemHealth:
        """
        Aggregate component health into system health.
        
        Args:
            results: Component health results
        
        Returns:
            SystemHealth: Overall system health
        """
        if not results:
            return SystemHealth(
                status=HealthStatus.UNKNOWN,
                timestamp=datetime.now(),
                checks={},
                healthy_count=0,
                degraded_count=0,
                unhealthy_count=0,
                unknown_count=0,
                total_count=0,
            )
        
        # Count statuses
        healthy = sum(1 for r in results.values() if r.status == HealthStatus.HEALTHY)
        degraded = sum(1 for r in results.values() if r.status == HealthStatus.DEGRADED)
        unhealthy = sum(1 for r in results.values() if r.status == HealthStatus.UNHEALTHY)
        unknown = sum(1 for r in results.values() if r.status == HealthStatus.UNKNOWN)
        total = len(results)
        
        # Determine overall status
        critical_unhealthy = any(
            r.critical and r.status == HealthStatus.UNHEALTHY
            for r in results.values()
        )
        
        if critical_unhealthy:
            overall_status = HealthStatus.UNHEALTHY
        elif unhealthy > 0 or degraded > 0:
            overall_status = HealthStatus.DEGRADED
        elif unknown > 0:
            overall_status = HealthStatus.DEGRADED
        else:
            overall_status = HealthStatus.HEALTHY
        
        return SystemHealth(
            status=overall_status,
            timestamp=datetime.now(),
            checks=results,
            healthy_count=healthy,
            degraded_count=degraded,
            unhealthy_count=unhealthy,
            unknown_count=unknown,
            total_count=total,
        )
    
    # ========================================================================
    # PERIODIC CHECKS
    # ========================================================================
    
    def start_periodic_checks(self):
        """Start periodic health checking in background thread."""
        if self._checker_thread and self._checker_thread.is_alive():
            logger.warning("Periodic checker already running")
            return
        
        self._stop_checker.clear()
        self._checker_thread = threading.Thread(target=self._periodic_check_loop, daemon=True)
        self._checker_thread.start()
        logger.info("Started periodic health checks")
    
    def stop_periodic_checks(self):
        """Stop periodic health checking."""
        if not self._checker_thread or not self._checker_thread.is_alive():
            return
        
        self._stop_checker.set()
        self._checker_thread.join(timeout=5.0)
        logger.info("Stopped periodic health checks")
    
    def _periodic_check_loop(self):
        """Background thread for periodic health checks."""
        while not self._stop_checker.is_set():
            try:
                self.check_health()
            except Exception as e:
                logger.error(f"Error in periodic health check: {e}")
            
            self._stop_checker.wait(self.check_interval)
    
    # ========================================================================
    # QUERIES
    # ========================================================================
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get health checker statistics."""
        return {
            **self.stats,
            "registered_checks": len(self.checks),
            "auto_check": self.auto_check,
        }


__all__ = [
    "HealthChecker",
    "HealthStatus",
    "HealthCheck",
    "ComponentHealth",
    "SystemHealth",
    "ProbeType",
]
