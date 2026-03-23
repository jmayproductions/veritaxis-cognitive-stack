# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Rollback Validator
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
    SKIPPED = "skipped"


@dataclass
class ValidationError:
    """A validation error."""
    error_id: str
    field: str
    message: str
    severity: str = "error"


@dataclass
class ValidationResult:
    """Result of rollback validation."""
    result_id: str
    status: ValidationStatus
    validated_at: datetime
    point_id: str
    checks_passed: int = 0
    checks_failed: int = 0
    errors: List[ValidationError] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


class RollbackValidator:
    """
    Validates rollback operations before execution.
    
    Validates:
    - State integrity
    - Rollback feasibility
    - Constraint compliance
    """
    
    def __init__(self):
        self._validators: Dict[str, Callable] = {}
        self._constraints: List[Callable[[Dict[str, Any], Dict[str, Any]], bool]] = []
        self._results: List[ValidationResult] = []
    
    def add_validator(
        self,
        name: str,
        validator: Callable[[Any], bool],
    ) -> None:
        """Add a field validator."""
        self._validators[name] = validator
    
    def add_constraint(
        self,
        constraint: Callable[[Dict[str, Any], Dict[str, Any]], bool],
    ) -> None:
        """Add a rollback constraint."""
        self._constraints.append(constraint)
    
    def validate(
        self,
        current_state: Dict[str, Any],
        target_state: Dict[str, Any],
        point_id: str,
    ) -> ValidationResult:
        """
        Validate a rollback operation.
        
        Args:
            current_state: Current state
            target_state: Target state to rollback to
            point_id: Rollback point ID
            
        Returns:
            ValidationResult
        """
        result = ValidationResult(
            result_id=str(uuid.uuid4()),
            status=ValidationStatus.VALID,
            validated_at=datetime.now(),
            point_id=point_id,
        )
        
        # Validate individual fields
        for field, validator in self._validators.items():
            if field in target_state:
                try:
                    is_valid = validator(target_state[field])
                    if is_valid:
                        result.checks_passed += 1
                    else:
                        result.checks_failed += 1
                        result.errors.append(ValidationError(
                            error_id=str(uuid.uuid4()),
                            field=field,
                            message=f"Field '{field}' failed validation",
                        ))
                except Exception as e:
                    result.checks_failed += 1
                    result.errors.append(ValidationError(
                        error_id=str(uuid.uuid4()),
                        field=field,
                        message=f"Validation error: {str(e)}",
                    ))
        
        # Check constraints
        for i, constraint in enumerate(self._constraints):
            try:
                is_valid = constraint(current_state, target_state)
                if is_valid:
                    result.checks_passed += 1
                else:
                    result.checks_failed += 1
                    result.errors.append(ValidationError(
                        error_id=str(uuid.uuid4()),
                        field=f"constraint_{i}",
                        message="Constraint violated",
                    ))
            except Exception as e:
                result.checks_failed += 1
                result.errors.append(ValidationError(
                    error_id=str(uuid.uuid4()),
                    field=f"constraint_{i}",
                    message=f"Constraint check error: {str(e)}",
                ))
        
        # Determine overall status
        if result.checks_failed > 0:
            result.status = ValidationStatus.INVALID
        elif result.warnings:
            result.status = ValidationStatus.WARNING
        
        self._results.append(result)
        return result
    
    def validate_state_integrity(
        self,
        state: Dict[str, Any],
    ) -> ValidationResult:
        """Validate state integrity."""
        result = ValidationResult(
            result_id=str(uuid.uuid4()),
            status=ValidationStatus.VALID,
            validated_at=datetime.now(),
            point_id="integrity_check",
        )
        
        # Check for None values in required fields
        for key, value in state.items():
            if value is None:
                result.warnings.append(f"Field '{key}' is None")
        
        # Check for serializable values
        for key, value in state.items():
            try:
                import json
                json.dumps({key: value}, default=str)
                result.checks_passed += 1
            except Exception as e:
                result.checks_failed += 1
                result.errors.append(ValidationError(
                    error_id=str(uuid.uuid4()),
                    field=key,
                    message=f"Not serializable: {str(e)}",
                ))
        
        if result.checks_failed > 0:
            result.status = ValidationStatus.INVALID
        elif result.warnings:
            result.status = ValidationStatus.WARNING
        
        self._results.append(result)
        return result
    
    def validate_rollback_chain(
        self,
        points: List[Dict[str, Any]],
    ) -> ValidationResult:
        """Validate a chain of rollback points."""
        result = ValidationResult(
            result_id=str(uuid.uuid4()),
            status=ValidationStatus.VALID,
            validated_at=datetime.now(),
            point_id="chain_validation",
        )
        
        for i, point in enumerate(points):
            if "state" not in point:
                result.errors.append(ValidationError(
                    error_id=str(uuid.uuid4()),
                    field=f"point_{i}",
                    message="Point missing state",
                ))
                result.checks_failed += 1
            else:
                result.checks_passed += 1
        
        if result.checks_failed > 0:
            result.status = ValidationStatus.INVALID
        
        self._results.append(result)
        return result
    
    def get_results(
        self,
        status: Optional[ValidationStatus] = None,
        limit: int = 100,
    ) -> List[ValidationResult]:
        """Get validation results."""
        results = self._results
        if status:
            results = [r for r in results if r.status == status]
        return results[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get validation statistics."""
        status_counts = {}
        for r in self._results:
            s = r.status.value
            status_counts[s] = status_counts.get(s, 0) + 1
        
        return {
            "total_validations": len(self._results),
            "validators_registered": len(self._validators),
            "constraints_registered": len(self._constraints),
            "status_counts": status_counts,
        }
