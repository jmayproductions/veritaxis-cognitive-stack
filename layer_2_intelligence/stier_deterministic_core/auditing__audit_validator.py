# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Audit Validator
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
import uuid


class ValidationStatus(str, Enum):
    """Validation statuses."""
    VALID = "valid"
    INVALID = "invalid"
    WARNING = "warning"


@dataclass
class ValidationIssue:
    """A validation issue."""
    issue_id: str
    severity: str
    category: str
    message: str
    location: Optional[str] = None


@dataclass
class AuditValidationResult:
    """Result of audit validation."""
    result_id: str
    status: ValidationStatus
    validated_at: datetime
    target_type: str
    target_id: str
    checks_passed: int = 0
    checks_failed: int = 0
    issues: List[ValidationIssue] = field(default_factory=list)


class AuditValidator:
    """
    Validates audit data for integrity and compliance.
    
    Validates:
    - Hash chain integrity
    - Entry completeness
    - Trail consistency
    """
    
    def __init__(self):
        self._rules: Dict[str, Callable] = {}
        self._results: List[AuditValidationResult] = []
    
    def add_rule(
        self,
        name: str,
        rule: Callable[[Dict[str, Any]], Optional[ValidationIssue]],
    ) -> None:
        """Add a validation rule."""
        self._rules[name] = rule
    
    def validate_entry(
        self,
        entry: Dict[str, Any],
    ) -> AuditValidationResult:
        """Validate a single audit entry."""
        result = AuditValidationResult(
            result_id=str(uuid.uuid4()),
            status=ValidationStatus.VALID,
            validated_at=datetime.now(),
            target_type="entry",
            target_id=entry.get("entry_id", "unknown"),
        )
        
        # Required fields check
        required = ["entry_id", "timestamp", "action"]
        for field in required:
            if field not in entry:
                result.issues.append(ValidationIssue(
                    issue_id=str(uuid.uuid4()),
                    severity="error",
                    category="missing_field",
                    message=f"Missing required field: {field}",
                ))
                result.checks_failed += 1
            else:
                result.checks_passed += 1
        
        # Apply custom rules
        for name, rule in self._rules.items():
            try:
                issue = rule(entry)
                if issue:
                    result.issues.append(issue)
                    result.checks_failed += 1
                else:
                    result.checks_passed += 1
            except Exception as e:
                result.issues.append(ValidationIssue(
                    issue_id=str(uuid.uuid4()),
                    severity="warning",
                    category="rule_error",
                    message=f"Rule '{name}' failed: {str(e)}",
                ))
        
        # Determine status
        if result.checks_failed > 0:
            has_error = any(i.severity == "error" for i in result.issues)
            result.status = ValidationStatus.INVALID if has_error else ValidationStatus.WARNING
        
        self._results.append(result)
        return result
    
    def validate_trail(
        self,
        trail: Dict[str, Any],
    ) -> AuditValidationResult:
        """Validate an entire audit trail."""
        result = AuditValidationResult(
            result_id=str(uuid.uuid4()),
            status=ValidationStatus.VALID,
            validated_at=datetime.now(),
            target_type="trail",
            target_id=trail.get("trail_id", "unknown"),
        )
        
        entries = trail.get("entries", [])
        
        # Check sequence continuity
        for i, entry in enumerate(entries):
            if entry.get("sequence") != i:
                result.issues.append(ValidationIssue(
                    issue_id=str(uuid.uuid4()),
                    severity="error",
                    category="sequence",
                    message=f"Sequence gap at position {i}",
                    location=f"entry[{i}]",
                ))
                result.checks_failed += 1
            else:
                result.checks_passed += 1
        
        # Check timestamp ordering
        last_time = None
        for i, entry in enumerate(entries):
            ts = entry.get("timestamp")
            if ts and last_time:
                if isinstance(ts, str):
                    ts = datetime.fromisoformat(ts)
                if isinstance(last_time, str):
                    last_time = datetime.fromisoformat(last_time)
                if ts < last_time:
                    result.issues.append(ValidationIssue(
                        issue_id=str(uuid.uuid4()),
                        severity="warning",
                        category="timestamp",
                        message=f"Timestamp out of order at position {i}",
                        location=f"entry[{i}]",
                    ))
                    result.checks_failed += 1
                else:
                    result.checks_passed += 1
            last_time = ts
        
        # Determine status
        if result.checks_failed > 0:
            has_error = any(i.severity == "error" for i in result.issues)
            result.status = ValidationStatus.INVALID if has_error else ValidationStatus.WARNING
        
        self._results.append(result)
        return result
    
    def validate_hash_chain(
        self,
        entries: List[Dict[str, Any]],
        hash_func: Callable[[Dict[str, Any], Optional[str]], str],
    ) -> AuditValidationResult:
        """Validate hash chain integrity."""
        result = AuditValidationResult(
            result_id=str(uuid.uuid4()),
            status=ValidationStatus.VALID,
            validated_at=datetime.now(),
            target_type="hash_chain",
            target_id=entries[0].get("entry_id", "unknown") if entries else "empty",
        )
        
        previous_hash = None
        for i, entry in enumerate(entries):
            expected = hash_func(entry, previous_hash)
            actual = entry.get("hash")
            
            if expected != actual:
                result.issues.append(ValidationIssue(
                    issue_id=str(uuid.uuid4()),
                    severity="error",
                    category="hash_mismatch",
                    message=f"Hash mismatch at position {i}",
                    location=f"entry[{i}]",
                ))
                result.checks_failed += 1
            else:
                result.checks_passed += 1
            
            previous_hash = actual
        
        if result.checks_failed > 0:
            result.status = ValidationStatus.INVALID
        
        self._results.append(result)
        return result
    
    def get_results(
        self,
        status: Optional[ValidationStatus] = None,
        limit: int = 100,
    ) -> List[AuditValidationResult]:
        """Get validation results."""
        results = self._results
        if status:
            results = [r for r in results if r.status == status]
        return results[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get validator statistics."""
        status_counts = {}
        for r in self._results:
            s = r.status.value
            status_counts[s] = status_counts.get(s, 0) + 1
        
        return {
            "total_validations": len(self._results),
            "custom_rules": len(self._rules),
            "status_counts": status_counts,
        }
