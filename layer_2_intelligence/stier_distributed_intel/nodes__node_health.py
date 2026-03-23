# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Node Health
# ═══════════════════════════════════════════════════════════════════════════════

"""
Node health monitoring.

Monitors and reports node health status.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Callable


class HealthStatus(Enum):
    """Health status levels."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


class CheckType(Enum):
    """Types of health checks."""
    LIVENESS = "liveness"
    READINESS = "readiness"
    STARTUP = "startup"
    CUSTOM = "custom"


@dataclass
class HealthCheck:
    """Health check definition."""
    id: str
    check_type: CheckType
    name: str
    checker: Callable[[], bool]
    interval_seconds: int = 30
    timeout_seconds: int = 5
    last_check: Optional[datetime] = None
    last_result: Optional[bool] = None
    failure_count: int = 0


@dataclass
class HealthReport:
    """Health check report."""
    status: HealthStatus
    checks: Dict[str, bool]
    timestamp: datetime
    details: Dict[str, Any] = field(default_factory=dict)


class NodeHealth:
    """
    Node health status.
    
    Tracks health of a node.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._status = HealthStatus.UNKNOWN
        self._checks: Dict[str, HealthCheck] = {}
        self._history: List[HealthReport] = []
        
        # Health thresholds
        self._failure_threshold = 3
        
        # Statistics
        self._stats = {
            "checks_executed": 0,
            "checks_passed": 0,
            "checks_failed": 0,
        }
    
    @property
    def status(self) -> HealthStatus:
        """Get current health status."""
        return self._status
    
    def register_check(
        self,
        check_type: CheckType,
        name: str,
        checker: Callable[[], bool],
        interval_seconds: int = 30,
    ) -> HealthCheck:
        """Register a health check."""
        check_id = f"{check_type.value}:{name}"
        
        check = HealthCheck(
            id=check_id,
            check_type=check_type,
            name=name,
            checker=checker,
            interval_seconds=interval_seconds,
        )
        
        self._checks[check_id] = check
        
        return check
    
    def unregister_check(self, check_id: str) -> Dict[str, Any]:
        """Unregister a health check."""
        if check_id not in self._checks:
            return {"unregistered": False, "reason": "not_found"}
        
        del self._checks[check_id]
        
        return {"unregistered": True, "check_id": check_id}
    
    def execute_check(
        self,
        check_id: str,
    ) -> Dict[str, Any]:
        """Execute a specific health check."""
        if check_id not in self._checks:
            return {"executed": False, "reason": "not_found"}
        
        check = self._checks[check_id]
        self._stats["checks_executed"] += 1
        
        try:
            result = check.checker()
            check.last_result = result
            check.last_check = datetime.now()
            
            if result:
                check.failure_count = 0
                self._stats["checks_passed"] += 1
            else:
                check.failure_count += 1
                self._stats["checks_failed"] += 1
            
            return {
                "executed": True,
                "check_id": check_id,
                "result": result,
            }
        except Exception as e:
            check.failure_count += 1
            check.last_result = False
            check.last_check = datetime.now()
            self._stats["checks_failed"] += 1
            
            return {
                "executed": True,
                "check_id": check_id,
                "result": False,
                "error": str(e),
            }
    
    def execute_all_checks(self) -> HealthReport:
        """Execute all health checks."""
        results = {}
        
        for check_id in self._checks:
            result = self.execute_check(check_id)
            results[check_id] = result.get("result", False)
        
        # Determine overall status
        if not results:
            status = HealthStatus.UNKNOWN
        elif all(results.values()):
            status = HealthStatus.HEALTHY
        elif any(results.values()):
            status = HealthStatus.DEGRADED
        else:
            status = HealthStatus.UNHEALTHY
        
        self._status = status
        
        report = HealthReport(
            status=status,
            checks=results,
            timestamp=datetime.now(),
        )
        
        self._history.append(report)
        
        return report
    
    def get_due_checks(self) -> List[HealthCheck]:
        """Get checks that are due for execution."""
        now = datetime.now()
        due = []
        
        for check in self._checks.values():
            if check.last_check is None:
                due.append(check)
            elif now - check.last_check > timedelta(seconds=check.interval_seconds):
                due.append(check)
        
        return due
    
    def is_healthy(self) -> bool:
        """Check if node is healthy."""
        return self._status == HealthStatus.HEALTHY
    
    def is_ready(self) -> bool:
        """Check if node is ready."""
        readiness_checks = [
            c for c in self._checks.values()
            if c.check_type == CheckType.READINESS
        ]
        
        return all(c.last_result for c in readiness_checks if c.last_result is not None)
    
    def is_live(self) -> bool:
        """Check if node is live."""
        liveness_checks = [
            c for c in self._checks.values()
            if c.check_type == CheckType.LIVENESS
        ]
        
        return all(c.last_result for c in liveness_checks if c.last_result is not None)
    
    def get_report(self) -> HealthReport:
        """Get current health report."""
        return HealthReport(
            status=self._status,
            checks={c.id: c.last_result or False for c in self._checks.values()},
            timestamp=datetime.now(),
            details={
                "checks_registered": len(self._checks),
                "failure_counts": {
                    c.id: c.failure_count for c in self._checks.values()
                },
            },
        )
    
    def get_history(
        self,
        limit: int = 10,
    ) -> List[HealthReport]:
        """Get health history."""
        return self._history[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get health statistics."""
        return {
            "node_id": self._node_id,
            "status": self._status.value,
            "checks_registered": len(self._checks),
            **self._stats,
        }


class HealthChecker:
    """
    Health checker utility.
    
    Provides common health check implementations.
    """
    
    @staticmethod
    def memory_check(threshold: float = 0.9) -> Callable[[], bool]:
        """Create memory usage check."""
        def check() -> bool:
            # Simulated - in production use psutil
            return True
        return check
    
    @staticmethod
    def cpu_check(threshold: float = 0.9) -> Callable[[], bool]:
        """Create CPU usage check."""
        def check() -> bool:
            # Simulated
            return True
        return check
    
    @staticmethod
    def disk_check(threshold: float = 0.9) -> Callable[[], bool]:
        """Create disk usage check."""
        def check() -> bool:
            # Simulated
            return True
        return check
    
    @staticmethod
    def network_check(host: str = "localhost") -> Callable[[], bool]:
        """Create network connectivity check."""
        def check() -> bool:
            # Simulated
            return True
        return check
    
    @staticmethod
    def service_check(url: str) -> Callable[[], bool]:
        """Create service availability check."""
        def check() -> bool:
            # Simulated
            return True
        return check
