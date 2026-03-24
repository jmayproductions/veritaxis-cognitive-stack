# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Replay Validator
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum
import uuid


class ValidationStatus(str, Enum):
    """Validation status."""
    VALID = "valid"
    INVALID = "invalid"
    PARTIAL = "partial"
    UNKNOWN = "unknown"


@dataclass
class ValidationError:
    """Validation error."""
    step: int
    field: str
    expected: Any
    actual: Any
    message: str


@dataclass
class ValidationResult:
    """Result of replay validation."""
    validation_id: str
    execution_id: str
    status: ValidationStatus
    validated_at: datetime
    steps_validated: int = 0
    steps_failed: int = 0
    errors: List[ValidationError] = field(default_factory=list)
    
    @property
    def is_valid(self) -> bool:
        return self.status == ValidationStatus.VALID


class ReplayValidator:
    """
    Validates replay accuracy.
    
    Ensures:
    - Output matches original
    - No divergence
    - Determinism verification
    """
    
    def __init__(self):
        self._validations: Dict[str, ValidationResult] = {}
        self._strict_mode = True
    
    def validate(
        self,
        original_trace: List[Dict[str, Any]],
        replay_trace: List[Dict[str, Any]],
        execution_id: str = "",
    ) -> ValidationResult:
        """Validate replay against original."""
        validation_id = str(uuid.uuid4())
        
        errors = []
        steps_validated = 0
        steps_failed = 0
        
        # Check step count
        if len(original_trace) != len(replay_trace):
            errors.append(ValidationError(
                step=0,
                field="step_count",
                expected=len(original_trace),
                actual=len(replay_trace),
                message=f"Step count mismatch: {len(original_trace)} vs {len(replay_trace)}",
            ))
        
        # Validate each step
        for i, (orig, replay) in enumerate(zip(original_trace, replay_trace)):
            step_num = i + 1
            step_errors = self._validate_step(step_num, orig, replay)
            
            if step_errors:
                steps_failed += 1
                errors.extend(step_errors)
            else:
                steps_validated += 1
        
        # Determine status
        if not errors:
            status = ValidationStatus.VALID
        elif steps_validated > 0 and steps_failed > 0:
            status = ValidationStatus.PARTIAL
        else:
            status = ValidationStatus.INVALID
        
        result = ValidationResult(
            validation_id=validation_id,
            execution_id=execution_id,
            status=status,
            validated_at=datetime.now(),
            steps_validated=steps_validated,
            steps_failed=steps_failed,
            errors=errors,
        )
        
        self._validations[validation_id] = result
        return result
    
    def _validate_step(
        self,
        step_num: int,
        original: Dict[str, Any],
        replay: Dict[str, Any],
    ) -> List[ValidationError]:
        """Validate a single step."""
        errors = []
        
        # Compare hashes
        if original.get("output_hash") != replay.get("output_hash"):
            errors.append(ValidationError(
                step=step_num,
                field="output_hash",
                expected=original.get("output_hash", ""),
                actual=replay.get("output_hash", ""),
                message=f"Output hash mismatch at step {step_num}",
            ))
        
        # In strict mode, also compare input
        if self._strict_mode:
            if original.get("input_hash") != replay.get("input_hash"):
                errors.append(ValidationError(
                    step=step_num,
                    field="input_hash",
                    expected=original.get("input_hash", ""),
                    actual=replay.get("input_hash", ""),
                    message=f"Input hash mismatch at step {step_num}",
                ))
        
        return errors
    
    def validate_determinism(
        self,
        traces: List[List[Dict[str, Any]]],
        execution_id: str = "",
    ) -> ValidationResult:
        """Validate determinism across multiple replays."""
        validation_id = str(uuid.uuid4())
        errors = []
        
        if len(traces) < 2:
            result = ValidationResult(
                validation_id=validation_id,
                execution_id=execution_id,
                status=ValidationStatus.UNKNOWN,
                validated_at=datetime.now(),
            )
            self._validations[validation_id] = result
            return result
        
        reference = traces[0]
        
        for trace_idx, trace in enumerate(traces[1:], start=2):
            for step_idx, (ref_step, test_step) in enumerate(zip(reference, trace)):
                if ref_step.get("output_hash") != test_step.get("output_hash"):
                    errors.append(ValidationError(
                        step=step_idx + 1,
                        field="determinism",
                        expected=ref_step.get("output_hash", ""),
                        actual=test_step.get("output_hash", ""),
                        message=f"Non-determinism detected at step {step_idx + 1} in trace {trace_idx}",
                    ))
        
        status = ValidationStatus.VALID if not errors else ValidationStatus.INVALID
        
        result = ValidationResult(
            validation_id=validation_id,
            execution_id=execution_id,
            status=status,
            validated_at=datetime.now(),
            steps_validated=len(reference),
            steps_failed=len(errors),
            errors=errors,
        )
        
        self._validations[validation_id] = result
        return result
    
    def set_strict_mode(self, strict: bool) -> None:
        """Set strict validation mode."""
        self._strict_mode = strict
    
    def get_validation(self, validation_id: str) -> Optional[ValidationResult]:
        """Get a validation result."""
        return self._validations.get(validation_id)
    
    def get_validations(self, limit: int = 100) -> List[ValidationResult]:
        """Get validation history."""
        results = sorted(
            self._validations.values(),
            key=lambda r: r.validated_at,
            reverse=True,
        )
        return results[:limit]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get validator statistics."""
        valid = sum(1 for v in self._validations.values() if v.is_valid)
        
        return {
            "total_validations": len(self._validations),
            "valid": valid,
            "invalid": len(self._validations) - valid,
            "strict_mode": self._strict_mode,
        }
