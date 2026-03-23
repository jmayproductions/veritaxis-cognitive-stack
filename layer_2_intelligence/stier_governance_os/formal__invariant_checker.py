"""
S_TIER LLM Core - Invariant Checker
====================================

Verification engine for checking invariants and enforcing guarantees.

Migrated from: llm_framework/enterprise/decision_system/formal/invariant_checker.py
Version: 2.0.0
Migration Date: 2026-01-26
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from .invariants import (
    ALL_INVARIANTS,
    FailureClass,
    Invariant,
    InvariantViolation,
    INVARIANTS_BY_CLASS,
)
from .proof_objects import (
    create_invariant_hold_proof,
    InvariantHoldProof,
)


@dataclass(frozen=True)
class CheckerConfig:
    """Configuration for invariant checking."""
    
    check_determinism: bool = True
    check_auditability: bool = True
    check_non_retroactivity: bool = True
    check_escalation_integrity: bool = True
    check_learning_constraints: bool = True
    check_conflict_completeness: bool = True
    check_deadlock_visibility: bool = True
    check_human_boundary: bool = True
    
    halt_on_hard_failure: bool = True
    halt_on_unacceptable_failure: bool = True
    
    generate_hold_proofs: bool = True
    generate_violation_proofs: bool = True
    
    max_check_duration_ms: float = 5000.0
    parallel_checks: bool = False
    
    invariant_overrides: Dict[str, bool] = field(default_factory=dict)
    
    def is_invariant_enabled(self, invariant: Invariant) -> bool:
        """Check if a specific invariant is enabled."""
        if invariant.invariant_id in self.invariant_overrides:
            return self.invariant_overrides[invariant.invariant_id]
        
        class_checks = {
            "DETERMINISM": self.check_determinism,
            "AUDITABILITY": self.check_auditability,
            "NON_RETROACTIVITY": self.check_non_retroactivity,
            "ESCALATION_INTEGRITY": self.check_escalation_integrity,
            "LEARNING_CONSTRAINTS": self.check_learning_constraints,
            "CONFLICT_COMPLETENESS": self.check_conflict_completeness,
            "DEADLOCK_VISIBILITY": self.check_deadlock_visibility,
            "HUMAN_BOUNDARY": self.check_human_boundary,
        }
        
        return class_checks.get(invariant.invariant_class, True)


PARANOID_CONFIG = CheckerConfig(
    halt_on_hard_failure=True,
    halt_on_unacceptable_failure=True,
    generate_hold_proofs=True,
    generate_violation_proofs=True,
)

BALANCED_CONFIG = CheckerConfig(
    halt_on_hard_failure=True,
    halt_on_unacceptable_failure=True,
    generate_hold_proofs=False,
    generate_violation_proofs=True,
)

DEVELOPMENT_CONFIG = CheckerConfig(
    halt_on_hard_failure=False,
    halt_on_unacceptable_failure=True,
    generate_hold_proofs=True,
    generate_violation_proofs=True,
)


@dataclass(frozen=True)
class InvariantCheckResult:
    """Result of checking a single invariant."""
    
    invariant_id: str
    invariant_class: str
    checked: bool
    held: bool
    duration_ms: float
    violation: Optional[InvariantViolation] = None
    proof: Optional[InvariantHoldProof] = None
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "invariant_id": self.invariant_id,
            "invariant_class": self.invariant_class,
            "checked": self.checked,
            "held": self.held,
            "duration_ms": self.duration_ms,
            "violation": self.violation.to_canonical_json() if self.violation else None,
            "error": self.error,
        }


@dataclass(frozen=True)
class CheckerResult:
    """Complete result of running invariant checker."""
    
    timestamp: str
    config_hash: str
    context_hash: str
    total_invariants: int
    invariants_checked: int
    invariants_held: int
    invariants_violated: int
    check_results: Tuple[InvariantCheckResult, ...]
    total_duration_ms: float
    hard_failures: Tuple[InvariantViolation, ...]
    soft_failures: Tuple[InvariantViolation, ...]
    observable_failures: Tuple[InvariantViolation, ...]
    unacceptable_failures: Tuple[InvariantViolation, ...]
    
    @property
    def has_hard_failures(self) -> bool:
        return len(self.hard_failures) > 0
    
    @property
    def has_unacceptable_failures(self) -> bool:
        return len(self.unacceptable_failures) > 0
    
    @property
    def requires_halt(self) -> bool:
        return self.has_hard_failures or self.has_unacceptable_failures
    
    @property
    def all_held(self) -> bool:
        return self.invariants_violated == 0
    
    def get_violation_summary(self) -> Dict[str, int]:
        summary: Dict[str, int] = {}
        for result in self.check_results:
            if result.violation:
                cls = result.invariant_class
                summary[cls] = summary.get(cls, 0) + 1
        return summary
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "config_hash": self.config_hash,
            "context_hash": self.context_hash,
            "total_invariants": self.total_invariants,
            "invariants_checked": self.invariants_checked,
            "invariants_held": self.invariants_held,
            "invariants_violated": self.invariants_violated,
            "total_duration_ms": self.total_duration_ms,
            "requires_halt": self.requires_halt,
            "hard_failure_count": len(self.hard_failures),
            "soft_failure_count": len(self.soft_failures),
            "observable_failure_count": len(self.observable_failures),
            "unacceptable_failure_count": len(self.unacceptable_failures),
        }


class SystemHaltRequired(Exception):
    """Raised when invariant violations require system halt."""
    
    def __init__(self, result: CheckerResult, message: str = ""):
        self.result = result
        self.violations = result.hard_failures + result.unacceptable_failures
        
        if not message:
            message = self._build_message()
        
        super().__init__(message)
    
    def _build_message(self) -> str:
        lines = [
            "SYSTEM HALT REQUIRED - INVARIANT VIOLATION DETECTED",
            "=" * 60,
            f"Hard Failures: {len(self.result.hard_failures)}",
            f"Unacceptable Failures: {len(self.result.unacceptable_failures)}",
            "",
        ]
        
        for violation in self.violations[:5]:
            lines.append(f"[{violation.invariant_id}] {violation.description}")
        
        if len(self.violations) > 5:
            lines.append(f"... and {len(self.violations) - 5} more")
        
        return "\n".join(lines)


class InvariantChecker:
    """Main invariant checking engine."""
    
    def __init__(self, config: Optional[CheckerConfig] = None):
        self.config = config or BALANCED_CONFIG
        self._config_hash = self._compute_config_hash()
    
    def _compute_config_hash(self) -> str:
        config_dict = {
            "check_determinism": self.config.check_determinism,
            "check_auditability": self.config.check_auditability,
            "check_non_retroactivity": self.config.check_non_retroactivity,
            "check_escalation_integrity": self.config.check_escalation_integrity,
            "check_learning_constraints": self.config.check_learning_constraints,
            "check_conflict_completeness": self.config.check_conflict_completeness,
            "check_deadlock_visibility": self.config.check_deadlock_visibility,
            "check_human_boundary": self.config.check_human_boundary,
            "halt_on_hard_failure": self.config.halt_on_hard_failure,
            "halt_on_unacceptable_failure": self.config.halt_on_unacceptable_failure,
            "overrides": self.config.invariant_overrides,
        }
        config_json = json.dumps(config_dict, sort_keys=True)
        return hashlib.sha256(config_json.encode()).hexdigest()
    
    def _compute_context_hash(self, context: Dict[str, Any]) -> str:
        def make_serializable(obj: Any) -> Any:
            if isinstance(obj, (str, int, float, bool, type(None))):
                return obj
            elif isinstance(obj, dict):
                return {k: make_serializable(v) for k, v in obj.items()}
            elif isinstance(obj, (list, tuple)):
                return [make_serializable(v) for v in obj]
            elif isinstance(obj, set):
                return sorted([make_serializable(v) for v in obj])
            else:
                return str(obj)
        
        serializable = make_serializable(context)
        context_json = json.dumps(serializable, sort_keys=True)
        return hashlib.sha256(context_json.encode()).hexdigest()
    
    def check_single(
        self,
        invariant: Invariant,
        context: Dict[str, Any],
    ) -> InvariantCheckResult:
        """Check a single invariant."""
        start_time = time.perf_counter()
        
        try:
            violation = invariant.check(context)
            duration_ms = (time.perf_counter() - start_time) * 1000
            
            if violation is None:
                proof = None
                if self.config.generate_hold_proofs:
                    proof = create_invariant_hold_proof(
                        invariant_id=invariant.invariant_id,
                        invariant_class=invariant.invariant_class,
                        context_hash=self._compute_context_hash(context),
                        duration_ms=duration_ms,
                    )
                
                return InvariantCheckResult(
                    invariant_id=invariant.invariant_id,
                    invariant_class=invariant.invariant_class,
                    checked=True,
                    held=True,
                    duration_ms=duration_ms,
                    proof=proof,
                )
            else:
                return InvariantCheckResult(
                    invariant_id=invariant.invariant_id,
                    invariant_class=invariant.invariant_class,
                    checked=True,
                    held=False,
                    duration_ms=duration_ms,
                    violation=violation,
                )
                
        except Exception as e:
            duration_ms = (time.perf_counter() - start_time) * 1000
            return InvariantCheckResult(
                invariant_id=invariant.invariant_id,
                invariant_class=invariant.invariant_class,
                checked=False,
                held=False,
                duration_ms=duration_ms,
                error=f"Check failed with exception: {type(e).__name__}: {str(e)}",
            )
    
    def check_class(
        self,
        invariant_class: str,
        context: Dict[str, Any],
    ) -> List[InvariantCheckResult]:
        """Check all invariants in a class."""
        invariants = INVARIANTS_BY_CLASS.get(invariant_class, [])
        results = []
        
        for invariant in invariants:
            if self.config.is_invariant_enabled(invariant):
                result = self.check_single(invariant, context)
                results.append(result)
        
        return results
    
    def check_all(
        self,
        context: Dict[str, Any],
        invariants: Optional[List[Invariant]] = None,
    ) -> CheckerResult:
        """Check all enabled invariants."""
        start_time = time.perf_counter()
        timestamp = datetime.utcnow().isoformat() + "Z"
        
        if invariants is None:
            invariants = ALL_INVARIANTS
        
        results: List[InvariantCheckResult] = []
        hard_failures: List[InvariantViolation] = []
        soft_failures: List[InvariantViolation] = []
        observable_failures: List[InvariantViolation] = []
        unacceptable_failures: List[InvariantViolation] = []
        
        invariants_held = 0
        invariants_checked = 0
        
        for invariant in invariants:
            if not self.config.is_invariant_enabled(invariant):
                continue
            
            result = self.check_single(invariant, context)
            results.append(result)
            invariants_checked += 1
            
            if result.held:
                invariants_held += 1
            elif result.violation:
                if result.violation.failure_class == FailureClass.HARD_FAILURE:
                    hard_failures.append(result.violation)
                elif result.violation.failure_class == FailureClass.SOFT_FAILURE:
                    soft_failures.append(result.violation)
                elif result.violation.failure_class == FailureClass.OBSERVABLE_FAILURE:
                    observable_failures.append(result.violation)
                elif result.violation.failure_class == FailureClass.UNACCEPTABLE_FAILURE:
                    unacceptable_failures.append(result.violation)
            elif result.error:
                violation = InvariantViolation(
                    invariant_id=result.invariant_id,
                    invariant_class=result.invariant_class,
                    failure_class=FailureClass.UNACCEPTABLE_FAILURE,
                    timestamp=timestamp,
                    description=f"Invariant check failed: {result.error}",
                    evidence={"error": result.error},
                    expected="Check completes without exception",
                    actual=f"Exception: {result.error}",
                    remediation="Fix invariant check implementation",
                )
                unacceptable_failures.append(violation)
        
        total_duration = (time.perf_counter() - start_time) * 1000
        
        checker_result = CheckerResult(
            timestamp=timestamp,
            config_hash=self._config_hash,
            context_hash=self._compute_context_hash(context),
            total_invariants=len(ALL_INVARIANTS),
            invariants_checked=invariants_checked,
            invariants_held=invariants_held,
            invariants_violated=len(hard_failures) + len(soft_failures) + 
                               len(observable_failures) + len(unacceptable_failures),
            check_results=tuple(results),
            total_duration_ms=total_duration,
            hard_failures=tuple(hard_failures),
            soft_failures=tuple(soft_failures),
            observable_failures=tuple(observable_failures),
            unacceptable_failures=tuple(unacceptable_failures),
        )
        
        if self.config.halt_on_hard_failure and checker_result.has_hard_failures:
            raise SystemHaltRequired(checker_result)
        
        if self.config.halt_on_unacceptable_failure and checker_result.has_unacceptable_failures:
            raise SystemHaltRequired(checker_result)
        
        return checker_result


def create_paranoid_checker() -> InvariantChecker:
    """Create checker with paranoid (maximum) settings."""
    return InvariantChecker(PARANOID_CONFIG)


def create_balanced_checker() -> InvariantChecker:
    """Create checker with balanced settings."""
    return InvariantChecker(BALANCED_CONFIG)


def create_development_checker() -> InvariantChecker:
    """Create checker for development (non-halting)."""
    return InvariantChecker(DEVELOPMENT_CONFIG)


def format_violation_report(violations: List[InvariantViolation]) -> str:
    """Format a list of violations into a human-readable report."""
    if not violations:
        return "No violations detected."
    
    lines = [
        "=" * 70,
        "INVARIANT VIOLATION REPORT",
        "=" * 70,
        f"Total Violations: {len(violations)}",
        "",
    ]
    
    by_class: Dict[str, List[InvariantViolation]] = {}
    for v in violations:
        if v.invariant_class not in by_class:
            by_class[v.invariant_class] = []
        by_class[v.invariant_class].append(v)
    
    for cls, class_violations in sorted(by_class.items()):
        lines.append(f"\n[{cls}] - {len(class_violations)} violation(s)")
        lines.append("-" * 50)
        
        for v in class_violations:
            lines.append(f"  ID: {v.invariant_id}")
            lines.append(f"  Severity: {v.failure_class.name}")
            lines.append(f"  Description: {v.description}")
            lines.append(f"  Expected: {v.expected}")
            lines.append(f"  Actual: {v.actual}")
            lines.append(f"  Remediation: {v.remediation}")
            lines.append("")
    
    lines.append("=" * 70)
    return "\n".join(lines)


def format_checker_summary(result: CheckerResult) -> str:
    """Format a checker result into a summary string."""
    status = "✓ PASSED" if result.all_held else "✗ FAILED"
    
    lines = [
        f"Invariant Check {status}",
        f"  Checked: {result.invariants_checked}/{result.total_invariants}",
        f"  Held: {result.invariants_held}",
        f"  Violated: {result.invariants_violated}",
        f"  Duration: {result.total_duration_ms:.2f}ms",
    ]
    
    if not result.all_held:
        lines.append(f"  Hard Failures: {len(result.hard_failures)}")
        lines.append(f"  Soft Failures: {len(result.soft_failures)}")
        lines.append(f"  Observable Failures: {len(result.observable_failures)}")
        lines.append(f"  Unacceptable Failures: {len(result.unacceptable_failures)}")
        
        if result.requires_halt:
            lines.append("  *** SYSTEM HALT REQUIRED ***")
    
    return "\n".join(lines)
