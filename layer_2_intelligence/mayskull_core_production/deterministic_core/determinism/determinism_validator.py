# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Determinism Validator
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
import uuid


class DeterminismLevel(str, Enum):
    """Determinism levels."""
    FULL = "full"           # Completely deterministic
    PARTIAL = "partial"     # Some nondeterminism controlled
    NONE = "none"           # No determinism guarantees


@dataclass
class DeterminismReport:
    """Report on determinism validation."""
    report_id: str
    execution_id: str
    level: DeterminismLevel
    validated_at: datetime
    runs_compared: int = 0
    identical_runs: int = 0
    divergent_runs: int = 0
    issues: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


class DeterminismValidator:
    """
    Validates execution determinism.
    
    Verifies:
    - Reproducibility
    - Consistent outputs
    - Controlled entropy
    """
    
    def __init__(self):
        self._reports: Dict[str, DeterminismReport] = []
        self._validators: Dict[str, Callable] = {}
    
    async def validate(
        self,
        executor: Callable,
        input_data: Any,
        execution_id: str,
        runs: int = 3,
    ) -> DeterminismReport:
        """
        Validate determinism by running multiple times.
        
        Args:
            executor: Function to execute
            input_data: Input for execution
            execution_id: Execution identifier
            runs: Number of runs to compare
            
        Returns:
            DeterminismReport
        """
        results = []
        issues = []
        
        for i in range(runs):
            try:
                result = await executor(input_data)
                results.append(result)
            except Exception as e:
                issues.append(f"Run {i + 1} failed: {str(e)}")
        
        # Compare results
        identical = 0
        divergent = 0
        
        if len(results) > 1:
            reference = results[0]
            for i, result in enumerate(results[1:], start=2):
                if self._compare_results(reference, result):
                    identical += 1
                else:
                    divergent += 1
                    issues.append(f"Run {i} diverged from reference")
        
        # Determine level
        if divergent == 0 and len(issues) == 0:
            level = DeterminismLevel.FULL
        elif divergent < len(results) / 2:
            level = DeterminismLevel.PARTIAL
        else:
            level = DeterminismLevel.NONE
        
        # Generate recommendations
        recommendations = self._generate_recommendations(issues, level)
        
        report = DeterminismReport(
            report_id=str(uuid.uuid4()),
            execution_id=execution_id,
            level=level,
            validated_at=datetime.now(),
            runs_compared=runs,
            identical_runs=identical + 1 if results else 0,
            divergent_runs=divergent,
            issues=issues,
            recommendations=recommendations,
        )
        
        self._reports.append(report)
        return report
    
    def _compare_results(self, a: Any, b: Any) -> bool:
        """Compare two results for equality."""
        if type(a) != type(b):
            return False
        
        if isinstance(a, dict) and isinstance(b, dict):
            if set(a.keys()) != set(b.keys()):
                return False
            return all(self._compare_results(a[k], b[k]) for k in a)
        
        if isinstance(a, list) and isinstance(b, list):
            if len(a) != len(b):
                return False
            return all(self._compare_results(x, y) for x, y in zip(a, b))
        
        return a == b
    
    def _generate_recommendations(
        self,
        issues: List[str],
        level: DeterminismLevel,
    ) -> List[str]:
        """Generate recommendations based on issues."""
        recommendations = []
        
        if level == DeterminismLevel.NONE:
            recommendations.append("Review all sources of randomness")
            recommendations.append("Ensure seeds are set consistently")
            recommendations.append("Check for timestamp dependencies")
        
        if level == DeterminismLevel.PARTIAL:
            recommendations.append("Identify remaining nondeterminism sources")
            recommendations.append("Consider using EntropyLimiter")
        
        if "failed" in " ".join(issues).lower():
            recommendations.append("Fix execution failures before validating determinism")
        
        return recommendations
    
    def validate_hash_consistency(
        self,
        hashes: List[str],
        execution_id: str,
    ) -> DeterminismReport:
        """Validate hash consistency across runs."""
        issues = []
        
        unique_hashes = set(hashes)
        if len(unique_hashes) > 1:
            issues.append(f"Found {len(unique_hashes)} unique hashes across runs")
            level = DeterminismLevel.NONE
        else:
            level = DeterminismLevel.FULL
        
        report = DeterminismReport(
            report_id=str(uuid.uuid4()),
            execution_id=execution_id,
            level=level,
            validated_at=datetime.now(),
            runs_compared=len(hashes),
            identical_runs=len(hashes) if level == DeterminismLevel.FULL else 0,
            divergent_runs=len(hashes) - 1 if level == DeterminismLevel.NONE else 0,
            issues=issues,
        )
        
        self._reports.append(report)
        return report
    
    def register_validator(
        self,
        name: str,
        validator: Callable[[Any, Any], bool],
    ) -> None:
        """Register a custom validator."""
        self._validators[name] = validator
    
    def get_reports(
        self,
        execution_id: Optional[str] = None,
        level: Optional[DeterminismLevel] = None,
        limit: int = 100,
    ) -> List[DeterminismReport]:
        """Get validation reports."""
        reports = self._reports
        
        if execution_id:
            reports = [r for r in reports if r.execution_id == execution_id]
        if level:
            reports = [r for r in reports if r.level == level]
        
        return reports[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get validation statistics."""
        level_counts = {}
        for r in self._reports:
            l = r.level.value
            level_counts[l] = level_counts.get(l, 0) + 1
        
        return {
            "total_reports": len(self._reports),
            "level_counts": level_counts,
            "custom_validators": len(self._validators),
        }
