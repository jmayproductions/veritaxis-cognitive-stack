# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Self-Diagnostics
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class DiagnosticLevel(str, Enum):
    """Levels of diagnostic severity."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class DiagnosticCategory(str, Enum):
    """Categories of diagnostics."""
    SYSTEM = "system"
    COMPONENT = "component"
    INTEGRATION = "integration"
    PERFORMANCE = "performance"
    SECURITY = "security"


@dataclass
class DiagnosticResult:
    """Result of a diagnostic check."""
    result_id: str
    name: str
    category: DiagnosticCategory
    level: DiagnosticLevel
    passed: bool
    message: str
    details: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)
    duration_ms: float = 0.0


@dataclass
class DiagnosticCheck:
    """A diagnostic check definition."""
    check_id: str
    name: str
    category: DiagnosticCategory
    check_func: Callable[[], DiagnosticResult]
    enabled: bool = True
    interval_seconds: int = 300
    last_run: Optional[datetime] = None


class SelfDiagnostics:
    """
    Self-diagnostic system for health checks.
    
    Runs diagnostic checks to:
    - Detect system issues
    - Verify component health
    - Check integration status
    - Monitor performance
    """
    
    def __init__(self):
        self._checks: Dict[str, DiagnosticCheck] = {}
        self._results: List[DiagnosticResult] = []
        self._run_count = 0
        self._failure_count = 0
    
    def register_check(
        self,
        name: str,
        category: DiagnosticCategory,
        check_func: Callable[[], DiagnosticResult],
        interval_seconds: int = 300,
    ) -> DiagnosticCheck:
        """Register a diagnostic check."""
        check = DiagnosticCheck(
            check_id=str(uuid.uuid4()),
            name=name,
            category=category,
            check_func=check_func,
            interval_seconds=interval_seconds,
        )
        
        self._checks[check.check_id] = check
        return check
    
    def run_check(self, check_id: str) -> Optional[DiagnosticResult]:
        """Run a specific diagnostic check."""
        if check_id not in self._checks:
            return None
        
        check = self._checks[check_id]
        
        if not check.enabled:
            return None
        
        start_time = datetime.now()
        
        try:
            result = check.check_func()
            result.duration_ms = (datetime.now() - start_time).total_seconds() * 1000
        except Exception as e:
            result = DiagnosticResult(
                result_id=str(uuid.uuid4()),
                name=check.name,
                category=check.category,
                level=DiagnosticLevel.ERROR,
                passed=False,
                message=f"Check failed with exception: {str(e)}",
                details={"exception": str(e)},
                duration_ms=(datetime.now() - start_time).total_seconds() * 1000,
            )
        
        check.last_run = datetime.now()
        self._results.append(result)
        self._run_count += 1
        
        if not result.passed:
            self._failure_count += 1
        
        return result
    
    def run_all_checks(
        self,
        category: Optional[DiagnosticCategory] = None,
    ) -> List[DiagnosticResult]:
        """Run all diagnostic checks."""
        results = []
        
        for check in self._checks.values():
            if category and check.category != category:
                continue
            
            result = self.run_check(check.check_id)
            if result:
                results.append(result)
        
        return results
    
    def run_due_checks(self) -> List[DiagnosticResult]:
        """Run checks that are due based on interval."""
        results = []
        now = datetime.now()
        
        for check in self._checks.values():
            if not check.enabled:
                continue
            
            if check.last_run is None:
                should_run = True
            else:
                elapsed = (now - check.last_run).total_seconds()
                should_run = elapsed >= check.interval_seconds
            
            if should_run:
                result = self.run_check(check.check_id)
                if result:
                    results.append(result)
        
        return results
    
    def create_system_check(
        self,
        name: str,
        condition: Callable[[], bool],
        success_message: str = "Check passed",
        failure_message: str = "Check failed",
    ) -> DiagnosticCheck:
        """Create a simple system check."""
        def check_func() -> DiagnosticResult:
            passed = condition()
            return DiagnosticResult(
                result_id=str(uuid.uuid4()),
                name=name,
                category=DiagnosticCategory.SYSTEM,
                level=DiagnosticLevel.INFO if passed else DiagnosticLevel.ERROR,
                passed=passed,
                message=success_message if passed else failure_message,
                details={},
            )
        
        return self.register_check(name, DiagnosticCategory.SYSTEM, check_func)
    
    def create_threshold_check(
        self,
        name: str,
        value_func: Callable[[], float],
        threshold: float,
        comparison: str = "less_than",
        category: DiagnosticCategory = DiagnosticCategory.PERFORMANCE,
    ) -> DiagnosticCheck:
        """Create a threshold-based check."""
        def check_func() -> DiagnosticResult:
            value = value_func()
            
            if comparison == "less_than":
                passed = value < threshold
            elif comparison == "greater_than":
                passed = value > threshold
            elif comparison == "equals":
                passed = value == threshold
            else:
                passed = value < threshold
            
            return DiagnosticResult(
                result_id=str(uuid.uuid4()),
                name=name,
                category=category,
                level=DiagnosticLevel.INFO if passed else DiagnosticLevel.WARNING,
                passed=passed,
                message=f"Value: {value}, Threshold: {threshold}, Comparison: {comparison}",
                details={"value": value, "threshold": threshold},
            )
        
        return self.register_check(name, category, check_func)
    
    def enable_check(self, check_id: str) -> bool:
        """Enable a diagnostic check."""
        if check_id in self._checks:
            self._checks[check_id].enabled = True
            return True
        return False
    
    def disable_check(self, check_id: str) -> bool:
        """Disable a diagnostic check."""
        if check_id in self._checks:
            self._checks[check_id].enabled = False
            return True
        return False
    
    def get_failing_checks(self) -> List[DiagnosticResult]:
        """Get recent failing check results."""
        return [r for r in self._results if not r.passed]
    
    def get_results_by_level(
        self,
        level: DiagnosticLevel,
    ) -> List[DiagnosticResult]:
        """Get results filtered by level."""
        return [r for r in self._results if r.level == level]
    
    def get_health_summary(self) -> Dict[str, Any]:
        """Get overall health summary."""
        if not self._results:
            return {"status": "unknown", "checks_run": 0}
        
        recent = self._results[-100:]
        passed = sum(1 for r in recent if r.passed)
        failed = len(recent) - passed
        
        if failed == 0:
            status = "healthy"
        elif failed / len(recent) < 0.1:
            status = "mostly_healthy"
        elif failed / len(recent) < 0.3:
            status = "degraded"
        else:
            status = "unhealthy"
        
        return {
            "status": status,
            "checks_run": len(recent),
            "passed": passed,
            "failed": failed,
            "pass_rate": passed / len(recent) if recent else 0,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get diagnostic statistics."""
        by_category = {}
        for check in self._checks.values():
            by_category[check.category.value] = by_category.get(check.category.value, 0) + 1
        
        return {
            "total_checks": len(self._checks),
            "enabled_checks": sum(1 for c in self._checks.values() if c.enabled),
            "total_runs": self._run_count,
            "total_failures": self._failure_count,
            "failure_rate": self._failure_count / self._run_count if self._run_count > 0 else 0,
            "by_category": by_category,
        }
